#!/usr/bin/env python3
"""세인에스앤씨(주) 홈페이지 생성기.

머리글(메뉴)과 바닥글은 모든 페이지에 똑같이 들어가므로 이 파일 한 곳에서 관리합니다.
메뉴나 페이지 본문을 고친 뒤 저장소 최상위 폴더에서 아래 명령을 실행하면
모든 .html 파일이 다시 만들어집니다.

    python3 tools/build.py

공지사항·갤러리·문의 메일 주소는 assets/js/data.js 만 고치면 되고, 다시 생성할 필요가 없습니다.
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

COMPANY = "세인에스앤씨(주)"
ADDRESS = "서울시 영등포구 63로 32 (여의도동, 라이프 콤비빌딩) 308"
TEL = "02-3437-1702"
FAX = "02-3437-1710"
BIZ_NO = "206-86-13975"

# ---------------------------------------------------------------- 메뉴
MENU = [
    ("회사소개", "company/greeting.html", [
        ("인사말", "company/greeting.html"),
        ("연혁(사업성과)", "company/history.html"),
        ("기업인증 현황", "company/certification.html"),
        ("조직도", "company/organization.html"),
        ("찾아오시는 길", "company/location.html"),
    ], False),
    ("사업분야", "business/radar-install.html", [
        ("기상레이더 도입 및 설치", "business/radar-install.html"),
        ("기상레이더 유지보수", "business/radar-maintenance.html"),
        ("기상장비 납품 및 유지보수", "business/equipment.html"),
        ("소프트웨어", "business/software.html"),
        ("항공장애표시등 (Obelux Korea)", "obelux-korea/index.html"),
    ], False),
    ("Obelux Korea", "obelux-korea/index.html", [], True),
    ("기술연구소", "rnd/index.html", [], True),
    ("사업분야 갤러리", "gallery/index.html", [
        ("기상레이더 도입 및 설치", "gallery/index.html#install"),
        ("기상레이더 유지보수", "gallery/index.html#maintain"),
        ("기상장비 납품 및 유지보수", "gallery/index.html#equip"),
        ("소프트웨어", "gallery/index.html#software"),
        ("항공장애표시등", "gallery/index.html#obelux"),
        ("기술연구소", "gallery/index.html#rnd"),
    ], False),
    ("게시판", "board/notice.html", [
        ("공지사항", "board/notice.html"),
        ("문의사항", "board/inquiry.html"),
    ], False),
]

# ---------------------------------------------------------------- 아이콘
CARET = '<svg class="caret" viewBox="0 0 10 10" fill="none" stroke="currentColor" stroke-width="1.6" aria-hidden="true"><path d="M1 3l4 4 4-4"/></svg>'
MARK = '<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><circle cx="16" cy="16" r="13" stroke="#2350dd" stroke-width="2"/><circle cx="16" cy="16" r="7" stroke="#2350dd" stroke-width="2" opacity=".5"/><path d="M16 16L27 8" stroke="#e5352b" stroke-width="2.6" stroke-linecap="round"/><circle cx="16" cy="16" r="2.6" fill="#2350dd"/></svg>'


def ico(body):
    return ('<svg class="ico" viewBox="0 0 64 64" fill="none" stroke="currentColor" stroke-width="2.6" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + body + "</svg>")


I_RADAR = ico('<path d="M14 30a20 20 0 0 0 28 18L14 30z"/><path d="M28 39l10-14"/><circle cx="40" cy="22" r="3.5"/><path d="M46 12a14 14 0 0 1 8 8M43 4a22 22 0 0 1 17 17"/><path d="M24 48v8M14 56h22"/>')
I_TOOL = ico('<path d="M40 8a12 12 0 0 0-11 17L9 45a6 6 0 0 0 9 9l20-20A12 12 0 0 0 55 23l-8 8-8-2-2-8 8-8a12 12 0 0 0-5-5z"/>')
I_GAUGE = ico('<path d="M32 8v10M32 34V18"/><circle cx="32" cy="40" r="7"/><path d="M12 54h40"/><path d="M14 20l-6-4M50 20l6-4M20 10l-3-6M44 10l3-6"/>')
I_CODE = ico('<rect x="8" y="10" width="48" height="34" rx="4"/><path d="M24 54h16M32 44v10"/><path d="M26 22l-6 5 6 5M38 22l6 5-6 5"/>')
I_LIGHT = ico('<path d="M24 34h16v14H24z"/><path d="M20 48h24v6H20z"/><path d="M24 34a8 8 0 0 1 16 0"/><path d="M32 8v8M12 16l6 6M52 16l-6 6M6 34h8M50 34h8"/>')
I_AMR = ico('<rect x="8" y="26" width="48" height="16" rx="5"/><circle cx="20" cy="48" r="6"/><circle cx="44" cy="48" r="6"/><path d="M22 26V16h20v10"/><path d="M28 16v-6M36 16v-6"/><circle cx="16" cy="34" r="1.5"/>')
I_MOTOR = ico('<circle cx="30" cy="32" r="18"/><circle cx="30" cy="32" r="6"/><path d="M30 14v6M30 44v6M12 32h6M42 32h6"/><path d="M48 32h10M52 26v12"/>')
I_DRIVE = ico('<rect x="10" y="12" width="44" height="40" rx="4"/><path d="M18 40c4-16 8-16 12 0s8 16 12 0"/><path d="M18 22h8M34 22h12"/>')
I_SENSOR = ico('<circle cx="32" cy="32" r="20"/><circle cx="32" cy="32" r="10"/><path d="M32 12v6M32 46v6M12 32h6M46 32h6M18 18l4 4M42 42l4 4M46 18l-4 4M22 42l-4 4"/>')
I_SHIELD = ico('<path d="M32 6l20 8v16c0 13-8 22-20 28C20 52 12 43 12 30V14l20-8z"/><path d="M23 31l7 7 12-14"/>')
I_CERT = ico('<rect x="12" y="8" width="40" height="34" rx="3"/><path d="M20 18h24M20 26h16"/><circle cx="32" cy="46" r="7"/><path d="M27 51l-3 9 8-4 8 4-3-9"/>')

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


# ---------------------------------------------------------------- 공통 틀
def strip_hash(href):
    return href.split("#")[0]


def header(root, current):
    lis = []
    for label, href, subs, is_new in MENU:
        cls = ' class="new"' if is_new else ""
        if subs:
            sub = "".join(
                '<li><a href="{r}{h}"{c}>{l}</a></li>'.format(
                    r=root, h=h, l=l, c=' aria-current="page"' if h == current else "")
                for l, h in subs)
            lis.append('<li><a href="{r}{h}"{c} aria-haspopup="true">{l}{caret}</a><ul class="sub">{s}</ul></li>'.format(
                r=root, h=href, c=cls, l=label, caret=CARET, s=sub))
        else:
            cur = ' aria-current="page"' if href == current else ""
            lis.append('<li><a href="{r}{h}"{c}{cur}>{l}</a></li>'.format(r=root, h=href, c=cls, cur=cur, l=label))
    return """<a class="skip" href="#main">본문 바로가기</a>
<header class="site-header">
  <div class="wrap header-in">
    <a class="brand" href="{r}index.html" aria-label="{co} 홈">
      <span class="brand-mark">{mark}</span>
      <span class="brand-name">세인에스앤씨<span class="brand-sub">SEIN SNC</span></span>
    </a>
    <button class="nav-toggle" type="button" aria-label="메뉴 열기" aria-expanded="false"><span></span><span></span><span></span></button>
    <nav class="gnb" aria-label="주 메뉴"><ul>{lis}</ul></nav>
  </div>
</header>""".format(r=root, co=COMPANY, mark=MARK, lis="".join(lis))


def footer(root):
    return """<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <p class="foot-brand">{co}</p>
        <p>{addr}</p>
        <p>TEL {tel} · FAX {fax}</p>
        <p>사업자등록번호 {biz}</p>
      </div>
      <div>
        <h4>회사</h4>
        <ul>
          <li><a href="{r}company/greeting.html">인사말</a></li>
          <li><a href="{r}company/history.html">연혁(사업성과)</a></li>
          <li><a href="{r}company/certification.html">기업인증 현황</a></li>
          <li><a href="{r}company/organization.html">조직도</a></li>
          <li><a href="{r}company/location.html">찾아오시는 길</a></li>
        </ul>
      </div>
      <div>
        <h4>사업</h4>
        <ul>
          <li><a href="{r}business/radar-install.html">기상레이더 도입 및 설치</a></li>
          <li><a href="{r}business/radar-maintenance.html">기상레이더 유지보수</a></li>
          <li><a href="{r}business/equipment.html">기상장비 납품 및 유지보수</a></li>
          <li><a href="{r}business/software.html">소프트웨어</a></li>
          <li><a href="{r}obelux-korea/index.html">Obelux Korea</a></li>
          <li><a href="{r}rnd/index.html">기술연구소</a></li>
        </ul>
      </div>
      <div>
        <h4>고객지원</h4>
        <ul>
          <li><a href="{r}gallery/index.html">사업분야 갤러리</a></li>
          <li><a href="{r}board/notice.html">공지사항</a></li>
          <li><a href="{r}board/inquiry.html">문의사항</a></li>
          <li><a href="http://webmail.seinsnc.com/intro.php" rel="noopener">사내 웹메일</a></li>
        </ul>
      </div>
    </div>
    <div class="foot-bottom">
      <span>COPYRIGHT © <span data-year>2026</span> SEIN SNC. ALL RIGHTS RESERVED.</span>
      <span>Obelux는 Obelux Oy의 상표입니다.</span>
    </div>
  </div>
</footer>""".format(r=root, co=COMPANY, addr=ADDRESS, tel=TEL, fax=FAX, biz=BIZ_NO)


def page(path, title, desc, body, current=None):
    depth = path.count("/")
    root = "../" * depth
    full_title = COMPANY if path == "index.html" else "{} | {}".format(title, COMPANY)
    html = """<!DOCTYPE html>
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
""".format(title=full_title, desc=desc, r=root, header=header(root, current or path),
           body=body.replace("{r}", root), footer=footer(root))
    out = ROOT / path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    print("  " + path)


def sub(section, title, lead, tabs, current, content):
    """서브 페이지 본문 틀: 상단 띠 + 같은 분류의 탭 + 내용"""
    tab_html = ""
    if tabs:
        tab_html = '<nav class="tabs" aria-label="{s} 하위 메뉴"><div class="wrap"><ul>{li}</ul></div></nav>'.format(
            s=section, li="".join(
                '<li><a href="{{r}}{h}"{c}>{l}</a></li>'.format(h=h, l=l, c=' aria-current="page"' if h == current else "")
                for l, h in tabs))
    crumb = '<a href="{r}index.html">HOME</a><span>' + section + "</span>"
    if title != section:
        crumb += "<span>" + title + "</span>"
    return """<section class="page-hero"><div class="wrap">
  <div class="crumb">{crumb}</div>
  <h1>{title}</h1>
  <p>{lead}</p>
</div></section>
{tabs}
<div class="content"><div class="wrap">
{content}
</div></div>""".format(crumb=crumb, title=title, lead=lead, tabs=tab_html, content=content)


COMPANY_TABS = MENU[0][2]
BUSINESS_TABS = MENU[1][2]
BOARD_TABS = MENU[5][2]


def ph(label, icon, teal=False):
    return '<div class="ph{t}"><div>{i}{l}</div></div>'.format(t=" teal" if teal else "", i=icon.replace('class="ico"', ""), l=label)


# ================================================================ 홈
HOME = """
<section class="hero">
  """ + RADAR_SVG + """
  <div class="wrap hero-in">
    <p class="eyebrow">기상 관측에서 로봇 구동 기술까지, 당신의 성공 파트너</p>
    <h1>세인에스앤씨</h1>
    <p class="lead">기상레이더 도입·설치·유지보수와 기상 소프트웨어를 기반으로, 항공장애표시등(Obelux Korea)과 운송 로봇(AMR) 구동 시스템 연구로 영역을 넓혀 갑니다.</p>
    <div class="hero-cta">
      <a class="btn arrow" href="{r}business/radar-install.html">사업분야 보기 </a>
      <a class="btn ghost" href="{r}board/inquiry.html">문의하기</a>
    </div>
  </div>
  <span class="scroll-cue" aria-hidden="true"></span>
</section>

<section class="section dark">
  <div class="wrap">
    <p class="statement reveal">2002년부터 이어 온 <em>기상레이더 기술</em> 위에,<br>하늘의 안전을 지키는 <em>항공장애표시등</em>과<br>물류 현장을 움직이는 <em>로봇 구동 기술</em>을 더합니다.</p>
    <div class="stats reveal">
      <div class="stat"><b>2002</b><span>설립 연도</span></div>
      <div class="stat"><b>12<small>개소</small></b><span>기상·강우레이더 유지보수 수행</span></div>
      <div class="stat"><b>3<small>개소</small></b><span>강우레이더 설치 (서대산·예봉산·가리산)</span></div>
      <div class="stat"><b>7<small>개사</small></b><span>해외 제작사 기술협정</span></div>
    </div>
  </div>
</section>

<section class="section blue">
  <div class="wrap">
    <div class="sec-head reveal">
      <div><span class="kicker">THREE PILLARS</span><h2 class="h-xl">하나의 회사,<br>세 개의 사업 축</h2></div>
      <p>기상 사업에서 쌓은 현장 설치·정비 역량을 바탕으로 항공 안전 조명 사업과 로봇 구동 시스템 선행연구를 함께 수행합니다.</p>
    </div>
    <div class="pillars">
      <a class="pillar reveal" href="{r}business/radar-install.html">
        <span class="num">01 · WEATHER</span>""" + I_RADAR + """
        <h3>기상 사업</h3>
        <p>기상레이더와 강우레이더의 도입, 설치, 유지보수, 그리고 기상장비 운영 소프트웨어까지 수행합니다.</p>
        <div class="chips"><span class="chip">기상레이더</span><span class="chip">강우레이더</span><span class="chip">기상장비</span><span class="chip">소프트웨어</span></div>
      </a>
      <a class="pillar reveal" href="{r}obelux-korea/index.html">
        <span class="num">02 · OBELUX KOREA</span>""" + I_LIGHT + """
        <h3>항공장애표시등</h3>
        <p>핀란드 Obelux의 한국 지사로서 LED 항공장애표시등과 제어·모니터링 시스템을 공급하고 기술 지원합니다.</p>
        <div class="chips"><span class="chip">저·중·고광도</span><span class="chip">태양광·배터리형</span><span class="chip">원격 모니터링</span></div>
      </a>
      <a class="pillar reveal" href="{r}rnd/index.html">
        <span class="num">03 · R&amp;D</span>""" + I_AMR + """
        <h3>기술연구소</h3>
        <p>연구전담부서에서 운송 로봇(AMR)용 구동 시스템의 선행기술을 연구합니다.</p>
        <div class="chips"><span class="chip">구동 모듈</span><span class="chip">모터 드라이브</span><span class="chip">센서·브레이크</span></div>
      </a>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div><span class="kicker">BUSINESS</span><h2 class="h-xl">사업분야</h2></div>
      <p>정확한 정비와 안정적인 장비 운영으로, 신속하고 정확한 자료가 필요한 수요처를 지원합니다.</p>
    </div>
    <div class="cards">
      <a class="card reveal" href="{r}business/radar-install.html">""" + I_RADAR + """<h3>기상레이더 도입 및 설치</h3><p>해외 제작사와의 네트워크를 바탕으로 최신 레이더 신규 설치 사업을 수행합니다.</p><span class="go arrow">자세히 </span></a>
      <a class="card reveal" href="{r}business/radar-maintenance.html">""" + I_TOOL + """<h3>기상레이더 유지보수</h3><p>기상청과 국토교통부 레이더의 정기 점검과 정비로 안정적인 자료 공급을 돕습니다.</p><span class="go arrow">자세히 </span></a>
      <a class="card reveal" href="{r}business/equipment.html">""" + I_GAUGE + """<h3>기상장비 납품 및 유지보수</h3><p>레이더 예비품과 고층기상관측장비 등 기상장비를 납품하고 정비합니다.</p><span class="go arrow">자세히 </span></a>
      <a class="card reveal" href="{r}business/software.html">""" + I_CODE + """<h3>소프트웨어</h3><p>기상장비의 운영·점검·제어에 필요한 소프트웨어를 개발하고 관리합니다.</p><span class="go arrow">자세히 </span></a>
      <a class="card reveal" href="{r}obelux-korea/index.html"><span class="tag">NEW</span>""" + I_LIGHT + """<h3>항공장애표시등</h3><p>Obelux Korea가 풍력, 통신탑, 고층 건물, 공항을 위한 LED 항공장애표시등을 공급합니다.</p><span class="go arrow">자세히 </span></a>
      <a class="card reveal" href="{r}rnd/index.html"><span class="tag">NEW</span>""" + I_AMR + """<h3>AMR 구동 시스템 연구</h3><p>연구전담부서가 운송 로봇용 구동 시스템의 선행기술을 연구합니다.</p><span class="go arrow">자세히 </span></a>
    </div>
  </div>
</section>

<section class="section soft">
  <div class="wrap">
    <div class="sec-head single reveal">
      <div><span class="kicker">NEW BUSINESS</span><h2 class="h-xl">새롭게 시작하는 두 가지</h2></div>
    </div>
    <div class="feature">
      <div class="panel p-obelux reveal">
        <span class="kicker">OBELUX KOREA</span>
        <h3>하늘길의 안전을 밝히는<br>항공장애표시등</h3>
        <p>핀란드에서 설계·생산되는 Obelux의 LED 항공장애표시등을 한국 지사가 직접 공급하고 지원합니다.</p>
        <div class="chips"><span class="chip">풍력 발전</span><span class="chip">통신탑</span><span class="chip">고층 건물</span><span class="chip">공항</span></div>
        <a class="btn arrow" href="{r}obelux-korea/index.html">Obelux Korea </a>
        <svg class="deco" viewBox="0 0 300 300" fill="none" aria-hidden="true"><path d="M150 290V120" stroke="#8fb4ff" stroke-width="6"/><path d="M120 290l30-150 30 150M128 240h44M134 200h32" stroke="#8fb4ff" stroke-width="3"/><circle class="beacon" cx="150" cy="104" r="14" fill="#ff5a4d"/><circle class="beacon" cx="150" cy="104" r="46" stroke="#ff5a4d" stroke-width="2"/><circle class="beacon" cx="150" cy="104" r="80" stroke="#ff5a4d" stroke-width="1.5" opacity=".5"/></svg>
      </div>
      <div class="panel p-rnd reveal">
        <span class="kicker">R&amp;D CENTER</span>
        <h3>운송 로봇을 움직이는<br>구동 시스템 선행연구</h3>
        <p>모터, 감속기, 드라이브, 센서, 브레이크를 하나의 구동 시스템으로 통합하는 기술을 연구합니다.</p>
        <div class="chips"><span class="chip">AMR</span><span class="chip">구동 모듈</span><span class="chip">모터 제어</span><span class="chip">안전</span></div>
        <a class="btn arrow" href="{r}rnd/index.html">기술연구소 </a>
        <svg class="deco" viewBox="0 0 300 300" fill="none" stroke="#7fe3d6" aria-hidden="true"><circle cx="150" cy="150" r="110" stroke-width="3"/><circle cx="150" cy="150" r="70" stroke-width="3" stroke-dasharray="14 10"/><circle cx="150" cy="150" r="26" stroke-width="6"/><path d="M150 40v40M150 220v40M40 150h40M220 150h40M72 72l28 28M200 200l28 28M228 72l-28 28M100 200l-28 28" stroke-width="3"/></svg>
      </div>
    </div>
  </div>
</section>

<section class="section">
  <div class="wrap">
    <div class="sec-head reveal">
      <div><span class="kicker">NEWS</span><h2 class="h-xl">소식</h2></div>
      <p style="text-align:right"><a class="more arrow" href="{r}board/notice.html">공지사항 전체 보기 </a></p>
    </div>
    <ul class="news-list reveal" data-notices="4"></ul>
  </div>
</section>

<section class="section soft">
  <div class="wrap">
    <div class="sec-head single reveal">
      <div><span class="kicker">PARTNERS</span><h2 class="h-xl">함께하는 기관과 기업</h2></div>
    </div>
    <div class="partner-cols reveal">
      <div><h3>주요 수요처</h3><ul><li>기상청</li><li>기상청 기상연구소</li><li>국토교통부 한강홍수통제소</li></ul></div>
      <div><h3>해외 기술협정</h3><ul><li>RADTEC<small>미국 · 기상레이더</small></li><li>SIGMET<small>미국 · 기상 소프트웨어</small></li><li>MODEM<small>프랑스 · 고층기상관측장비</small></li><li>Beijing Metstar<small>중국 · 기상레이더</small></li><li>SELEX GmbH<small>독일 · 기상레이더</small></li><li>EEC<small>미국 · 기상레이더</small></li><li>ARC<small>미국 · 기상레이더</small></li></ul></div>
      <div><h3>신사업 파트너</h3><ul><li>Obelux Oy<small>핀란드 · 항공장애표시등</small></li></ul>
      <h3 style="margin-top:36px">기업 인증</h3><ul><li>ISO 9001 · ISO 14001</li><li>기상청 기상사업자</li><li>정보통신공사업 · 소프트웨어사업자</li></ul></div>
    </div>
  </div>
</section>

<section class="section dark closing">
  <div class="wrap reveal">
    <h2>무엇을 도와드릴까요?</h2>
    <p>기상레이더와 기상장비, 항공장애표시등, 로봇 구동 시스템 공동 연구까지 편하게 문의해 주세요.</p>
    <div class="hero-cta">
      <a class="btn" href="{r}board/inquiry.html">사업 문의</a>
      <a class="btn ghost" href="{r}company/location.html">찾아오시는 길</a>
      <a class="btn ghost" href="tel:""" + TEL + """">""" + TEL + """</a>
    </div>
  </div>
</section>
"""

# ================================================================ 회사소개
GREETING = sub("회사소개", "인사말", "당신의 성공 파트너, 세인에스앤씨와 함께하세요.", COMPANY_TABS, "company/greeting.html", """
<div class="two">
  <div class="prose">
    <p class="lead-xl">21세기 첨단 정보통신 분야의 사업을 개척해 나가는 세인에스앤씨㈜는 <em>도전과 진취적 기상</em>으로 뭉쳐진 젊은 기업입니다.</p>
    <p style="margin-top:32px">당사가 추구하는 경영철학은 기업의 생존과 성장이 고객의 선택에 달려 있음을 알고, 고객 감동을 모든 업무의 판단 기준으로 삼아 앞선 기술과 서비스로 고객에게 최선을 다하는 것입니다.</p>
    <p>기술력에서 최고를 추구하는 세인에스앤씨㈜는 항공감시 레이더 및 강우(기상)레이더 사업과 고층기상 솔루션에 인력과 기술을 집중하여 21세기 기상산업을 선도하는 기업으로 성장하겠습니다.</p>
    <p>나아가 핀란드 Obelux의 한국 지사인 Obelux Korea를 통해 항공장애표시등 사업을 시작하고, 연구전담부서를 조직하여 운송 로봇(AMR)용 구동 시스템의 선행기술 연구에 나섰습니다. 하늘을 관측하는 기술에서 현장을 움직이는 기술까지, 고객이 믿고 맡길 수 있는 파트너가 되겠습니다.</p>
    <p>감사합니다.</p>
    <p class="sign">세인에스앤씨㈜ 대표이사</p>
  </div>
  <div>
    <div class="callout">
      <h3>회사 개요</h3>
      <table class="info">
        <tr><th>회사명</th><td>세인에스앤씨㈜ (SEIN SNC)</td></tr>
        <tr><th>설립</th><td>2002년 1월 (2007년 3월 법인 전환)</td></tr>
        <tr><th>사업분야</th><td>기상레이더 도입·설치·유지보수, 기상장비, 소프트웨어, 항공장애표시등(Obelux Korea), AMR 구동 시스템 연구</td></tr>
        <tr><th>주소</th><td>""" + ADDRESS + """</td></tr>
        <tr><th>대표전화</th><td>""" + TEL + """</td></tr>
      </table>
    </div>
  </div>
</div>
""")

HISTORY = sub("회사소개", "연혁(사업성과)", "2002년 설립 이후 걸어온 길입니다.", COMPANY_TABS, "company/history.html", """
<div class="timeline">
  <div class="tl now reveal"><div class="y">2026</div><ul>
    <li><strong>Obelux Korea 지사 운영</strong> (핀란드 Obelux 항공장애표시등 사업)</li>
    <li><strong>연구전담부서 조직</strong> (운송 로봇(AMR)용 구동 시스템 선행기술 연구)</li>
  </ul></div>
  <div class="tl reveal"><div class="y">2014</div><ul>
    <li>기상청 무안 연구용레이더 유지보수 용역 수행</li>
    <li>국토교통부 한강홍수통제소 서대산 강우레이더시스템 구매 및 설치</li>
    <li>기상레이더 제작사 ARC(미국)와 기술협정 체결</li>
  </ul></div>
  <div class="tl reveal"><div class="y">2010</div><ul>
    <li>기상청 기상레이더 유지보수 용역 수행</li>
    <li>국토해양부 서대산, 예봉산, 가리산 강우레이더시스템 구매 및 설치 사업 계약</li>
  </ul></div>
  <div class="tl reveal"><div class="y">2009</div><ul>
    <li>건설교통부 한강홍수통제소 임진강 강우레이더시스템 유지보수 용역 수행</li>
    <li>기상레이더 제작사 SELEX GmbH(독일)와 기술협정 체결</li>
    <li>기상레이더 제작사 EEC(미국)와 기술협정 체결</li>
  </ul></div>
  <div class="tl reveal"><div class="y">2008</div><ul>
    <li>프랑스 고층기상관측장비 제작사 MODEM과 기술협정 체결</li>
    <li>기상레이더 제작사 Beijing Metstar Co., Ltd.(중국)와 기술협정 체결</li>
    <li>기상청 백령도기상대 기상레이더 예비품 납품 및 정비</li>
  </ul></div>
  <div class="tl reveal"><div class="y">2007</div><ul>
    <li><strong>3월 세인에스앤씨㈜로 법인 전환</strong></li>
    <li>건설교통부 한강홍수통제소 임진강 강우레이더시스템 유지보수 용역 수행</li>
  </ul></div>
  <div class="tl reveal"><div class="y">2002</div><ul>
    <li><strong>1월 세인 설립</strong></li>
    <li>기상레이더 제작사 RADTEC(미국)과 기술협정</li>
    <li>기상 소프트웨어 제작사 SIGMET(미국)과 기술협정</li>
    <li>건설교통부 한강홍수통제소 임진강 강우레이더 설치 기술 컨설팅</li>
    <li>기상청 기상레이더 예비품 납품 및 정비</li>
  </ul></div>
</div>
""")

CERTS = [
    ("ISO 9001", "품질경영시스템 인증"),
    ("ISO 14001", "환경경영시스템 인증"),
    ("기상사업자", "기상청 기상사업 등록"),
    ("정보통신공사업", "정보통신공사업 등록"),
    ("소프트웨어사업자", "소프트웨어사업자 신고"),
    ("직접생산 확인", "중소기업청 직접생산확인증명"),
    ("소상공인 확인", "중소기업청 중소기업(소상공인) 확인"),
]
CERTIFICATION = sub("회사소개", "기업인증 현황", "품질과 전문성을 공인받은 인증·등록 현황입니다.", COMPANY_TABS, "company/certification.html", """
<div class="cards c4">
""" + "".join('<div class="card reveal">' + I_CERT + "<h3>" + a + "</h3><p>" + b + "</p></div>" for a, b in CERTS) + """
</div>
<p class="note">인증서 사본이 필요하신 경우 <a href="{r}board/inquiry.html" style="color:var(--blue);font-weight:600">문의사항</a>으로 요청해 주세요.</p>
""")

ORGANIZATION = sub("회사소개", "조직도", "기존 4개 부서에 Obelux Korea와 연구전담부서가 더해졌습니다.", COMPANY_TABS, "company/organization.html", """
<div class="org reveal">
  <div class="org-top">세인에스앤씨㈜</div>
  <div class="org-line"></div>
  <div class="org-row">
    <div class="org-box"><b>총무부</b><span>경영지원 · 인사 · 회계</span></div>
    <div class="org-box"><b>기상레이더사업부</b><span>레이더 도입 · 설치 · 유지보수</span></div>
    <div class="org-box"><b>소프트웨어사업부</b><span>기상장비 운영 소프트웨어</span></div>
    <div class="org-box"><b>해외사업부</b><span>해외 제작사 협력</span></div>
    <div class="org-box new"><b>Obelux Korea</b><span>항공장애표시등 사업 (지사)</span></div>
    <div class="org-box new"><b>연구전담부서</b><span>AMR 구동 시스템 선행연구</span></div>
  </div>
</div>
<div class="cards c2 block">
  <a class="card" href="{r}obelux-korea/index.html">""" + I_LIGHT + """<h3>Obelux Korea</h3><p>핀란드 Obelux의 한국 지사로, 항공장애표시등의 국내 공급과 기술 지원을 담당합니다.</p><span class="go arrow">자세히 </span></a>
  <a class="card" href="{r}rnd/index.html">""" + I_AMR + """<h3>연구전담부서 (기술연구소)</h3><p>운송 로봇(AMR)용 구동 시스템에 대한 선행기술 연구를 수행합니다.</p><span class="go arrow">자세히 </span></a>
</div>
""")

LOCATION = sub("회사소개", "찾아오시는 길", "여의도 63로, 라이프 콤비빌딩 308호에 있습니다.", COMPANY_TABS, "company/location.html", """
<iframe class="map" title="세인에스앤씨 위치 지도" loading="lazy" referrerpolicy="no-referrer-when-downgrade"
  src="https://www.google.com/maps?q=%EC%84%9C%EC%9A%B8%20%EC%98%81%EB%93%B1%ED%8F%AC%EA%B5%AC%2063%EB%A1%9C%2032&z=16&output=embed"></iframe>
<div class="two">
  <table class="info">
    <tr><th>회사명</th><td>세인에스앤씨㈜</td></tr>
    <tr><th>주소</th><td>""" + ADDRESS + """</td></tr>
    <tr><th>대표전화</th><td><a href="tel:""" + TEL + """">""" + TEL + """</a></td></tr>
    <tr><th>FAX</th><td>""" + FAX + """</td></tr>
  </table>
  <div class="callout">
    <h3>지도 앱으로 보기</h3>
    <p>아래 버튼을 누르면 각 지도 서비스에서 위치를 확인할 수 있습니다.</p>
    <div class="hero-cta" style="margin-top:20px">
      <a class="btn line" target="_blank" rel="noopener" href="https://map.naver.com/p/search/%EC%84%9C%EC%9A%B8%20%EC%98%81%EB%93%B1%ED%8F%AC%EA%B5%AC%2063%EB%A1%9C%2032">네이버 지도</a>
      <a class="btn line" target="_blank" rel="noopener" href="https://map.kakao.com/?q=%EC%84%9C%EC%9A%B8%20%EC%98%81%EB%93%B1%ED%8F%AC%EA%B5%AC%2063%EB%A1%9C%2032">카카오맵</a>
    </div>
  </div>
</div>
""")

# ================================================================ 사업분야
RADAR_INSTALL = sub("사업분야", "기상레이더 도입 및 설치", "급변하는 기상변화에 실시간으로 대응할 수 있는 최신 레이더를 설치합니다.", BUSINESS_TABS, "business/radar-install.html", """
<div class="two">
  <div class="prose">
    <p class="lead-xl">해외 제작사와의 네트워크로 <em>우리나라 기상레이더 발전</em>을 이끌어 갑니다.</p>
    <p style="margin-top:28px">세인에스앤씨㈜는 급변하는 기상변화에 맞추어 실시간 대응을 할 수 있는 최신 레이더 추가 설치와 해외 제작사와의 네트워크를 형성하고, 기상레이더 신규 설치 사업을 영위하여 우리나라 기상레이더 발전을 이끌어 가고 있습니다.</p>
    <table class="info" style="margin-top:36px">
      <tr><th>설치 위치</th><td>서대산, 예봉산, 가리산 강우레이더</td></tr>
      <tr><th>수행 범위</th><td>레이더시스템 구매, 설치, 시험, 기술 컨설팅</td></tr>
    </table>
  </div>
  """ + ph("현장 사진 준비 중", I_RADAR) + """
</div>
<div class="block">
  <h2>수행 절차</h2>
  <ol class="steps" style="margin-top:28px;list-style:none;padding:0">
    <li><b>기술 검토</b><span>설치 환경과 요구 성능 검토</span></li>
    <li><b>도입</b><span>해외 제작사 협력을 통한 장비 도입</span></li>
    <li><b>설치·시험</b><span>현장 설치와 성능 시험</span></li>
    <li><b>운영 지원</b><span>유지보수와 예비품 지원</span></li>
  </ol>
</div>
<p><a class="more arrow" href="{r}gallery/index.html#install">설치 사례 갤러리 보기 </a></p>
""")

RADAR_MAINT = sub("사업분야", "기상레이더 유지보수", "정확한 정비와 안정적인 장비 운영으로 안정적인 레이더 자료 공급을 추구합니다.", BUSINESS_TABS, "business/radar-maintenance.html", """
<div class="two">
  <div class="prose">
    <p class="lead-xl">정확한 정비, 안정적인 운영, <em>끊김 없는 레이더 자료</em>.</p>
    <p style="margin-top:28px">세인에스앤씨㈜의 기상레이더 유지보수 사업은 정확한 정비와 안정적인 장비 운영을 토대로, 신속하고 정확한 자료를 요하는 수요처에 안정적인 기상레이더 자료 공급을 추구합니다.</p>
  </div>
  """ + ph("현장 사진 준비 중", I_TOOL) + """
</div>
<div class="block">
  <h2>유지보수 수행 위치</h2>
  <table class="info" style="margin-top:24px">
    <tr><th>기상청 8개소</th><td>관악산, 구덕산, 고산, 성산, 광덕산, 진도, 오성산, 면봉산</td></tr>
    <tr><th>기상청 기상연구소</th><td>무안 (연구용 레이더)</td></tr>
    <tr><th>국토교통부 3개소</th><td>임진강, 비슬산, 소백산</td></tr>
  </table>
</div>
<p><a class="more arrow" href="{r}gallery/index.html#maintain">유지보수 사례 갤러리 보기 </a></p>
""")

EQUIPMENT = sub("사업분야", "기상장비 납품 및 유지보수", "레이더 예비품부터 고층기상관측장비까지, 기상장비를 납품하고 정비합니다.", BUSINESS_TABS, "business/equipment.html", """
<div class="two">
  <div class="prose">
    <p class="lead-xl">필요한 장비를 제때 공급하고, <em>오래 안정적으로</em> 쓰도록 정비합니다.</p>
    <p style="margin-top:28px">세인에스앤씨㈜는 해외 기상장비 제작사와의 기술협정을 바탕으로 기상레이더 예비품과 각종 기상장비를 납품하고, 납품 이후의 정비까지 책임지고 수행합니다.</p>
    <ul class="ticks" style="margin-top:24px">
      <li>기상레이더 예비품 납품 및 정비 (기상청, 백령도기상대 등)</li>
      <li>고층기상관측장비 (프랑스 MODEM 기술협정)</li>
      <li>납품 장비의 정기 점검과 유지보수</li>
    </ul>
  </div>
  """ + ph("장비 사진 준비 중", I_GAUGE) + """
</div>
<p><a class="more arrow" href="{r}gallery/index.html#equip">납품 사례 갤러리 보기 </a></p>
""")

SOFTWARE = sub("사업분야", "소프트웨어", "기상장비의 운영, 점검, 제어에 필요한 소프트웨어를 개발하고 관리합니다.", BUSINESS_TABS, "business/software.html", """
<div class="two">
  <div class="prose">
    <p class="lead-xl">기상장비의 <em>운영 효율</em>을 높이는 소프트웨어.</p>
    <p style="margin-top:28px">세인에스앤씨㈜의 소프트웨어 개발실은 각종 기상장비의 운영 및 점검, 그리고 제어에 필요한 소프트웨어를 관리 및 개발함으로써 기상장비 운영 효율을 증대할 수 있도록 노력하고, 꾸준한 BACK-UP과 철저한 관리로 장애 요소를 사전에 방지하여 효율적이고 정확한 자료 분석을 지원합니다.</p>
  </div>
  """ + ph("화면 예시 준비 중", I_CODE) + """
</div>
<div class="block callout">
  <h3>소프트웨어 BACK-UP</h3>
  <p>SATA 하드디스크 및 IDE 하드디스크까지 안정적으로 BACK-UP을 할 수 있도록 자체 하드카피기를 보유하고 있으며, 여러 수요처의 요구에 맞추어 하드카피, 디스크 BACK-UP 등의 작업을 수행합니다.</p>
</div>
<p><a class="more arrow" href="{r}gallery/index.html#software">소프트웨어 갤러리 보기 </a></p>
""")

# ================================================================ Obelux Korea
OBELUX = sub("Obelux Korea", "Obelux Korea", "핀란드 Obelux의 한국 지사. LED 항공장애표시등의 국내 공급과 기술 지원을 담당합니다.", None, None, """
<div class="two">
  <div class="prose">
    <span class="kicker">ABOUT</span>
    <p class="lead-xl">높은 구조물이 있는 곳 어디에나, <em>하늘길의 안전</em>을 밝힙니다.</p>
    <p style="margin-top:28px">Obelux Oy는 핀란드 헬싱키에 본사를 둔 LED 항공장애표시등 전문 제조사입니다. 풍력 발전기, 통신탑, 고층 건물, 공항 등 높은 구조물에 설치하는 표시등을 핀란드에서 생산하며, 제품은 ICAO와 FAA 등 항공 관련 기준에 맞추어 설계됩니다.</p>
    <p>세인에스앤씨㈜는 Obelux Korea를 지사(브랜치)로 운영하며, 국내 고객에게 제품 선정 상담부터 공급, 설치 지원, 사후 관리까지 제공합니다. 기상레이더 현장에서 쌓은 고지대·철탑 설치와 정비 경험이 그 바탕입니다.</p>
    <div class="hero-cta">
      <a class="btn blue" href="{r}board/inquiry.html">제품 문의</a>
      <a class="btn line arrow" href="https://obelux.com/" target="_blank" rel="noopener">Obelux 본사 사이트 </a>
    </div>
  </div>
  """ + ph("제품 사진 준비 중", I_LIGHT) + """
</div>

<div class="block" id="products">
  <span class="kicker">PRODUCTS</span>
  <h2>제품군</h2>
  <div class="cards" style="margin-top:28px">
    <div class="card reveal">""" + I_LIGHT + """<h3>항공장애표시등</h3><p>저광도, 중광도, 고광도 LED 표시등. 구조물 높이와 적용 기준에 맞추어 선택합니다.</p></div>
    <div class="card reveal">""" + I_GAUGE + """<h3>독립 전원형 표시등</h3><p>태양광과 배터리로 동작하는 표시등. 전원 인입이 어려운 현장과 임시 구조물에 적합합니다.</p></div>
    <div class="card reveal">""" + I_RADAR + """<h3>비행장 등화</h3><p>비행장 지상 등화와 헬리포트 비콘 등 공항·헬기장용 조명입니다.</p></div>
    <div class="card reveal">""" + I_DRIVE + """<h3>제어반·전원</h3><p>표시등 제어반, 무정전 전원(UPS), 접속함 등 시스템 구성품입니다.</p></div>
    <div class="card reveal">""" + I_SENSOR + """<h3>동기화·모니터링</h3><p>GPS 동기 점멸, Modbus 연동, 원격 고장 감시로 여러 표시등을 하나의 시스템으로 운영합니다.</p></div>
    <div class="card reveal">""" + I_SHIELD + """<h3>품질·규격</h3><p>ICAO·FAA 기준 대응 제품이며, 제조사는 ISO 9001과 ISO 14001 인증을 보유하고 있습니다.</p></div>
  </div>
</div>

<div class="block" id="applications">
  <span class="kicker">APPLICATIONS</span>
  <h2>적용 분야</h2>
  <div class="chips" style="margin-top:20px">
    <span class="chip on-light">풍력 발전</span><span class="chip on-light">통신탑</span><span class="chip on-light">고층 건물</span><span class="chip on-light">크레인</span><span class="chip on-light">산업 구조물</span><span class="chip on-light">교량</span><span class="chip on-light">공항·헬기장</span>
  </div>
</div>

<div class="block" id="service">
  <span class="kicker">SERVICE</span>
  <h2>Obelux Korea가 하는 일</h2>
  <ol class="steps" style="margin-top:28px;list-style:none;padding:0">
    <li><b>상담·선정</b><span>구조물과 적용 기준에 맞는 제품 구성 제안</span></li>
    <li><b>공급</b><span>핀란드 본사 제품의 국내 공급</span></li>
    <li><b>설치 지원</b><span>시공 기술 지원과 시운전</span></li>
    <li><b>사후 관리</b><span>점검, 예비품, 기술 지원</span></li>
  </ol>
</div>
<p class="note">국내 설치 시 적용되는 항공장애 표시등 설치 기준은 구조물의 위치와 높이에 따라 달라지므로, 문의 시 구조물 정보를 함께 알려 주시면 정확히 안내해 드립니다.</p>
""")

# ================================================================ 기술연구소
RND = sub("기술연구소", "기술연구소 (연구전담부서)", "운송 로봇(AMR)용 구동 시스템의 선행기술을 연구합니다.", None, None, """
<div class="two">
  <div class="prose">
    <span class="kicker">ABOUT</span>
    <p class="lead-xl">로봇이 움직이는 힘, <em>구동 시스템</em>을 연구합니다.</p>
    <p style="margin-top:28px">세인에스앤씨㈜는 운송 로봇(AMR, Autonomous Mobile Robot)용 구동 시스템에 대한 선행기술 연구를 위해 연구전담부서를 조직하였습니다.</p>
    <p>물류와 제조 현장에서 스스로 이동하며 물건을 나르는 AMR은 좁은 공간 안에 모터, 감속기, 드라이브, 센서, 브레이크를 담아야 하고, 사람과 함께 일하는 만큼 높은 안전성과 신뢰성이 요구됩니다. 연구전담부서는 이 구성 요소들을 하나의 구동 시스템으로 통합하는 기술을 연구합니다.</p>
    <div class="hero-cta">
      <a class="btn blue" href="{r}board/inquiry.html">공동 연구·협력 문의</a>
    </div>
  </div>
  """ + ph("연구 사진 준비 중", I_AMR, teal=True) + """
</div>

<div class="block" id="areas">
  <span class="kicker">RESEARCH AREAS</span>
  <h2>연구 분야</h2>
  <div class="cards" style="margin-top:28px">
    <div class="card reveal">""" + I_AMR + """<h3>휠 구동 모듈</h3><p>모터와 감속기, 휠을 일체화한 소형·고출력 구동 모듈의 구조와 사양을 연구합니다.</p></div>
    <div class="card reveal">""" + I_MOTOR + """<h3>구동 모터</h3><p>프레임리스 모터 등 AMR에 맞는 저전압·고토크 모터의 선정과 적용 기술을 다룹니다.</p></div>
    <div class="card reveal">""" + I_DRIVE + """<h3>모터 드라이브·제어</h3><p>배터리 전원 기반의 서보 드라이브와 속도·토크 제어 기술을 연구합니다.</p></div>
    <div class="card reveal">""" + I_SENSOR + """<h3>위치 센서</h3><p>레졸버와 엔코더 등 위치 검출 센서의 특성을 비교하고 구동 시스템에 통합합니다.</p></div>
    <div class="card reveal">""" + I_TOOL + """<h3>브레이크</h3><p>정지 유지와 비상 정지를 위한 전자 브레이크의 사양과 제어 방식을 검토합니다.</p></div>
    <div class="card reveal">""" + I_SHIELD + """<h3>안전·신뢰성</h3><p>사람과 같은 공간에서 운용되는 로봇에 필요한 안전 기능과 내구 신뢰성 평가를 연구합니다.</p></div>
  </div>
</div>

<div class="block" id="process">
  <span class="kicker">APPROACH</span>
  <h2>연구 수행 방식</h2>
  <ol class="steps" style="margin-top:28px;list-style:none;padding:0">
    <li><b>기술 조사</b><span>국내외 구동 부품과 시스템 사양 분석</span></li>
    <li><b>사양 설계</b><span>대상 로봇에 맞는 구동 시스템 요구 사양 도출</span></li>
    <li><b>시제품·시험</b><span>시제품 구성과 성능 평가</span></li>
    <li><b>협력</b><span>대학·연구기관·기업과의 공동 연구</span></li>
  </ol>
</div>
""")

# ================================================================ 갤러리 / 게시판
GALLERY = sub("사업분야 갤러리", "사업분야 갤러리", "사업 현장의 모습을 분야별로 소개합니다.", None, None, """
<div class="filters" data-filters role="group" aria-label="분야 선택"></div>
<div class="gallery" data-gallery></div>
<noscript><p class="note">갤러리를 보려면 브라우저의 자바스크립트를 켜 주세요.</p></noscript>
""")

NOTICE = sub("게시판", "공지사항", "세인에스앤씨의 새로운 소식을 알려 드립니다.", BOARD_TABS, "board/notice.html", """
<ul class="news-list" data-notices="0"></ul>
<noscript><p class="note">공지사항을 보려면 브라우저의 자바스크립트를 켜 주세요.</p></noscript>
""")

INQUIRY = sub("게시판", "문의사항", "사업, 제품, 공동 연구에 관한 문의를 남겨 주세요.", BOARD_TABS, "board/inquiry.html", """
<div class="two">
  <form class="form" data-inquiry>
    <div class="row">
      <label>회사 / 소속<input name="company" type="text" autocomplete="organization"></label>
      <label>성함<input name="name" type="text" autocomplete="name" required></label>
    </div>
    <div class="row">
      <label>연락처<input name="phone" type="tel" autocomplete="tel" placeholder="전화번호 또는 이메일" required></label>
      <label>문의 분야
        <select name="topic">
          <option>기상레이더 도입 및 설치</option>
          <option>기상레이더 유지보수</option>
          <option>기상장비 납품 및 유지보수</option>
          <option>소프트웨어</option>
          <option>항공장애표시등 (Obelux Korea)</option>
          <option>기술연구소 (AMR 구동 시스템)</option>
          <option>기타</option>
        </select>
      </label>
    </div>
    <label>제목<input name="title" type="text" required></label>
    <label>문의 내용<textarea name="message" required></textarea></label>
    <div><button class="btn blue" type="submit">메일로 문의 보내기</button></div>
    <p class="note">버튼을 누르면 사용하시는 메일 프로그램이 열리고, 작성하신 내용이 자동으로 채워집니다. 내용은 이 홈페이지에 저장되지 않습니다.</p>
  </form>
  <div class="callout">
    <h3>직접 연락하기</h3>
    <table class="info">
      <tr><th>대표전화</th><td><a href="tel:""" + TEL + """">""" + TEL + """</a></td></tr>
      <tr><th>FAX</th><td>""" + FAX + """</td></tr>
      <tr><th>이메일</th><td><a data-mail href="#"></a></td></tr>
      <tr><th>주소</th><td>""" + ADDRESS + """</td></tr>
    </table>
  </div>
</div>
""")

def main():
    print("페이지 생성:")
    page("index.html", COMPANY, "기상레이더 도입·설치·유지보수, 기상장비, 소프트웨어, 항공장애표시등(Obelux Korea), AMR 구동 시스템 연구 - 세인에스앤씨(주)", HOME)
    page("company/greeting.html", "인사말", "세인에스앤씨(주) 대표이사 인사말", GREETING)
    page("company/history.html", "연혁(사업성과)", "세인에스앤씨(주) 연혁과 사업 성과", HISTORY)
    page("company/certification.html", "기업인증 현황", "세인에스앤씨(주) 기업 인증 및 등록 현황", CERTIFICATION)
    page("company/organization.html", "조직도", "세인에스앤씨(주) 조직도", ORGANIZATION)
    page("company/location.html", "찾아오시는 길", "세인에스앤씨(주) 주소와 연락처", LOCATION)
    page("business/radar-install.html", "기상레이더 도입 및 설치", "기상레이더·강우레이더 도입 및 설치 사업", RADAR_INSTALL)
    page("business/radar-maintenance.html", "기상레이더 유지보수", "기상청·국토교통부 기상레이더 유지보수 사업", RADAR_MAINT)
    page("business/equipment.html", "기상장비 납품 및 유지보수", "기상장비 납품 및 유지보수 사업", EQUIPMENT)
    page("business/software.html", "소프트웨어", "기상장비 운영 소프트웨어 개발 및 관리", SOFTWARE)
    page("obelux-korea/index.html", "Obelux Korea", "핀란드 Obelux의 한국 지사 - LED 항공장애표시등 공급 및 기술 지원", OBELUX)
    page("rnd/index.html", "기술연구소", "운송 로봇(AMR)용 구동 시스템 선행기술 연구 - 세인에스앤씨(주) 연구전담부서", RND)
    page("gallery/index.html", "사업분야 갤러리", "세인에스앤씨(주) 사업분야 갤러리", GALLERY)
    page("board/notice.html", "공지사항", "세인에스앤씨(주) 공지사항", NOTICE)
    page("board/inquiry.html", "문의사항", "세인에스앤씨(주) 문의사항", INQUIRY)
    print("완료")


if __name__ == "__main__":
    main()
