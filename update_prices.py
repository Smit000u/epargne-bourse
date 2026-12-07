"""Relève les cours de clôture et les écrit en euros dans prices.json."""
import json
import yfinance as yf

SYMBOLS = ["AGGH.AS","IWDA.AS","SXR8.DE","SXRV.DE","EMIM.AS","IMAE.AS","NVDA","MSFT","GOOGL","AMZN","AAPL","MA",
           "ASML.AS","BNP.PA","AI.PA","TTE.PA","MC.PA","KBC.BR",
           "IUSN.DE","IGLN.L","TTWO","NDAQ","1810.HK","1211.HK"]
USD = {"NVDA","MSFT","GOOGL","AMZN","AAPL","MA","IGLN.L","TTWO","NDAQ"}
HKD = {"1810.HK","1211.HK"}

def closes(symbol):
    # auto_adjust : dividendes et divisions d'actions pris en compte
    return yf.Ticker(symbol).history(period="6y", auto_adjust=True)["Close"].dropna()

def by_day(s):
    return {d.strftime("%Y-%m-%d"): float(v) for d, v in s.items()}

def rate(pair):
    try:
        r = by_day(closes(pair))
        return r, sorted(r)
    except Exception as e:
        print("Taux indisponible", pair, e)
        return None, []

fx_usd, fx_usd_days = rate("EURUSD=X")   # dollars pour 1 euro
fx_hkd, fx_hkd_days = rate("EURHKD=X")   # dollars de Hong Kong pour 1 euro
series, failed = {}, []
for sym in SYMBOLS:
    try:
        data = by_day(closes(sym))
        if sym in USD or sym in HKD:
            fx, fx_days = (fx_usd, fx_usd_days) if sym in USD else (fx_hkd, fx_hkd_days)
            if not fx:
                raise ValueError("taux de change indisponible")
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
