import json
import pandas as pd
import yfinance as yf

spx = yf.Ticker("^GSPC").history(period="max")["Close"]
spx.index = spx.index.tz_localize(None).normalize()

# Option A: 14-day Wilder RSI (0 to 100)
delta = spx.diff()
gain = delta.clip(lower=0)
loss = -delta.clip(upper=0)
avg_gain = gain.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
avg_loss = loss.ewm(alpha=1/14, min_periods=14, adjust=False).mean()
rs = avg_gain / avg_loss
rsi_14 = 100 - (100 / (1 + rs))

# Option B: % distance from 10-day EMA shifted by +100 (100 = neutral, 104 = +4%, 96 = -4%)
ema_10 = spx.ewm(span=10, adjust=False).mean()
ema10_proxy = 100 + ((spx - ema_10) / ema_10) * 100

df = pd.concat(
    [rsi_14.rename("rsi_14"), ema10_proxy.rename("ema10_proxy")],
    axis=1
).dropna()

records = [
    {
        "date": idx.strftime("%Y-%m-%d"),
        "rsi_14": round(float(row["rsi_14"]), 2),
        "ema10_proxy": round(float(row["ema10_proxy"]), 2),
    }
    for idx, row in df.sort_index().iterrows()
]

with open("sp500_oscillators.json", "w", encoding="utf-8") as f:
    json.dump(records, f, indent=2)
