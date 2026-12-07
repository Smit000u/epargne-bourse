"""Relève les cours de clôture et les écrit en euros dans prices.json."""
import json
import yfinance as yf

SYMBOLS = ["AGGH.AS","IWDA.AS","SXR8.DE","SXRV.DE","EMIM.AS","IMAE.AS","NVDA","MSFT","GOOGL","AMZN","AAPL","MA",
           "ASML.AS","BNP.PA","AI.PA","TTE.PA","MC.PA","KBC.BR"]
USD = {"NVDA","MSFT","GOOGL","AMZN","AAPL","MA"}

def closes(symbol):
    # auto_adjust : dividendes et divisions d'actions pris en compte
    return yf.Ticker(symbol).history(period="6y", auto_adjust=True)["Close"].dropna()

def by_day(s):
    return {d.strftime("%Y-%m-%d"): float(v) for d, v in s.items()}

fx = by_day(closes("EURUSD=X"))          # dollars pour 1 euro
fx_days = sorted(fx)
series, failed = {}, []
for sym in SYMBOLS:
    try:
        data = by_day(closes(sym))
        if sym in USD:
            out, i = {}, 0
            for day in sorted(data):
                while i + 1 < len(fx_days) and fx_days[i + 1] <= day:
                    i += 1
                out[day] = data[day] / fx[fx_days[i]]
            data = out
        if not data:
            raise ValueError("aucune donnée")
        days = sorted(data)
        series[sym] = {"d": days, "p": [round(data[d], 4) for d in days]}
    except Exception as e:
        failed.append(sym)
        print("Échec", sym, e)

if len(failed) > len(SYMBOLS) // 2:
    raise SystemExit("Trop d'échecs : l'ancien fichier est conservé.")
updated = max(s["d"][-1] for s in series.values())
with open("prices.json", "w") as f:
    json.dump({"updated": updated, "series": series}, f, separators=(",", ":"))
print("OK", updated, "échecs :", failed)
