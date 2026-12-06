/**
 * Stage 04: Aside 6-Tab Round-Robin + Random Jitter + DOM Index-0 Monitoring + 10-Min Circuit Breaker
 * Adapted from https://kingspledu.github.io/reading-illustration-pipeline-meta/ for LF_G1 2x2 Workbook Line-Art Sheets.
 *
 * Usage inside Aside REPL:
 *   import { buildWorkbook2x2Prompt, runWorkbookSheetWave } from './engine/asset_manager/aside_flow_6tab.mjs';
 */
import fs from 'node:fs/promises';
import path from 'node:path';

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

export function buildWorkbook2x2Prompt(panelDescriptions, styleBible, characterTokens = []) {
  const charBlock = characterTokens.length
    ? `\nCHARACTER CONSISTENCY BIBLE:\n${characterTokens.map((c) => `- ${c}`).join('\n')}\n`
    : '';
  const panels = panelDescriptions
    .slice(0, 4)
    .map((desc, i) => `Panel ${i + 1} (${['Top-Left', 'Top-Right', 'Bottom-Left', 'Bottom-Right'][i]}): ${desc}`)
    .join('\n');

  return `${styleBible.interior_style_lock.style_prompt_prefix}${charBlock}\n${panels}\nREMINDER: Right 14% of canvas MUST remain completely empty pure white (#FFFFFF).`;
}

export async function sendFlowPrompt(page, promptText) {
  const tb = page.locator('div[role="textbox"][contenteditable="true"]').first();
  await tb.click();
  await page.keyboard.press('Control+A');
  await page.keyboard.press('Backspace');
  await tb.fill(promptText);
  await sleep(600);
  const startBtn = page.locator('button[aria-label="Start generation"], button[aria-label="생성 시작"]').first();
  await startBtn.click();
}

export async function getTopTileInfo(page) {
  return await page.evaluate(() => {
    const g = document.querySelector('[role="group"]');
    if (!g) return { imgSrc: null, failed: false };
    const img = g.querySelector('img');
    const txt = g.innerText || '';
    return {
      imgSrc: img && img.naturalWidth > 200 ? img.src : null,
      failed: /Failed|실패|unusual activity|limit/i.test(txt),
    };
  });
}

export async function runWorkbookSheetWave(sheetJobs, flowPages, outDir) {
  await fs.mkdir(outDir, { recursive: true });
  const tabCooldownUntil = flowPages.map(() => 0);
  const active = [];
  let rr = 0;

  for (const job of sheetJobs) {
    const now = Date.now();
    let chosen = -1;
    for (let k = 0; k < flowPages.length; k++) {
      const cand = (rr + k) % flowPages.length;
      if (tabCooldownUntil[cand] <= now && !active.some((a) => a.status === 'running' && a.tabIdx === cand)) {
        chosen = cand;
        rr = (cand + 1) % flowPages.length;
        break;
      }
    }
    if (chosen === -1) continue;
    const p = flowPages[chosen];
    const before = await getTopTileInfo(p);
    await sendFlowPrompt(p, job.prompt);
    active.push({ ...job, tabIdx: chosen, beforeSrc: before.imgSrc, status: 'running' });
    await sleep(2500 + Math.floor(Math.random() * 1700)); // 2.5–4.2s random jitter
  }

  for (let round = 0; round < 60; round++) {
    let pending = 0;
    for (const job of active) {
      if (job.status !== 'running') continue;
      pending++;
      const p = flowPages[job.tabIdx];
      const top = await getTopTileInfo(p);

      if (top.imgSrc && top.imgSrc !== job.beforeSrc) {
        const b64 = await p.evaluate(async (url) => {
          const r = await fetch(url);
          const blob = await r.blob();
          return await new Promise((res) => {
            const fr = new FileReader();
            fr.onloadend = () => res(fr.result.split(',')[1]);
            fr.readAsDataURL(blob);
          });
        }, top.imgSrc);
        await fs.writeFile(path.join(outDir, `${job.sheet_id}.png`), Buffer.from(b64, 'base64'));
        job.status = 'done';
      } else if (top.failed) {
        tabCooldownUntil[job.tabIdx] = Date.now() + 10 * 60 * 1000; // 10-min circuit breaker
        const now = Date.now();
        const alt = flowPages.findIndex((_, x) => tabCooldownUntil[x] <= now && !active.some((a) => a.status === 'running' && a.tabIdx === x));
        if (alt >= 0) {
          const np = flowPages[alt];
          const nb = await getTopTileInfo(np);
          job.tabIdx = alt;
          job.beforeSrc = nb.imgSrc;
          await sendFlowPrompt(np, job.prompt);
        } else {
          job.status = 'failed';
        }
      }
    }
    if (pending === 0) break;
    await sleep(3500);
  }
  return active;
}
