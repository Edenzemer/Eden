// Render the kit artboards (.dc.html) to PNG with Playwright, swapping uploaded-asset urls for local SVGs.
const fs = require('fs'), path = require('path');
const { chromium } = require('playwright');
const PROJ = path.join(__dirname, 'project'), OUT = path.join(__dirname, 'png');
const LOGOS = '/home/user/Eden/logos/afol-il';
const MAP = {
  '209f36994897e32cca72efa290cead1b': 'a-lockup-color.svg', 'd9b6566520f77f2175375a922fdbe564': 'a-lockup-dark.svg',
  '21124d619708bd0dbd0ca1f7efcf00b4': 'a-symbol-color.svg', '77fc262ca8b1f45d4e930683e152b7ff': 'b-lockup-color.svg',
  '25dbabaca63d25d4b6f16ad72530e93d': 'b-symbol-color.svg', '2407f4b3e7d93543c8e7201f84777f71': 'c-lockup-color.svg',
  'fb64c531a16e3283be69e2b859f72194': 'c-lockup-dark.svg', '845cb9eaf7a45448fdb674845bb14486': 'c-symbol-color.svg', 'cccc0000000000000000000000000001': 'c-stacked-color.svg',
};
(async () => {
  fs.mkdirSync(OUT, { recursive: true });
  const browser = await chromium.launch();
  const only = process.argv.slice(2);
  for (const f of fs.readdirSync(PROJ).filter(f => /^[ABC]-.*\.dc\.html$/.test(f))) {
    if (only.length && !only.some(o => f.startsWith(o))) continue;
    const src = fs.readFileSync(path.join(PROJ, f), 'utf8');
    const m = src.match(/<x-dc>([\s\S]*)<\/x-dc>/);
    const prev = JSON.parse(src.match(/data-props='([^']*)'/)[1]).$preview;
    let inner = m[1].replace(/<\/?helmet>/g, '').replace(/\/_blob\/([0-9a-f]+)/g, (_, id) => 'file://' + path.join(LOGOS, MAP[id]));
    const html = `<!doctype html><html lang="he"><head><meta charset="utf-8"></head><body style="margin:0">${inner}</body></html>`;
    const tmp = path.join(OUT, f + '.html');
    fs.writeFileSync(tmp, html);
    const page = await browser.newPage({ viewport: { width: prev.width, height: prev.height }, deviceScaleFactor: 1 });
    await page.goto('file://' + tmp, { waitUntil: 'networkidle' });
    await page.evaluate(() => document.fonts.ready);
    await page.screenshot({ path: path.join(OUT, f.replace('.dc.html', '.png')) });
    await page.close();
    fs.unlinkSync(tmp);
    console.log('ok', f);
  }
  await browser.close();
})();
