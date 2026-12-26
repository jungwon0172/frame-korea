/* 프레임 코리아. 이 파일은 build/static/script.js 에서 만들어집니다. */
(function () {
  'use strict';
  var D = document, W = window, R = D.documentElement.getAttribute('data-root') || '';
  function $(s, e) { return (e || D).querySelector(s); }
  function $$(s, e) { return [].slice.call((e || D).querySelectorAll(s)); }
  function get(k, d) { try { var v = localStorage.getItem('frame.' + k); return v === null ? d : JSON.parse(v); } catch (e) { return d; } }
  function set(k, v) { try { localStorage.setItem('frame.' + k, JSON.stringify(v)); } catch (e) { toast('이 브라우저에서는 저장할 수 없어요.'); } }
  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  var tt;
  function toast(m) { var t = $('.toast') || D.body.appendChild(D.createElement('div')); t.className = 'toast'; t.setAttribute('role', 'status'); t.textContent = m; clearTimeout(tt); tt = setTimeout(function () { t.remove(); }, 2800); }

  /* 화면 설정 */
  function setTheme(v) { D.documentElement.setAttribute('data-theme', v); set('theme', v); }
  function setBig(v) { if (v) D.documentElement.setAttribute('data-big', '1'); else D.documentElement.removeAttribute('data-big'); set('big', v ? 1 : 0); $$('[data-act=big]').forEach(function (b) { b.setAttribute('aria-pressed', !!v); }); }
  $$('[data-act=big]').forEach(function (b) { b.setAttribute('aria-pressed', !!get('big', 0)); });

  /* 지역 지도와 목록 함께 표시 */
  $$('[data-region]').forEach(function (el) {
    var r = el.getAttribute('data-region');
    function h(on) { return function () { $$('[data-region="' + r + '"]').forEach(function (x) { x.classList.toggle('is-hover', on); }); }; }
    el.addEventListener('mouseenter', h(true)); el.addEventListener('mouseleave', h(false)); el.addEventListener('focus', h(true)); el.addEventListener('blur', h(false));
  });

  /* 쿠키 선택 */
  var CK = 'frame-korea-cookie-consent', banner = $('#cookie-banner');
  function consent() { try { return localStorage.getItem(CK); } catch (e) { return null; } }
  function choose(v) { var before = consent(); try { localStorage.setItem(CK, v); } catch (e) {} banner.classList.remove('show'); if (before !== v && (v === 'rejected' || before === 'rejected')) location.reload(); else if (v === '1' && W.adsbygoogle) W.adsbygoogle.requestNonPersonalizedAds = 0; }
  if (banner) {
    if (!consent()) banner.classList.add('show');
    $('#cookie-accept').addEventListener('click', function () { choose('1'); });
    $('#cookie-reject').addEventListener('click', function () { choose('rejected'); });
  }

  /* 해 계산: NOAA 근사식, 한국 표준시 */
  var rad = Math.PI / 180;
  function sun(date, lat, lon) {
    var y = date.getFullYear(), n = Math.round((Date.UTC(y, date.getMonth(), date.getDate()) - Date.UTC(y, 0, 1)) / 864e5) + 1;
    var g = 2 * Math.PI / 365 * (n - 1);
    var eq = 229.18 * (0.000075 + 0.001868 * Math.cos(g) - 0.032077 * Math.sin(g) - 0.014615 * Math.cos(2 * g) - 0.040849 * Math.sin(2 * g));
    var d = 0.006918 - 0.399912 * Math.cos(g) + 0.070257 * Math.sin(g) - 0.006758 * Math.cos(2 * g) + 0.000907 * Math.sin(2 * g) - 0.002697 * Math.cos(3 * g) + 0.00148 * Math.sin(3 * g);
    var noon = 720 - 4 * lon - eq + 540;
    function ha(alt) { return Math.acos((Math.sin(alt * rad) - Math.sin(lat * rad) * Math.sin(d)) / (Math.cos(lat * rad) * Math.cos(d))) / rad * 4; }
    var az = Math.acos(Math.sin(d) / Math.cos(lat * rad)) / rad;
    return { dawn: noon - ha(-6), rise: noon - ha(-0.833), gm: noon - ha(6), ge: noon + ha(6), set: noon + ha(-0.833), dusk: noon + ha(-6), az: az };
  }
  function hm(m) { m = Math.round(m); return ('0' + Math.floor(m / 60)).slice(-2) + ':' + ('0' + m % 60).slice(-2); }
  function kst() { var n = new Date(); return new Date(n.getTime() + (n.getTimezoneOffset() + 540) * 6e4); }
  function iso(d) { return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2); }
  function parse(v) { var p = (v || iso(kst())).split('-'); return new Date(+p[0], p[1] - 1, +p[2]); }
  function dur(m) { m = Math.max(0, Math.round(m)); return (m >= 60 ? Math.floor(m / 60) + '시간 ' : '') + m % 60 + '분'; }
  function next(lat, lon) {
    var n = kst(), now = n.getHours() * 60 + n.getMinutes() + n.getSeconds() / 60, s = sun(n, lat, lon);
    if (now < s.rise) return ['해돋이까지', s.rise - now, s];
    if (now < s.set) return ['일몰까지', s.set - now, s];
    if (now < s.dusk) return ['푸른 하늘이 남은 시간', s.dusk - now, s];
    var t = new Date(n); t.setDate(t.getDate() + 1);
    return ['내일 해돋이까지', sun(t, lat, lon).rise + 1440 - now, s];
  }
  $$('.today-box').forEach(function (b) {
    var la = +b.dataset.lat, lo = +b.dataset.lon;
    function draw() { var x = next(la, lo); b.innerHTML = '<strong>' + x[0] + ' ' + dur(x[1]) + '</strong><span>오늘 해돋이 ' + hm(x[2].rise) + '</span><span>저녁 골든아워 ' + hm(x[2].ge) + '</span><span>일몰 ' + hm(x[2].set) + '</span><span>야경 시작 ' + hm(x[2].dusk) + '</span>'; b.hidden = false; }
    draw(); setInterval(draw, 30000);
  });
  $$('[data-calc]').forEach(function (c) {
    var di = $('input[type=date]', c), sel = $('select', c), out = $('.calc-out', c);
    if (!di.value) di.value = iso(kst());
    function draw() {
      if (!di.value) return;
      var p = sel ? sel.value.split(',') : c.dataset.calc.split(','), s = sun(parse(di.value), +p[0], +p[1]);
      out.innerHTML = [['해돋이', s.rise], ['아침 골든아워 끝', s.gm], ['저녁 골든아워', s.ge], ['일몰', s.set], ['야경 시작', s.dusk]].map(function (x) { return '<div><span>' + x[0] + '</span><b>' + hm(x[1]) + '</b></div>'; }).join('');
      var sv = $('#compass-now');
      if (sv) { [['r', s.az], ['s', 360 - s.az]].forEach(function (a) { var l = $('[data-now=' + a[0] + ']', sv), t = a[1] * rad; l.setAttribute('x2', 110 + 78 * Math.sin(t)); l.setAttribute('y2', 110 - 78 * Math.cos(t)); }); sv.removeAttribute('hidden'); var az = $('#az-text'); if (az) az.textContent = '고른 날의 해는 북쪽에서 시계 방향으로 ' + Math.round(s.az) + '도에서 떠서 ' + Math.round(360 - s.az) + '도로 집니다.'; }
    }
    di.addEventListener('change', draw); if (sel) sel.addEventListener('change', draw); draw();
  });

  /* 저장과 다녀온 곳 */
  function list(k) { return get(k, []); }
  function has(k, s) { return list(k).indexOf(s) > -1; }
  function flip(k, s) { var l = list(k), i = l.indexOf(s); if (i > -1) l.splice(i, 1); else l.unshift(s); set(k, l); return i < 0; }
  function keep(slug) { if (!('serviceWorker' in navigator)) return; navigator.serviceWorker.ready.then(function (r) { if (r.active) r.active.postMessage({ keep: new URL(R + 'spot/' + slug + '.html', location.href).href }); }).catch(function () {}); }
  function paint() {
    $$('[data-save]').forEach(function (b) { b.setAttribute('aria-pressed', has('want', b.dataset.save)); });
    $$('[data-been]').forEach(function (b) { b.setAttribute('aria-pressed', has('been', b.dataset.been)); });
    var c = list('compare'), bar = $('.compare-bar');
    if (c.length && !D.body.hasAttribute('data-compare')) { if (!bar) { bar = D.createElement('a'); bar.className = 'btn main compare-bar'; bar.href = R + 'compare.html'; D.body.appendChild(bar); } bar.textContent = '비교 ' + c.length + '곳 보기'; } else if (bar) bar.remove();
    $$('[data-cmp]').forEach(function (b) { b.setAttribute('aria-pressed', c.indexOf(b.dataset.cmp) > -1); });
  }
  D.addEventListener('click', function (e) {
    var b = e.target.closest('button,[data-act]'); if (!b) { closePop(); return; }
    if (b.dataset.save) { e.preventDefault(); var on = flip('want', b.dataset.save); if (on) keep(b.dataset.save); toast(on ? '가고 싶은 곳에 저장했어요.' : '저장을 취소했어요.'); paint(); mine(); }
    else if (b.dataset.been) { toast(flip('been', b.dataset.been) ? '다녀온 곳에 기록했어요.' : '기록을 지웠어요.'); paint(); mine(); }
    else if (b.dataset.cmp) { var l = list('compare'); if (l.indexOf(b.dataset.cmp) < 0 && l.length >= 3) return toast('세 곳까지 비교할 수 있어요.'); flip('compare', b.dataset.cmp); paint(); cmp(); }
    else if (b.dataset.act === 'theme') setTheme(D.documentElement.getAttribute('data-theme') === 'dark' ? 'light' : 'dark');
    else if (b.dataset.act === 'big') setBig(!get('big', 0));
    else if (b.dataset.act === 'cookie') banner && banner.classList.add('show');
    else if (b.dataset.act === 'share') share();
    else if (b.dataset.act === 'ics') ics(b);
    else if (b.dataset.act === 'cards') cards();
    else if (b.dataset.act === 'intro-close') { set('intro', 1); $('.intro').hidden = true; }
    else if (b.classList.contains('term')) { e.stopPropagation(); return pop(b); }
    closePop();
  });
  function closePop() { var p = $('.pop'); if (p) p.remove(); }
  function pop(b) { var old = $('.pop'); closePop(); if (old && old.dataset.w === b.textContent) return; var p = D.createElement('div'); p.className = 'pop'; p.dataset.w = b.textContent; p.setAttribute('role', 'status'); p.innerHTML = '<b>' + esc(b.textContent) + '</b><br>' + esc(b.dataset.d) + ' <a href="' + R + 'glossary.html">용어 모두 보기</a>'; D.body.appendChild(p); var r = b.getBoundingClientRect(); p.style.top = r.bottom + W.scrollY + 6 + 'px'; p.style.left = Math.max(10, Math.min(r.left, D.documentElement.clientWidth - p.offsetWidth - 10)) + 'px'; }
  D.addEventListener('keydown', function (e) { if (e.key === 'Escape') { closePop(); closeCards(); } });
  function share() { var u = $('link[rel=canonical]').href, t = D.title; if (navigator.share) navigator.share({ title: t, url: u }).catch(function () {}); else if (navigator.clipboard) navigator.clipboard.writeText(u).then(function () { toast('주소를 복사했어요.'); }, function () { toast(u); }); else toast(u); }
  function ics(b) {
    var c = $('[data-calc]'), di = $('input[type=date]', c), d = parse(di.value), p = c.dataset.calc.split(','), s = sun(d, +p[0], +p[1]), k = b.dataset.kind;
    var at = k === 'S' ? s.rise - 40 : k === 'M' ? Math.max(s.rise + 60, 540) : k === 'A' ? 840 : s.set - 60, end = at + 120, day = iso(d).replace(/-/g, '');
    function z(m) { return day + 'T' + hm(m).replace(':', '') + '00'; }
    var name = b.dataset.name, txt = ['BEGIN:VCALENDAR', 'VERSION:2.0', 'PRODID:-//frame-korea//KO', 'CALSCALE:GREGORIAN', 'BEGIN:VEVENT', 'UID:' + day + '-' + b.dataset.slug + '@frame-korea', 'DTSTAMP:' + new Date().toISOString().replace(/[-:]|\.\d+/g, ''), 'DTSTART;TZID=Asia/Seoul:' + z(at), 'DTEND;TZID=Asia/Seoul:' + z(end), 'SUMMARY:' + name + ' 촬영', 'LOCATION:' + name, 'DESCRIPTION:해돋이 ' + hm(s.rise) + ' / 일몰 ' + hm(s.set) + '\\n' + $('link[rel=canonical]').href, 'END:VEVENT', 'END:VCALENDAR'].join('\r\n');
    var a = D.createElement('a'); a.href = URL.createObjectURL(new Blob([txt], { type: 'text/calendar' })); a.download = b.dataset.slug + '-' + day + '.ics'; a.click(); setTimeout(function () { URL.revokeObjectURL(a.href); }, 4000); toast(di.value + ' 일정 파일을 만들었어요. 날짜는 아래 해 시각에서 바꿀 수 있어요.');
  }
  /* 촬영 카드 */
  var lastFocus;
  function closeCards() { var c = $('.cards'); if (c) { c.remove(); D.body.style.overflow = ''; if (lastFocus) lastFocus.focus(); } }
  function cards() {
    lastFocus = D.activeElement; var secs = $$('[data-card]'), c = D.createElement('div'); c.className = 'cards'; c.setAttribute('role', 'dialog'); c.setAttribute('aria-modal', 'true'); c.setAttribute('aria-label', '촬영 카드');
    c.innerHTML = '<header><b>' + esc($('h1').textContent) + '</b><button type="button">닫기</button></header><div class="rail" tabindex="0">' + secs.map(function (s) { return '<div>' + s.innerHTML.replace(/ id="[^"]*"/g, '') + '</div>'; }).join('') + '</div><div class="dots">1 / ' + secs.length + ' · 옆으로 넘기세요</div>';
    D.body.appendChild(c); D.body.style.overflow = 'hidden'; var rail = $('.rail', c); $('header button', c).addEventListener('click', closeCards); $('header button', c).focus();
    rail.addEventListener('scroll', function () { $('.dots', c).textContent = Math.round(rail.scrollLeft / rail.clientWidth) + 1 + ' / ' + secs.length; });
    rail.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { e.preventDefault(); rail.scrollBy({ left: (e.key === 'ArrowRight' ? 1 : -1) * rail.clientWidth, behavior: 'smooth' }); } });
  }

  /* 스팟 자료를 쓰는 화면 */
  var S = W.FRAME || [], by = {}; S.forEach(function (s) { by[s.s] = s; });
  var TN = { S: '해돋이', M: '오전', A: '오후', E: '노을', N: '야경' }, LV = ['', '쉬움', '보통', '많이 걸음'];
  function months(m) { return m.slice().sort(function (a, b) { return a - b; }).join('·') + '월'; }
  function card(s, extra) { return '<div class="spot-card ' + s.c + '"><a href="' + R + 'spot/' + s.s + '.html">' + s.h.replace(/%R%/g, R) + '<h3>' + esc(s.n) + '</h3><p class="spot-line">' + esc(s.u) + '</p><p class="spot-meta"><b>' + s.cn + '</b><span>' + s.rn + '</span>' + (extra ? '<span class="dist">' + esc(extra) + '</span>' : '<span>' + s.t.split('').map(function (t) { return TN[t]; }).join('·') + '</span>') + '</p></a><button type="button" class="save-btn" data-save="' + s.s + '" aria-label="' + esc(s.n) + ' 저장" aria-pressed="false"><svg viewBox="0 0 24 24"><path d="M12 20s-7-4.6-7-10a4 4 0 0 1 7-2.6A4 4 0 0 1 19 10c0 5.4-7 10-7 10z"/></svg></button></div>'; }
  function km(a, b) { var h = Math.pow(Math.sin((b.la - a.la) * rad / 2), 2) + Math.cos(a.la * rad) * Math.cos(b.la * rad) * Math.pow(Math.sin((b.lo - a.lo) * rad / 2), 2); return 12742 * Math.asin(Math.sqrt(h)); }
  function locate(ok) { if (!navigator.geolocation) return toast('이 브라우저는 위치를 알려 주지 않아요.'); toast('현재 위치를 확인하고 있어요.'); navigator.geolocation.getCurrentPosition(function (p) { ok({ la: p.coords.latitude, lo: p.coords.longitude }); }, function () { toast('위치를 쓸 수 없어요. 브라우저의 위치 권한을 확인해 주세요.'); }, { maximumAge: 6e5, timeout: 1e4 }); }

  /* 찾기 */
  (function () {
    var box = $('#find'); if (!box) return;
    var f = {}, q = $('#q'), grid = $('#results'), cs = $$('.spot-card', grid), me = null, sort = $('#sort');
    var P = new URLSearchParams(location.search); q.value = P.get('q') || '';
    ['r', 'c', 't', 'm', 'p', 'l'].forEach(function (k) { if (P.get(k)) f[k] = P.get(k); });
    function run(push) {
      var words = q.value.trim().toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      cs.forEach(function (c) {
        var d = c.dataset, ok = words.every(function (w) { return d.x.indexOf(w) > -1; }) && (!f.r || d.r === f.r) && (!f.c || d.c === f.c) && (!f.l || d.l === f.l) && (!f.t || d.t.indexOf(f.t) > -1) && (!f.m || (',' + d.m + ',').indexOf(',' + f.m + ',') > -1) && (!f.p || (',' + d.p + ',').indexOf(',' + f.p + ',') > -1);
        c.hidden = !ok; if (ok) n++;
      });
      $('#count').textContent = n + '곳'; $('#none').hidden = n > 0;
      $$('.chip[data-k]').forEach(function (b) { b.setAttribute('aria-pressed', f[b.dataset.k] === b.dataset.v); });
      if (push) { var o = new URLSearchParams(); if (q.value.trim()) o.set('q', q.value.trim()); Object.keys(f).forEach(function (k) { if (f[k]) o.set(k, f[k]); }); history.replaceState(null, '', location.pathname + (o.toString() ? '?' + o : '')); }
    }
    function order() {
      var k = sort.value;
      if (k === 'near' && !me) { locate(function (p) { me = p; order(); }); sort.value = 'no'; return; }
      cs.sort(function (a, b) { return k === 'near' ? km(me, { la: +a.dataset.la, lo: +a.dataset.lo }) - km(me, { la: +b.dataset.la, lo: +b.dataset.lo }) : k === 'name' ? $('h3', a).textContent.localeCompare($('h3', b).textContent, 'ko') : k === 'easy' ? a.dataset.l - b.dataset.l : a.dataset.i - b.dataset.i; }).forEach(function (c) { grid.appendChild(c); var o = $('.dist', c); if (o) o.remove(); if (k === 'near') { o = D.createElement('span'); o.className = 'dist'; o.textContent = '약 ' + Math.round(km(me, { la: +c.dataset.la, lo: +c.dataset.lo })) + 'km'; $('.spot-meta', c).appendChild(o); } });
    }
    box.addEventListener('click', function (e) { var b = e.target.closest('.chip[data-k]'); if (b) { f[b.dataset.k] = f[b.dataset.k] === b.dataset.v ? '' : b.dataset.v; run(true); } if (e.target.closest('[data-reset]')) { f = {}; q.value = ''; run(true); } });
    q.addEventListener('input', function () { run(true); }); $('form', box).addEventListener('submit', function (e) { e.preventDefault(); run(true); });
    $('#near').addEventListener('click', function () { locate(function (p) { me = p; sort.value = 'near'; order(); toast('가까운 순서로 바꿨어요.'); }); });
    sort.addEventListener('change', function () { if (sort.value === 'near' && !me) locate(function (p) { me = p; sort.value = 'near'; order(); }); else order(); });
    run(false);
  })();

  /* 전체 지도 */
  (function () {
    var box = $('#pinmap'); if (!box) return;
    var svg = $('svg', box), full = svg.getAttribute('viewBox'), panel = $('#pin-panel'), f = { c: '', r: '' }, pins = $$('.pin', svg);
    function show(p) { pins.forEach(function (x) { x.classList.toggle('on', x === p); }); var s = by[p.dataset.pin]; panel.innerHTML = card(s) + '<p style="margin-top:12px"><a class="btn main" href="' + R + 'spot/' + s.s + '.html">촬영 방법 보기</a></p>'; paint(); }
    function view() {
      var on = pins.filter(function (p) { var s = by[p.dataset.pin], ok = (!f.c || s.c === f.c) && (!f.r || s.r === f.r); p.style.display = ok ? '' : 'none'; return ok; }), k = 1, vb = full;
      if (f.r) { var xs = on.map(function (p) { return +p.dataset.x; }), ys = on.map(function (p) { return +p.dataset.y; }); if (xs.length) { var x0 = Math.min.apply(0, xs), x1 = Math.max.apply(0, xs), y0 = Math.min.apply(0, ys), y1 = Math.max.apply(0, ys), w = Math.max(x1 - x0, y1 - y0, 6) * 1.35; vb = [(x0 + x1 - w) / 2, (y0 + y1 - w) / 2, w, w].join(' '); k = w / 315; } }
      svg.setAttribute('viewBox', vb); pins.forEach(function (p) { p.setAttribute('transform', 'translate(' + p.dataset.x + ' ' + p.dataset.y + ') scale(' + Math.max(k, .02) + ')'); }); $('#pin-count').textContent = on.length + '곳'; $$('.chip[data-k]').forEach(function (b) { b.setAttribute('aria-pressed', f[b.dataset.k] === b.dataset.v); });
    }
    pins.forEach(function (p) { p.addEventListener('click', function () { show(p); if (W.innerWidth < 861) panel.scrollIntoView({ block: 'nearest', behavior: 'smooth' }); }); p.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); show(p); } }); });
    D.addEventListener('click', function (e) { var b = e.target.closest('.chip[data-k]'); if (b) { f[b.dataset.k] = b.dataset.v; view(); } }); view();
  })();

  /* 오늘 갈 만한 곳 */
  function rank(d, reg, want) {
    var m = d.getMonth() + 1, day = d.getDate();
    return S.filter(function (s) { return (!reg || s.r === reg) && s.t.indexOf(want) > -1; }).map(function (s) { var v = s.m.indexOf(m) > -1 ? 3 : (s.m.indexOf(m % 12 + 1) > -1 && day > 20) || (s.m.indexOf((m + 10) % 12 + 1) > -1 && day < 10) ? 2 : 0; if (s.t.charAt(0) === want) v += 1; return [v, s]; }).sort(function (a, b) { return b[0] - a[0] || a[1].i - b[1].i; });
  }
  (function () {
    var box = $('#today'); if (!box) return; var di = $('#t-date'), re = $('#t-region'); di.value = iso(kst());
    function draw() {
      var d = parse(di.value), n = kst(), today = iso(d) === iso(n), now = n.getHours() * 60 + n.getMinutes(), out = '', late = '';
      [['S', '해돋이'], ['M', '오전'], ['A', '오후'], ['E', '노을'], ['N', '야경']].forEach(function (t) {
        var l = rank(d, re.value, t[0]).filter(function (x) { return x[0] >= 2 || re.value; }).slice(0, 6); if (!l.length) return;
        var s = sun(d, 36.5, 127.8), end = { S: s.rise, M: 720, A: s.ge, E: s.set, N: 1380 }[t[0]], past = today && now > end;
        var h = '<section class="sec"><h2>' + t[1] + (past ? ' <small>(오늘은 지났어요)</small>' : '') + '</h2><div class="spot-grid">' + l.map(function (x) { var q = sun(d, x[1].la, x[1].lo); return card(x[1], t[0] === 'S' ? '해돋이 ' + hm(q.rise) : t[0] === 'E' ? '일몰 ' + hm(q.set) : t[0] === 'N' ? '야경 ' + hm(q.dusk) + '부터' : x[0] >= 3 ? '이달이 제철' : LV[x[1].l]); }).join('') + '</div></section>'; if (past) late += h; else out += h;
      });
      box.innerHTML = out + late || '<div class="empty"><p>이 지역은 고른 달에 딱 맞는 곳이 없어요.</p></div>'; paint();
    }
    di.addEventListener('change', draw); re.addEventListener('change', draw); draw();
  })();
  (function () { var h = $('#home-now'); if (!h) return; var d = kst(), seen = {}, out = []; ['E', 'S', 'N', 'M', 'A'].forEach(function (t) { rank(d, '', t).slice(0, 3).forEach(function (x) { if (!seen[x[1].s] && x[0] >= 3 && out.length < 6) { seen[x[1].s] = 1; out.push(card(x[1])); } }); }); if (out.length > 2) { h.innerHTML = out.join(''); $('#home-now-title').textContent = d.getMonth() + 1 + '월에 주목할 스팟'; } if (!get('intro', 0)) $('.intro').hidden = false; })();

  /* 세 가지 질문 */
  (function () {
    var box = $('#quiz'); if (!box) return;
    var Q = [['누구와 가나요?', 'p', [['혼자', '혼자'], ['연인과', '커플'], ['가족과', '가족'], ['반려동물과', '반려동물'], ['한복을 입고', '한복']]], ['언제 찍고 싶나요?', 't', [['해돋이', 'S'], ['오전', 'M'], ['오후', 'A'], ['노을', 'E'], ['야경', 'N']]], ['얼마나 걸을 수 있나요?', 'l', [['조금만', 1], ['30분에서 1시간쯤', 2], ['많이 걸어도 좋아요', 3]]]], a = {}, i = 0;
    function draw() {
      if (i < 3) { box.innerHTML = '<p>' + (i + 1) + ' / 3</p><h2>' + Q[i][0] + '</h2><div class="opts">' + Q[i][2].map(function (o) { return '<button type="button" data-o="' + o[1] + '">' + o[0] + '</button>'; }).join('') + '</div>' + (i ? '<p style="margin-top:14px"><button type="button" class="btn" data-back>이전 질문</button></p>' : ''); return; }
      var m = kst().getMonth() + 1, l = S.map(function (s) { var v = (s.p.indexOf(a.p) > -1 ? 4 : 0) + (s.t.indexOf(a.t) > -1 ? 4 : 0) + (s.l <= +a.l ? 3 : -4) + (s.m.indexOf(m) > -1 ? 2 : 0); return [v, s]; }).sort(function (x, y) { return y[0] - x[0]; }).slice(0, 3);
      box.innerHTML = '<h2>이곳은 어때요?</h2><div class="spot-grid">' + l.map(function (x) { return card(x[1], x[1].m.indexOf(m) > -1 ? '지금이 제철' : '좋은 때 ' + months(x[1].m)); }).join('') + '</div><p style="margin-top:16px"><button type="button" class="btn" data-again>다시 고르기</button> <a class="btn" href="find.html">직접 찾기</a></p>'; paint();
    }
    box.addEventListener('click', function (e) { var b = e.target.closest('button'); if (!b) return; if (b.dataset.o) { a[Q[i][1]] = b.dataset.o; i++; draw(); } else if (b.hasAttribute('data-back')) { i--; draw(); } else if (b.hasAttribute('data-again')) { i = 0; a = {}; draw(); } }); draw();
  })();

  /* 비교 */
  function cmp() {
    var box = $('#compare'); if (!box) return; var l = list('compare').filter(function (s) { return by[s]; });
    var opt = '<option value="">스팟 고르기</option>' + S.map(function (s) { return '<option value="' + s.s + '">' + esc(s.n) + ' (' + s.rn + ')</option>'; }).join('');
    var h = l.length < 3 ? '<div class="calc"><label>비교할 곳 더하기<select id="cmp-add">' + opt + '</select></label></div>' : '';
    if (!l.length) h += '<div class="empty"><p>아직 고른 곳이 없어요. 위에서 두세 곳을 골라 보세요.</p></div>';
    else { var n = kst(), rows = [['테마', function (s) { return s.cn; }], ['지역', function (s) { return s.rn; }], ['좋은 때', function (s) { return months(s.m); }], ['찍기 좋은 시간', function (s) { return s.t.split('').map(function (t) { return TN[t]; }).join(', '); }], ['걷기', function (s) { return LV[s.l]; }], ['어울리는 사람', function (s) { return s.p.join(', '); }], ['구도', function (s) { return s.k.join(', '); }], ['오늘 해돋이', function (s) { return hm(sun(n, s.la, s.lo).rise); }], ['오늘 일몰', function (s) { return hm(sun(n, s.la, s.lo).set); }]];
      h += '<div class="table-wrap"><table><thead><tr><th></th>' + l.map(function (s) { return '<th>' + esc(by[s].n) + '</th>'; }).join('') + '</tr></thead><tbody>' + rows.map(function (r) { return '<tr><th scope="row">' + r[0] + '</th>' + l.map(function (s) { return '<td>' + esc(r[1](by[s])) + '</td>'; }).join('') + '</tr>'; }).join('') + '<tr><th></th>' + l.map(function (s) { return '<td><a href="spot/' + s + '.html">자세히</a> · <button type="button" class="term" data-cmp="' + s + '">빼기</button></td>'; }).join('') + '</tr></tbody></table></div>'; }
    box.innerHTML = h; var a = $('#cmp-add'); if (a) a.addEventListener('change', function () { if (a.value && !has('compare', a.value)) { flip('compare', a.value); cmp(); } });
  }
  /* 내 저장 */
  function mine() {
    var box = $('#mine'); if (!box) return; var w = list('want').filter(function (s) { return by[s]; }), b = list('been').filter(function (s) { return by[s]; });
    function g(l, t) { return l.length ? '<div class="spot-grid">' + l.map(function (s) { return card(by[s]); }).join('') + '</div>' : '<div class="empty"><p>' + t + '</p><a class="btn" href="find.html">스팟 찾기</a></div>'; }
    var rs = {}; S.forEach(function (s) { rs[s.rn] = rs[s.rn] || [0, 0]; rs[s.rn][1]++; if (b.indexOf(s.s) > -1) rs[s.rn][0]++; });
    box.innerHTML = '<section class="sec"><h2>가고 싶은 곳 ' + w.length + '</h2>' + g(w, '하트를 누르면 여기에 모여요. 한 번 연 페이지와 저장한 페이지는 인터넷이 없어도 열려요.') + '</section><section class="sec"><h2>다녀온 곳 ' + b.length + '</h2>' + g(b, '스팟 페이지에서 다녀왔어요를 누르면 기록돼요.') + '</section><section class="sec"><h2>지역별 기록</h2><div class="table-wrap"><table><tbody>' + Object.keys(rs).map(function (r) { return '<tr><th scope="row">' + r + '</th><td>' + rs[r][0] + ' / ' + rs[r][1] + '곳</td></tr>'; }).join('') + '</tbody></table></div></section>'; paint();
  }
  /* 체크리스트 */
  $$('.check').forEach(function (u) { var k = 'check', v = get(k, {}); $$('input', u).forEach(function (i) { i.checked = !!v[i.value]; i.addEventListener('change', function () { v[i.value] = i.checked ? 1 : 0; set(k, v); left(); }); }); function left() { var n = $$('input:not(:checked)', u).length; $('#check-left').textContent = n ? '남은 준비 ' + n + '가지' : '준비가 끝났어요. 잘 다녀오세요!'; } $('#check-reset').addEventListener('click', function () { v = {}; set(k, v); $$('input', u).forEach(function (i) { i.checked = false; }); left(); }); left(); });
  $$('.month').forEach(function (m) { if (+m.dataset.month === kst().getMonth() + 1) m.classList.add('now'); });

  /* 앱 설치 */
  var bip; W.addEventListener('beforeinstallprompt', function (e) { e.preventDefault(); bip = e; $$('[data-install]').forEach(function (b) { b.hidden = false; }); });
  $$('[data-install]').forEach(function (b) { b.addEventListener('click', function () { if (bip) { bip.prompt(); bip = null; b.hidden = true; } }); });
  if ('serviceWorker' in navigator && location.protocol !== 'file:') W.addEventListener('load', function () { navigator.serviceWorker.register(D.documentElement.getAttribute('data-root') === '/' ? '/sw.js' : R + 'sw.js').catch(function () {}); });
  $$('img[data-alt]').forEach(function (i) { function f() { i.replaceWith(D.importNode($('#fallback-' + i.dataset.alt) ? $('#fallback-' + i.dataset.alt).content : D.createDocumentFragment(), true)); } if (i.complete && !i.naturalWidth) f(); else i.addEventListener('error', f); });
  cmp(); mine(); paint();
})();
