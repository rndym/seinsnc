#!/usr/bin/env python3
"""세인에스앤씨(주) 홈페이지 생성기.

홈페이지는 열릴 때마다 관리 시트(구글 스프레드시트)를 직접 읽어 최신 내용을 보여 줍니다 (assets/js/live.js).
이 생성기는 그 전에 먼저 보이는 화면과 예비 화면을 만들어 둡니다.

  1) data/sheet-url.txt 의 구글 스프레드시트를 내려받습니다. (실패하면 data/content.xlsx 사용)
  2) 시트 내용을 data/snapshot.json, assets/js/snapshot.js 에 저장하고, 시트 ID를 assets/js/config.js 에 적습니다.
  3) node tools/prerender.js 로 모든 페이지의 HTML을 만듭니다.

    python3 tools/build.py            # 구글 시트 기준
    python3 tools/build.py --local    # data/content.xlsx 기준

필요한 것: Python 패키지 openpyxl, Node.js
"""
import datetime as dt
import io
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    sys.exit("openpyxl 이 필요합니다:  pip install openpyxl")

ROOT = Path(__file__).resolve().parent.parent
LOCAL_XLSX = ROOT / "data" / "content.xlsx"
URL_FILE = ROOT / "data" / "sheet-url.txt"


def sheet_id_from(text):
    m = re.search(r"/spreadsheets/d/([A-Za-z0-9_-]{20,})", text or "")
    return m.group(1) if m else ""


def configured_sheet_id():
    text = os.environ.get("SHEET_URL", "").strip()
    if not text and URL_FILE.exists():
        text = "\n".join(l for l in URL_FILE.read_text(encoding="utf-8").splitlines()
                         if l.strip() and not l.lstrip().startswith("#"))
    return sheet_id_from(text)


def open_workbook(sheet_id, local_only):
    if sheet_id and not local_only:
        url = "https://docs.google.com/spreadsheets/d/{}/export?format=xlsx".format(sheet_id)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "seinsnc-site-builder"})
            data = urllib.request.urlopen(req, timeout=60).read()
            if not data.startswith(b"PK"):
                raise ValueError("엑셀 파일이 아닌 응답입니다. 시트 공유가 '링크가 있는 모든 사용자: 뷰어'인지 확인하세요.")
            print("구글 스프레드시트를 읽었습니다.")
            return load_workbook(io.BytesIO(data), data_only=True)
        except Exception as e:
            print("::warning::구글 스프레드시트를 읽지 못해 data/content.xlsx 를 사용합니다. ({})".format(e))
    print("data/content.xlsx 를 읽었습니다.")
    return load_workbook(LOCAL_XLSX, data_only=True)


def cell_text(v):
    if v is None:
        return ""
    if isinstance(v, (dt.datetime, dt.date)):
        return v.strftime("%Y-%m-%d")
    if isinstance(v, float) and v.is_integer():
        return str(int(v))
    return str(v).replace("\r\n", "\n").strip()


def snapshot(wb):
    out = {}
    for ws in wb.worksheets:
        it = ws.iter_rows(values_only=True)
        try:
            head = [cell_text(h) for h in next(it)]
        except StopIteration:
            continue
        while head and not head[-1]:
            head.pop()
        rows = []
        for raw in it:
            r = {h: cell_text(v) for h, v in zip(head, raw) if h and h != "안내"}
            if any(r.values()):
                rows.append({k: v for k, v in r.items() if v})
        out[ws.title] = {"headers": head, "rows": rows}
    return out


def main():
    local_only = "--local" in sys.argv
    sid = configured_sheet_id()
    wb = open_workbook(sid, local_only)
    snap = snapshot(wb)

    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "snapshot.json").write_text(json.dumps(snap, ensure_ascii=False, indent=1), encoding="utf-8")
    js = ("/* 자동 생성 파일: 마지막 빌드 시점의 관리 시트 내용 (시트를 읽지 못할 때 사용). 직접 고치지 마세요. */\n"
          "window.SEIN_SNAPSHOT=(function(s){var D={};for(var k in s){var r=s[k].rows;r.headers=s[k].headers;D[k]=r;}return D;})("
          + json.dumps(snap, ensure_ascii=False, separators=(",", ":")) + ");\n")
    (ROOT / "assets" / "js" / "snapshot.js").write_text(js, encoding="utf-8")
    (ROOT / "assets" / "js" / "config.js").write_text(
        "/* 자동 생성 파일: 홈페이지가 읽는 관리 시트 (data/sheet-url.txt 에서 가져옴) */\n"
        "window.SEIN_CONFIG = " + json.dumps({"sheetId": sid}) + ";\n", encoding="utf-8")
    print("시트 내용 저장: data/snapshot.json, assets/js/snapshot.js, assets/js/config.js")

    print("페이지 생성:")
    r = subprocess.run(["node", str(ROOT / "tools" / "prerender.js")])
    if r.returncode != 0:
        sys.exit("오류: 페이지를 만들지 못했습니다. 위의 메시지를 확인하세요.")
    print("완료")


if __name__ == "__main__":
    main()
