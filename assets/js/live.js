/* 관리 시트(구글 스프레드시트)를 페이지가 열릴 때마다 읽어 최신 내용으로 다시 그립니다.
 * 시트를 읽지 못하면 미리 만들어 둔 화면(마지막 빌드 시점의 내용)이 그대로 보입니다.
 */
(function () {
  "use strict";
  var C = window.SEIN_CONFIG || {};
  var R = window.SeinRender;
  if (!C.sheetId || !R || !window.fetch) return;
  var body = document.body;
  var code = body.getAttribute("data-page");
  var root = body.getAttribute("data-root") || "";
  if (!code) return;

  var BASE = "https://docs.google.com/spreadsheets/d/" + encodeURIComponent(C.sheetId) + "/gviz/tq?tqx=out:csv&headers=1&sheet=";

  function parseCSV(text) {
    var rows = [], row = [], cell = "", q = false, i, c;
    for (i = 0; i < text.length; i++) {
      c = text[i];
      if (q) {
        if (c === '"') {
          if (text[i + 1] === '"') { cell += '"'; i++; } else q = false;
        } else cell += c;
      } else if (c === '"') q = true;
      else if (c === ",") { row.push(cell); cell = ""; }
      else if (c === "\n") { row.push(cell); rows.push(row); row = []; cell = ""; }
      else if (c !== "\r") cell += c;
    }
    if (cell !== "" || row.length) { row.push(cell); rows.push(row); }
    if (!rows.length) return null;
    var head = rows[0].map(function (h) { return h.trim(); });
    var out = rows.slice(1).map(function (r) {
      var o = {};
      head.forEach(function (h, j) { if (h) o[h] = (r[j] || "").trim(); });
      return o;
    });
    out.headers = head;
    return out;
  }

  var snap = window.SEIN_SNAPSHOT || {};
  var tabs = R.tabsFor(snap, code);
  Promise.all(tabs.map(function (t) {
    return fetch(BASE + encodeURIComponent(t), { cache: "no-store" })
      .then(function (r) { return r.ok ? r.text() : null; })
      .then(function (txt) { return [t, txt == null ? null : parseCSV(txt)]; })
      .catch(function () { return [t, null]; });
  })).then(function (res) {
    var D = {}, changed = false, got = 0;
    Object.keys(snap).forEach(function (k) { D[k] = snap[k]; });
    res.forEach(function (x) {
      var t = x[0], rows = x[1];
      if (!rows || !R.valid(t, rows)) {
        if (window.console) console.info("[홈페이지] 시트 탭을 읽지 못해 저장된 내용을 사용합니다:", t);
        return;
      }
      got++;
      if (JSON.stringify(strip(rows)) !== JSON.stringify(strip(snap[t] || []))) changed = true;
      D[t] = rows;
    });
    document.documentElement.setAttribute("data-source", got ? "live" : "saved");
    if (!got || !changed) return;
    var out = R.page(D, code, root);
    if (!out) return;
    /* 처음 화면(저장된 내용)과 비교해 실제로 달라진 부분만 바꿈 → 로고·메뉴가 불필요하게 깜빡이지 않음 */
    var base = R.page(snap, code, root) || {};
    swap(out, base);
  });

  /* 비교할 때 빈 줄과 안내 칸은 무시 */
  function strip(rows) {
    return (rows || []).map(function (r) {
      var o = {}, any = false;
      Object.keys(r).sort().forEach(function (k) { if (k !== "안내" && r[k]) { o[k] = r[k]; any = true; } });
      return any ? o : null;
    }).filter(Boolean);
  }

  function swap(out, base) {
    var tmp = document.createElement("div");
    var h = document.querySelector(".site-header");
    var m = document.getElementById("main");
    var f = document.querySelector(".site-footer");
    var changed = false;
    if (h && out.header !== base.header) {
      var logoOld = h.querySelector(".brand-logo img");
      tmp.innerHTML = out.header;
      var nh = tmp.firstChild;
      var logoNew = nh.querySelector(".brand-logo img");
      /* 로고 주소가 같으면 이미 불러온 로고 그림을 그대로 옮겨 다시 불러오지 않음 */
      if (logoOld && logoNew && logoOld.getAttribute("src") === logoNew.getAttribute("src")) {
        logoNew.parentNode.replaceChild(logoOld, logoNew);
      }
      if (h.classList.contains("scrolled")) nh.classList.add("scrolled");
      h.parentNode.replaceChild(nh, h);
      changed = true;
    }
    if (m && out.main !== base.main) { m.innerHTML = out.main; changed = true; }
    if (f && out.footer !== base.footer) { tmp.innerHTML = out.footer; f.parentNode.replaceChild(tmp.firstChild, f); changed = true; }
    document.title = out.title;
    if (changed && window.SeinInit) window.SeinInit(true);
  }
})();
