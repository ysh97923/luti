// Validate generated formulas through the exact renderer used by review-app.
import fs from 'node:fs';
import { u as renderLatexHtml } from '../../review-app/node_modules/@weixue/weixue-editor/dist/WeixueEditor/module/html-6e5ab6be.js';
const dataset = JSON.parse(fs.readFileSync('workspaces/2A_TR/full_book_items.json', 'utf8'));
let checked = 0;
const failures = [];
function walk(value, id, path) {
  if (Array.isArray(value)) return value.forEach((child, i) => walk(child, id, `${path}/${i}`));
  if (!value || typeof value !== 'object') return;
  if (value._type === 'latexFormula') {
    checked++;
    const rendered = renderLatexHtml(value.latex, value.displayMode);
    if (/katex-error|WXE-latex-render-error|color:\s*#cc0000/i.test(rendered)) failures.push({id, path, latex:value.latex, rendered});
  }
  for (const [key, child] of Object.entries(value)) walk(child, id, `${path}/${key}`);
}
for (const item of dataset.items) walk(item, item.id, '');
fs.writeFileSync('workspaces/2A_TR/math_render_audit.json', JSON.stringify({checked, failures}, null, 2));
console.log(JSON.stringify({checked, failures:failures.length, examples:failures.slice(0,12).map(({id,path,latex})=>({id,path,latex}))},null,2));
process.exitCode = failures.length ? 1 : 0;
