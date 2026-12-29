#!/usr/bin/env node
/**
 * Real KaTeX compilation validator for Weixue Portable Text items.json / full_book_items.json.
 * Usage: node scripts/check_katex.js <path-to-items.json> [--json]
 * Exit codes:
 *   0 = all formulas compiled cleanly
 *   1 = one or more KaTeX parse errors found
 *   2 = KaTeX runtime inaccessible (e.g. missing install or sandbox EPERM on symlinked node_modules)
 */
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..');

function loadKatex() {
  const candidates = [
    path.join(ROOT, 'review-app/node_modules/vditor/dist/js/katex/katex.min.js'),
    path.join(ROOT, 'review-app/node_modules/katex/dist/katex.min.js'),
    path.join(ROOT, 'node_modules/katex/dist/katex.min.js'),
  ];
  for (const p of candidates) {
    try {
      if (fs.existsSync(p)) {
        return require(p);
      }
    } catch (e) {
      if (e && (e.code === 'EPERM' || e.code === 'ERR_INVALID_PACKAGE_CONFIG')) {
        return { _blocked: e.message };
      }
    }
  }
  // Fallback: check pnpm store
  const pnpmDir = path.join(ROOT, 'review-app/node_modules/.pnpm');
  try {
    if (fs.existsSync(pnpmDir)) {
      for (const entry of fs.readdirSync(pnpmDir)) {
        if (entry.startsWith('katex@')) {
          const p = path.join(pnpmDir, entry, 'node_modules/katex/dist/katex.min.js');
          try {
            return require(p);
          } catch (e) {
            return { _blocked: e.message };
          }
        }
      }
    }
  } catch (e) {
    return { _blocked: e.message };
  }
  return null;
}

function main() {
  const args = process.argv.slice(2);
  const asJson = args.includes('--json');
  const target = args.find((a) => !a.startsWith('--'));
  if (!target) {
    console.error('Usage: node scripts/check_katex.js <items.json> [--json]');
    process.exit(2);
  }

  const katex = loadKatex();
  if (!katex || katex._blocked) {
    const msg = katex && katex._blocked ? `KaTeX runtime blocked (${katex._blocked})` : 'KaTeX runtime not found';
    if (asJson) {
      console.log(JSON.stringify({ skipped: true, reason: msg, total: 0, errors: [] }));
    } else {
      console.error(`[check_katex] SKIPPED: ${msg}`);
    }
    process.exit(2);
  }

  const raw = JSON.parse(fs.readFileSync(path.resolve(target), 'utf8'));
  const items = Array.isArray(raw) ? raw : (raw.items || raw.list || []);

  let total = 0;
  const errors = [];

  function walk(blocks, qid, loc) {
    if (!Array.isArray(blocks)) return;
    for (const b of blocks) {
      if (!b || typeof b !== 'object') continue;
      const t = b._type || b.type;
      if (t === 'latexFormula') {
        total++;
        const tex = b.latex !== undefined ? b.latex : (b.text || '');
        try {
          katex.renderToString(tex, { throwOnError: true, strict: false });
        } catch (e) {
          errors.push({ qid, loc, tex, err: e.message });
        }
      }
      if (Array.isArray(b.children)) walk(b.children, qid, loc);
    }
  }

  for (const it of items) {
    const qid = it.id || (it._meta && it._meta.id) || '?';
    walk(it.content, qid, 'stem');
    if (Array.isArray(it.instruction_json)) walk(it.instruction_json, qid, 'instruction');
    const ex = it.exercise || {};
    for (const sq of (ex.item_list || [])) {
      walk(sq.text, qid, 'sq_text');
      if (Array.isArray(sq.answer)) walk(sq.answer, qid, 'answer');
      walk(sq.analysis, qid, 'analysis');
      for (let oi = 0; oi < (sq.options || []).length; oi++) {
        walk(sq.options[oi].text, qid, `opt_${String.fromCharCode(65 + oi)}`);
      }
    }
  }

  if (asJson) {
    console.log(JSON.stringify({ skipped: false, total, error_count: errors.length, errors: errors.slice(0, 50) }));
  } else {
    console.log(`Total latexFormula nodes: ${total} | KaTeX errors: ${errors.length}`);
    for (const e of errors.slice(0, 40)) {
      console.log(`  [${e.qid}] (${e.loc}) ${JSON.stringify(e.tex)} => ${e.err}`);
    }
  }
  process.exit(errors.length > 0 ? 1 : 0);
}

main();
