import type { AnyExtension } from "@tiptap/core";
import {
  PLUGIN_API_VERSION,
  type ConfiguredWeixueEditorPlugin,
  type PluginContributions,
  type PluginHostCreateOptions,
  type PluginHtmlMarkRenderer,
  type PluginHtmlTypeRenderer,
  type PluginMarkerExtractor,
  type PluginMarkdownHandler,
  type PluginClipboardHandler,
  type PluginPasteReferenceHandler,
  type PluginMigration,
  type PluginOriginExtractor,
  type PluginPublicRegistry,
  type PluginVueMarkRenderer,
  type PluginVueTypeRenderer,
  type PortableTextTransformer,
  type WeixueEditorPluginInput,
  type WeixuePluginError,
} from "./types";
import { normalizePluginInput } from "./sdk";

interface ResolvedPlugin {
  configured: ConfiguredWeixueEditorPlugin<any, any>;
  contributions: PluginContributions<any>;
  setupComplete: boolean;
  destroyed: boolean;
}

export class PluginHostError extends Error {
  pluginError: WeixuePluginError;

  constructor(pluginError: WeixuePluginError) {
    super(pluginError.message);
    this.name = "PluginHostError";
    this.pluginError = pluginError;
  }
}

function parseVersion(value: string): [number, number, number] | null {
  const match = String(value || "").trim().match(/^(\d+)\.(\d+)\.(\d+)(?:[-+].*)?$/);
  return match ? [Number(match[1]), Number(match[2]), Number(match[3])] : null;
}

function compareVersion(left: [number, number, number], right: [number, number, number]): number {
  for (let index = 0; index < 3; index += 1) {
    if (left[index] !== right[index]) return left[index] - right[index];
  }
  return 0;
}

function satisfiesVersion(version: string, range: string): boolean {
  const actual = parseVersion(version);
  const requested = String(range || "*").trim();
  if (!actual || requested === "*" || requested.toLowerCase() === "latest") return !!actual;

  const candidates = requested.split(/\s+/).filter(Boolean);
  return candidates.every((candidate) => {
    const operator = candidate.match(/^(\^|~|>=|<=|>|<|=)?(\d+)(?:\.(\d+|x|\*))?(?:\.(\d+|x|\*))?$/i);
    if (!operator) return false;
    const [, token = "=", majorRaw, minorRaw = "0", patchRaw = "0"] = operator;
    const major = Number(majorRaw);
    if (minorRaw === "x" || minorRaw === "*") return actual[0] === major;
    const minor = Number(minorRaw);
    if (patchRaw === "x" || patchRaw === "*") return actual[0] === major && actual[1] === minor;
    const target: [number, number, number] = [major, minor, Number(patchRaw)];
    const comparison = compareVersion(actual, target);
    if (token === "^") return actual[0] === major && comparison >= 0;
    if (token === "~") return actual[0] === major && actual[1] === minor && comparison >= 0;
    if (token === ">=") return comparison >= 0;
    if (token === "<=") return comparison <= 0;
    if (token === ">") return comparison > 0;
    if (token === "<") return comparison < 0;
    return comparison === 0;
  });
}

function toPluginError(
  pluginId: string,
  phase: WeixuePluginError["phase"],
  code: string,
  message: string,
  cause?: unknown,
  fatal = true,
): WeixuePluginError {
  return { pluginId, phase, code, fatal, message, cause };
}

function resolvePluginOrder(
  configuredPlugins: ConfiguredWeixueEditorPlugin<any, any>[],
): ConfiguredWeixueEditorPlugin<any, any>[] {
  const byId = new Map<string, ConfiguredWeixueEditorPlugin<any, any>>();
  configuredPlugins.forEach((configured) => {
    const { plugin } = configured;
    if (byId.has(plugin.id)) {
      throw new PluginHostError(toPluginError(plugin.id, "resolve", "DUPLICATE_PLUGIN_ID", `插件 ID 重复：${plugin.id}`));
    }
    byId.set(plugin.id, configured);
  });

  configuredPlugins.forEach(({ plugin }) => {
    Object.entries(plugin.dependencies || {}).forEach(([dependencyId, range]) => {
      const dependency = byId.get(dependencyId)?.plugin;
      if (!dependency) {
        throw new PluginHostError(toPluginError(plugin.id, "resolve", "MISSING_PLUGIN_DEPENDENCY", `插件 ${plugin.id} 缺少依赖 ${dependencyId}`));
      }
      if (!satisfiesVersion(dependency.version, range)) {
        throw new PluginHostError(toPluginError(plugin.id, "resolve", "INCOMPATIBLE_PLUGIN_DEPENDENCY", `插件 ${plugin.id} 需要 ${dependencyId}@${range}，当前为 ${dependency.version}`));
      }
    });
  });

  const visiting = new Set<string>();
  const visited = new Set<string>();
  const ordered: ConfiguredWeixueEditorPlugin<any, any>[] = [];

  const visit = (configured: ConfiguredWeixueEditorPlugin<any, any>) => {
    const id = configured.plugin.id;
    if (visited.has(id)) return;
    if (visiting.has(id)) {
      throw new PluginHostError(toPluginError(id, "resolve", "CYCLIC_PLUGIN_DEPENDENCY", `插件依赖存在循环：${id}`));
    }
    visiting.add(id);
    Object.keys(configured.plugin.dependencies || {}).forEach((dependencyId) => visit(byId.get(dependencyId)!));
    visiting.delete(id);
    visited.add(id);
    ordered.push(configured);
  };

  configuredPlugins.forEach(visit);
  return ordered;
}

class ReadonlyPluginPublicRegistry implements PluginPublicRegistry {
  constructor(private readonly values: Map<string, unknown>) {}

  get<T = unknown>(pluginId: string): T | undefined {
    return this.values.get(pluginId) as T | undefined;
  }

  has(pluginId: string): boolean {
    return this.values.has(pluginId);
  }

  ids(): readonly string[] {
    return Object.freeze([...this.values.keys()]);
  }
}

export class PluginHost {
  readonly extensions: AnyExtension[] = [];
  private availableNodeTypes?: ReadonlySet<string>;
  setAvailableNodeTypes(names: Iterable<string>) { this.availableNodeTypes = new Set(names); }
  hasNodeType(name: string): boolean | undefined { return this.availableNodeTypes?.has(name); }
  readonly transformersByPortable = new Map<string, PortableTextTransformer>();
  readonly transformersByTiptap = new Map<string, PortableTextTransformer>();
  readonly vueTypes = new Map<string, PluginVueTypeRenderer | any>();
  readonly vueMarks = new Map<string, PluginVueMarkRenderer | any>();
  readonly htmlTypes = new Map<string, PluginHtmlTypeRenderer>();
  readonly htmlMarks = new Map<string, PluginHtmlMarkRenderer>();
  readonly originExtractors = new Map<string, PluginOriginExtractor>();
  readonly markerExtractors: Array<{ pluginId: string; extractor: PluginMarkerExtractor }> = [];
  readonly markdownHandlers: Array<{ pluginId: string; handler: PluginMarkdownHandler }> = [];
  readonly pasteReferenceHandlers: Array<{pluginId:string;handler:PluginPasteReferenceHandler}> = [];
  readonly clipboardHandlers: Array<{ pluginId: string; handler: PluginClipboardHandler }> = [];
  readonly migrations = new Map<string, PluginMigration[]>();
  readonly portableTypesByPlugin = new Map<string, Set<string>>();
  readonly keyedTypes = new Set<string>();
  readonly publicApis: PluginPublicRegistry;

  private readonly apiValues = new Map<string, unknown>();
  private readonly contributionOwners = new Map<string, string>();
  private readonly resolved: ResolvedPlugin[] = [];
  private destroyed = false;

  constructor(
    readonly pluginIds: string[],
    private readonly options: PluginHostCreateOptions,
  ) {
    this.publicApis = new ReadonlyPluginPublicRegistry(this.apiValues);
  }

  getTransformerForPortable(type: string): PortableTextTransformer | undefined {
    return this.transformersByPortable.get(type);
  }

  getTransformerForTiptap(type: string): PortableTextTransformer | undefined {
    return this.transformersByTiptap.get(type);
  }

  getPluginApi<T = unknown>(pluginId: string): T | undefined {
    return this.publicApis.get<T>(pluginId);
  }

  getContributionOwner(kind: string, name: string): string | undefined {
    return this.contributionOwners.get(`${kind}:${name}`);
  }

  getSummary() {
    return {
      pluginIds: [...this.pluginIds],
      extensions: this.extensions.map((extension: any) => extension?.name).filter(Boolean),
      portableTypes: [...this.transformersByPortable.keys()],
    };
  }

  async destroy(): Promise<void> {
    if (this.destroyed) return;
    this.destroyed = true;
    for (const resolved of [...this.resolved].reverse()) {
      if (resolved.destroyed) continue;
      resolved.destroyed = true;
      if (!resolved.setupComplete || !resolved.contributions.destroy) continue;
      try {
        await resolved.contributions.destroy();
      } catch (cause) {
        this.report(toPluginError(resolved.configured.plugin.id, "destroy", "PLUGIN_DESTROY_FAILED", `插件 ${resolved.configured.plugin.id} 清理失败`, cause, false));
      }
    }
  }

  report(error: WeixuePluginError): void {
    this.options.onError?.(error);
  }

  addResolved(configured: ConfiguredWeixueEditorPlugin<any, any>): ResolvedPlugin {
    const plugin = configured.plugin;
    if (!plugin.id || !/^[a-z0-9][a-z0-9._-]*$/i.test(plugin.id)) {
      throw new PluginHostError(toPluginError(plugin.id || "<unknown>", "validate", "INVALID_PLUGIN_ID", `无效插件 ID：${plugin.id || "<empty>"}`));
    }
    if (!parseVersion(plugin.version)) {
      throw new PluginHostError(toPluginError(plugin.id, "validate", "INVALID_PLUGIN_VERSION", `插件 ${plugin.id} 的 version 必须是语义版本`));
    }
    if (plugin.apiVersion !== PLUGIN_API_VERSION) {
      throw new PluginHostError(toPluginError(plugin.id, "validate", "INCOMPATIBLE_PLUGIN_API", `插件 ${plugin.id} 使用 API ${plugin.apiVersion}，当前支持 ${PLUGIN_API_VERSION}`));
    }

    let contributions: PluginContributions<any>;
    try {
      contributions = plugin.create({
        pluginId: plugin.id,
        getPluginApi: <T>(id: string) => this.getPluginApi<T>(id),
        emit: (name, payload) => this.options.onEvent?.({ pluginId: plugin.id, name, payload }),
        report: (error) => this.report({ ...error, pluginId: plugin.id }),
      }, configured.options);
    } catch (cause) {
      throw new PluginHostError(toPluginError(plugin.id, "create", "PLUGIN_CREATE_FAILED", `插件 ${plugin.id} 创建失败`, cause));
    }

    const resolved: ResolvedPlugin = { configured, contributions: contributions || {}, setupComplete: false, destroyed: false };
    this.registerContributions(resolved);
    this.resolved.push(resolved);

    return resolved;
  }

  async setupResolved(resolved: ResolvedPlugin): Promise<void> {
    const { plugin } = resolved.configured;
    const { contributions } = resolved;
    if (!this.options.dryRun && contributions.setup) {
      try {
        await contributions.setup();
        resolved.setupComplete = true;
      } catch (cause) {
        throw new PluginHostError(toPluginError(plugin.id, "setup", "PLUGIN_SETUP_FAILED", `插件 ${plugin.id} 初始化失败`, cause));
      }
    } else {
      resolved.setupComplete = true;
    }
  }

  private registerContributions(resolved: ResolvedPlugin): void {
    const { plugin } = resolved.configured;
    const contributions = resolved.contributions;

    (contributions.pasteReferences || []).forEach(handler => this.pasteReferenceHandlers.push({pluginId:plugin.id,handler}));

    (contributions.extensions || []).forEach((extension: any) => {
      const name = extension?.name;
      if (!name) throw new PluginHostError(toPluginError(plugin.id, "validate", "INVALID_EXTENSION", `插件 ${plugin.id} 提供了没有 name 的 extension`));
      if (this.extensions.some((item: any) => item?.name === name)) {
        throw new PluginHostError(toPluginError(plugin.id, "resolve", "DUPLICATE_EXTENSION", `Tiptap extension name 重复：${name}`));
      }
      this.extensions.push(extension);
    });

    (contributions.transformers || []).forEach((transformer) => {
      const portableType = transformer.portableType;
      const tiptapType = transformer.tiptapType || portableType;
      if (!portableType || !tiptapType) {
        throw new PluginHostError(toPluginError(plugin.id, "validate", "INVALID_TRANSFORMER", `插件 ${plugin.id} transformer 缺少类型声明`));
      }
      if (this.transformersByPortable.has(portableType) || this.transformersByTiptap.has(tiptapType)) {
        throw new PluginHostError(toPluginError(plugin.id, "resolve", "DUPLICATE_TRANSFORMER", `内容转换类型冲突：${portableType}/${tiptapType}`));
      }
      const normalized = { ...transformer, pluginId: plugin.id, tiptapType };
      this.transformersByPortable.set(portableType, normalized);
      this.transformersByTiptap.set(tiptapType, normalized);
      const pluginPortableTypes = this.portableTypesByPlugin.get(plugin.id) || new Set<string>();
      pluginPortableTypes.add(portableType);
      this.portableTypesByPlugin.set(plugin.id, pluginPortableTypes);
      if (transformer.keyed) this.keyedTypes.add(tiptapType);
    });

    this.registerMap(plugin.id, "vue-type", "Vue type renderer", contributions.renderers?.vue?.types, this.vueTypes);
    this.registerMap(plugin.id, "vue-mark", "Vue mark renderer", contributions.renderers?.vue?.marks, this.vueMarks);
    this.registerMap(plugin.id, "html-type", "HTML type renderer", contributions.renderers?.html?.types, this.htmlTypes);
    this.registerMap(plugin.id, "html-mark", "HTML mark renderer", contributions.renderers?.html?.marks, this.htmlMarks);
    this.registerMap(plugin.id, "origin", "origin extractor", contributions.renderers?.origin, this.originExtractors);

    (contributions.markers || []).forEach((extractor) => this.markerExtractors.push({ pluginId: plugin.id, extractor }));
    (contributions.markdown || []).forEach((handler) => this.markdownHandlers.push({ pluginId: plugin.id, handler }));
    (contributions.clipboard || []).forEach((handler) => this.clipboardHandlers.push({ pluginId: plugin.id, handler }));
    if (contributions.migrations?.length) {
      this.migrations.set(plugin.id, [...contributions.migrations].sort((a, b) => a.fromVersion - b.fromVersion));
    }
    (contributions.keyedTypes || []).forEach((name) => this.keyedTypes.add(name));
    if (contributions.api !== undefined) this.apiValues.set(plugin.id, contributions.api);
  }

  private registerMap<T>(pluginId: string, kind: string, label: string, source: Record<string, T> | undefined, target: Map<string, T>): void {
    Object.entries(source || {}).forEach(([name, value]) => {
      if (target.has(name)) {
        throw new PluginHostError(toPluginError(pluginId, "resolve", "DUPLICATE_CONTRIBUTION", `${label} 重复：${name}`));
      }
      target.set(name, value as T);
      this.contributionOwners.set(`${kind}:${name}`, pluginId);
    });
  }
}

export async function createPluginHost(
  plugins: readonly WeixueEditorPluginInput[] = [],
  options: PluginHostCreateOptions = {},
): Promise<PluginHost> {
  const configured = plugins.map(normalizePluginInput);
  let ordered: ConfiguredWeixueEditorPlugin<any, any>[];
  try {
    ordered = resolvePluginOrder(configured);
  } catch (cause: any) {
    if (cause?.pluginError) options.onError?.(cause.pluginError);
    throw cause;
  }

  const host = new PluginHost(ordered.map((entry) => entry.plugin.id), options);
  try {
    const resolved = ordered.map((entry) => host.addResolved(entry));
    for (const entry of resolved) await host.setupResolved(entry);
    return host;
  } catch (cause: any) {
    if (cause?.pluginError) host.report(cause.pluginError);
    await host.destroy();
    throw cause;
  }
}

/**
 * 为同步转换和纯渲染函数创建只包含声明贡献的 host。
 * 该路径不会运行 setup/destroy；需要生命周期的插件应使用异步 createPluginHost。
 */
export function createPluginHostSync(
  plugins: readonly WeixueEditorPluginInput[] = [],
  options: Omit<PluginHostCreateOptions, "dryRun"> = {},
): PluginHost {
  const configured = plugins.map(normalizePluginInput);
  const ordered = resolvePluginOrder(configured);
  const host = new PluginHost(ordered.map((entry) => entry.plugin.id), { ...options, dryRun: true });
  ordered.forEach((entry) => host.addResolved(entry));
  return host;
}
