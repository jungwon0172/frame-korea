/* 한 번 연 페이지와 저장한 스팟을 인터넷 없이 보여 준다. */
var V = 'frame-__V__', KEEP = 'frame-keep', CORE = __CORE__;
self.addEventListener('install', function (e) { e.waitUntil(caches.open(V).then(function (c) { return c.addAll(CORE); }).then(function () { return self.skipWaiting(); })); });
self.addEventListener('activate', function (e) { e.waitUntil(caches.keys().then(function (k) { return Promise.all(k.filter(function (x) { return x.indexOf('frame-') === 0 && x !== V && x !== KEEP; }).map(function (x) { return caches.delete(x); })); }).then(function () { return self.clients.claim(); })); });
self.addEventListener('message', function (e) {
  if (!e.data || !e.data.keep) return;
  e.waitUntil(caches.open(KEEP).then(function (c) { return fetch(e.data.keep).then(function (r) { if (!r.ok) return; var t = r.clone().text(); return c.put(e.data.keep, r).then(function () { return t; }).then(function (h) { var m = h.match(/<img class="shot-img"[^>]* src="([^"]+)"/); if (m) { var u = new URL(m[1].replace(/&amp;/g, '&'), e.data.keep).href; return fetch(u, { mode: u.indexOf(self.location.origin) ? 'no-cors' : 'cors' }).then(function (p) { return c.put(u, p); }); } }); }); }).catch(function () {}));
});
self.addEventListener('fetch', function (e) {
  var r = e.request, u = new URL(r.url);
  if (r.method !== 'GET') return;
  if (r.mode === 'navigate') { e.respondWith(fetch(r).then(function (p) { if (p.ok) { var c = p.clone(); caches.open(V).then(function (x) { x.put(r, c); }); } return p; }).catch(function () { return caches.match(r, { ignoreSearch: true }).then(function (m) { return m || caches.match('offline.html'); }); })); return; }
  if (u.origin === location.origin) e.respondWith(caches.match(r, { ignoreSearch: false }).then(function (m) { return m || fetch(r).then(function (p) { if (p.ok) { var c = p.clone(); caches.open(V).then(function (x) { x.put(r, c); }); } return p; }); }));
  else if (r.destination === 'image' && u.hostname.indexOf('wikimedia.org') > -1) e.respondWith(caches.match(r.url).then(function (m) { return m || fetch(r); }));
});
