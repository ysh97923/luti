/** 测量与装饰 DOM 的共享部分，不依赖编辑器实例。 */
export function createLayoutWidget(breaks: number, gap: number) {
  const element = document.createElement('span');
  element.className = 'wxe-layout-widget';
  element.contentEditable = 'false';
  element.setAttribute('aria-hidden', 'true');
  for (let i = 0; i < breaks; i++) element.append(document.createElement('br'));
  if (gap > 0.01) {
    const spacer = document.createElement('span');
    spacer.style.cssText = `display:inline-block;width:${gap}px;height:0;vertical-align:baseline;`;
    element.append(spacer);
  }
  return element;
}

export function createTextMeter() {
  const meter = document.createElement('span');
  meter.style.cssText = 'position:fixed;left:-100000px;top:0;visibility:hidden;white-space:pre;width:max-content;pointer-events:none;';
  meter.setAttribute('aria-hidden', 'true');
  document.body.append(meter);
  const cache = new Map<string, number>();
  const sources = new WeakMap<Element, {signature: string; values: string[]}>();
  return {
    width(text: string, source: Element) {
      const properties = ['font-family', 'font-size', 'font-weight', 'font-style', 'letter-spacing', 'word-spacing', 'font-kerning', 'font-feature-settings', 'font-variation-settings', 'font-variant', 'font-stretch'];
      let measured = sources.get(source);
      if (!measured) {
        const style = getComputedStyle(source);
        const values = properties.map(property => style.getPropertyValue(property));
        measured = {signature:values.join('|'),values};
        sources.set(source,measured);
      }
      const signature = measured.signature + '\0' + text;
      if (cache.has(signature)) return cache.get(signature)!;
      properties.forEach((property,index) => meter.style.setProperty(property,measured!.values[index]));
      meter.textContent = text;
      const width = meter.getBoundingClientRect().width;
      cache.set(signature, width);
      return width;
    },
    destroy: () => meter.remove(),
  };
}

/** 用浏览器的行盒和零尺寸基线标记测量，不用 font-size 猜测 ascent。 */
export function createLineMeter(paragraph: HTMLElement) {
  const host = document.createElement('div');
  const paragraphStyle = getComputedStyle(paragraph);
  const fontProperties = ['font-family', 'font-size', 'font-weight', 'font-style', 'line-height', 'letter-spacing', 'word-spacing', 'font-kerning', 'font-feature-settings','font-variation-settings','font-variant','font-stretch'];
  for (const property of fontProperties) host.style.setProperty(property, paragraphStyle.getPropertyValue(property));
  host.style.cssText += ';position:fixed;left:-100000px;top:0;visibility:hidden;white-space:pre;width:max-content;padding:0;margin:0;border:0;';
  host.setAttribute('aria-hidden', 'true');
  const baseline = document.createElement('span');
  baseline.style.cssText = 'display:inline-block;width:0;height:0;padding:0;margin:0;border:0;vertical-align:baseline;';
  document.body.append(host);
  const measure = (content?: HTMLElement) => {
    host.replaceChildren(...(content ? [content] : []), baseline);
    const rect = host.getBoundingClientRect();
    const baselineY = baseline.getBoundingClientRect().top;
    return { ascent: baselineY - rect.top, descent: rect.bottom - baselineY };
  };
  const base = measure();
  const cache = new Map<string, { ascent: number; descent: number }>();
  const textSources = new WeakMap<HTMLElement, {ascent:number;descent:number}>();
  return {
    base,
    text(source: HTMLElement) {
      const cached = textSources.get(source);
      if (cached) return cached;
      const style = getComputedStyle(source);
      const signature = fontProperties.map(p => style.getPropertyValue(p)).concat(style.verticalAlign).join('|');
      if (!cache.has(signature)) {
        const text = document.createElement('span');
        for (const property of fontProperties) text.style.setProperty(property, style.getPropertyValue(property));
        text.style.verticalAlign = style.verticalAlign;
        text.textContent = 'Mg';
        cache.set(signature, measure(text));
      }
      const result = cache.get(signature)!;
      textSources.set(source,result);
      return result;
    },
    atom(source: HTMLElement) {
      // 克隆仅用于离屏测量，不挂载组件或复用其交互状态。
      // 固化计算样式，避免脱离原父级后丢失 scoped/继承样式与基线。
      const copy = source.cloneNode(true) as HTMLElement;
      const originals = [source, ...Array.from(source.querySelectorAll('*'))];
      const copies = [copy, ...Array.from(copy.querySelectorAll('*'))];
      originals.forEach((original, index) => {
        const target = copies[index] as HTMLElement;
        if (!target.style) return;
        const style = getComputedStyle(original);
        const properties = [...fontProperties,'display','box-sizing','width','height','min-width','min-height','max-width','max-height','position','top','right','bottom','left','transform','transform-origin','vertical-align','white-space','overflow','align-items','align-content','justify-content','flex-direction','flex-wrap','gap','order','flex','direction','writing-mode'];
        for (const side of ['top','right','bottom','left']) properties.push(`margin-${side}`,`padding-${side}`,`border-${side}-width`,`border-${side}-style`);
        for (const property of properties) target.style.setProperty(property, style.getPropertyValue(property));
        target.removeAttribute('id');
      });
      return measure(copy);
    },
    destroy: () => host.remove(),
  };
}
