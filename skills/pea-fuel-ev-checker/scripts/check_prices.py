#!/usr/bin/env python3
"""
Fetch today's public fuel prices from Bangchak Open API and print
a clean Markdown summary table + PEA Volta EV reference rates.
Zero external dependencies (Python 3 standard library only).
"""

import json
import sys
import urllib.request
import urllib.error

BANGCHAK_API = "https://oil-price.bangchak.co.th/ApiOilPrice2/th"

# Standard public PEA Volta reference rates (verify live promotions at https://peavolta.pea.co.th/)
EV_REFERENCE_RATES = [
    ("PEA Volta DC Fast Charge (On-Peak)", "7.50 - 7.90", "บาท/kWh"),
    ("PEA Volta DC Fast Charge (Off-Peak)", "4.50", "บาท/kWh"),
    ("PEA Volta AC Normal Charge", "4.50 - 5.50", "บาท/kWh"),
]


def fetch_bangchak_prices() -> tuple[str, list[dict]]:
    req = urllib.request.Request(
        BANGCHAK_API,
        headers={"User-Agent": "Mozilla/5.0 (PEA-AGY-Workshop/1.0)"},
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        payload = json.loads(resp.read().decode("utf-8"))

    if not payload or not isinstance(payload, list):
        raise ValueError("Unexpected API response format")

    latest = payload[0]
    date_label = latest.get("OilDateNow") or latest.get("OilPriceDate") or "ไม่ระบุวันที่"
    oil_list_raw = latest.get("OilList", "[]")
    oil_list = json.loads(oil_list_raw) if isinstance(oil_list_raw, str) else oil_list_raw
    return date_label, oil_list


def main() -> int:
    try:
        date_label, oil_list = fetch_bangchak_prices()
    except (urllib.error.URLError, TimeoutError, ValueError, json.JSONDecodeError) as exc:
        print(f"[ERROR] ไม่สามารถดึงราคาน้ำมันจาก Bangchak API ได้: {exc}", file=sys.stderr)
        print("คำแนะนำ: ตรวจสอบการเชื่อมต่ออินเทอร์เน็ต/Proxy หรือใช้ Playwright MCP เปิดหน้าเว็บสาธารณะแทน", file=sys.stderr)
        return 1

    print(f"## สรุปราคาพลังงานประจำวันที่ {date_label}\n")
    print("### 1. ราคาน้ำมันสาธารณะ (อ้างอิง Bangchak)")
    print("| ประเภทเชื้อเพลิง | ราคาวันนี้ (บาท/ลิตร) | ราคาพรุ่งนี้ | เปลี่ยนแปลง |")
    print("|---|---:|---:|---:|")
    for item in oil_list:
        name = item.get("OilName", "-")
        today = item.get("PriceToday", 0.0)
        tomorrow = item.get("PriceTomorrow", 0.0)
        diff = item.get("PriceDifYesterday", 0.0)
        diff_str = f"{diff:+.2f}" if diff else "0.00"
        print(f"| {name} | {today:.2f} | {tomorrow:.2f} | {diff_str} |")

    print("\n### 2. อัตราค่าชาร์จ EV อ้างอิง (PEA Volta)")
    print("| รูปแบบการชาร์จ | อัตราค่าบริการ | หน่วย |")
    print("|---|---:|---|")
    for name, rate, unit in EV_REFERENCE_RATES:
        print(f"| {name} | {rate} | {unit} |")

    print("\n**แหล่งอ้างอิง:**")
    print(f"- ราคาน้ำมัน: {BANGCHAK_API}")
    print("- ค่าชาร์จ EV: https://peavolta.pea.co.th/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
