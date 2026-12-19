/* ==========================================================
   자주 바꾸는 내용은 이 파일만 수정하면 됩니다.
   - SITE     : 문의 메일 주소
   - NOTICES  : 공지사항 (위에 있을수록 최신)
   - GALLERY  : 사업분야 갤러리
   ========================================================== */

window.SITE = {
  // 문의사항 양식이 메일을 보낼 주소입니다. 실제 사용하는 주소로 바꿔 주세요.
  email: "info@seinsnc.com",
};

/* 공지사항
   title: 제목 / date: 날짜 / body: 본문(없으면 "" 로 둡니다) / isNew: true 면 NEW 표시 */
window.NOTICES = [
  {
    title: "Obelux Korea 지사 사업 개시 및 연구전담부서 신설 안내",
    date: "2026-12-19",
    body: "핀란드 Obelux의 항공장애표시등 사업을 담당하는 Obelux Korea 지사를 운영하고, 운송 로봇(AMR)용 구동 시스템 선행기술 연구를 위한 연구전담부서를 조직하였습니다.",
    isNew: true,
  },
  { title: "2026 병오년 새해 업무 시작", date: "2026-01-05", body: "" },
  { title: "2021년도 사업 착수", date: "2021-03-15", body: "" },
  { title: "2018년도 사업 준비 착수", date: "2017-10-19", body: "" },
];

/* 사업분야 갤러리
   cat  : install(기상레이더 도입 및 설치) / maintain(기상레이더 유지보수)
          equip(기상장비 납품 및 유지보수) / software(소프트웨어)
          obelux(항공장애표시등) / rnd(기술연구소)
   img  : 사진 파일 경로. 예) "assets/img/gallery/seodaesan.jpg"
          비워 두면 "사진 준비 중" 자리가 표시됩니다. */
window.GALLERY = [
  { cat: "install", title: "서대산 강우레이더 설치", desc: "강우레이더시스템 구매 및 설치", img: "" },
  { cat: "install", title: "예봉산 강우레이더 설치", desc: "강우레이더시스템 구매 및 설치", img: "" },
  { cat: "install", title: "가리산 강우레이더 설치", desc: "강우레이더시스템 구매 및 설치", img: "" },
  { cat: "maintain", title: "기상청 기상레이더 유지보수", desc: "정기 점검 및 정비", img: "" },
  { cat: "maintain", title: "무안 연구용 레이더 유지보수", desc: "기상청 기상연구소", img: "" },
  { cat: "maintain", title: "임진강 강우레이더 유지보수", desc: "국토교통부 한강홍수통제소", img: "" },
  { cat: "equip", title: "기상레이더 예비품 납품 및 정비", desc: "기상청", img: "" },
  { cat: "software", title: "기상장비 운영 소프트웨어", desc: "운영·점검·제어 소프트웨어", img: "" },
  { cat: "obelux", title: "항공장애표시등", desc: "Obelux Korea", img: "" },
  { cat: "rnd", title: "AMR 구동 시스템 선행연구", desc: "기술연구소", img: "" },
];

window.GALLERY_CATS = {
  install: "기상레이더 도입 및 설치",
  maintain: "기상레이더 유지보수",
  equip: "기상장비 납품 및 유지보수",
  software: "소프트웨어",
  obelux: "항공장애표시등",
  rnd: "기술연구소",
};
