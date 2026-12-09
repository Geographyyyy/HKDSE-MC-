#!/usr/bin/env python3
"""
從已發佈到網路的 Google Sheet CSV 同步 HKDSE 地理科 MC 閃卡題庫至 data/*.json。
支援：
  - 透過 sheet_config.json 讀取線上 CSV 網址（GitHub Actions 預設模式）
  - 透過 --local-csv <檔案路徑> 測試本地 CSV 轉換
"""
import argparse
import csv
import io
import json
import re
import urllib.request
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
CONFIG_PATH = ROOT / "sheet_config.json"


def parse_table(text: str):
    lines = [ln.strip() for ln in (text or "").splitlines() if ln.strip()]
    if len(lines) < 2:
        return None
    headers = [c.strip() for c in lines[0].split("|")]
    rows = [[c.strip() for c in ln.split("|")] for ln in lines[1:]]
    return {"headers": headers, "rows": rows}


def parse_rate_num(rate_str: str):
    m = re.search(r"(\d+)", rate_str or "")
    return int(m.group(1)) if m else None


def convert_rows(rows):
    by_topic = defaultdict(list)
    topic_names = {}

    for idx, r in enumerate(rows, start=2):
        cid = (r.get("id") or "").strip()
        topic_code = (r.get("topic_code") or "").strip().upper()
        if not cid or not topic_code:
            continue

        topic_name = (r.get("topic_name") or topic_code).strip()
        topic_names[topic_code] = topic_name

        ans = (r.get("answer") or "").strip().upper()
        if ans not in {"A", "B", "C", "D"}:
            raise ValueError(f"第 {idx} 列（{cid}）答案無效：{ans!r}（必須為 A/B/C/D）")

        year_raw = (r.get("year") or "").strip()
        qnum_raw = (r.get("qnum") or "").strip()
        year = int(year_raw) if year_raw.isdigit() else 0
        qnum = int(qnum_raw) if qnum_raw.isdigit() else qnum_raw

        rate_str = (r.get("correct_rate") or "").strip()
        fig_file = (r.get("fig_file") or "").strip()
        needs_fig = (r.get("needs_fig") or "").strip().upper() in {"TRUE", "1", "YES", "Y"} or bool(fig_file)

        statements = [ln.strip() for ln in (r.get("statements") or "").splitlines() if ln.strip()]
        options_exp = [ln.strip() for ln in (r.get("options_exp") or "").splitlines() if ln.strip()]

        card = {
            "id": cid,
            "topic_code": topic_code,
            "topic_name": topic_name,
            "year": year,
            "qnum": qnum,
            "needs_fig": needs_fig,
            "fig_file": fig_file or None,
            "stem": (r.get("stem") or "").strip(),
            "table": parse_table(r.get("table_text") or ""),
            "statements": statements,
            "options": {
                "A": (r.get("option_a") or "").strip(),
                "B": (r.get("option_b") or "").strip(),
                "C": (r.get("option_c") or "").strip(),
                "D": (r.get("option_d") or "").strip(),
            },
            "answer": ans,
            "correct_rate": rate_str or "—",
            "correct_rate_num": parse_rate_num(rate_str),
            "clue": (r.get("clue") or "").strip(),
            "ans_summary": (r.get("ans_summary") or "").strip(),
            "options_exp": options_exp,
            "pitfall": (r.get("pitfall") or "").strip(),
        }
        by_topic[topic_code].append(card)

    DATA_DIR.mkdir(parents=True, exist_ok=True)
    topic_order = ["C1", "C2", "C3", "C4", "C5", "C6", "C7", "S1", "E1", "E2", "E3", "E4"]
    sorted_codes = sorted(by_topic.keys(), key=lambda k: (topic_order.index(k) if k in topic_order else 99, k))

    manifest = []
    for code in sorted_codes:
        tcards = sorted(by_topic[code], key=lambda c: (c["year"], int(c["qnum"]) if str(c["qnum"]).isdigit() else 999))
        filename = f"{code.lower()}.json"
        out_file = DATA_DIR / filename
        out_file.write_text(
            json.dumps({"topic_code": code, "topic_name": topic_names[code], "cards": tcards}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        manifest.append({
            "code": code,
            "name": topic_names[code],
            "file": f"data/{filename}",
            "count": len(tcards),
        })

    (DATA_DIR / "topics.json").write_text(
        json.dumps({"topics": manifest, "total_cards": sum(m["count"] for m in manifest)}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"同步完成：共 {len(manifest)} 個課題，{sum(m['count'] for m in manifest)} 題。")


def fetch_csv_text(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": "HKDSE-Geo-Flashcards-Sync/1.0"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return resp.read().decode("utf-8-sig")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--local-csv", help="指定本地 CSV 路徑作測試")
    args = parser.parse_args()

    if args.local_csv:
        csv_text = Path(args.local_csv).read_text(encoding="utf-8-sig")
    else:
        cfg = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
        url = (cfg.get("google_sheet_csv_url") or "").strip()
        if not url or "PASTE_YOUR" in url:
            raise SystemExit("請先在 sheet_config.json 填入已發佈的 Google Sheet CSV 網址！")
        csv_text = fetch_csv_text(url)

    reader = csv.DictReader(io.StringIO(csv_text))
    convert_rows(list(reader))


if __name__ == "__main__":
    main()
