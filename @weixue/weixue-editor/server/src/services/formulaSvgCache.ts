import { randomUUID } from "node:crypto";
import { mkdir, readFile, readdir, rename, stat, unlink, writeFile } from "node:fs/promises";
import path from "node:path";
import baseConfig from "../config/base-config.js";

export interface FormulaCacheOptions {
  directory: string;
  ttlMs: number;
  memoryMaxBytes: number;
  diskMaxBytes: number;
  maxEntries: number;
  maxEntryBytes: number;
}

interface MemoryEntry {
  svg: string;
  bytes: number;
  expiresAt: number;
}

export interface CachedFormulaSvg {
  svg: string;
  cache: "MEMORY" | "DISK";
}

export class FormulaSvgCache {
  private readonly memory = new Map<string, MemoryEntry>();
  private memoryBytes = 0;
  private maintenance?: Promise<void>;
  private lastMaintenanceAt = 0;
  private bytesWritten = 0;
  private lastWarningAt = 0;

  constructor(private readonly options: FormulaCacheOptions = {
    directory: baseConfig.FORMULA.CACHE_DIR,
    ttlMs: baseConfig.FORMULA.CACHE_TTL_MS,
    memoryMaxBytes: baseConfig.FORMULA.CACHE_MEMORY_MAX_BYTES,
    diskMaxBytes: baseConfig.FORMULA.CACHE_DISK_MAX_BYTES,
    maxEntries: baseConfig.FORMULA.CACHE_MAX_ENTRIES,
    maxEntryBytes: baseConfig.FORMULA.CACHE_MAX_ENTRY_BYTES,
  }) {}

  async get(key: string): Promise<CachedFormulaSvg | undefined> {
    const entry = this.memory.get(key);
    if (entry) {
      this.removeMemory(key);
      if (entry.expiresAt > Date.now()) {
        this.remember(key, entry);
        return { svg: entry.svg, cache: "MEMORY" };
      }
    }

    try {
      const file = this.filePath(key);
      const info = await stat(file);
      const expiresAt = info.mtimeMs + this.options.ttlMs;
      if (expiresAt <= Date.now() || info.size > this.options.maxEntryBytes) return undefined;
      const svg = await readFile(file, "utf8");
      this.remember(key, { svg, bytes: Buffer.byteLength(svg), expiresAt });
      return { svg, cache: "DISK" };
    } catch (error) {
      if (!isMissing(error)) this.warn(error);
      return undefined;
    }
  }

  async set(key: string, svg: string): Promise<void> {
    const bytes = Buffer.byteLength(svg);
    if (bytes > this.options.maxEntryBytes) return;
    this.remember(key, { svg, bytes, expiresAt: Date.now() + this.options.ttlMs });
    if (bytes > this.options.diskMaxBytes) return;

    const file = this.filePath(key);
    const temporaryFile = `${file}.${randomUUID()}.tmp`;
    try {
      await mkdir(this.options.directory, { recursive: true });
      // Atomic replacement also permits several server processes to share the directory.
      await writeFile(temporaryFile, svg, { flag: "wx", mode: 0o600 });
      await rename(temporaryFile, file);
      this.bytesWritten += bytes;
      await this.maintain();
    } catch (error) {
      this.warn(error);
    } finally {
      await unlink(temporaryFile).catch(() => undefined);
    }
  }

  // Lazy maintenance avoids a background timer keeping the server alive.
  async maintain(force = false): Promise<void> {
    if (this.maintenance) return this.maintenance;
    if (!force && Date.now() - this.lastMaintenanceAt < 60_000
      && this.bytesWritten < Math.min(this.options.diskMaxBytes / 4, 16 * 1024 * 1024)) return;
    this.lastMaintenanceAt = Date.now();
    this.bytesWritten = 0;
    this.maintenance = this.pruneDisk().catch((error: unknown) => this.warn(error));
    try {
      await this.maintenance;
    } finally {
      this.maintenance = undefined;
    }
  }

  private remember(key: string, entry: MemoryEntry): void {
    this.removeMemory(key);
    if (entry.bytes > this.options.memoryMaxBytes) return;
    this.memory.set(key, entry);
    this.memoryBytes += entry.bytes;
    while (this.memoryBytes > this.options.memoryMaxBytes || this.memory.size > this.options.maxEntries) {
      const oldest = this.memory.keys().next().value;
      if (oldest === undefined) break;
      this.removeMemory(oldest);
    }
  }

  private removeMemory(key: string): void {
    const entry = this.memory.get(key);
    if (entry) this.memoryBytes -= entry.bytes;
    this.memory.delete(key);
  }

  private filePath(key: string): string {
    return path.join(this.options.directory, `${key}.svg`);
  }

  private async pruneDisk(): Promise<void> {
    const files = await readdir(this.options.directory, { withFileTypes: true });
    const retained: { file: string; bytes: number; mtimeMs: number }[] = [];
    let totalBytes = 0;
    const now = Date.now();
    for (const entry of files) {
      if (!entry.isFile() || !/^[a-f0-9]{64}\.svg(?:\.[a-f0-9-]+\.tmp)?$/.test(entry.name)) continue;
      const file = path.join(this.options.directory, entry.name);
      try {
        const info = await stat(file);
        if (entry.name.endsWith(".tmp")) {
          if (now - info.mtimeMs > 60 * 60 * 1_000) await unlink(file);
        } else if (now - info.mtimeMs >= this.options.ttlMs || info.size > this.options.maxEntryBytes) {
          await unlink(file);
        } else {
          retained.push({ file, bytes: info.size, mtimeMs: info.mtimeMs });
          totalBytes += info.size;
        }
      } catch (error) {
        if (!isMissing(error)) throw error;
      }
    }
    retained.sort((left, right) => left.mtimeMs - right.mtimeMs);
    let count = retained.length;
    for (const entry of retained) {
      if (totalBytes <= this.options.diskMaxBytes && count <= this.options.maxEntries) break;
      await unlink(entry.file).catch((error: unknown) => { if (!isMissing(error)) throw error; });
      totalBytes -= entry.bytes;
      count -= 1;
    }
  }

  private warn(error: unknown): void {
    if (Date.now() - this.lastWarningAt < 60_000) return;
    this.lastWarningAt = Date.now();
    console.warn(JSON.stringify({
      level: "warn",
      event: "formula_cache_io_error",
      error: error instanceof Error ? error.message : String(error),
    }));
  }
}

function isMissing(error: unknown): boolean {
  return (error as NodeJS.ErrnoException)?.code === "ENOENT";
}
