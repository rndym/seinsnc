/* 세인에스앤씨(주) 홈페이지 공통 스크립트 */
(function () {
  "use strict";
  var doc = document.documentElement;
  var root = document.body.getAttribute("data-root") || "";
  doc.classList.add("js");

  /* 헤더: 스크롤 시 배경 진하게 */
  var header = document.querySelector(".site-header");
  function onScroll() {
    if (header) header.classList.toggle("scrolled", window.scrollY > 20);
  }
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  /* 모바일 메뉴 */
  var toggle = document.querySelector(".nav-toggle");
  if (toggle) {
    toggle.addEventListener("click", function () {
      var open = doc.classList.toggle("nav-open");
      toggle.setAttribute("aria-expanded", open ? "true" : "false");
    });
  }

  /* 등장 효과 */
  var items = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            io.unobserve(e.target);
          }
        });
      },
      { threshold: 0.12 }
    );
    items.forEach(function (el) { io.observe(el); });
  } else {
    items.forEach(function (el) { el.classList.add("in"); });
  }

  function esc(s) {
    return String(s).replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  /* 공지사항 목록: data-notices="3" 이면 최근 3건만 */
  document.querySelectorAll("[data-notices]").forEach(function (ul) {
    var list = window.NOTICES || [];
    var limit = parseInt(ul.getAttribute("data-notices"), 10);
    var full = !limit;
    if (limit) list = list.slice(0, limit);
    ul.innerHTML = list
      .map(function (n) {
        var badge = n.isNew ? '<span class="badge">NEW</span>' : "";
        var body = full && n.body ? '<p class="b">' + esc(n.body).replace(/\n/g, "<br>") + "</p>" : "";
        if (full && n.file && n.file.url) {
          var fu = /^https?:/.test(n.file.url) ? n.file.url : root + n.file.url;
          body += '<p class="b"><a class="attach" href="' + esc(fu) + '" target="_blank" rel="noopener">첨부파일 · ' + esc(n.file.name) + "</a></p>";
        }
        var inner =
          '<span class="t">' + badge + esc(n.title) + "</span>" +
          '<time class="d" datetime="' + esc(n.date) + '">' + esc(n.date) + "</time>" + body;
        return full
          ? "<li><div>" + inner + "</div></li>"
          : '<li><a href="' + root + 'board/notice.html">' + inner + "</a></li>";
      })
      .join("");
  });

  /* 갤러리 */
  var grid = document.querySelector("[data-gallery]");
  if (grid) {
    var cats = window.GALLERY_CATS || {};
    var bar = document.querySelector("[data-filters]");
    var current = (location.hash || "").replace("#", "");
    if (!cats[current]) current = "all";

    var icon =
      '<svg viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true">' +
      '<rect x="8" y="14" width="48" height="36" rx="5"/><circle cx="24" cy="28" r="5"/>' +
      '<path d="M10 46l14-12 10 8 8-7 12 11"/></svg>';

    function draw() {
      var list = (window.GALLERY || []).filter(function (g) {
        return current === "all" || g.cat === current;
      });
      grid.innerHTML = list.length
        ? list.map(function (g) {
            var pic = g.img
              ? '<img src="' + (/^https?:/.test(g.img) ? "" : root) + esc(g.img) + '" alt="' + esc(g.title) + '" loading="lazy">'
              : "<div>" + icon + "사진 준비 중</div>";
            return (
              '<figure class="g-item"><div class="ph' + (g.cat === "rnd" ? " teal" : "") + '">' + pic + "</div>" +
              "<figcaption><b>" + esc(g.title) + "</b><span>" + esc(cats[g.cat] || "") +
              (g.desc ? " · " + esc(g.desc) : "") + "</span></figcaption></figure>"
            );
          }).join("")
        : '<p class="note">등록된 사진이 없습니다.</p>';
      if (bar) {
        bar.querySelectorAll("button").forEach(function (b) {
          b.setAttribute("aria-pressed", b.getAttribute("data-cat") === current ? "true" : "false");
        });
      }
    }

    if (bar) {
      var keys = ["all"].concat(Object.keys(cats));
      bar.innerHTML = keys
        .map(function (k) {
          return '<button type="button" data-cat="' + k + '">' + (k === "all" ? "전체" : esc(cats[k])) + "</button>";
        })
        .join("");
      bar.addEventListener("click", function (e) {
        var b = e.target.closest("button");
        if (!b) return;
        current = b.getAttribute("data-cat");
        history.replaceState(null, "", current === "all" ? location.pathname : "#" + current);
        draw();
      });
    }
    window.addEventListener("hashchange", function () {
      var h = location.hash.replace("#", "");
      current = cats[h] ? h : "all";
      draw();
    });
    draw();
  }

  /* 문의사항: 작성 내용을 메일 프로그램으로 넘깁니다 (서버 저장 없음) */
  var form = document.querySelector("[data-inquiry]");
  if (form) {
    var mail = (window.SITE && window.SITE.email) || "";
    document.querySelectorAll("[data-mail]").forEach(function (a) {
      a.textContent = mail;
      a.setAttribute("href", "mailto:" + mail);
    });
    form.addEventListener("submit", function (e) {
      e.preventDefault();
      var f = form.elements;
      var subject = "[홈페이지 문의] " + f.topic.value + " - " + f.title.value;
      var body =
        "회사/소속: " + f.company.value + "\n" +
        "성함: " + f.name.value + "\n" +
        "연락처: " + f.phone.value + "\n" +
        "문의 분야: " + f.topic.value + "\n\n" +
        f.message.value;
      location.href = "mailto:" + mail + "?subject=" + encodeURIComponent(subject) + "&body=" + encodeURIComponent(body);
    });
  }

  /* 푸터 연도 */
  var y = document.querySelector("[data-year]");
  if (y) y.textContent = new Date().getFullYear();
})();
