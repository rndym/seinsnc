#!/usr/bin/env python3
"""세인에스앤씨(주) 홈페이지 생성기.

홈페이지의 모든 내용은 관리용 엑셀(구글 스프레드시트)에서 가져옵니다.

  1) data/sheet-url.txt 에 구글 스프레드시트 주소가 있으면 그 시트를 내려받아 사용합니다.
  2) 주소가 없거나 내려받기에 실패하면 저장소의 data/content.xlsx 를 사용합니다.

저장소 최상위 폴더에서 실행합니다.

    python3 tools/build.py            # 시트 → 홈페이지 전체 생성
    python3 tools/build.py --local    # 구글 시트를 무시하고 data/content.xlsx 만 사용

사진·자료 파일:
  구글 드라이브 내 드라이브 > SEINSNC > 사진 / 자료 폴더에 올린 파일은 시트에 파일 이름만 적으면 됩니다.
  시트에 붙은 Apps Script가 두 폴더의 파일 목록을 숨김 시트 '_파일목록'에 적어 두고,
  이 생성기는 그 목록에서 파일을 찾아 사진은 내려받아 홈페이지에 넣고, 자료는 드라이브 링크로 연결합니다.
  구글 드라이브 링크를 그대로 붙여 넣어도 됩니다.

필요한 패키지: openpyxl, pillow  (pip install openpyxl pillow)
"""
import datetime as dt
import html
import io
import json
import os
import re
import sys
import urllib.parse
import urllib.request
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    sys.exit("openpyxl 이 필요합니다:  pip install openpyxl")

ROOT = Path(__file__).resolve().parent.parent
LOCAL_XLSX = ROOT / "data" / "content.xlsx"
URL_FILE = ROOT / "data" / "sheet-url.txt"
DRIVE_IMG_DIR = "assets/img/drive"
MAX_IMG = 1600   # 사진 긴 변 최대 픽셀


class SheetError(Exception):
    pass


# ================================================================ 엑셀 읽기
def sheet_export_url(text):
    m = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]{20,})", text or "")
    if not m:
        return None
    return "https://docs.google.com/spreadsheets/d/{}/export?format=xlsx".format(m.group(1))


def open_workbook(local_only=False):
    url_text = os.environ.get("SHEET_URL", "").strip()
    if not url_text and URL_FILE.exists():
        url_text = "\n".join(l for l in URL_FILE.read_text(encoding="utf-8").splitlines()
                             if l.strip() and not l.lstrip().startswith("#")).strip()
    url = None if local_only else sheet_export_url(url_text)
    if url:
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "seinsnc-site-builder"})
            data = urllib.request.urlopen(req, timeout=60).read()
            if not data.startswith(b"PK"):
                raise SheetError("엑셀 파일이 아닌 응답을 받았습니다. 시트의 공유 설정이 "
                                 "'링크가 있는 모든 사용자: 뷰어'인지 확인하세요.")
            print("구글 스프레드시트를 읽었습니다.")
            return load_workbook(io.BytesIO(data), data_only=True)
        except Exception as e:  # 네트워크 오류 등
            print("::warning::구글 스프레드시트를 읽지 못해 data/content.xlsx 를 사용합니다. ({})".format(e))
    elif url_text and not local_only:
        print("::warning::data/sheet-url.txt 의 주소가 구글 스프레드시트 주소가 아닙니다. data/content.xlsx 를 사용합니다.")
    if not LOCAL_XLSX.exists():
        raise SheetError("data/content.xlsx 파일이 없습니다.")
    print("data/content.xlsx 를 읽었습니다.")
    return load_workbook(LOCAL_XLSX, data_only=True)


def cell_text(v):
    if v is None:
        return ""
    if isinstance(v, dt.datetime):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, dt.date):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).replace("\r\n", "\n").strip()


def read_rows(wb, name, required=()):
    if name not in wb.sheetnames:
        raise SheetError("'{}' 시트가 없습니다. 시트 이름을 바꾸지 마세요.".format(name))
    ws = wb[name]
    it = ws.iter_rows(values_only=True)
    try:
        head = [cell_text(h) for h in next(it)]
    except StopIteration:
        return []
    for col in required:
        if col not in head:
            raise SheetError("'{}' 시트에 '{}' 열이 없습니다. 첫 줄(제목 줄)을 바꾸지 마세요.".format(name, col))
    out = []
    for raw in it:
        row = {h: cell_text(v) for h, v in zip(head, raw) if h}
        if not any(row.values()):
            continue
        if row.get("보이기", "").upper() == "X":
            continue
        out.append(row)
    return out


def read_optional(wb, name, required=()):
    if name not in wb.sheetnames:
        return []
    return read_rows(wb, name, required)


def yes(v):
    return v.strip().upper() in ("O", "Y", "YES", "○", "●", "V", "✓", "1", "TRUE")


# ================================================================ 글자 처리
def esc(s):
    return html.escape(s or "", quote=True)


def fmt(s):
    """*강조* → 파란 글자, 칸 안 줄바꿈 → <br>"""
    t = esc(s)
    t = re.sub(r"\*([^*\n]+)\*", r"<em>\1</em>", t)
    return t.replace("\n", "<br>")


def plain(s):
    return (s or "").replace("*", "").replace("\n", " ")


def paras(s, cls=""):
    parts = [p.strip() for p in re.split(r"\n\s*\n", s or "") if p.strip()]
    attr = ' class="{}"'.format(cls) if cls else ""
    return "".join("<p{}>{}</p>".format(attr, fmt(p)) for p in parts)


def tags(s):
    return [t.strip() for t in re.split(r"[,，、]", s or "") if t.strip()]


# ================================================================ 아이콘
def _ico(body):
    return ('<svg class="ico" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + "</svg>")


ICONS = {
    "레이더": _ico('<path d="M14 30a20 20 0 0 0 28 18L14 30z"/><path d="M28 39l10-14"/><circle cx="40" cy="22" r="3.5"/><path d="M46 12a14 14 0 0 1 8 8M43 4a22 22 0 0 1 17 17"/><path d="M24 48v8M14 56h22"/>'),
    "공구": _ico('<path d="M40 8a12 12 0 0 0-11 17L9 45a6 6 0 0 0 9 9l20-20A12 12 0 0 0 55 23l-8 8-8-2-2-8 8-8a12 12 0 0 0-5-5z"/>'),
    "계기": _ico('<path d="M32 8v10M32 34V18"/><circle cx="32" cy="40" r="7"/><path d="M12 54h40"/><path d="M14 20l-6-4M50 20l6-4M20 10l-3-6M44 10l3-6"/>'),
    "코드": _ico('<rect x="8" y="10" width="48" height="34" rx="4"/><path d="M24 54h16M32 44v10"/><path d="M26 22l-6 5 6 5M38 22l6 5-6 5"/>'),
    "조명": _ico('<path d="M24 34h16v14H24z"/><path d="M20 48h24v6H20z"/><path d="M24 34a8 8 0 0 1 16 0"/><path d="M32 8v8M12 16l6 6M52 16l-6 6M6 34h8M50 34h8"/>'),
    "로봇": _ico('<rect x="8" y="26" width="48" height="16" rx="5"/><circle cx="20" cy="48" r="6"/><circle cx="44" cy="48" r="6"/><path d="M22 26V16h20v10"/><path d="M28 16v-6M36 16v-6"/><circle cx="16" cy="34" r="1.5"/>'),
    "모터": _ico('<circle cx="30" cy="32" r="18"/><circle cx="30" cy="32" r="6"/><path d="M30 14v6M30 44v6M12 32h6M42 32h6"/><path d="M48 32h10M52 26v12"/>'),
    "드라이브": _ico('<rect x="10" y="12" width="44" height="40" rx="4"/><path d="M18 40c4-16 8-16 12 0s8 16 12 0"/><path d="M18 22h8M34 22h12"/>'),
    "센서": _ico('<circle cx="32" cy="32" r="20"/><circle cx="32" cy="32" r="10"/><path d="M32 12v6M32 46v6M12 32h6M46 32h6M18 18l4 4M42 42l4 4M46 18l-4 4M22 42l-4 4"/>'),
    "방패": _ico('<path d="M32 6l20 8v16c0 13-8 22-20 28C20 52 12 43 12 30V14l20-8z"/><path d="M23 31l7 7 12-14"/>'),
    "인증": _ico('<rect x="12" y="8" width="40" height="34" rx="3"/><path d="M20 18h24M20 26h16"/><circle cx="32" cy="46" r="7"/><path d="M27 51l-3 9 8-4 8 4-3-9"/>'),
}


def icon(name, default="레이더"):
    return ICONS.get((name or "").strip(), ICONS[default])


CARET = '<svg class="caret" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 3l4 4 4-4"/></svg>'
MARK = '<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="16" cy="16" r="13" stroke="#2350dd" stroke-width="2"/><circle cx="16" cy="16" r="7" stroke="#2350dd" stroke-width="2" opacity=".5"/><path d="M16 16L27 8" stroke="#e5352b" stroke-width="2.6" stroke-linecap="round"/><circle cx="16" cy="16" r="2.6" fill="#2350dd"/></svg>'

RADAR_SVG = """<svg class="radar" viewBox="0 0 800 800" fill="none" aria-hidden="true">
<defs>
<radialGradient id="rg" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#2350dd" stop-opacity=".35"/><stop offset="1" stop-color="#2350dd" stop-opacity="0"/></radialGradient>
<linearGradient id="sw" x1="400" y1="400" x2="400" y2="40" gradientUnits="userSpaceOnUse"><stop offset="0" stop-color="#6fd3ff" stop-opacity=".55"/><stop offset="1" stop-color="#6fd3ff" stop-opacity="0"/></linearGradient>
</defs>
<circle cx="400" cy="400" r="380" fill="url(#rg)"/>
<g stroke="#8fb4ff" stroke-opacity=".28">
<circle cx="400" cy="400" r="360"/><circle cx="400" cy="400" r="270" stroke-dasharray="3 9"/><circle cx="400" cy="400" r="180"/><circle cx="400" cy="400" r="90" stroke-dasharray="3 9"/>
<path d="M40 400h720M400 40v720M145 145l510 510M655 145L145 655" stroke-opacity=".14"/>
</g>
<g class="sweep"><path d="M400 400L400 40A360 360 0 0 1 654 146Z" fill="url(#sw)" opacity=".55"/><path d="M400 400L654 146" stroke="#6fd3ff" stroke-width="2"/></g>
<g fill="#6fd3ff">
<circle class="blip" cx="560" cy="250" r="6"/><circle class="blip b2" cx="610" cy="520" r="5"/><circle class="blip b3" cx="250" cy="560" r="6"/><circle class="blip b4" cx="300" cy="230" r="4"/>
</g>
<circle cx="400" cy="400" r="6" fill="#fff"/>
</svg>"""

DECOS = [
    '<svg class="deco" viewBox="0 0 300 300" fill="none" aria-hidden="true"><path d="M150 290V120" stroke="#8fb4ff" stroke-width="6"/><path d="M120 290l30-150 30 150M128 240h44M134 200h32" stroke="#8fb4ff" stroke-width="3"/><circle class="beacon" cx="150" cy="104" r="14" fill="#ff5a4d"/><circle class="beacon" cx="150" cy="104" r="46" stroke="#ff5a4d" stroke-width="2"/><circle class="beacon" cx="150" cy="104" r="80" stroke="#ff5a4d" stroke-width="1.5" opacity=".5"/></svg>',
    '<svg class="deco" viewBox="0 0 300 300" fill="none" stroke="#7fe3d6" aria-hidden="true"><circle cx="150" cy="150" r="110" stroke-width="3"/><circle cx="150" cy="150" r="70" stroke-width="3" stroke-dasharray="14 10"/><circle cx="150" cy="150" r="26" stroke-width="6"/><path d="M150 40v40M150 220v40M40 150h40M220 150h40M72 72l28 28M200 200l28 28M228 72l-28 28M100 200l-28 28" stroke-width="3"/></svg>',
]


# ================================================================ 구글 드라이브 파일
DRIVE_ID = re.compile(r"(?:/d/|[?&]id=|/folders/)([A-Za-z0-9_-]{20,})")


def _http_get(url, timeout=60):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 seinsnc-site-builder"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read(), r.headers.get("Content-Type", "")


def download_drive_image(fid, name):
    """공개된 드라이브 사진을 내려받아 줄인 뒤 assets/img/drive 에 저장. 실패하면 None"""
    data = None
    for url in ("https://drive.usercontent.google.com/download?id={}&export=download".format(fid),
                "https://drive.google.com/uc?export=download&id={}".format(fid)):
        try:
            body, ctype = _http_get(url)
            if body[:20].lstrip().lower().startswith((b"<!doctype", b"<html")):
                continue
            data = body
            break
        except Exception:
            continue
    if data is None:
        print("::warning::드라이브 사진 '{}'를 내려받지 못했습니다. 파일이 SEINSNC/사진 폴더에 있고 "
              "'링크가 있는 모든 사용자'로 공유되어 있는지 확인하세요.".format(name))
        return None
    out_dir = ROOT / DRIVE_IMG_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    try:
        from PIL import Image, ImageOps
        im = Image.open(io.BytesIO(data))
        im = ImageOps.exif_transpose(im)
        im.thumbnail((MAX_IMG, MAX_IMG))
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            rel = "{}/{}.png".format(DRIVE_IMG_DIR, fid)
            im.save(ROOT / rel, "PNG", optimize=False)
        else:
            rel = "{}/{}.jpg".format(DRIVE_IMG_DIR, fid)
            im.convert("RGB").save(ROOT / rel, "JPEG", quality=84, progressive=True)
        return rel
    except ImportError:
        ext = (Path(name).suffix or ".jpg").lower()
        rel = "{}/{}{}".format(DRIVE_IMG_DIR, fid, ext)
        (ROOT / rel).write_bytes(data)
        return rel
    except Exception as e:
        print("::warning::'{}'는 사진 파일로 열 수 없습니다. JPG나 PNG로 올려 주세요. ({})".format(name, e))
        return None


# ================================================================ 사이트 데이터
class Site:
    def __init__(self, wb):
        self.info = {r["항목"]: r.get("내용", "") for r in read_rows(wb, "기본정보", ["항목", "내용"]) if r.get("항목")}
        self.stats = read_rows(wb, "메인_숫자", ["숫자", "설명"])
        self.pillars = read_rows(wb, "메인_사업축", ["제목", "설명"])
        self.pages = [p for p in read_rows(wb, "메뉴_페이지", ["코드", "형식", "메뉴분류", "메뉴이름", "제목"]) if p.get("코드")]
        self.blocks = read_rows(wb, "페이지_구성", ["페이지코드", "구역제목", "형식", "항목", "설명"])
        self.greeting = read_rows(wb, "인사말", ["종류", "내용"])
        self.overview = read_rows(wb, "회사개요", ["항목", "내용"])
        self.history = read_rows(wb, "연혁", ["연도", "내용"])
        self.certs = read_rows(wb, "기업인증", ["인증명", "설명"])
        self.org = read_rows(wb, "조직도", ["부서명", "업무"])
        self.partners = read_rows(wb, "협력기관", ["구분", "이름"])
        self.notices = read_rows(wb, "공지사항", ["날짜", "제목"])
        self.gallery = read_rows(wb, "갤러리", ["분류", "제목"])
        self.library = read_optional(wb, "자료실", ["제목"])
        self.files = {}
        for f in read_optional(wb, "_파일목록", ["파일명", "파일ID"]):
            for key in (f["파일명"], (f.get("폴더", "") + "/" + f["파일명"]).strip("/")):
                self.files.setdefault(key.lower(), f)
        self._img_cache = {}

        seen = set()
        for p in self.pages:
            code = p["코드"]
            if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", code):
                raise SheetError("메뉴_페이지 시트의 코드 '{}'는 영문 소문자, 숫자, - 만 쓸 수 있습니다.".format(code))
            if code in seen:
                raise SheetError("메뉴_페이지 시트에 코드 '{}'가 두 번 있습니다.".format(code))
            seen.add(code)
            if not p.get("파일주소"):
                p["파일주소"] = "business/{}.html".format(code)
            if not re.fullmatch(r"[a-z0-9-]+(/[a-z0-9-]+)*\.html", p["파일주소"]):
                raise SheetError("'{}' 페이지의 파일주소 '{}'가 올바르지 않습니다. 예) business/new.html".format(code, p["파일주소"]))
        self.by_code = {p["코드"]: p for p in self.pages}
        self.by_type = {}
        for p in self.pages:
            self.by_type.setdefault(p["형식"], []).append(p)
        self.business = self.by_type.get("사업", [])
        for need in ("인사말", "공지사항", "문의"):
            if need not in self.by_type:
                print("::warning::메뉴_페이지 시트에 형식 '{}' 페이지가 없습니다.".format(need))

        # 상단 메뉴: 메뉴분류 순서대로 묶기
        self.groups = []
        idx = {}
        for p in self.pages:
            g = p["메뉴분류"] or p["메뉴이름"]
            if g not in idx:
                idx[g] = len(self.groups)
                self.groups.append((g, []))
            self.groups[idx[g]][1].append(p)

    def get(self, key, default=""):
        return self.info.get(key, default) or default

    def href(self, code):
        p = self.by_code.get(code)
        return p["파일주소"] if p else None

    def drive_file(self, value):
        """시트 칸의 값(파일 이름 또는 드라이브 링크) → (파일ID, 이름)"""
        v = (value or "").strip()
        if not v:
            return None, ""
        m = DRIVE_ID.search(v) if v.startswith("http") else None
        if m:
            return m.group(1), v
        f = self.files.get(v.lower()) or self.files.get(v.lower().lstrip("/"))
        if f:
            return f["파일ID"], f["파일명"]
        return None, v

    def image(self, value):
        """사진 칸 → 홈페이지에서 쓸 주소 (http 로 시작하면 그대로, 아니면 저장소 기준 경로). 없으면 ''"""
        v = (value or "").strip()
        if not v:
            return ""
        if v in self._img_cache:
            return self._img_cache[v]
        fid, name = self.drive_file(v)
        if fid:
            res = download_drive_image(fid, name) or ""
        elif v.startswith("http"):
            res = v
        elif (ROOT / v).exists():
            res = v
        else:
            print("::warning::사진 '{}'를 찾을 수 없습니다. SEINSNC/사진 폴더의 파일 이름과 똑같이 적었는지 확인하세요.".format(v))
            res = ""
        self._img_cache[v] = res
        return res

    def file_link(self, value):
        """자료 칸 → 내려받기 주소 (드라이브 파일이면 드라이브 보기 링크)"""
        v = (value or "").strip()
        if not v:
            return ""
        fid, _ = self.drive_file(v)
        if fid:
            return "https://drive.google.com/file/d/{}/view".format(fid)
        if v.startswith("http"):
            return v
        if (ROOT / v).exists():
            return "{r}" + v
        print("::warning::자료 '{}'를 찾을 수 없습니다. SEINSNC/자료 폴더의 파일 이름과 똑같이 적었는지 확인하세요.".format(v))
        return ""

    def gallery_count(self, code):
        return sum(1 for g in self.gallery if g["분류"] == code)


# ================================================================ 공통 틀
def menu_html(s, root, current):
    lis = []
    for gname, items in s.groups:
        first = items[0]
        single = len(items) == 1
        new = any(yes(p.get("신규", "")) for p in items) and single
        cls = ' class="new"' if new else ""
        subs = []
        if single and first["형식"] == "갤러리":
            subs = [(c["메뉴이름"], first["파일주소"] + "#" + c["코드"], False) for c in s.business]
        elif not single:
            subs = [(p["메뉴이름"], p["파일주소"], p["파일주소"] == current) for p in items]
        label = esc(first["메뉴이름"] if single else gname)
        if subs:
            sub = "".join('<li><a href="{r}{h}"{c}>{l}</a></li>'.format(
                r=root, h=esc(h), l=esc(l), c=' aria-current="page"' if cur else "") for l, h, cur in subs)
            lis.append('<li><a href="{r}{h}"{c} aria-haspopup="true">{l}{caret}</a><ul class="sub">{s}</ul></li>'.format(
                r=root, h=esc(first["파일주소"]), c=cls, l=label, caret=CARET, s=sub))
        else:
            cur = ' aria-current="page"' if first["파일주소"] == current else ""
            lis.append('<li><a href="{r}{h}"{c}{cur}>{l}</a></li>'.format(r=root, h=esc(first["파일주소"]), c=cls, cur=cur, l=label))
    return "".join(lis)


def header(s, root, current):
    return """<a class="skip" href="#main">본문 바로가기</a>
<header class="site-header">
  <div class="wrap header-in">
    <a class="brand" href="{r}index.html" aria-label="{co} 홈">
      <span class="brand-mark">{mark}</span>
      <span class="brand-name">{short}<span class="brand-sub">{en}</span></span>
    </a>
    <button class="nav-toggle" type="button" aria-label="메뉴 열기" aria-expanded="false"><span></span><span></span><span></span></button>
    <nav class="gnb" aria-label="주 메뉴"><ul>{lis}</ul></nav>
  </div>
</header>""".format(r=root, co=esc(s.get("회사명")), mark=MARK, short=esc(s.get("회사명_짧게", s.get("회사명"))),
                     en=esc(s.get("영문표기")), lis=menu_html(s, root, current))


def footer(s, root):
    def links(items):
        return "".join('<li><a href="{r}{h}">{l}</a></li>'.format(r=root, h=esc(p["파일주소"]), l=esc(p["메뉴이름"])) for p in items)

    first_group = s.groups[0][1] if s.groups else []
    company = [p for p in first_group if p["형식"] != "사업"]
    others = [p for p in s.pages if p["형식"] in ("갤러리", "공지사항", "문의", "자료실")]
    webmail = s.get("웹메일주소")
    extra = '<li><a href="{}" rel="noopener">사내 웹메일</a></li>'.format(esc(webmail)) if webmail else ""
    note = s.get("바닥글_안내")
    lines = [esc(s.get("주소"))]
    tel_fax = " · ".join(x for x in ["TEL " + s.get("대표전화") if s.get("대표전화") else "", "FAX " + s.get("팩스") if s.get("팩스") else ""] if x)
    if tel_fax:
        lines.append(esc(tel_fax))
    if s.get("사업자등록번호"):
        lines.append("사업자등록번호 " + esc(s.get("사업자등록번호")))
    return """<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <p class="foot-brand">{co}</p>
        {lines}
      </div>
      <div><h4>회사</h4><ul>{c1}</ul></div>
      <div><h4>사업</h4><ul>{c2}</ul></div>
      <div><h4>고객지원</h4><ul>{c3}{extra}</ul></div>
    </div>
    <div class="foot-bottom">
      <span>COPYRIGHT © <span data-year>{year}</span> {en}. ALL RIGHTS RESERVED.</span>
      {note}
    </div>
  </div>
</footer>""".format(co=esc(s.get("회사명")), lines="".join("<p>{}</p>".format(l) for l in lines if l),
                     c1=links(company), c2=links(s.business), c3=links(others), extra=extra,
                     year=dt.date.today().year, en=esc(s.get("영문표기")),
                     note="<span>{}</span>".format(esc(note)) if note else "")


def write_page(s, path, title, desc, body):
    depth = path.count("/")
    root = "../" * depth
    co = s.get("회사명")
    full_title = co if path == "index.html" else "{} | {}".format(title, co)
    doc = """<!DOCTYPE html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:type" content="website">
<meta name="theme-color" content="#060a14">
<link rel="icon" href="{r}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://cdn.jsdelivr.net" crossorigin>
<link rel="stylesheet" href="{r}assets/css/style.css">
</head>
<body data-root="{r}">
{header}
<main id="main">
{body}
</main>
{footer}
<script src="{r}assets/js/data.js"></script>
<script src="{r}assets/js/main.js"></script>
</body>
</html>
""".format(title=esc(full_title), desc=esc(plain(desc)), r=root, header=header(s, root, path),
           body=body.replace("{r}", root), footer=footer(s, root))
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(doc, encoding="utf-8")
    print("  " + path)


def sub_page(s, p, content):
    group = next((items for g, items in s.groups if p in items), [p])
    tabs = ""
    if len(group) > 1:
        tabs = '<nav class="tabs" aria-label="{g} 하위 메뉴"><div class="wrap"><ul>{li}</ul></div></nav>'.format(
            g=esc(p["메뉴분류"]), li="".join('<li><a href="{{r}}{h}"{c}>{l}</a></li>'.format(
                h=esc(q["파일주소"]), l=esc(q["메뉴이름"]), c=' aria-current="page"' if q is p else "") for q in group))
    section = p["메뉴분류"] or p["메뉴이름"]
    crumb = '<a href="{r}index.html">HOME</a><span>' + esc(section) + "</span>"
    if p["제목"] != section:
        crumb += "<span>" + esc(p["제목"]) + "</span>"
    return """<section class="page-hero"><div class="wrap">
  <div class="crumb">{crumb}</div>
  <h1>{title}</h1>
  {lead}
</div></section>
{tabs}
<div class="content"><div class="wrap">
{content}
</div></div>""".format(crumb=crumb, title=fmt(p["제목"]), lead="<p>{}</p>".format(fmt(p.get("상단설명", ""))) if p.get("상단설명") else "",
                        tabs=tabs, content=content)


def src(path):
    return esc(path) if path.startswith("http") else "{r}" + esc(path)


def photo(path, label, ico, teal=False):
    t = " teal" if teal else ""
    if path:
        return '<div class="ph{t}"><img src="{p}" alt="{a}" loading="lazy"></div>'.format(t=t, p=src(path), a=esc(label))
    return '<div class="ph{t}"><div>{i}사진 준비 중</div></div>'.format(t=t, i=ico.replace('class="ico"', ""))


# ================================================================ 페이지별 본문
def home(s):
    stats = "".join('<div class="stat"><b>{n}{u}</b><span>{d}</span></div>'.format(
        n=esc(r["숫자"]), u="<small>{}</small>".format(esc(r.get("단위", ""))) if r.get("단위") else "", d=fmt(r["설명"]))
        for r in s.stats)
    pillars = ""
    for i, r in enumerate(s.pillars, 1):
        href = s.href(r.get("연결페이지", ""))
        tag = "a" if href else "div"
        pillars += '<{t} class="pillar reveal"{h}><span class="num">{k}</span>{i}<h3>{title}</h3><p>{d}</p><div class="chips">{c}</div></{t}>'.format(
            t=tag, h=' href="{{r}}{}"'.format(esc(href)) if href else "", k=esc(r.get("작은제목") or "{:02d}".format(i)),
            i=icon(r.get("아이콘")), title=fmt(r["제목"]), d=fmt(r["설명"]),
            c="".join('<span class="chip">{}</span>'.format(esc(t)) for t in tags(r.get("태그"))))
    cards = "".join(
        '<a class="card reveal" href="{{r}}{h}">{tag}{i}<h3>{t}</h3><p>{d}</p><span class="go arrow">자세히 </span></a>'.format(
            h=esc(p["파일주소"]), tag='<span class="tag">NEW</span>' if yes(p.get("신규", "")) else "", i=icon(p.get("아이콘")),
            t=esc(p["메뉴이름"]), d=fmt(p.get("요약", ""))) for p in s.business)
    new_biz = [p for p in s.business if yes(p.get("신규", ""))]
    panels = ""
    for i, p in enumerate(new_biz):
        panels += """<div class="panel {cls} reveal">
        <span class="kicker">{k}</span>
        <h3>{t}</h3>
        <p>{d}</p>
        <div class="chips">{c}</div>
        <a class="btn arrow" href="{{r}}{h}">{b} </a>
        {deco}
      </div>""".format(cls="p-rnd" if i % 2 else "p-obelux", k=esc(p["메뉴이름"].upper()),
                       t=fmt(p.get("메인_신사업제목") or p["제목"]), d=fmt(p.get("요약", "")),
                       c="".join('<span class="chip">{}</span>'.format(esc(t)) for t in tags(p.get("태그"))),
                       h=esc(p["파일주소"]), b=esc(p["메뉴이름"]), deco=DECOS[i % 2])
    new_section = ""
    if panels:
        new_section = """<section class="section soft">
  <div class="wrap">
    <div class="sec-head single reveal"><div><span class="kicker">NEW BUSINESS</span><h2 class="h-xl">{t}</h2></div></div>
    <div class="feature">{p}</div>
  </div>
</section>""".format(t=fmt(s.get("메인_신사업_제목", "새로운 사업")), p=panels)

    groups = []
    for r in s.partners:
        if not groups or groups[-1][0] != r["구분"]:
            found = next((g for g in groups if g[0] == r["구분"]), None)
            if found:
                found[1].append(r)
                continue
            groups.append((r["구분"], []))
        groups[-1][1].append(r)
    partners = "".join('<div><h3>{g}</h3><ul>{li}</ul></div>'.format(g=esc(g), li="".join(
        "<li>{}{}</li>".format(esc(r["이름"]), "<small>{}</small>".format(esc(r["설명"])) if r.get("설명") else "") for r in items))
        for g, items in groups)

    notice_page = s.by_type.get("공지사항", [{}])[0].get("파일주소", "board/notice.html")
    inquiry_page = s.by_type.get("문의", [{}])[0].get("파일주소", "board/inquiry.html")
    location_page = s.by_type.get("오시는길", [{}])[0].get("파일주소", "")
    first_biz = s.business[0]["파일주소"] if s.business else inquiry_page
    tel = s.get("대표전화")

    return """
<section class="hero">
  {radar}
  <div class="wrap hero-in">
    <p class="eyebrow">{eyebrow}</p>
    <h1>{h1}</h1>
    <p class="lead">{lead}</p>
    <div class="hero-cta">
      <a class="btn arrow" href="{{r}}{biz}">사업분야 보기 </a>
      <a class="btn ghost" href="{{r}}{inq}">문의하기</a>
    </div>
  </div>
  <span class="scroll-cue" aria-hidden="true"></span>
</section>

<section class="section dark">
  <div class="wrap">
    <p class="statement reveal">{statement}</p>
    <div class="stats reveal">{stats}</div>
  </div>
</section>

<section class="section blue">
  <div class="wrap">
    <div class="sec-head reveal">
      <div><span class="kicker">THREE PILLARS</span><h2 class="h-xl">{pt}</h2></div>
      <p>{pd}</p>
    </div>
    <div class="pillars">{pillars}</div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div><span class="kicker">BUSINESS</span><h2 class="h-xl">사업분야</h2></div>
      <p>{bd}</p>
    </div>
    <div class="cards">{cards}</div>
  </div>
</section>

{new_section}

<section class="section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div><span class="kicker">NEWS</span><h2 class="h-xl">소식</h2></div>
      <p style="text-align:right"><a class="more arrow" href="{{r}}{notice}">공지사항 전체 보기 </a></p>
    </div>
    <ul class="news-list reveal" data-notices="4"></ul>
  </div>
</section>

<section class="section soft">
  <div class="wrap">
    <div class="sec-head single reveal"><div><span class="kicker">PARTNERS</span><h2 class="h-xl">{prt}</h2></div></div>
    <div class="partner-cols reveal">{partners}</div>
  </div>
</section>

<section class="section dark closing">
  <div class="wrap reveal">
    <h2>{ct}</h2>
    <p>{cd}</p>
    <div class="hero-cta">
      <a class="btn" href="{{r}}{inq}">사업 문의</a>
      {loc}
      {tel}
    </div>
  </div>
</section>
""".format(radar=RADAR_SVG, eyebrow=fmt(s.get("메인_작은제목")), h1=fmt(s.get("메인_큰제목", s.get("회사명_짧게"))),
           lead=fmt(s.get("메인_소개글")), biz=esc(first_biz), inq=esc(inquiry_page),
           statement=fmt(s.get("메인_강조문장")), stats=stats, pt=fmt(s.get("메인_사업축_제목")), pd=fmt(s.get("메인_사업축_설명")),
           pillars=pillars, bd=fmt(s.get("메인_사업분야_설명")), cards=cards, new_section=new_section,
           notice=esc(notice_page), prt=fmt(s.get("메인_협력기관_제목", "함께하는 기관과 기업")), partners=partners,
           ct=fmt(s.get("맺음_제목")), cd=fmt(s.get("맺음_문장")),
           loc='<a class="btn ghost" href="{{r}}{}">찾아오시는 길</a>'.format(esc(location_page)) if location_page else "",
           tel='<a class="btn ghost" href="tel:{0}">{0}</a>'.format(esc(tel)) if tel else "")


def page_greeting(s, p):
    big = "".join('<p class="lead-xl">{}</p>'.format(fmt(r["내용"])) for r in s.greeting if r["종류"] == "큰문장")
    body = "".join("<p>{}</p>".format(fmt(r["내용"])) for r in s.greeting if r["종류"] not in ("큰문장", "서명"))
    sign = "".join('<p class="sign">{}</p>'.format(fmt(r["내용"])) for r in s.greeting if r["종류"] == "서명")
    rows = "".join("<tr><th>{}</th><td>{}</td></tr>".format(esc(r["항목"]), fmt(r["내용"])) for r in s.overview)
    side = '<div><div class="callout"><h3>회사 개요</h3><table class="info">{}</table></div></div>'.format(rows) if rows else ""
    return sub_page(s, p, '<div class="two"><div class="prose">{big}<div class="prose" style="margin-top:32px">{body}</div>{sign}</div>{side}</div>'.format(
        big=big, body=body, sign=sign, side=side))


def page_history(s, p):
    years = {}
    for r in s.history:
        years.setdefault(r["연도"], []).append(r)

    def key(y):
        m = re.search(r"\d{4}", y)
        return int(m.group()) if m else 0
    out = ""
    for i, y in enumerate(sorted(years, key=key, reverse=True)):
        li = "".join("<li>{}</li>".format("<strong>{}</strong>".format(fmt(r["내용"])) if yes(r.get("강조", "")) else fmt(r["내용"]))
                     for r in years[y])
        out += '<div class="tl{n} reveal"><div class="y">{y}</div><ul>{li}</ul></div>'.format(n=" now" if i == 0 else "", y=esc(y), li=li)
    return sub_page(s, p, '<div class="timeline">{}</div>'.format(out))


def page_cert(s, p):
    cards = ""
    for r in s.certs:
        img = s.image(r.get("인증서이미지"))
        top = ('<img src="{}" alt="{} 인증서" loading="lazy" style="border-radius:10px;margin-bottom:20px;border:1px solid var(--line)">'
               .format(src(img), esc(r["인증명"])) if img else ICONS["인증"])
        cards += '<div class="card reveal">{}<h3>{}</h3><p>{}</p></div>'.format(top, fmt(r["인증명"]), fmt(r["설명"]))
    inq = s.by_type.get("문의", [{}])[0].get("파일주소")
    note = ('<p class="note">인증서 사본이 필요하신 경우 <a href="{{r}}{}" style="color:var(--blue);font-weight:600">문의사항</a>으로 요청해 주세요.</p>'
            .format(esc(inq)) if inq else "")
    return sub_page(s, p, '<div class="cards c4">{}</div>{}'.format(cards, note))


def page_org(s, p):
    boxes = "".join('<div class="org-box{n}"><b>{d}</b><span>{w}</span></div>'.format(
        n=" new" if yes(r.get("신규", "")) else "", d=fmt(r["부서명"]), w=fmt(r["업무"])) for r in s.org)
    linked = [r for r in s.org if s.href(r.get("연결페이지", ""))]
    cards = ""
    if linked:
        cards = '<div class="cards c2 block">{}</div>'.format("".join(
            '<a class="card" href="{{r}}{h}">{i}<h3>{t}</h3><p>{d}</p><span class="go arrow">자세히 </span></a>'.format(
                h=esc(s.href(r["연결페이지"])), i=icon(s.by_code[r["연결페이지"]].get("아이콘")), t=fmt(r["부서명"]),
                d=fmt(s.by_code[r["연결페이지"]].get("요약") or r["업무"])) for r in linked))
    return sub_page(s, p, """<div class="org reveal">
  <div class="org-top">{co}</div>
  <div class="org-line"></div>
  <div class="org-row" style="--n:{n}">{boxes}</div>
</div>{cards}""".format(co=esc(s.get("회사명")), n=max(len(s.org), 1), boxes=boxes, cards=cards))


def page_location(s, p):
    addr = s.get("주소")
    q = urllib.parse.quote(re.sub(r"\s*\(.*?\)", "", addr))
    tel = s.get("대표전화")
    rows = "<tr><th>회사명</th><td>{}</td></tr><tr><th>주소</th><td>{}</td></tr>".format(esc(s.get("회사명")), esc(addr))
    if tel:
        rows += '<tr><th>대표전화</th><td><a href="tel:{0}">{0}</a></td></tr>'.format(esc(tel))
    if s.get("팩스"):
        rows += "<tr><th>FAX</th><td>{}</td></tr>".format(esc(s.get("팩스")))
    return sub_page(s, p, """<iframe class="map" title="{co} 위치 지도" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
  src="https://www.google.com/maps?q={q}&amp;z=16&amp;output=embed"></iframe>
<div class="two">
  <table class="info">{rows}</table>
  <div class="callout">
    <h3>지도 앱으로 보기</h3>
    <p>아래 버튼을 누르면 각 지도 서비스에서 위치를 확인할 수 있습니다.</p>
    <div class="hero-cta" style="margin-top:20px">
      <a class="btn line" target="_blank" rel="noopener" href="https://map.naver.com/p/search/{q}">네이버 지도</a>
      <a class="btn line" target="_blank" rel="noopener" href="https://map.kakao.com/?q={q}">카카오맵</a>
    </div>
  </div>
</div>""".format(co=esc(s.get("회사명")), q=q, rows=rows))


def render_blocks(s, code):
    rows = [b for b in s.blocks if b["페이지코드"] == code]
    groups = []
    for b in rows:
        k = (b.get("구역제목", ""), b["형식"])
        if groups and groups[-1][0] == k:
            groups[-1][1].append(b)
        else:
            groups.append((k, [b]))
    out = ""
    for (title, kind), items in groups:
        kicker = items[0].get("구역작은제목", "")
        head = ('<span class="kicker">{}</span>'.format(esc(kicker)) if kicker else "") + ("<h2>{}</h2>".format(fmt(title)) if title else "")
        if kind == "표":
            inner = '<table class="info" style="margin-top:24px">{}</table>'.format("".join(
                "<tr><th>{}</th><td>{}</td></tr>".format(fmt(b["항목"]), fmt(b["설명"])) for b in items))
        elif kind == "목록":
            inner = '<ul class="ticks" style="margin-top:20px">{}</ul>'.format("".join(
                "<li>{}</li>".format(fmt(b["항목"] or b["설명"])) for b in items))
        elif kind == "단계":
            inner = '<ol class="steps" style="margin-top:28px;list-style:none;padding:0">{}</ol>'.format("".join(
                "<li><b>{}</b><span>{}</span></li>".format(fmt(b["항목"]), fmt(b["설명"])) for b in items))
        elif kind == "카드":
            inner = '<div class="cards" style="margin-top:28px">{}</div>'.format("".join(
                '<div class="card reveal">{}<h3>{}</h3><p>{}</p></div>'.format(icon(b.get("아이콘")), fmt(b["항목"]), fmt(b["설명"]))
                for b in items))
        elif kind == "태그":
            inner = '<div class="chips" style="margin-top:20px">{}</div>'.format("".join(
                '<span class="chip on-light">{}</span>'.format(esc(b["항목"])) for b in items))
        elif kind == "안내":
            out += "".join('<div class="block callout">{k}<h3>{t}</h3><p>{d}</p></div>'.format(
                k='<span class="kicker">{}</span>'.format(esc(kicker)) if kicker else "",
                t=fmt(b["항목"] or title), d=fmt(b["설명"])) for b in items)
            continue
        else:
            raise SheetError("페이지_구성 시트의 형식 '{}'를 알 수 없습니다. (표, 목록, 단계, 카드, 태그, 안내 중 하나)".format(kind))
        out += '<div class="block">{}{}</div>'.format(head, inner)
    return out


def page_business(s, p):
    btns = ""
    inq = s.by_type.get("문의", [{}])[0].get("파일주소")
    if p.get("문의버튼") and inq:
        btns += '<a class="btn blue" href="{{r}}{}">{}</a>'.format(esc(inq), esc(p["문의버튼"]))
    if p.get("외부링크주소"):
        btns += '<a class="btn line arrow" href="{}" target="_blank" rel="noopener">{} </a>'.format(
            esc(p["외부링크주소"]), esc(p.get("외부링크이름") or p["외부링크주소"]))
    teal = p.get("아이콘") in ("로봇", "모터")
    lead = '<p class="lead-xl">{}</p>'.format(fmt(p["핵심문장"])) if p.get("핵심문장") else ""
    body = paras(p.get("본문", ""))
    top = """<div class="two">
  <div class="prose">{lead}<div class="prose" style="margin-top:28px">{body}</div>{btns}</div>
  {ph}
</div>""".format(lead=lead, body=body, btns='<div class="hero-cta">{}</div>'.format(btns) if btns else "",
                 ph=photo(s.image(p.get("사진")), p["제목"], icon(p.get("아이콘")), teal))
    tail = ""
    if p.get("하단안내"):
        tail += '<p class="note">{}</p>'.format(fmt(p["하단안내"]))
    gal = s.by_type.get("갤러리", [{}])[0].get("파일주소")
    if gal and s.gallery_count(p["코드"]):
        tail += '<p><a class="more arrow" href="{{r}}{}#{}">{} 갤러리 보기 </a></p>'.format(esc(gal), esc(p["코드"]), esc(p["메뉴이름"]))
    return sub_page(s, p, top + render_blocks(s, p["코드"]) + tail)


def page_gallery(s, p):
    return sub_page(s, p, """<div class="filters" data-filters role="group" aria-label="분야 선택"></div>
<div class="gallery" data-gallery></div>
<noscript><p class="note">갤러리를 보려면 브라우저의 자바스크립트를 켜 주세요.</p></noscript>""")


def page_notice(s, p):
    return sub_page(s, p, """<ul class="news-list" data-notices="0"></ul>
<noscript><p class="note">공지사항을 보려면 브라우저의 자바스크립트를 켜 주세요.</p></noscript>""")


def page_inquiry(s, p):
    opts = "".join("<option>{}</option>".format(esc(b["메뉴이름"])) for b in s.business) + "<option>기타</option>"
    tel = s.get("대표전화")
    rows = ""
    if tel:
        rows += '<tr><th>대표전화</th><td><a href="tel:{0}">{0}</a></td></tr>'.format(esc(tel))
    if s.get("팩스"):
        rows += "<tr><th>FAX</th><td>{}</td></tr>".format(esc(s.get("팩스")))
    rows += '<tr><th>이메일</th><td><a data-mail href="#"></a></td></tr><tr><th>주소</th><td>{}</td></tr>'.format(esc(s.get("주소")))
    return sub_page(s, p, """<div class="two">
  <form class="form" data-inquiry>
    <div class="row">
      <label>회사 / 소속<input name="company" type="text" autocomplete="organization"></label>
      <label>성함<input name="name" type="text" autocomplete="name" required></label>
    </div>
    <div class="row">
      <label>연락처<input name="phone" type="tel" autocomplete="tel" placeholder="전화번호 또는 이메일" required></label>
      <label>문의 분야<select name="topic">{opts}</select></label>
    </div>
    <label>제목<input name="title" type="text" required></label>
    <label>문의 내용<textarea name="message" required></textarea></label>
    <div><button class="btn blue" type="submit">메일로 문의 보내기</button></div>
    <p class="note">버튼을 누르면 사용하시는 메일 프로그램이 열리고, 작성하신 내용이 자동으로 채워집니다. 내용은 이 홈페이지에 저장되지 않습니다.</p>
  </form>
  <div class="callout"><h3>직접 연락하기</h3><table class="info">{rows}</table></div>
</div>""".format(opts=opts, rows=rows))


def page_library(s, p):
    items = sorted(s.library, key=lambda r: r.get("날짜", ""), reverse=True)
    if not items:
        return sub_page(s, p, '<p class="note">등록된 자료가 없습니다.</p>')
    li = ""
    for r in items:
        link = s.file_link(r.get("파일", ""))
        btn = ('<a class="btn line" href="{}" target="_blank" rel="noopener">내려받기</a>'.format(link) if link else "")
        li += ('<li><div class="lib"><span class="t">{t}</span><time class="d">{d}</time>{b}'
               '{desc}</div></li>').format(t=fmt(r["제목"]), d=esc(r.get("날짜", "")), b=btn,
                                           desc='<p class="b">{}</p>'.format(fmt(r["설명"])) if r.get("설명") else "")
    return sub_page(s, p, '<ul class="news-list library">{}</ul>'.format(li))


RENDER = {
    "인사말": page_greeting, "연혁": page_history, "기업인증": page_cert, "조직도": page_org,
    "오시는길": page_location, "사업": page_business, "갤러리": page_gallery, "공지사항": page_notice, "문의": page_inquiry, "자료실": page_library,
}


def write_data_js(s):
    def dkey(n):
        return n["날짜"]
    notices = sorted(s.notices, key=dkey, reverse=True)
    data = {
        "SITE": {"email": s.get("문의메일")},
        "NOTICES": [{"title": n["제목"], "date": n["날짜"], "body": n.get("내용", ""), "isNew": yes(n.get("NEW", "")),
                     "file": {"name": s.drive_file(n["첨부"])[1] if not n["첨부"].startswith("http") else "첨부파일",
                              "url": s.file_link(n["첨부"]).replace("{r}", "")} if n.get("첨부") else None}
                    for n in notices],
        "GALLERY": [{"cat": g["분류"], "title": g["제목"], "desc": g.get("설명", ""), "img": s.image(g.get("사진파일") or g.get("사진", ""))}
                    for g in s.gallery],
        "GALLERY_CATS": {b["코드"]: b["메뉴이름"] for b in s.business},
    }
    lines = ["/* 이 파일은 tools/build.py 가 관리용 엑셀에서 자동으로 만듭니다. 직접 고치지 말고 엑셀을 수정하세요. */"]
    for k, v in data.items():
        lines.append("window.{} = {};".format(k, json.dumps(v, ensure_ascii=False, indent=2)))
    (ROOT / "assets" / "js" / "data.js").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("  assets/js/data.js")


def main():
    local_only = "--local" in sys.argv
    try:
        wb = open_workbook(local_only)
        s = Site(wb)
        for p in s.pages:
            if p["형식"] not in RENDER:
                raise SheetError("메뉴_페이지 시트 '{}' 줄의 형식 '{}'를 알 수 없습니다. ({})".format(
                    p["코드"], p["형식"], ", ".join(RENDER)))
        known = {b["형식"] for b in s.blocks} - {"표", "목록", "단계", "카드", "태그", "안내"}
        if known:
            raise SheetError("페이지_구성 시트의 형식 '{}'를 알 수 없습니다. (표, 목록, 단계, 카드, 태그, 안내 중 하나)".format(", ".join(known)))
        print("페이지 생성:")
        write_page(s, "index.html", s.get("회사명"), s.get("검색설명") or s.get("메인_소개글"), home(s))
        for p in s.pages:
            fn = RENDER.get(p["형식"])
            if not fn:
                raise SheetError("메뉴_페이지 시트 '{}' 줄의 형식 '{}'를 알 수 없습니다.".format(p["코드"], p["형식"]))
            desc = p.get("상단설명") or p.get("요약") or p["제목"]
            write_page(s, p["파일주소"], plain(p["제목"]), desc, fn(s, p))
        write_data_js(s)
        print("완료")
    except SheetError as e:
        print("::error::" + str(e))
        sys.exit("오류: " + str(e))


if __name__ == "__main__":
    main()
