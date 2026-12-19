#!/usr/bin/env node
/* data/snapshot.json(관리 시트 내용)과 assets/js/render.js로 모든 페이지의 HTML 파일을 만듭니다.
 * 이 파일들은 시트를 읽기 전에 처음 보이는 화면이자, 시트를 읽지 못할 때의 예비 화면입니다.
 * tools/build.py 가 자동으로 실행합니다.
 */
"use strict";
const fs = require("fs");
const path = require("path");
const ROOT = path.resolve(__dirname, "..");
const R = require(path.join(ROOT, "assets/js/render.js"));

const snap = JSON.parse(fs.readFileSync(path.join(ROOT, "data/snapshot.json"), "utf8"));
const D = {};
for (const [tab, v] of Object.entries(snap)) {
  const rows = v.rows.slice();
  rows.headers = v.headers;
  D[tab] = rows;
}

/* 시트 구조 확인 */
const errors = [];
for (const [tab, need] of Object.entries(R.REQUIRED)) {
  if (!D[tab]) { errors.push(`'${tab}' 탭이 없습니다. 탭 이름을 바꾸지 마세요.`); continue; }
  const miss = need.filter((h) => !D[tab].headers.includes(h));
  if (miss.length) errors.push(`'${tab}' 탭에 '${miss.join("', '")}' 열이 없습니다. 첫 줄(제목 줄)을 바꾸지 마세요.`);
}
const KINDS = ["인사말", "연혁", "기업인증", "조직도", "오시는길", "사업", "갤러리", "공지사항", "문의", "자료실"];
for (const p of D["Menu_페이지"] || []) {
  const code = (p["코드"] || "").trim(), kind = (p["형식"] || "").trim();
  if (!code && !kind) continue;
  if (!KINDS.includes(kind)) errors.push(`Menu_페이지 '${code}' 줄의 형식 '${kind}'를 알 수 없습니다. (${KINDS.join(", ")})`);
  if (code && !/^[a-z0-9][a-z0-9-]*$/.test(code)) errors.push(`Menu_페이지 코드 '${code}'는 영문 소문자, 숫자, - 만 쓸 수 있습니다.`);
  const f = (p["파일주소"] || "").trim();
  if (f && !/^[a-z0-9-]+(\/[a-z0-9-]+)*\.html$/.test(f)) errors.push(`Menu_페이지 '${code}' 줄의 파일주소 '${f}'가 올바르지 않습니다. 예) business/new.html`);
}
if (errors.length) {
  errors.forEach((e) => console.log("::error::" + e));
  process.exit(1);
}

/* 빌드할 때마다 바뀌는 번호: 디자인·스크립트를 고친 뒤 방문자 브라우저가 예전 파일을 쓰지 않도록 */
const V = Date.now().toString(36);
const esc = (s) => String(s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

for (const { code, path: rel } of R.pages(D)) {
  const depth = rel.split("/").length - 1;
  const root = "../".repeat(depth);
  const out = R.page(D, code, root);
  if (!out) continue;
  const html = `<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>${esc(out.title)}</title>
<meta name="description" content="${esc(out.desc)}">
<meta property="og:title" content="${esc(out.title)}">
<meta property="og:description" content="${esc(out.desc)}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#060a14">
<link rel="icon" href="${root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="preconnect" href="https://docs.google.com" crossorigin>
<link rel="stylesheet" href="${root}assets/css/style.css?v=${V}">
</head>
<body data-root="${root}" data-page="${esc(code)}">
<a class="skip" href="#main">본문 바로가기</a>
${out.header}
<main id="main">
${out.main}
</main>
${out.footer}
<script src="${root}assets/js/config.js?v=${V}"></script>
<script src="${root}assets/js/snapshot.js?v=${V}"></script>
<script src="${root}assets/js/render.js?v=${V}"></script>
<script src="${root}assets/js/main.js?v=${V}"></script>
<script src="${root}assets/js/live.js?v=${V}"></script>
</body>
</html>
`;
  const file = path.join(ROOT, rel);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  fs.writeFileSync(file, html);
  console.log("  " + rel);
}
