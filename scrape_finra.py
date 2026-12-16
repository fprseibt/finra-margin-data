import calendar
import json
from datetime import datetime
import requests
from bs4 import BeautifulSoup

URL = "https://www.finra.org/rules-guidance/key-topics/margin-accounts/margin-statistics"
HEADERS = {"User-Agent": "Mozilla/5.0"}

def parse_month_end(text):
    dt = datetime.strptime(text.strip(), "%b-%y")
    last_day = calendar.monthrange(dt.year, dt.month)[1]
    return f"{dt.year:04d}-{dt.month:02d}-{last_day:02d}"

def clean_num(text):
    return int(text.strip().replace(",", ""))

response = requests.get(URL, headers=HEADERS, timeout=30)
response.raise_for_status()
soup = BeautifulSoup(response.text, "html.parser")

records = []
for table in soup.find_all("table"):
    for row in table.find_all("tr"):
        cols = [c.get_text(strip=True) for c in row.find_all("td")]
        if len(cols) >= 4:
            try:
                records.append({
                    "date": parse_month_end(cols[0]),
                    "debit_balances": clean_num(cols[1]),
                    "free_credit_cash": clean_num(cols[2]),
                    "free_credit_margin": clean_num(cols[3]),
                })
            except ValueError:
                continue

records.sort(key=lambda x: x["date"])

with open("finra_margin.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)
