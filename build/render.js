// HTML を PDF に変換する: node build/render.js [passage_v | dialogue_iii]
const path = require('path');
const { chromium } = require('playwright');

(async () => {
  const name = process.argv[2] || 'passage_v';
  const outName = { passage_v: 'english_passage_V_solution.pdf', dialogue_iii: 'english_dialogue_III_solution.pdf' }[name];
  const src = path.join(__dirname, name + '.html');
  const out = path.join(__dirname, '..', outName);
  const browser = await chromium.launch();
  const page = await browser.newPage();
  await page.goto('file://' + src);
  await page.pdf({
    path: out, format: 'A4', printBackground: true, preferCSSPageSize: true,
    displayHeaderFooter: true, headerTemplate: '<span></span>',
    footerTemplate: '<div style="width:100%;text-align:center;font-size:8pt;color:#666"><span class="pageNumber"></span> / <span class="totalPages"></span></div>',
  });
  await browser.close();
  console.log('wrote', out);
})();
