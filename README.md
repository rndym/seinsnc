# 세인에스앤씨(주) 홈페이지

홈페이지의 모든 내용은 **관리용 엑셀(구글 스프레드시트)** 하나로 관리합니다.
시트를 고치면 GitHub Actions가 홈페이지를 다시 만들어 GitHub Pages에 올립니다.

## 내용이 반영되는 흐름

```
구글 스프레드시트 수정 → (매시간 자동, 또는 Actions에서 Run workflow) → tools/build.py 가 시트를 읽어 페이지 생성 → GitHub Pages 배포
```

- 시트 주소는 `data/sheet-url.txt` 에 적습니다.
- 시트를 읽지 못하면 저장소의 `data/content.xlsx` 로 만듭니다.
- 시트 내용에 오류가 있으면 만들기가 멈추고, 홈페이지는 이전 상태 그대로 유지됩니다.
  Actions 탭의 실패한 실행을 열면 어느 시트의 어느 칸이 문제인지 한글로 나옵니다.

## 엑셀 시트 구성

| 시트 | 내용 |
|---|---|
| 사용법 | 입력 규칙, 아이콘 이름, 형식 설명 |
| 기본정보 | 회사명, 주소, 전화, 문의 메일, 메인 화면 문구 |
| 메인_숫자 / 메인_사업축 | 메인 화면의 숫자와 사업 축 카드 |
| 메뉴_페이지 | 상단 메뉴와 각 페이지의 제목·설명·본문 (한 줄이 한 페이지) |
| 페이지_구성 | 사업 페이지 아래쪽의 표, 목록, 단계, 카드, 태그, 안내 상자 |
| 인사말 / 회사개요 / 연혁 / 기업인증 / 조직도 | 회사소개 메뉴 |
| 협력기관 | 메인 화면 '함께하는 기관과 기업' |
| 공지사항 / 갤러리 | 게시판과 사업분야 갤러리 |

## 폴더 구성

| 경로 | 내용 |
|---|---|
| `data/content.xlsx` | 관리용 엑셀 (구글 시트를 쓰지 않을 때, 또는 예비용) |
| `data/sheet-url.txt` | 구글 스프레드시트 주소 |
| `tools/build.py` | 엑셀을 읽어 모든 페이지를 만드는 생성기 |
| `.github/workflows/update-site.yml` | 자동 갱신 설정 |
| `assets/css/style.css` | 디자인 (색상, 글꼴, 배치) |
| `assets/img/gallery/` | 갤러리·사업 페이지 사진 |
| 나머지 `.html`, `assets/js/data.js` | 생성기가 만드는 파일 (직접 고치지 마세요) |

## 내 컴퓨터에서 미리 보기

```bash
pip install openpyxl
python3 tools/build.py --local     # data/content.xlsx 로 만들기
python3 -m http.server 8000        # 브라우저에서 http://localhost:8000
```
