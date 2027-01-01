#!/usr/bin/env node
/* Redraw the four-page poster PDF and the README picture after a change in posters/.
 *
 *     node scripts/render_pdf.js
 *
 * Needs Node and Playwright with Chromium. Run scripts/build.py afterwards.
 */
const { execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(__dirname, '..');
const source = JSON.parse(execFileSync('python3', [path.join(__dirname, 'posters.py')],
  { maxBuffer: 64 * 1024 * 1024 }));

const pages = source.svgs.map((svg, i) => {
  const [, width, height] = svg.match(/viewBox="0 0 (\d+) (\d+)"/);
  return {
    rule: `@page p${i} { size:${width}px ${height}px; margin:0 } .p${i} { page:p${i}; width:${width}px; height:${height}px }`,
    // Marker and pattern ids repeat between posters, so keep them apart on a shared page.
    body: `<section class="p${i}">${svg.replace(/id="/g, `id="p${i}-`).replace(/url\(#/g, `url(#p${i}-`)}</section>`,
  };
});
const html = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Quranic Creativity posters</title><style>
${source.fonts}
html, body { margin:0 } section { break-after:page; overflow:hidden } section:last-child { break-after:auto }
svg { display:block } ${pages.map(p => p.rule).join('\n')}
</style></head><body>${pages.map(p => p.body).join('')}</body></html>`;

(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.setContent(html);
  await page.evaluate(() => document.fonts.ready);
  await page.pdf({ path: path.join(root, source.pdf), preferCSSPageSize: true, printBackground: true });
  const hero = await browser.newPage({ viewport: { width: 1600, height: 900 } });
  await hero.setContent(`<style>${source.fonts} body { margin:0; background:#E8E1D3 } svg { display:block; width:1600px; height:900px }</style>${source.svgs[0]}`);
  await hero.evaluate(() => document.fonts.ready);
  await hero.screenshot({ path: path.join(root, 'posters', 'preview.png') });
  await browser.close();
  fs.writeFileSync(path.join(root, 'posters', 'pdf-source.sha256'), source.hash + '\n');
  console.log('wrote ' + source.pdf);
})();
