/* eslint-disable @typescript-eslint/no-require-imports */
// usage: node cards.cjs cards.json outdir   (run where node_modules/@fontsource is installed)
// cards.json: {"title":{"en":"Weekly Training - Agility","ja":"..."},
//              "drills":[{"id":"01","name":"Linear quick step","category":"Quick feet","point":"..."}]}
const { chromium } = require("playwright");
const fs = require("fs");
const path = require("path");
const [, , cfgPath, out] = process.argv;
const cfg = JSON.parse(fs.readFileSync(cfgPath, "utf8"));
const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;");
const base = "file://" + process.cwd() + "/node_modules/@fontsource/";
const head = `<!doctype html><meta charset=utf8><link rel=stylesheet href="${base}league-gothic/index.css"><link rel=stylesheet href="${base}noto-sans-jp/700.css"><style>
*{margin:0}body{width:1080px;height:1920px;position:relative;color:#fff;text-align:center;font-family:'League Gothic','Noto Sans JP'}
.j{font-family:'Noto Sans JP';font-weight:700}.b{position:absolute;width:100%;text-shadow:0 3px 14px #000c}.s{position:absolute;inset:0}
.l{width:90px;height:8px;background:#ff5a1f;margin:52px auto}</style>`;
const pages = {
  title: `<div class=s style="background:#0005"></div><div class=b style="top:800px"><div style="font-size:150px;line-height:1.05">${esc(cfg.title.en)}</div><div class=j style="font-size:52px;margin-top:14px">${esc(cfg.title.ja)}</div></div>`,
  end: `<div class=s style="background:#0009"></div><div class=b style="top:480px"><div class=j style="font-size:100px;line-height:1.2;letter-spacing:8px;text-indent:8px">渡邊将人</div><div style="font-size:62px;line-height:1.25;margin-top:18px;letter-spacing:1px">Athletic Trainer<br>Strength and Conditioning Coach</div><div class=l></div><div class=j style="font-size:76px;line-height:1.35">幅広く、深く。</div><div class=j style="font-size:56px;line-height:1.4">選手を支えるトレーナー</div><div class=l></div><div style="font-size:72px">@watanabe__at</div></div>`,
};
for (const d of cfg.drills)
  pages[d.id] = `<div style="position:absolute;inset:0 0 auto;height:640px;background:linear-gradient(#000a 25%,#0000)"></div><div class=b style="top:150px"><div style="font-size:122px;line-height:1.05">${esc(d.name)}</div><div style="font-size:44px;letter-spacing:1px">- ${esc(d.category)} -</div><div class=j style="font-size:48px;margin-top:8px">${esc(d.point)}</div></div>`;
(async () => {
  fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  const tmp = path.resolve(out, "_card.html");
  for (const [id, html] of Object.entries(pages)) {
    fs.writeFileSync(tmp, head + html);
    await p.goto("file://" + tmp);
    await p.evaluate(() => document.fonts.ready);
    await p.screenshot({ path: path.join(out, id + ".png"), omitBackground: true });
  }
  fs.unlinkSync(tmp);
  await b.close();
})();
