"""Categorise free-text expense lines, one expense per line."""

import csv
import re

from main import categorise  # reusing the model setup in main.py

INPUT_FILE = "messy.csv"
OUTPUT_FILE = "categorised_messy.csv"

MONTH = r"(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*"
DATE = re.compile(
    rf"\b(\d{{4}}-\d{{1,2}}-\d{{1,2}}|\d{{1,2}}[/-]\d{{1,2}}(?:[/-]\d{{2,4}})?"
    rf"|\d{{1,2}}(?:st|nd|rd|th)?\s+{MONTH}|{MONTH}\s+\d{{1,2}}(?:st|nd|rd|th)?)\b",
    re.IGNORECASE,
)
NUMBER = r"(\d+(?:,\d+)*(?:\.\d+)?)(?![\w,])"
WITH_CURRENCY = re.compile(rf"(?:₹|\brs\.?|\binr)\s*{NUMBER}|\b{NUMBER}\s*(?:rs\b|rupees|/-)", re.IGNORECASE)
PLAIN = re.compile(rf"(?<![\w.]){NUMBER}")


def parse(line: str) -> dict:
    date_match = DATE.search(line)
    date = date_match.group(0) if date_match else ""
    text = DATE.sub(" ", line)

    marked = [a or b for a, b in WITH_CURRENCY.findall(text)]
    found = marked or PLAIN.findall(text)
    amount = float(found[-1].replace(",", "")) if found else None

    return {
        "date": date,
        "original": line,
        "amount": amount,
        "check": "yes" if len(found) != 1 else "",
    }


def main() -> None:
    with open(INPUT_FILE, encoding="utf-8-sig") as f:
        lines = [line.strip().strip('",').strip() for line in f]
    lines = [line for line in lines if line]
    if lines and not any(c.isdigit() for c in lines[0]):
        lines = lines[1:]  # header row

    rows = []
    for line in lines:
        row = parse(line)
        row["category"] = categorise(line)
        rows.append(row)
        print(f"{line:<40} {row['amount']}  {row['category']}")

    with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["date", "original", "amount", "category", "check"])
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nTotal (Rs): {sum(r['amount'] or 0 for r in rows):.2f}")
    print(f"Rows to check: {sum(1 for r in rows if r['check'])}")


if __name__ == "__main__":
    main()
