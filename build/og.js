/* 공유 이미지 만들기: node build/og.js (build.py 다음에 실행) */
const fs = require('fs'), path = require('path'), { chromium } = require('playwright');
const root = path.dirname(__dirname), out = root + '/assets/og', list = JSON.parse(fs.readFileSync(__dirname + '/og.json', 'utf8'));
const b64 = f => fs.readFileSync(root + '/' + f).toString('base64'), esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
const font = (n, f, w) => `@font-face{font-family:${n};font-weight:${w};src:url(data:font/woff2;base64,${b64('assets/fonts/' + f)})}`;
const css = font('S', 'serif-700.woff2', 700) + font('P', 'pretendard-700.woff2', 700) + `*{box-sizing:border-box;margin:0}body{width:1200px;height:630px;background:#F6F3EC;color:#1B2A3D;font-family:P;font-weight:700;word-break:keep-all;display:grid;grid-template-columns:600px 600px}.i{height:630px;overflow:hidden}.i img,.i svg{width:600px;height:630px;object-fit:cover}.t{padding:64px 56px;display:flex;flex-direction:column;border-top:16px solid var(--c)}h1{font:700 62px/1.28 S;margin:26px 0 20px}p{font-size:28px;line-height:1.5;opacity:.8}.g{color:var(--c);font-size:26px}.l{margin-top:auto;font:700 30px S}`;
(async () => {
  fs.mkdirSync(out, { recursive: true }); const b = await chromium.launch(), q = list.slice(); let n = 0;
  await Promise.all([0, 1, 2, 3].map(async () => { const p = await b.newPage({ viewport: { width: 1200, height: 630 } }); let first = true;
    for (let x; (x = q.shift());) { const art = x.img ? `<img src="data:image/jpeg;base64,${b64(x.img)}">` : x.art.replace('<svg ', '<svg preserveAspectRatio="xMidYMid slice" '), body = `<div class="t"><div class="g">${esc(x.tag)}</div><h1 style="${x.t.length > 16 ? 'font-size:50px' : ''}">${esc(x.t)}</h1><p>${esc(x.sub)}</p><div class="l">프레임 코리아</div></div><div class="i">${art}</div>`;
      if (first) { await p.setContent(`<style>${css}</style><body></body>`); first = false; }
      await p.evaluate(async ([h, c]) => { document.body.style.setProperty('--c', c); document.body.innerHTML = h; await document.fonts.ready; await Promise.all([...document.images].map(i => i.decode())); }, [body, x.col]);
      await p.screenshot({ path: `${out}/${x.id}.jpg`, type: 'jpeg', quality: 80 }); n++; } }));
  await b.close(); console.log('공유 이미지', n);
})();
