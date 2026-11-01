(function () {
  /* 지도 ↔ 지역 목록 hover 동기화 */
  var els = document.querySelectorAll("[data-region]");
  function setHover(region, on) {
    document.querySelectorAll('[data-region="' + region + '"]').forEach(function (x) {
      x.classList.toggle("is-hover", on);
    });
  }
  els.forEach(function (el) {
    var r = el.getAttribute("data-region");
    el.addEventListener("mouseenter", function () { setHover(r, true); });
    el.addEventListener("mouseleave", function () { setHover(r, false); });
    el.addEventListener("focus", function () { setHover(r, true); });
    el.addEventListener("blur", function () { setHover(r, false); });
  });
})();

(function () {
  /* 쿠키 동의 배너 */
  var KEY = "frame-korea-cookie-consent";
  var banner = document.getElementById("cookie-banner");
  var btn = document.getElementById("cookie-accept");
  if (!banner) return;
  try {
    if (!localStorage.getItem(KEY)) {
      banner.classList.add("show");
    }
  } catch (e) {}
  if (btn) {
    btn.addEventListener("click", function () {
      try { localStorage.setItem(KEY, "1"); } catch (e) {}
      banner.classList.remove("show");
    });
  }
})();
