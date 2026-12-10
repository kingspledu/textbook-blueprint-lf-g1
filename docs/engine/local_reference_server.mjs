/**
 * PHASE 5: AI Reference Website & REST JSON API Server (Node.js 24, zero external dependencies).
 * Implements Section 15-2 (12 menus) and Section 15-3 (AI Data Access API).
 */
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, '..');
const PORT = Number(process.env.PORT || 4173);

const MIME = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.pdf': 'application/pdf',
  '.md': 'text/markdown; charset=utf-8',
};

function readJsonSafe(relPath, fallback = null) {
  const full = path.join(ROOT, relPath);
  if (!fs.existsSync(full)) return fallback;
  return JSON.parse(fs.readFileSync(full, 'utf-8'));
}

function sendJson(res, status, obj) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Access-Control-Allow-Origin': '*',
  });
  res.end(JSON.stringify(obj, null, 2));
}

function serveFile(res, fullPath) {
  if (!fs.existsSync(fullPath) || fs.statSync(fullPath).isDirectory()) {
    res.writeHead(404);
    res.end('Not Found');
    return;
  }
  const ext = path.extname(fullPath).toLowerCase();
  res.writeHead(200, { 'Content-Type': MIME[ext] || 'application/octet-stream' });
  fs.createReadStream(fullPath).pipe(res);
}

const server = http.createServer((req, res) => {
  const url = new URL(req.url, `http://127.0.0.1:${PORT}`);
  const p = url.pathname;

  // --- API ROUTES (Section 15-3) ---
  if (p === '/api/book') {
    return sendJson(res, 200, {
      metadata: readJsonSafe('data/book/book_metadata.json'),
      architecture: readJsonSafe('data/book/book_architecture.json'),
      manifest: readJsonSafe('source/source_manifest.json'),
      toc_count: readJsonSafe('data/book/table_of_contents.json', { entries: [] }).entries.length,
    });
  }

  if (p === '/api/pages') {
    const pagesDir = path.join(ROOT, 'data', 'original', 'pages');
    const files = fs.existsSync(pagesDir) ? fs.readdirSync(pagesDir).filter(f => f.endsWith('.json')).sort() : [];
    const summary = files.map(f => {
      const d = JSON.parse(fs.readFileSync(path.join(pagesDir, f), 'utf-8'));
      return {
        page_id: d.page_id,
        physical_pdf_page: d.physical_pdf_page,
        printed_page_number: d.printed_page_number,
        section_id: d.section_id,
        unit_id: d.unit_id || null,
        page_type: d.page_type,
        template_id: d.template_id,
        verification: d.verification,
      };
    });
    return sendJson(res, 200, { total: summary.length, pages: summary });
  }

  if (p.startsWith('/api/pages/')) {
    const rawId = p.replace('/api/pages/', '').trim();
    const numMatch = rawId.match(/(\d+)/);
    if (!numMatch) return sendJson(res, 400, { error: 'Invalid page id' });
    const num = String(Number(numMatch[1])).padStart(3, '0');
    const data = readJsonSafe(`data/original/pages/pdf_${num}.json`);
    if (!data) return sendJson(res, 404, { error: `Page pdf_${num}.json not found` });
    return sendJson(res, 200, data);
  }

  if (p === '/api/units') {
    const uDir = path.join(ROOT, 'data', 'units');
    const files = fs.existsSync(uDir) ? fs.readdirSync(uDir).filter(f => f.endsWith('.json')).sort() : [];
    const units = files.map(f => JSON.parse(fs.readFileSync(path.join(uDir, f), 'utf-8')));
    return sendJson(res, 200, { total: units.length, units });
  }

  if (p.startsWith('/api/units/')) {
    const uid = p.replace('/api/units/', '').toLowerCase().replace(/^unit_/, '');
    const data = readJsonSafe(`data/units/unit_${uid}.json`);
    if (!data) return sendJson(res, 404, { error: `Unit ${uid} not found` });
    return sendJson(res, 200, data);
  }

  if (p === '/api/templates' || p.startsWith('/api/templates/')) {
    const doc = readJsonSafe('data/architecture/page_templates.json', { templates: [] });
    if (p === '/api/templates') return sendJson(res, 200, doc);
    const tid = p.replace('/api/templates/', '');
    const found = doc.templates.find(t => t.template_id === tid);
    return found ? sendJson(res, 200, found) : sendJson(res, 404, { error: `Template ${tid} not found` });
  }

  if (p === '/api/components' || p.startsWith('/api/components/')) {
    const doc = readJsonSafe('data/components/components.json', { components: [] });
    if (p === '/api/components') return sendJson(res, 200, doc);
    const cid = p.replace('/api/components/', '');
    const found = doc.components.find(c => c.component_type === cid);
    return found ? sendJson(res, 200, found) : sendJson(res, 404, { error: `Component ${cid} not found` });
  }

  if (p === '/api/design') {
    return sendJson(res, 200, readJsonSafe('data/design/design_tokens.json'));
  }

  if (p === '/api/standards') {
    return sendJson(res, 200, {
      learning_structure: readJsonSafe('data/learning/learning_structure.json'),
      standards: readJsonSafe('data/learning/standards.json'),
      review_map: readJsonSafe('data/learning/review_map.json'),
    });
  }

  if (p === '/api/search') {
    const q = (url.searchParams.get('q') || '').trim().toLowerCase();
    const idx = readJsonSafe('data/original/text_index.json', { pages: [] });
    if (!q) return sendJson(res, 200, { query: '', hits: [], total: 0 });
    const hits = idx.pages
      .filter(pg => (pg.text || '').toLowerCase().includes(q) || (pg.skill_title || '').toLowerCase().includes(q))
      .slice(0, 40)
      .map(pg => ({
        page_id: pg.page_id,
        physical_pdf_page: pg.physical_pdf_page,
        unit_id: pg.unit_id,
        skill_title: pg.skill_title,
        snippet: (pg.text || '').slice(0, 220),
      }));
    return sendJson(res, 200, { query: q, total: hits.length, hits });
  }

  if (p === '/api/assets') {
    return sendJson(res, 200, readJsonSafe('source/rights_and_asset_register.json'));
  }

  if (p === '/api/answers') {
    return sendJson(res, 200, {
      pilot: readJsonSafe('data/answers/answer_key_pilot.json'),
      master: readJsonSafe('data/answers/answer_key_master.json'),
    });
  }

  if (p === '/api/validation') {
    return sendJson(res, 200, {
      structural_pilot: readJsonSafe('validation/structural_reports/pilot_schema_report.json'),
      structural_full: readJsonSafe('validation/structural_reports/full_270_report.json'),
      visual_pilot: readJsonSafe('validation/visual_reports/pilot_visual_report.json'),
      ocr_report: readJsonSafe('validation/ocr_reports/ocr_270_report.json'),
      content_report: readJsonSafe('validation/structural_reports/new_theme_content_report.json'),
    });
  }

  if (p === '/api/export/reference-package') {
    return sendJson(res, 200, {
      package_version: '2.0.0',
      book_metadata: readJsonSafe('data/book/book_metadata.json'),
      book_architecture: readJsonSafe('data/book/book_architecture.json'),
      design_tokens: readJsonSafe('data/design/design_tokens.json'),
      page_templates: readJsonSafe('data/architecture/page_templates.json'),
      components: readJsonSafe('data/components/components.json'),
      content_rules: readJsonSafe('data/content/content_generation_rules.json'),
    });
  }

  // --- STATIC ASSETS & PREVIEW FILES ---
  for (const prefix of ['/assets/', '/output/', '/validation/', '/data/']) {
    if (p.startsWith(prefix)) {
      const target = path.resolve(ROOT, '.' + decodeURIComponent(p));
      if (!target.startsWith(ROOT)) {
        res.writeHead(403);
        return res.end('Forbidden');
      }
      return serveFile(res, target);
    }
  }

  // --- SPA FRONTEND ---
  if (p === '/' || p === '/index.html') {
    return serveFile(res, path.join(__dirname, 'public', 'index.html'));
  }

  res.writeHead(404);
  res.end('Not Found');
});

server.listen(PORT, '127.0.0.1', () => {
  console.log(`AI_REFERENCE_SERVER_READY http://127.0.0.1:${PORT}`);
});
