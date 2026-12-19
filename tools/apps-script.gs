/**
 * 세인에스앤씨 홈페이지 관리 스크립트 (구글 시트 → 확장 프로그램 → Apps Script 에 붙여 넣는 코드)
 *
 *  - 시트를 고치면 약 1~2분 뒤 GitHub Actions '홈페이지 업데이트'를 실행합니다.
 *  - 내 드라이브 > SEINSNC > 사진 / 자료 폴더의 파일 목록을 숨김 시트 '_파일목록'에 적고,
 *    폴더에 파일이 추가·변경되면 5분 안에 홈페이지에 반영합니다.
 *  - 시트 위쪽 메뉴 '홈페이지'에서 바로 반영하거나 상태를 볼 수 있습니다.
 *
 * GitHub 토큰은 스크립트 속성(GITHUB_TOKEN)에만 저장되고 시트에는 보이지 않습니다.
 */
const REPO = 'rndym/seinsnc';
const WORKFLOW = 'update-site.yml';
const ROOT_FOLDER = 'SEINSNC';
const SUB_FOLDERS = ['사진', '자료'];
const LIST_SHEET = '_파일목록';
const QUIET_SECONDS = 30;     // 마지막 수정 후 이만큼 조용하면 반영
const SCAN_MINUTES = 5;       // 드라이브 폴더 확인 간격

/* ------------------------------------------------------------------ 메뉴 */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('홈페이지')
    .addItem('지금 홈페이지에 반영하기', 'publishNow')
    .addItem('반영 상태 보기', 'showStatus')
    .addSeparator()
    .addItem('처음 설정 (한 번만)', 'setup')
    .addItem('GitHub 토큰 입력', 'askToken')
    .addToUi();
}

/* ------------------------------------------------------------------ 처음 설정 */
function setup() {
  const ui = SpreadsheetApp.getUi();
  const ss = SpreadsheetApp.getActive();
  ensureFolders_();
  ensureSheets_();
  ScriptApp.getProjectTriggers().forEach(function (t) { ScriptApp.deleteTrigger(t); });
  ScriptApp.newTrigger('markEdited').forSpreadsheet(ss).onEdit().create();
  ScriptApp.newTrigger('markEdited').forSpreadsheet(ss).onChange().create();
  ScriptApp.newTrigger('autoPublish').timeBased().everyMinutes(1).create();
  refreshFileList_();
  if (!props_().getProperty('GITHUB_TOKEN')) {
    askToken();
  }
  ui.alert('설정 완료',
    '이제 시트를 고치면 약 1~2분 뒤 홈페이지에 반영됩니다.\n\n' +
    '사진은 내 드라이브 > SEINSNC > 사진, 자료는 SEINSNC > 자료 폴더에 올리고\n' +
    '시트에는 파일 이름만 적으면 됩니다.',
    ui.ButtonSet.OK);
}

function askToken() {
  const ui = SpreadsheetApp.getUi();
  const r = ui.prompt('GitHub 토큰 입력',
    'GitHub에서 만든 토큰(github_pat_ 로 시작)을 붙여 넣으세요.\n토큰은 이 스크립트에만 저장되고 시트에는 보이지 않습니다.',
    ui.ButtonSet.OK_CANCEL);
  if (r.getSelectedButton() !== ui.Button.OK) return;
  const token = r.getResponseText().trim();
  if (!token) return;
  props_().setProperty('GITHUB_TOKEN', token);
  const res = dispatch_();
  ui.alert(res.ok ? '토큰이 저장되었고, 홈페이지 반영을 시작했습니다.' : '토큰은 저장했지만 GitHub 실행에 실패했습니다.\n' + res.msg);
}

/* ------------------------------------------------------------------ 반영 */
function markEdited(e) {
  props_().setProperty('LAST_EDIT', String(Date.now()));
}

function autoPublish() {
  const p = props_();
  const now = Date.now();
  const lastEdit = Number(p.getProperty('LAST_EDIT') || 0);
  const lastPub = Number(p.getProperty('LAST_PUBLISH') || 0);
  let due = lastEdit > lastPub && now - lastEdit > QUIET_SECONDS * 1000;

  const lastScan = Number(p.getProperty('LAST_SCAN') || 0);
  if (!due && now - lastScan > SCAN_MINUTES * 60 * 1000) {
    p.setProperty('LAST_SCAN', String(now));
    if (refreshFileList_()) due = true;   // 드라이브 폴더 파일이 바뀜
  }
  if (due) publish_('자동');
}

function publishNow() {
  const res = publish_('수동');
  SpreadsheetApp.getActive().toast(res.ok ? '반영을 시작했습니다. 1분쯤 뒤 홈페이지를 새로고침해 보세요.' : res.msg, '홈페이지', 8);
}

function publish_(why) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(20000)) return { ok: false, msg: '다른 반영이 진행 중입니다.' };
  try {
    const p = props_();
    const start = Date.now();
    refreshFileList_();
    const res = dispatch_();
    p.setProperty('LAST_PUBLISH', String(start));
    p.setProperty('LAST_RESULT', Utilities.formatDate(new Date(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm:ss') +
      ' (' + why + ') ' + (res.ok ? '성공' : '실패: ' + res.msg));
    return res;
  } finally {
    lock.releaseLock();
  }
}

function dispatch_() {
  const token = props_().getProperty('GITHUB_TOKEN');
  if (!token) return { ok: false, msg: 'GitHub 토큰이 없습니다. 메뉴 홈페이지 → GitHub 토큰 입력을 눌러 주세요.' };
  const r = UrlFetchApp.fetch('https://api.github.com/repos/' + REPO + '/actions/workflows/' + WORKFLOW + '/dispatches', {
    method: 'post',
    contentType: 'application/json',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/vnd.github+json',
      'X-GitHub-Api-Version': '2022-11-28'
    },
    payload: JSON.stringify({ ref: 'main' }),
    muteHttpExceptions: true
  });
  const code = r.getResponseCode();
  if (code === 204) return { ok: true, msg: '' };
  if (code === 401) return { ok: false, msg: '토큰이 올바르지 않거나 만료되었습니다. 새 토큰을 입력해 주세요.' };
  if (code === 403 || code === 404) return { ok: false, msg: '토큰에 rndym/seinsnc 저장소의 Actions 쓰기 권한이 없습니다. (' + code + ')' };
  return { ok: false, msg: 'GitHub 응답 ' + code + ': ' + r.getContentText().slice(0, 200) };
}

function showStatus() {
  const p = props_();
  SpreadsheetApp.getUi().alert('홈페이지 반영 상태',
    '마지막 반영: ' + (p.getProperty('LAST_RESULT') || '아직 없음') + '\n' +
    'GitHub 토큰: ' + (p.getProperty('GITHUB_TOKEN') ? '저장됨' : '없음') + '\n\n' +
    '실행 기록: https://github.com/' + REPO + '/actions',
    SpreadsheetApp.getUi().ButtonSet.OK);
}

/* ------------------------------------------------------------------ 드라이브 */
function rootFolder_() {
  const it = DriveApp.getRootFolder().getFoldersByName(ROOT_FOLDER);
  return it.hasNext() ? it.next() : DriveApp.getRootFolder().createFolder(ROOT_FOLDER);
}

function ensureFolders_() {
  const root = rootFolder_();
  SUB_FOLDERS.forEach(function (name) {
    if (!root.getFoldersByName(name).hasNext()) root.createFolder(name);
  });
}

/** 사진·자료 폴더의 파일 목록을 '_파일목록' 시트에 적고, 목록이 바뀌었으면 true */
function refreshFileList_() {
  const root = rootFolder_();
  const rows = [];
  SUB_FOLDERS.forEach(function (name) {
    const it = root.getFoldersByName(name);
    if (it.hasNext()) walk_(it.next(), name, rows);
  });
  rows.sort(function (a, b) { return (a[1] + '/' + a[0]).localeCompare(b[1] + '/' + b[0]); });

  const ss = SpreadsheetApp.getActive();
  let sh = ss.getSheetByName(LIST_SHEET);
  if (!sh) {
    sh = ss.insertSheet(LIST_SHEET);
    sh.hideSheet();
  }
  const values = [['파일명', '폴더', '파일ID', '종류', '수정일']].concat(rows);
  const sig = Utilities.base64Encode(Utilities.computeDigest(Utilities.DigestAlgorithm.MD5, JSON.stringify(values)));
  const p = props_();
  if (p.getProperty('FILE_SIG') === sig && sh.getLastRow() === values.length) return false;
  sh.clearContents();
  sh.getRange(1, 1, values.length, values[0].length).setValues(values);
  p.setProperty('FILE_SIG', sig);
  return true;
}

function walk_(folder, path, rows) {
  const files = folder.getFiles();
  while (files.hasNext()) {
    const f = files.next();
    if (f.isTrashed()) continue;
    try {
      if (f.getSharingAccess() !== DriveApp.Access.ANYONE_WITH_LINK) {
        f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
      }
    } catch (err) { /* 공유를 바꿀 수 없는 파일은 그대로 둠 */ }
    rows.push([f.getName(), path, f.getId(), f.getMimeType(),
      Utilities.formatDate(f.getLastUpdated(), 'Asia/Seoul', 'yyyy-MM-dd HH:mm')]);
  }
  const subs = folder.getFolders();
  while (subs.hasNext()) {
    const s = subs.next();
    walk_(s, path + '/' + s.getName(), rows);
  }
}

/* ------------------------------------------------------------------ 시트 구조 보완 (처음 설정 때 한 번) */
function ensureSheets_() {
  const ss = SpreadsheetApp.getActive();

  // 자료실 시트
  if (!ss.getSheetByName('자료실')) {
    const lib = ss.insertSheet('자료실', ss.getSheets().length);
    lib.getRange(1, 1, 2, 5).setValues([
      ['날짜', '제목', '설명', '파일', '보이기'],
      ['2026-12-19', '예시) 회사 소개서', '보이기 칸의 X를 지우면 홈페이지에 표시됩니다.', '회사소개서.pdf', 'X']
    ]);
    styleHeader_(lib, 5);
    lib.getRange(2, 1).setNumberFormat('@');
  }

  // 공지사항 첨부 열
  const notice = ss.getSheetByName('공지사항');
  if (notice) {
    const head = notice.getRange(1, 1, 1, notice.getLastColumn()).getValues()[0];
    if (head.indexOf('첨부') < 0) {
      notice.getRange(1, head.length + 1).setValue('첨부');
      styleHeader_(notice, head.length + 1);
    }
  }

  // 메뉴_페이지에 자료실 줄
  const pages = ss.getSheetByName('메뉴_페이지');
  if (pages) {
    const data = pages.getDataRange().getValues();
    const head = data[0];
    const iType = head.indexOf('형식');
    const has = data.some(function (r) { return r[iType] === '자료실'; });
    if (!has) {
      const row = head.map(function (h) {
        return ({ '코드': 'library', '형식': '자료실', '메뉴분류': '게시판', '메뉴이름': '자료실',
          '파일주소': 'board/library.html', '제목': '자료실',
          '상단설명': '회사 소개서, 제품 카탈로그 등 자료를 내려받을 수 있습니다.' })[h] || '';
      });
      pages.appendRow(row);
    }
  }

  // 사용법 안내 추가
  const guide = ss.getSheetByName('사용법');
  if (guide) {
    const text = guide.getRange(1, 1, guide.getLastRow(), 1).getValues().map(function (r) { return r[0]; }).join('\n');
    if (text.indexOf('SEINSNC > 사진') < 0) {
      guide.appendRow(['']);
      guide.appendRow(['■ 사진과 자료 넣기 (구글 드라이브) · 이전 안내보다 이 안내가 우선합니다']);
      guide.getRange(guide.getLastRow(), 1).setFontWeight('bold').setFontColor('#2350DD');
      [
        '1) 사진은 내 드라이브 > SEINSNC > 사진 폴더에, 소개서·카탈로그 같은 자료는 SEINSNC > 자료 폴더에 올립니다.',
        '2) 시트의 사진·자료 칸(사진, 사진파일, 인증서이미지, 첨부, 파일)에 파일 이름을 그대로 적습니다.  예) seodaesan.jpg / 회사소개서.pdf',
        '   구글 드라이브의 \'링크 복사\'로 얻은 주소를 붙여 넣어도 됩니다.',
        '사진은 JPG 또는 PNG로 올려 주세요. 큰 사진은 홈페이지에 올릴 때 자동으로 줄어듭니다.',
        '두 폴더의 파일은 홈페이지에 쓰이도록 \'링크가 있는 모든 사용자 보기\'로 자동 공유됩니다. 공개하면 안 되는 파일은 넣지 마세요.',
        '',
        '■ 반영 시점 · 이전 안내보다 이 안내가 우선합니다',
        '시트를 고치면 약 1~2분 뒤 홈페이지에 반영됩니다. (마지막 수정 후 30초 동안 수정이 없으면 한 번에 반영)',
        'SEINSNC 사진·자료 폴더에 파일을 올리거나 바꾸면 5분 안에 반영됩니다.',
        '바로 반영하려면 위쪽 메뉴 \'홈페이지 → 지금 홈페이지에 반영하기\'를 누르세요.',
        '_파일목록 시트는 자동으로 채워지는 숨김 시트입니다. 고치지 마세요.'
      ].forEach(function (t) { guide.appendRow([t]); });
    }
  }
}

function styleHeader_(sh, col) {
  const r = sh.getRange(1, 1, 1, col);
  r.setBackground('#0B1224').setFontColor('#FFFFFF').setFontWeight('bold').setHorizontalAlignment('center');
  sh.setFrozenRows(1);
}

function props_() {
  return PropertiesService.getScriptProperties();
}
