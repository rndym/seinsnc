/* 세인에스앤씨(주) 홈페이지 렌더러
 * 관리 시트의 탭 데이터(D = { 탭이름: [ {열이름: 값} ] })로 각 페이지의 HTML을 만듭니다.
 * 브라우저(live.js가 시트를 읽은 뒤)와 빌드(tools/prerender.js)에서 똑같이 사용합니다.
 */
(function (global) {
  "use strict";

  /* ---------------------------------------------------------- 시트 규칙 */
  var TABS = {
    info: "Home_기본정보", hero: "Home_메인사진", stats: "Home_숫자", pillars: "Home_사업축", partners: "Home_협력기관",
    menu: "Menu_페이지", greeting: "Company_인사말", overview: "Company_회사개요", history: "Company_연혁",
    certs: "Company_기업인증", org: "Company_조직도", biz: "Business_내용", blocks: "Business_구성",
    gallery: "Gallery_사진", notices: "Board_공지사항", library: "Board_자료실"
  };
  /* 탭마다 꼭 있어야 하는 열 (구글 시트가 없는 탭 대신 첫 탭을 돌려주는 경우를 걸러냄) */
  var REQUIRED = {
    "Home_기본정보": ["항목", "내용"], "Home_메인사진": ["사진 링크", "게시"], "Home_숫자": ["숫자", "설명"],
    "Home_사업축": ["제목", "설명"], "Home_협력기관": ["구분", "이름"],
    "Menu_페이지": ["코드", "형식", "메뉴분류", "메뉴이름", "제목"], "Company_인사말": ["구분", "내용"],
    "Company_회사개요": ["항목", "내용"], "Company_연혁": ["연도", "내용"], "Company_기업인증": ["인증명", "설명"],
    "Company_조직도": ["부서명", "업무"], "Business_내용": ["페이지", "핵심문장"], "Business_구성": ["페이지", "형식", "항목"],
    "Gallery_사진": ["게시", "분류", "제목"], "Board_공지사항": ["게시", "날짜", "제목"], "Board_자료실": ["게시", "제목"]
  };
  var COMMON = [TABS.info, TABS.menu, TABS.biz];
  var BY_TYPE = {
    home: [TABS.hero, TABS.stats, TABS.pillars, TABS.partners, TABS.notices],
    "인사말": [TABS.greeting, TABS.overview], "연혁": [TABS.history], "기업인증": [TABS.certs], "조직도": [TABS.org],
    "오시는길": [], "사업": [TABS.blocks, TABS.gallery], "갤러리": [TABS.gallery], "공지사항": [TABS.notices],
    "문의": [], "자료실": [TABS.library]
  };
  var YES = ["y", "yes", "true", "o", "1", "예", "게시", "v", "✓", "✔", "○", "●"];
  var NO = ["n", "no", "false", "x", "0", "아니오", "아니요", "숨김", "비게시"];

  function val(r, k) { var v = r && r[k]; return v == null ? "" : String(v).trim(); }
  function yes(v) { return YES.indexOf(String(v || "").trim().toLowerCase()) >= 0; }
  function no(v) { return NO.indexOf(String(v || "").trim().toLowerCase()) >= 0; }
  function nonEmpty(r) {
    for (var k in r) if (k !== "안내" && val(r, k)) return true;
    return false;
  }
  /* 게시: require=true 이면 Y 일 때만, 아니면 N/X 일 때만 숨김. 순서 열이 있으면 순서대로 */
  function list(D, tab, require) {
    var rows = (D[tab] || []).filter(nonEmpty).filter(function (r) {
      var g = val(r, "게시");
      return require ? yes(g) : !no(g);
    });
    var idx = rows.map(function (r, i) { return { r: r, i: i }; });
    idx.sort(function (a, b) {
      var x = parseFloat(val(a.r, "순서")), y = parseFloat(val(b.r, "순서"));
      x = isNaN(x) ? 999 : x; y = isNaN(y) ? 999 : y;
      return x - y || a.i - b.i;
    });
    return idx.map(function (o) { return o.r; });
  }
  function kv(D, tab) {
    var o = {};
    (D[tab] || []).forEach(function (r) { if (val(r, "항목")) o[val(r, "항목")] = val(r, "내용"); });
    return o;
  }

  /* ---------------------------------------------------------- 글자 처리 */
  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
    });
  }
  function fmt(s) {
    return esc(s).replace(/\*([^*\n]+)\*/g, "<em>$1</em>").replace(/\r?\n/g, "<br>");
  }
  function plain(s) { return String(s || "").replace(/\*/g, "").replace(/\s*\n\s*/g, " "); }
  function paras(s) {
    return String(s || "").split(/\r?\n\s*\r?\n/).map(function (p) { return p.trim(); }).filter(Boolean)
      .map(function (p) { return "<p>" + fmt(p) + "</p>"; }).join("");
  }
  function tags(s) { return String(s || "").split(/[,，、]/).map(function (t) { return t.trim(); }).filter(Boolean); }

  /* 구글 드라이브 링크 → 보기 주소 / 사진 주소 */
  function driveId(link) {
    var m = String(link || "").match(/(?:\/d\/|[?&]id=)([A-Za-z0-9_-]{20,})/);
    return m ? m[1] : "";
  }
  function imgUrl(link, w, root) {
    link = String(link || "").trim();
    if (!link) return "";
    var id = driveId(link);
    if (id) return "https://lh3.googleusercontent.com/d/" + id + "=w" + (w || 1600);
    if (/^https?:\/\//.test(link)) return link;
    if (/\.(jpe?g|png|webp|gif|svg)$/i.test(link)) return (root || "") + "assets/img/" + link.replace(/^\/+/, "");
    return "";
  }
  function fileUrl(link, root) {
    link = String(link || "").trim();
    if (!link) return "";
    var id = driveId(link);
    if (id) return "https://drive.google.com/file/d/" + id + "/view";
    if (/^https?:\/\//.test(link)) return link;
    return (root || "") + link.replace(/^\/+/, "");
  }

  /* ---------------------------------------------------------- 아이콘 */
  function ico(body) {
    return '<svg class="ico" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + "</svg>";
  }
  var ICONS = {
    "레이더": ico('<path d="M14 30a20 20 0 0 0 28 18L14 30z"/><path d="M28 39l10-14"/><circle cx="40" cy="22" r="3.5"/><path d="M46 12a14 14 0 0 1 8 8M43 4a22 22 0 0 1 17 17"/><path d="M24 48v8M14 56h22"/>'),
    "공구": ico('<path d="M40 8a12 12 0 0 0-11 17L9 45a6 6 0 0 0 9 9l20-20A12 12 0 0 0 55 23l-8 8-8-2-2-8 8-8a12 12 0 0 0-5-5z"/>'),
    "계기": ico('<path d="M32 8v10M32 34V18"/><circle cx="32" cy="40" r="7"/><path d="M12 54h40"/><path d="M14 20l-6-4M50 20l6-4M20 10l-3-6M44 10l3-6"/>'),
    "코드": ico('<rect x="8" y="10" width="48" height="34" rx="4"/><path d="M24 54h16M32 44v10"/><path d="M26 22l-6 5 6 5M38 22l6 5-6 5"/>'),
    "조명": ico('<path d="M24 34h16v14H24z"/><path d="M20 48h24v6H20z"/><path d="M24 34a8 8 0 0 1 16 0"/><path d="M32 8v8M12 16l6 6M52 16l-6 6M6 34h8M50 34h8"/>'),
    "로봇": ico('<rect x="8" y="26" width="48" height="16" rx="5"/><circle cx="20" cy="48" r="6"/><circle cx="44" cy="48" r="6"/><path d="M22 26V16h20v10"/><path d="M28 16v-6M36 16v-6"/><circle cx="16" cy="34" r="1.5"/>'),
    "모터": ico('<circle cx="30" cy="32" r="18"/><circle cx="30" cy="32" r="6"/><path d="M30 14v6M30 44v6M12 32h6M42 32h6"/><path d="M48 32h10M52 26v12"/>'),
    "드라이브": ico('<rect x="10" y="12" width="44" height="40" rx="4"/><path d="M18 40c4-16 8-16 12 0s8 16 12 0"/><path d="M18 22h8M34 22h12"/>'),
    "센서": ico('<circle cx="32" cy="32" r="20"/><circle cx="32" cy="32" r="10"/><path d="M32 12v6M32 46v6M12 32h6M46 32h6M18 18l4 4M42 42l4 4M46 18l-4 4M22 42l-4 4"/>'),
    "방패": ico('<path d="M32 6l20 8v16c0 13-8 22-20 28C20 52 12 43 12 30V14l20-8z"/><path d="M23 31l7 7 12-14"/>'),
    "인증": ico('<rect x="12" y="8" width="40" height="34" rx="3"/><path d="M20 18h24M20 26h16"/><circle cx="32" cy="46" r="7"/><path d="M27 51l-3 9 8-4 8 4-3-9"/>')
  };
  function icon(name) { return ICONS[String(name || "").trim()] || ICONS["레이더"]; }
  var CARET = '<svg class="caret" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 3l4 4 4-4"/></svg>';
  var MARK = '<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="16" cy="16" r="13" stroke="#2350dd" stroke-width="2"/><circle cx="16" cy="16" r="7" stroke="#2350dd" stroke-width="2" opacity=".5"/><path d="M16 16L27 8" stroke="#e5352b" stroke-width="2.6" stroke-linecap="round"/><circle cx="16" cy="16" r="2.6" fill="#2350dd"/></svg>';
  var RADAR = '<svg class="radar" viewBox="0 0 800 800" fill="none" aria-hidden="true"><defs><radialGradient id="rg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#2350dd" stop-opacity=".35"/><stop offset="1" stop-color="#2350dd" stop-opacity="0"/></radialGradient><linearGradient id="sw" x1="400" y1="400" x2="400" y2="40" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#6fd3ff" stop-opacity=".55"/><stop offset="1" stop-color="#6fd3ff" stop-opacity="0"/></linearGradient></defs><circle cx="400" cy="400" r="380" fill="url(#rg)"/><g stroke="#8fb4ff" stroke-opacity=".28"><circle cx="400" cy="400" r="360"/><circle cx="400" cy="400" r="270" stroke-dasharray="3 9"/><circle cx="400" cy="400" r="180"/><circle cx="400" cy="400" r="90" stroke-dasharray="3 9"/><path d="M40 400h720M400 40v720M145 145l510 510M655 145L145 655" stroke-opacity=".14"/></g><g class="sweep"><path d="M400 400L400 40A360 360 0 0 1 654 146Z" fill="url(#sw)" opacity=".55"/><path d="M400 400L654 146" stroke="#6fd3ff" stroke-width="2"/></g><g fill="#6fd3ff"><circle class="blip" cx="560" cy="250" r="6"/><circle class="blip b2" cx="610" cy="520" r="5"/><circle class="blip b3" cx="250" cy="560" r="6"/><circle class="blip b4" cx="300" cy="230" r="4"/></g><circle cx="400" cy="400" r="6" fill="#fff"/></svg>';
  var DECOS = [
    '<svg class="deco" viewBox="0 0 300 300" fill="none" aria-hidden="true"><path d="M150 290V120" stroke="#8fb4ff" stroke-width="6"/><path d="M120 290l30-150 30 150M128 240h44M134 200h32" stroke="#8fb4ff" stroke-width="3"/><circle class="beacon" cx="150" cy="104" r="14" fill="#ff5a4d"/><circle class="beacon" cx="150" cy="104" r="46" stroke="#ff5a4d" stroke-width="2"/><circle class="beacon" cx="150" cy="104" r="80" stroke="#ff5a4d" stroke-width="1.5" opacity=".5"/></svg>',
    '<svg class="deco" viewBox="0 0 300 300" fill="none" stroke="#7fe3d6" aria-hidden="true"><circle cx="150" cy="150" r="110" stroke-width="3"/><circle cx="150" cy="150" r="70" stroke-width="3" stroke-dasharray="14 10"/><circle cx="150" cy="150" r="26" stroke-width="6"/><path d="M150 40v40M150 220v40M40 150h40M220 150h40M72 72l28 28M200 200l28 28M228 72l-28 28M100 200l-28 28" stroke-width="3"/></svg>'
  ];

  /* ---------------------------------------------------------- 사이트 모델 */
  function Site(D, root) {
    this.D = D;
    this.root = root || "";
    this.info = kv(D, TABS.info);
    this.pages = list(D, TABS.menu).filter(function (p) { return val(p, "코드") && val(p, "형식"); });
    var self = this;
    this.pages.forEach(function (p) {
      if (!val(p, "파일주소")) p["파일주소"] = "business/" + val(p, "코드") + ".html";
    });
    this.business = this.pages.filter(function (p) { return val(p, "형식") === "사업"; });
    this.bizContent = {};
    (D[TABS.biz] || []).filter(nonEmpty).forEach(function (r) {
      var pg = self.find(val(r, "페이지"));
      if (pg) self.bizContent[val(pg, "코드")] = r;
    });
    this.groups = [];
    var idx = {};
    this.pages.forEach(function (p) {
      var g = val(p, "메뉴분류") || val(p, "메뉴이름");
      if (!(g in idx)) { idx[g] = self.groups.length; self.groups.push({ name: g, items: [] }); }
      self.groups[idx[g]].items.push(p);
    });
  }
  Site.prototype.get = function (k, d) { return this.info[k] || d || ""; };
  /* 코드, 메뉴이름, 제목 중 무엇으로 적어도 찾기 */
  Site.prototype.find = function (key) {
    key = String(key || "").trim();
    if (!key) return null;
    for (var i = 0; i < this.pages.length; i++) {
      var p = this.pages[i];
      if (val(p, "코드") === key || val(p, "메뉴이름") === key || plain(val(p, "제목")) === key) return p;
    }
    return null;
  };
  Site.prototype.byType = function (t) {
    for (var i = 0; i < this.pages.length; i++) if (val(this.pages[i], "형식") === t) return this.pages[i];
    return null;
  };
  Site.prototype.href = function (p) { return p ? this.root + esc(val(p, "파일주소")) : ""; };
  Site.prototype.biz = function (p) { return this.bizContent[val(p, "코드")] || {}; };

  /* ---------------------------------------------------------- 머리글·바닥글 */
  function header(s, current) {
    var lis = s.groups.map(function (g) {
      var first = g.items[0], single = g.items.length === 1;
      var isNew = single && yes(val(first, "신규"));
      var cls = isNew ? ' class="new"' : "";
      var subs = [];
      if (single && val(first, "형식") === "갤러리") {
        subs = s.business.map(function (b) { return [val(b, "메뉴이름"), s.href(first) + "#" + encodeURIComponent(val(b, "메뉴이름")), false]; });
      } else if (!single) {
        subs = g.items.map(function (p) { return [val(p, "메뉴이름"), s.href(p), p === current]; });
      }
      var label = esc(single ? val(first, "메뉴이름") : g.name);
      if (subs.length) {
        return '<li><a href="' + s.href(first) + '"' + cls + ' aria-haspopup="true">' + label + CARET + '</a><ul class="sub">' +
          subs.map(function (x) { return '<li><a href="' + x[1] + '"' + (x[2] ? ' aria-current="page"' : "") + ">" + esc(x[0]) + "</a></li>"; }).join("") +
          "</ul></li>";
      }
      return '<li><a href="' + s.href(first) + '"' + cls + (first === current ? ' aria-current="page"' : "") + ">" + label + "</a></li>";
    }).join("");
    var logo = imgUrl(s.get("로고 링크"), 600, s.root);
    /* 로고 이미지가 있으면 흰 바탕 위에 로고만, 없으면 기본 심볼 + 회사 이름 */
    /* 로고를 불러오지 못하면(공유 안 됨 등) 기본 심볼 + 회사 이름으로 대신 표시 */
    var basic = '<span class="brand-mark">' + MARK + '</span><span class="brand-name">' + esc(s.get("회사명_짧게", s.get("회사명"))) +
        '<span class="brand-sub">' + esc(s.get("영문표기")) + "</span></span>";
    var brand = logo
      ? '<span class="brand-logo"><img src="' + esc(logo) + '" alt="' + esc(s.get("회사명")) +
        '" onerror="this.parentNode.parentNode.classList.add(\'logo-fail\')"></span><span class="brand-basic">' + basic + "</span>"
      : basic;
    return '<header class="site-header"><div class="wrap header-in">' +
      '<a class="brand" href="' + s.root + 'index.html" aria-label="' + esc(s.get("회사명")) + ' 홈">' + brand + "</a>" +
      '<button class="nav-toggle" type="button" aria-label="메뉴 열기" aria-expanded="false"><span></span><span></span><span></span></button>' +
      '<nav class="gnb" aria-label="주 메뉴"><ul>' + lis + "</ul></nav></div></header>";
  }

  function footer(s) {
    function links(items) {
      return items.map(function (p) { return '<li><a href="' + s.href(p) + '">' + esc(val(p, "메뉴이름")) + "</a></li>"; }).join("");
    }
    var firstGroup = s.groups.length ? s.groups[0].items : [];
    var company = firstGroup.filter(function (p) { return val(p, "형식") !== "사업"; });
    var others = s.pages.filter(function (p) { return ["갤러리", "공지사항", "문의", "자료실"].indexOf(val(p, "형식")) >= 0; });
    var web = s.get("웹메일주소");
    var lines = [esc(s.get("주소"))];
    var tf = [s.get("대표전화") ? "TEL " + s.get("대표전화") : "", s.get("팩스") ? "FAX " + s.get("팩스") : ""].filter(Boolean).join(" · ");
    if (tf) lines.push(esc(tf));
    if (s.get("사업자등록번호")) lines.push("사업자등록번호 " + esc(s.get("사업자등록번호")));
    var note = s.get("바닥글_안내");
    return '<footer class="site-footer"><div class="wrap"><div class="foot-grid"><div><p class="foot-brand">' + esc(s.get("회사명")) + "</p>" +
      lines.filter(Boolean).map(function (l) { return "<p>" + l + "</p>"; }).join("") + "</div>" +
      "<div><h4>회사</h4><ul>" + links(company) + "</ul></div>" +
      "<div><h4>사업</h4><ul>" + links(s.business) + "</ul></div>" +
      "<div><h4>고객지원</h4><ul>" + links(others) + (web ? '<li><a href="' + esc(web) + '" rel="noopener">사내 웹메일</a></li>' : "") + "</ul></div></div>" +
      '<div class="foot-bottom"><span>COPYRIGHT © <span data-year>' + new Date().getFullYear() + "</span> " + esc(s.get("영문표기")) + ". ALL RIGHTS RESERVED.</span>" +
      (note ? "<span>" + esc(note) + "</span>" : "") + "</div></div></footer>";
  }

  function sub(s, p, content) {
    var group = null;
    s.groups.forEach(function (g) { if (g.items.indexOf(p) >= 0) group = g; });
    var tabs = "";
    if (group && group.items.length > 1) {
      tabs = '<nav class="tabs" aria-label="' + esc(group.name) + ' 하위 메뉴"><div class="wrap"><ul>' +
        group.items.map(function (q) { return '<li><a href="' + s.href(q) + '"' + (q === p ? ' aria-current="page"' : "") + ">" + esc(val(q, "메뉴이름")) + "</a></li>"; }).join("") +
        "</ul></div></nav>";
    }
    var section = val(p, "메뉴분류") || val(p, "메뉴이름");
    var crumb = '<a href="' + s.root + 'index.html">HOME</a><span>' + esc(section) + "</span>" + (plain(val(p, "제목")) !== section ? "<span>" + esc(plain(val(p, "제목"))) + "</span>" : "");
    return '<section class="page-hero"><div class="wrap"><div class="crumb">' + crumb + "</div><h1>" + fmt(val(p, "제목")) + "</h1>" +
      (val(p, "상단설명") ? "<p>" + fmt(val(p, "상단설명")) + "</p>" : "") + "</div></section>" + tabs +
      '<div class="content"><div class="wrap">' + content + "</div></div>";
  }

  function photo(url, label, iconName, teal) {
    var t = teal ? " teal" : "";
    if (url) return '<div class="ph' + t + '"><img src="' + esc(url) + '" alt="' + esc(label) + '" loading="lazy"></div>';
    return '<div class="ph' + t + '"><div>' + icon(iconName).replace('class="ico"', "") + "사진 준비 중</div></div>";
  }

  function chips(list_, cls) {
    return list_.map(function (t) { return '<span class="chip' + (cls ? " " + cls : "") + '">' + esc(t) + "</span>"; }).join("");
  }

  /* ---------------------------------------------------------- 공지 */
  function noticeRows(s) {
    return list(s.D, TABS.notices, true).sort(function (a, b) { return val(b, "날짜").localeCompare(val(a, "날짜")); });
  }
  function isRecent(d) {
    var t = Date.parse(String(d).replace(/\.\s*/g, "-").replace(/-$/, ""));
    return !isNaN(t) && Date.now() - t < 30 * 864e5 && Date.now() - t > -864e5;
  }
  function noticeList(s, limit) {
    var rows = noticeRows(s);
    if (limit) rows = rows.slice(0, limit);
    if (!rows.length) return '<li><div><span class="t">등록된 공지가 없습니다.</span></div></li>';
    var np = s.byType("공지사항");
    return rows.map(function (n) {
      var badge = isRecent(val(n, "날짜")) ? '<span class="badge">NEW</span>' : "";
      var inner = '<span class="t">' + badge + esc(val(n, "제목")) + '</span><time class="d">' + esc(val(n, "날짜")) + "</time>";
      if (limit) return '<li><a href="' + s.href(np) + '">' + inner + "</a></li>";
      var body = val(n, "내용") ? '<p class="b">' + fmt(val(n, "내용")) + "</p>" : "";
      var f = fileUrl(val(n, "첨부 링크"), s.root);
      if (f) body += '<p class="b"><a class="attach" href="' + esc(f) + '" target="_blank" rel="noopener">첨부파일 보기</a></p>';
      return "<li><div>" + inner + body + "</div></li>";
    }).join("");
  }

  /* ---------------------------------------------------------- 페이지 본문 */
  function home(s) {
    var D = s.D;
    var heroes = list(D, TABS.hero, true).map(function (r) { return imgUrl(val(r, "사진 링크"), 2400, s.root); }).filter(Boolean);
    var heroBg = heroes.length ? '<div class="hero-photos" aria-hidden="true">' +
      heroes.map(function (u, i) { return '<div class="hero-photo' + (i === 0 ? " on" : "") + '" style="background-image:url(\'' + esc(u) + "')\"></div>"; }).join("") + "</div>" : "";
    var stats = list(D, TABS.stats).map(function (r) {
      return '<div class="stat"><b>' + esc(val(r, "숫자")) + (val(r, "단위") ? "<small>" + esc(val(r, "단위")) + "</small>" : "") + "</b><span>" + fmt(val(r, "설명")) + "</span></div>";
    }).join("");
    var pillars = list(D, TABS.pillars).map(function (r, i) {
      var p = s.find(val(r, "연결페이지"));
      var tag = p ? "a" : "div";
      return "<" + tag + ' class="pillar reveal"' + (p ? ' href="' + s.href(p) + '"' : "") + '><span class="num">' + esc(val(r, "작은제목") || ("0" + (i + 1))) + "</span>" +
        icon(val(r, "아이콘")) + "<h3>" + fmt(val(r, "제목")) + "</h3><p>" + fmt(val(r, "설명")) + '</p><div class="chips">' + chips(tags(val(r, "태그"))) + "</div></" + tag + ">";
    }).join("");
    var cards = s.business.map(function (p) {
      var b = s.biz(p);
      return '<a class="card reveal" href="' + s.href(p) + '">' + (yes(val(p, "신규")) ? '<span class="tag">NEW</span>' : "") + icon(val(b, "아이콘")) +
        "<h3>" + esc(val(p, "메뉴이름")) + "</h3><p>" + fmt(val(b, "요약")) + '</p><span class="go arrow">자세히 </span></a>';
    }).join("");
    var newBiz = s.business.filter(function (p) { return yes(val(p, "신규")); });
    var panels = newBiz.map(function (p, i) {
      var b = s.biz(p);
      return '<div class="panel ' + (i % 2 ? "p-rnd" : "p-obelux") + ' reveal"><span class="kicker">' + esc(val(p, "메뉴이름").toUpperCase()) + "</span>" +
        "<h3>" + fmt(val(b, "메인_신사업제목") || val(p, "제목")) + "</h3><p>" + fmt(val(b, "요약")) + '</p><div class="chips">' + chips(tags(val(b, "태그"))) + "</div>" +
        '<a class="btn arrow" href="' + s.href(p) + '">' + esc(val(p, "메뉴이름")) + " </a>" + DECOS[i % 2] + "</div>";
    }).join("");
    var groups = [];
    list(D, TABS.partners).forEach(function (r) {
      var g = null;
      groups.forEach(function (x) { if (x.name === val(r, "구분")) g = x; });
      if (!g) { g = { name: val(r, "구분"), items: [] }; groups.push(g); }
      g.items.push(r);
    });
    var partners = groups.map(function (g) {
      return "<div><h3>" + esc(g.name) + "</h3><ul>" + g.items.map(function (r) {
        return "<li>" + esc(val(r, "이름")) + (val(r, "설명") ? "<small>" + esc(val(r, "설명")) + "</small>" : "") + "</li>";
      }).join("") + "</ul></div>";
    }).join("");
    var inq = s.byType("문의"), loc = s.byType("오시는길"), np = s.byType("공지사항");
    var firstBiz = s.business[0] || inq;
    var tel = s.get("대표전화");
    return '<section class="hero' + (heroes.length ? " has-photos" : "") + '">' + heroBg + RADAR +
      '<div class="wrap hero-in"><p class="eyebrow">' + fmt(s.get("메인_작은제목")) + "</p><h1>" + fmt(s.get("메인_큰제목", s.get("회사명_짧게"))) + "</h1>" +
      '<p class="lead">' + fmt(s.get("메인_소개글")) + '</p><div class="hero-cta"><a class="btn arrow" href="' + s.href(firstBiz) + '">사업분야 보기 </a>' +
      '<a class="btn ghost" href="' + s.href(inq) + '">문의하기</a></div></div><span class="scroll-cue" aria-hidden="true"></span></section>' +
      '<section class="section dark"><div class="wrap"><p class="statement reveal">' + fmt(s.get("메인_강조문장")) + '</p><div class="stats reveal">' + stats + "</div></div></section>" +
      '<section class="section blue"><div class="wrap"><div class="sec-head reveal"><div><span class="kicker">THREE PILLARS</span><h2 class="h-xl">' + fmt(s.get("메인_사업축_제목")) +
      "</h2></div><p>" + fmt(s.get("메인_사업축_설명")) + '</p></div><div class="pillars">' + pillars + "</div></div></section>" +
      '<section class="section"><div class="wrap"><div class="sec-head reveal"><div><span class="kicker">BUSINESS</span><h2 class="h-xl">사업분야</h2></div><p>' +
      fmt(s.get("메인_사업분야_설명")) + '</p></div><div class="cards">' + cards + "</div></div></section>" +
      (panels ? '<section class="section soft"><div class="wrap"><div class="sec-head single reveal"><div><span class="kicker">NEW BUSINESS</span><h2 class="h-xl">' +
        fmt(s.get("메인_신사업_제목", "새로운 사업")) + '</h2></div></div><div class="feature">' + panels + "</div></div></section>" : "") +
      '<section class="section"><div class="wrap"><div class="sec-head reveal"><div><span class="kicker">NEWS</span><h2 class="h-xl">소식</h2></div>' +
      '<p style="text-align:right"><a class="more arrow" href="' + s.href(np) + '">공지사항 전체 보기 </a></p></div><ul class="news-list reveal">' + noticeList(s, 4) + "</ul></div></section>" +
      '<section class="section soft"><div class="wrap"><div class="sec-head single reveal"><div><span class="kicker">PARTNERS</span><h2 class="h-xl">' +
      fmt(s.get("메인_협력기관_제목", "함께하는 기관과 기업")) + '</h2></div></div><div class="partner-cols reveal">' + partners + "</div></div></section>" +
      '<section class="section dark closing"><div class="wrap reveal"><h2>' + fmt(s.get("맺음_제목")) + "</h2><p>" + fmt(s.get("맺음_문장")) + '</p><div class="hero-cta">' +
      '<a class="btn" href="' + s.href(inq) + '">사업 문의</a>' + (loc ? '<a class="btn ghost" href="' + s.href(loc) + '">찾아오시는 길</a>' : "") +
      (tel ? '<a class="btn ghost" href="tel:' + esc(tel) + '">' + esc(tel) + "</a>" : "") + "</div></div></section>";
  }

  function pageGreeting(s, p) {
    var rows = list(s.D, TABS.greeting);
    var big = rows.filter(function (r) { return val(r, "구분") === "큰문장"; }).map(function (r) { return '<p class="lead-xl">' + fmt(val(r, "내용")) + "</p>"; }).join("");
    var body = rows.filter(function (r) { return ["큰문장", "서명"].indexOf(val(r, "구분")) < 0; }).map(function (r) { return "<p>" + fmt(val(r, "내용")) + "</p>"; }).join("");
    var sign = rows.filter(function (r) { return val(r, "구분") === "서명"; }).map(function (r) { return '<p class="sign">' + fmt(val(r, "내용")) + "</p>"; }).join("");
    var ov = list(s.D, TABS.overview).map(function (r) { return "<tr><th>" + esc(val(r, "항목")) + "</th><td>" + fmt(val(r, "내용")) + "</td></tr>"; }).join("");
    return sub(s, p, '<div class="two"><div class="prose">' + big + '<div class="prose" style="margin-top:32px">' + body + "</div>" + sign + "</div>" +
      (ov ? '<div><div class="callout"><h3>회사 개요</h3><table class="info">' + ov + "</table></div></div>" : "") + "</div>");
  }

  function pageHistory(s, p) {
    var years = [], map = {};
    list(s.D, TABS.history).forEach(function (r) {
      var y = val(r, "연도");
      if (!(y in map)) { map[y] = []; years.push(y); }
      map[y].push(r);
    });
    function num(y) { var m = String(y).match(/\d{4}/); return m ? +m[0] : 0; }
    years.sort(function (a, b) { return num(b) - num(a); });
    return sub(s, p, '<div class="timeline">' + years.map(function (y, i) {
      return '<div class="tl' + (i === 0 ? " now" : "") + ' reveal"><div class="y">' + esc(y) + "</div><ul>" + map[y].map(function (r) {
        return "<li>" + (yes(val(r, "강조")) ? "<strong>" + fmt(val(r, "내용")) + "</strong>" : fmt(val(r, "내용"))) + "</li>";
      }).join("") + "</ul></div>";
    }).join("") + "</div>");
  }

  function pageCert(s, p) {
    var inq = s.byType("문의");
    return sub(s, p, '<div class="cards c4">' + list(s.D, TABS.certs).map(function (r) {
      var u = imgUrl(val(r, "사진 링크"), 800, s.root);
      var top = u ? '<img class="cert-img" src="' + esc(u) + '" alt="' + esc(val(r, "인증명")) + ' 인증서" loading="lazy">' : ICONS["인증"];
      return '<div class="card reveal">' + top + "<h3>" + fmt(val(r, "인증명")) + "</h3><p>" + fmt(val(r, "설명")) + "</p></div>";
    }).join("") + "</div>" + (inq ? '<p class="note">인증서 사본이 필요하신 경우 <a href="' + s.href(inq) + '" style="color:var(--blue);font-weight:600">문의사항</a>으로 요청해 주세요.</p>' : ""));
  }

  function pageOrg(s, p) {
    var rows = list(s.D, TABS.org);
    var boxes = rows.map(function (r) {
      return '<div class="org-box' + (yes(val(r, "신규")) ? " new" : "") + '"><b>' + fmt(val(r, "부서명")) + "</b><span>" + fmt(val(r, "업무")) + "</span></div>";
    }).join("");
    var linked = rows.filter(function (r) { return s.find(val(r, "연결페이지")); });
    var cards = linked.length ? '<div class="cards c2 block">' + linked.map(function (r) {
      var q = s.find(val(r, "연결페이지")), b = s.biz(q);
      return '<a class="card" href="' + s.href(q) + '">' + icon(val(b, "아이콘")) + "<h3>" + fmt(val(r, "부서명")) + "</h3><p>" + fmt(val(b, "요약") || val(r, "업무")) +
        '</p><span class="go arrow">자세히 </span></a>';
    }).join("") + "</div>" : "";
    return sub(s, p, '<div class="org reveal"><div class="org-top">' + esc(s.get("회사명")) + '</div><div class="org-line"></div><div class="org-row" style="--n:' +
      Math.max(rows.length, 1) + '">' + boxes + "</div></div>" + cards);
  }

  function pageLocation(s, p) {
    var addr = s.get("주소");
    var q = encodeURIComponent(addr.replace(/\s*\(.*?\)/g, ""));
    var tel = s.get("대표전화");
    var rows = "<tr><th>회사명</th><td>" + esc(s.get("회사명")) + "</td></tr><tr><th>주소</th><td>" + esc(addr) + "</td></tr>" +
      (tel ? '<tr><th>대표전화</th><td><a href="tel:' + esc(tel) + '">' + esc(tel) + "</a></td></tr>" : "") +
      (s.get("팩스") ? "<tr><th>FAX</th><td>" + esc(s.get("팩스")) + "</td></tr>" : "");
    return sub(s, p, '<iframe class="map" title="' + esc(s.get("회사명")) + ' 위치 지도" loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="https://www.google.com/maps?q=' +
      q + '&amp;z=16&amp;output=embed"></iframe><div class="two"><table class="info">' + rows + '</table><div class="callout"><h3>지도 앱으로 보기</h3>' +
      '<p>아래 버튼을 누르면 각 지도 서비스에서 위치를 확인할 수 있습니다.</p><div class="hero-cta" style="margin-top:20px">' +
      '<a class="btn line" target="_blank" rel="noopener" href="https://map.naver.com/p/search/' + q + '">네이버 지도</a>' +
      '<a class="btn line" target="_blank" rel="noopener" href="https://map.kakao.com/?q=' + q + '">카카오맵</a></div></div></div>');
  }

  function blocks(s, p) {
    var rows = list(s.D, TABS.blocks).filter(function (b) { var q = s.find(val(b, "페이지")); return q === p; });
    var groups = [];
    rows.forEach(function (b) {
      var k = val(b, "구역제목") + "\u0001" + val(b, "형식");
      var last = groups[groups.length - 1];
      if (last && last.k === k) last.items.push(b); else groups.push({ k: k, title: val(b, "구역제목"), kind: val(b, "형식"), items: [b] });
    });
    return groups.map(function (g) {
      var kicker = val(g.items[0], "구역작은제목");
      var head = (kicker ? '<span class="kicker">' + esc(kicker) + "</span>" : "") + (g.title ? "<h2>" + fmt(g.title) + "</h2>" : "");
      var inner;
      if (g.kind === "표") inner = '<table class="info" style="margin-top:24px">' + g.items.map(function (b) { return "<tr><th>" + fmt(val(b, "항목")) + "</th><td>" + fmt(val(b, "설명")) + "</td></tr>"; }).join("") + "</table>";
      else if (g.kind === "목록") inner = '<ul class="ticks" style="margin-top:20px">' + g.items.map(function (b) { return "<li>" + fmt(val(b, "항목") || val(b, "설명")) + "</li>"; }).join("") + "</ul>";
      else if (g.kind === "단계") inner = '<ol class="steps" style="margin-top:28px;list-style:none;padding:0">' + g.items.map(function (b) { return "<li><b>" + fmt(val(b, "항목")) + "</b><span>" + fmt(val(b, "설명")) + "</span></li>"; }).join("") + "</ol>";
      else if (g.kind === "카드") inner = '<div class="cards" style="margin-top:28px">' + g.items.map(function (b) { return '<div class="card reveal">' + icon(val(b, "아이콘")) + "<h3>" + fmt(val(b, "항목")) + "</h3><p>" + fmt(val(b, "설명")) + "</p></div>"; }).join("") + "</div>";
      else if (g.kind === "태그") inner = '<div class="chips" style="margin-top:20px">' + chips(g.items.map(function (b) { return val(b, "항목"); }), "on-light") + "</div>";
      else if (g.kind === "안내") {
        return g.items.map(function (b) {
          return '<div class="block callout">' + (kicker ? '<span class="kicker">' + esc(kicker) + "</span>" : "") + "<h3>" + fmt(val(b, "항목") || g.title) + "</h3><p>" + fmt(val(b, "설명")) + "</p></div>";
        }).join("");
      } else return "";
      return '<div class="block">' + head + inner + "</div>";
    }).join("");
  }

  function galleryCount(s, p) {
    return list(s.D, TABS.gallery, true).filter(function (g) { return s.find(val(g, "분류")) === p; }).length;
  }

  function pageBusiness(s, p) {
    var b = s.biz(p), inq = s.byType("문의"), btns = "";
    if (val(b, "문의버튼") && inq) btns += '<a class="btn blue" href="' + s.href(inq) + '">' + esc(val(b, "문의버튼")) + "</a>";
    if (val(b, "외부링크주소")) btns += '<a class="btn line arrow" href="' + esc(val(b, "외부링크주소")) + '" target="_blank" rel="noopener">' + esc(val(b, "외부링크이름") || val(b, "외부링크주소")) + " </a>";
    var teal = ["로봇", "모터"].indexOf(val(b, "아이콘")) >= 0;
    var top = '<div class="two"><div class="prose">' + (val(b, "핵심문장") ? '<p class="lead-xl">' + fmt(val(b, "핵심문장")) + "</p>" : "") +
      '<div class="prose" style="margin-top:28px">' + paras(val(b, "본문")) + "</div>" + (btns ? '<div class="hero-cta">' + btns + "</div>" : "") + "</div>" +
      photo(imgUrl(val(b, "사진 링크"), 1600, s.root), val(p, "제목"), val(b, "아이콘"), teal) + "</div>";
    var tail = val(b, "하단안내") ? '<p class="note">' + fmt(val(b, "하단안내")) + "</p>" : "";
    var gal = s.byType("갤러리");
    if (gal && galleryCount(s, p)) tail += '<p><a class="more arrow" href="' + s.href(gal) + "#" + encodeURIComponent(val(p, "메뉴이름")) + '">' + esc(val(p, "메뉴이름")) + " 갤러리 보기 </a></p>";
    return sub(s, p, top + blocks(s, p) + tail);
  }

  function pageGallery(s, p) {
    var items = list(s.D, TABS.gallery, true).sort(function (a, b) { return val(b, "날짜").localeCompare(val(a, "날짜")); });
    var cats = s.business.filter(function (q) { return items.some(function (g) { return s.find(val(g, "분류")) === q; }); });
    var filters = '<div class="filters" role="group" aria-label="분야 선택" data-filters><button type="button" data-cat="" aria-pressed="true">전체</button>' +
      cats.map(function (q) { return '<button type="button" data-cat="' + esc(val(q, "메뉴이름")) + '" aria-pressed="false">' + esc(val(q, "메뉴이름")) + "</button>"; }).join("") + "</div>";
    var grid = items.length ? items.map(function (g) {
      var q = s.find(val(g, "분류")), cat = q ? val(q, "메뉴이름") : val(g, "분류");
      var u = imgUrl(val(g, "사진 링크"), 1200, s.root);
      var b = q ? s.biz(q) : {};
      return '<figure class="g-item" data-cat="' + esc(cat) + '">' + photo(u, val(g, "제목"), val(b, "아이콘") || "레이더", false) +
        "<figcaption><b>" + esc(val(g, "제목")) + "</b><span>" + esc(cat) + (val(g, "설명") ? " · " + esc(val(g, "설명")) : "") + "</span></figcaption></figure>";
    }).join("") : '<p class="note">등록된 사진이 없습니다.</p>';
    return sub(s, p, filters + '<div class="gallery" data-gallery>' + grid + "</div>");
  }

  function pageNotice(s, p) {
    return sub(s, p, '<ul class="news-list">' + noticeList(s, 0) + "</ul>");
  }

  function pageLibrary(s, p) {
    var rows = list(s.D, TABS.library, true).sort(function (a, b) { return val(b, "날짜").localeCompare(val(a, "날짜")); });
    if (!rows.length) return sub(s, p, '<p class="note">등록된 자료가 없습니다.</p>');
    return sub(s, p, '<ul class="news-list library">' + rows.map(function (r) {
      var f = fileUrl(val(r, "파일 링크"), s.root);
      return '<li><div class="lib"><span class="t">' + fmt(val(r, "제목")) + '</span><time class="d">' + esc(val(r, "날짜")) + "</time>" +
        (f ? '<a class="btn line" href="' + esc(f) + '" target="_blank" rel="noopener">내려받기</a>' : "<span></span>") +
        (val(r, "설명") ? '<p class="b">' + fmt(val(r, "설명")) + "</p>" : "") + "</div></li>";
    }).join("") + "</ul>");
  }

  function pageInquiry(s, p) {
    var opts = s.business.map(function (b) { return "<option>" + esc(val(b, "메뉴이름")) + "</option>"; }).join("") + "<option>기타</option>";
    var tel = s.get("대표전화"), mail = s.get("문의메일");
    var rows = (tel ? '<tr><th>대표전화</th><td><a href="tel:' + esc(tel) + '">' + esc(tel) + "</a></td></tr>" : "") +
      (s.get("팩스") ? "<tr><th>FAX</th><td>" + esc(s.get("팩스")) + "</td></tr>" : "") +
      (mail ? '<tr><th>이메일</th><td><a href="mailto:' + esc(mail) + '">' + esc(mail) + "</a></td></tr>" : "") +
      "<tr><th>주소</th><td>" + esc(s.get("주소")) + "</td></tr>";
    return sub(s, p, '<div class="two"><form class="form" data-inquiry data-mail="' + esc(mail) + '">' +
      '<div class="row"><label>회사 / 소속<input name="company" type="text" autocomplete="organization"></label><label>성함<input name="name" type="text" autocomplete="name" required></label></div>' +
      '<div class="row"><label>연락처<input name="phone" type="tel" autocomplete="tel" placeholder="전화번호 또는 이메일" required></label><label>문의 분야<select name="topic">' + opts + "</select></label></div>" +
      '<label>제목<input name="title" type="text" required></label><label>문의 내용<textarea name="message" required></textarea></label>' +
      '<div><button class="btn blue" type="submit">메일로 문의 보내기</button></div>' +
      '<p class="note">버튼을 누르면 사용하시는 메일 프로그램이 열리고, 작성하신 내용이 자동으로 채워집니다. 내용은 이 홈페이지에 저장되지 않습니다.</p></form>' +
      '<div class="callout"><h3>직접 연락하기</h3><table class="info">' + rows + "</table></div></div>");
  }

  var RENDER = {
    "인사말": pageGreeting, "연혁": pageHistory, "기업인증": pageCert, "조직도": pageOrg, "오시는길": pageLocation,
    "사업": pageBusiness, "갤러리": pageGallery, "공지사항": pageNotice, "문의": pageInquiry, "자료실": pageLibrary
  };

  /* ---------------------------------------------------------- 공개 함수 */
  /* code: 'home' 또는 Menu_페이지의 코드 / root: 최상위까지의 상대 경로 ('', '../') */
  function page(D, code, root) {
    var s = new Site(D, root);
    if (code === "home") {
      return { title: s.get("회사명"), desc: plain(s.get("검색설명") || s.get("메인_소개글")),
        header: header(s, null), main: home(s), footer: footer(s) };
    }
    var p = s.find(code);
    if (!p || !RENDER[val(p, "형식")]) return null;
    return { title: plain(val(p, "제목")) + " | " + s.get("회사명"), desc: plain(val(p, "상단설명") || val(s.biz(p), "요약") || val(p, "제목")),
      header: header(s, p), main: RENDER[val(p, "형식")](s, p), footer: footer(s) };
  }
  /* 만들어야 할 페이지 목록 [{code, path}] */
  function pages(D) {
    var s = new Site(D, "");
    return [{ code: "home", path: "index.html" }].concat(s.pages.filter(function (p) { return RENDER[val(p, "형식")]; })
      .map(function (p) { return { code: val(p, "코드"), path: val(p, "파일주소") }; }));
  }
  /* 이 페이지에 필요한 탭 이름 */
  function tabsFor(D, code) {
    var t = COMMON.slice();
    var type = "home";
    if (code !== "home") {
      var p = new Site(D, "").find(code);
      type = p ? val(p, "형식") : "";
    }
    (BY_TYPE[type] || []).forEach(function (x) { if (t.indexOf(x) < 0) t.push(x); });
    return t;
  }
  function valid(tab, rows) {
    if (!rows || !rows.length && rows.length !== 0) return false;
    var need = REQUIRED[tab] || [];
    var heads = rows.headers || (rows[0] ? Object.keys(rows[0]) : []);
    return need.every(function (h) { return heads.indexOf(h) >= 0; });
  }

  var api = { page: page, pages: pages, tabsFor: tabsFor, valid: valid, TABS: TABS, REQUIRED: REQUIRED };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else global.SeinRender = api;
})(this);
