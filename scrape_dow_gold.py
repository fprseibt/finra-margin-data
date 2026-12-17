import json
import pandas as pd
import yfinance as yf

# Fetch daily close prices (GC=F history starts in 2000)
dow = yf.Ticker("^DJI").history(period="max")["Close"]
gold = yf.Ticker("GC=F").history(period="max")["Close"]

# Strip timezones and normalize to calendar dates so indices align cleanly
dow.index = dow.index.tz_localize(None).normalize()
gold.index = gold.index.tz_localize(None).normalize()

df = pd.concat([dow.rename("dow"), gold.rename("gold")], axis=1).dropna()
df["ratio"] = (df["dow"] / df["gold"]).round(2)

records = [
    {"date": idx.strftime("%Y-%m-%d"), "ratio": float(row["ratio"])}
    for idx, row in df.sort_index().iterrows()
]

with open("dow_gold.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)
