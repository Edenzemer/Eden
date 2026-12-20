const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const S = '/tmp/claude-0/s/067458593259/scratchpad';
const L = process.argv[2];
const deck = JSON.parse(fs.readFileSync(`${S}/deck/project/deck.json`));
const css = fs.readFileSync(`${S}/deck/project/deck.css`, 'utf8');
const build = fs.readFileSync(`${S}/deck/build.py`, 'utf8');
// map blob ids to local files
const map = {};
for (const K of ['A','B','C']) {
  const blk = build.slice(build.indexOf(`"${K}": dict(cover=`));
  const g = n => blk.match(new RegExp(n + '="([0-9a-f]+)"'))[1];
  map[g('cover')] = `${S}/afol/png/${K}-Cover.png`;
  map[g('profile')] = `${S}/afol/png/${K}-Profile.png`;
  map[blk.match(/logo=\("([0-9a-f]+)"/)[1]] = `${S}/${L}/${K}-logo-slogan.png`;
}
let body = deck.order.map(id => fs.readFileSync(`${S}/deck/project/slides/${id}.html`, 'utf8')).join('\n');
body = body.replace(/\/_blob\/([0-9a-f]+)/g, (m, id) => { if (!map[id]) throw new Error('missing ' + id); return 'file://' + map[id]; });
const html = `<!doctype html><html><head><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Rubik:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>@page{size:1920px 1080px;margin:0} html,body{margin:0}
section{width:1920px;height:1080px;overflow:hidden;page-break-after:always;break-after:page}
aside{display:none} ${css}</style></head><body>${body}</body></html>`;
fs.writeFileSync(`${S}/export/deck.html`, html);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  await p.goto('file://' + `${S}/export/deck.html`, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  console.log('font ok:', await p.evaluate(() => document.fonts.check('700 40px Rubik')));
  await p.pdf({ path: `${S}/export/AFOL-IL.pdf`, width: '1920px', height: '1080px', printBackground: true });
  const secs = await p.$$('section');
  await secs[0].screenshot({ path: `${S}/export/check-0.png` }); await secs[10].screenshot({ path: `${S}/export/check-10.png` });
  await b.close();
})();
