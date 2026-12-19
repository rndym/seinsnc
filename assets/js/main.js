/* 세인에스앤씨(주) 홈페이지 화면 동작 (메뉴, 등장 효과, 갤러리 분류, 문의 양식, 첫 화면 사진)
 * live.js가 시트 내용으로 화면을 다시 그린 뒤에도 SeinInit(true)로 다시 연결됩니다.
 */
(function () {
  "use strict";
  var doc = document.documentElement;
  doc.classList.add("js");
  var once = false, io = null, heroTimer = null;

  function onScroll() {
    var header = document.querySelector(".site-header");
    if (header) header.classList.toggle("scrolled", window.scrollY > 20);
  }

  function init(afterSwap) {
    if (!once) {
      once = true;
      window.addEventListener("scroll", onScroll, { passive: true });
      window.addEventListener("hashchange", applyHash);
    }
    onScroll();
    doc.classList.remove("nav-open");

    /* 모바일 메뉴 */
    var toggle = document.querySelector(".nav-toggle");
    if (toggle && !toggle._bound) {
      toggle._bound = true;
      toggle.addEventListener("click", function () {
        var open = doc.classList.toggle("nav-open");
        toggle.setAttribute("aria-expanded", open ? "true" : "false");
      });
    }

    /* 등장 효과: 다시 그린 경우 이미 화면에 보이는 부분은 바로 표시 */
    var items = document.querySelectorAll(".reveal:not(.in)");
    if ("IntersectionObserver" in window) {
      if (!io) {
        io = new IntersectionObserver(function (entries) {
          entries.forEach(function (e) {
            if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
          });
        }, { threshold: 0.12 });
      }
      items.forEach(function (el) {
        if (afterSwap && el.getBoundingClientRect().top < window.innerHeight) el.classList.add("in");
        else io.observe(el);
      });
    } else {
      items.forEach(function (el) { el.classList.add("in"); });
    }

    /* 갤러리 분류 */
    var bar = document.querySelector("[data-filters]");
    if (bar && !bar._bound) {
      bar._bound = true;
      bar.addEventListener("click", function (e) {
        var b = e.target.closest("button");
        if (!b) return;
        var cat = b.getAttribute("data-cat");
        history.replaceState(null, "", cat ? "#" + encodeURIComponent(cat) : location.pathname);
        filter(cat);
      });
    }
    applyHash();

    /* 문의 양식: 메일 프로그램으로 넘김 (저장하지 않음) */
    var form = document.querySelector("[data-inquiry]");
    if (form && !form._bound) {
      form._bound = true;
      form.addEventListener("submit", function (e) {
        e.preventDefault();
        var f = form.elements, mail = form.getAttribute("data-mail") || "";
        var subject = "[홈페이지 문의] " + f.topic.value + " - " + f.title.value;
        var body = "회사/소속: " + f.company.value + "\n성함: " + f.name.value + "\n연락처: " + f.phone.value +
          "\n문의 분야: " + f.topic.value + "\n\n" + f.message.value;
        location.href = "mailto:" + mail + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
      });
    }

    /* 첫 화면 배경 사진 순환 */
    if (heroTimer) { clearInterval(heroTimer); heroTimer = null; }
    var photos = document.querySelectorAll(".hero-photo");
    if (photos.length > 1 && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      var k = 0;
      heroTimer = setInterval(function () {
        photos[k].classList.remove("on");
        k = (k + 1) % photos.length;
        photos[k].classList.add("on");
      }, 6000);
    }
  }

  function applyHash() {
    if (!document.querySelector("[data-gallery]")) return;
    var h = "";
    try { h = decodeURIComponent(location.hash.replace(/^#/, "")); } catch (e) { h = ""; }
    filter(h);
  }

  function filter(cat) {
    var bar = document.querySelector("[data-filters]");
    var known = false;
    if (bar) {
      bar.querySelectorAll("button").forEach(function (b) { if (b.getAttribute("data-cat") === cat) known = true; });
      if (!known) cat = "";
      bar.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", b.getAttribute("data-cat") === cat ? "true" : "false");
      });
    }
    document.querySelectorAll("[data-gallery] .g-item").forEach(function (g) {
      g.hidden = !!cat && g.getAttribute("data-cat") !== cat;
    });
  }

  window.SeinInit = init;
  init(false);
})();
