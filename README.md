# 세인에스앤씨(주) 홈페이지

GitHub Pages로 운영하는 정적 홈페이지입니다. 별도 서버나 데이터베이스가 필요 없습니다.

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `index.html` | 메인 페이지 |
| `company/` | 회사소개 (인사말, 연혁, 기업인증 현황, 조직도, 찾아오시는 길) |
| `business/` | 사업분야 (기상레이더 도입 및 설치, 유지보수, 기상장비, 소프트웨어) |
| `obelux-korea/` | Obelux Korea (항공장애표시등) |
| `rnd/` | 기술연구소 (연구전담부서, AMR 구동 시스템) |
| `gallery/` | 사업분야 갤러리 |
| `board/` | 게시판 (공지사항, 문의사항) |
| `assets/css/style.css` | 디자인 (색상, 글꼴, 배치) |
| `assets/js/data.js` | **공지사항, 갤러리, 문의 메일 주소** |
| `assets/img/` | 이미지 |
| `tools/build.py` | 페이지 생성기 (메뉴, 본문 수정용) |

## 자주 하는 수정

### 공지사항 추가
`assets/js/data.js`의 `NOTICES` 맨 위에 한 줄을 추가합니다.

```js
{ title: "제목", date: "2027-01-04", body: "본문(없으면 빈칸)", isNew: true },
```

### 갤러리 사진 추가
1. 사진을 `assets/img/gallery/` 폴더에 올립니다. (가로 1200px 정도, JPG 권장)
2. `assets/js/data.js`의 `GALLERY`에서 해당 항목의 `img`에 경로를 적습니다.

```js
{ cat: "install", title: "서대산 강우레이더 설치", desc: "설명", img: "assets/img/gallery/seodaesan.jpg" },
```

### 문의 메일 주소 변경
`assets/js/data.js`의 `SITE.email` 값을 바꿉니다.

### 메뉴나 페이지 본문 수정
메뉴와 바닥글은 모든 페이지에 공통으로 들어가므로 `tools/build.py`에서 고친 뒤 다시 생성합니다.

```bash
python3 tools/build.py
```

글자 몇 개만 고치는 정도라면 해당 `.html` 파일을 직접 수정해도 됩니다.
다만 이후 `build.py`를 실행하면 직접 고친 내용이 덮어써지므로, 같은 내용을 `build.py`에도 반영해 두세요.

## 내 컴퓨터에서 미리 보기

```bash
python3 -m http.server 8000
```

브라우저에서 `http://localhost:8000` 을 엽니다.
