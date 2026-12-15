from flask import Flask, jsonify
from flask_cors import CORS
import yfinance as yf

app = Flask(__name__)
CORS(app)

# NSE के प्रमुख स्टॉक्स (आप इसमें सभी 2000+ NSE/BSE सिंबल जोड़ सकते हैं)
SYMBOLS = ["^NSEI", "^NSEBANK", "RELIANCE.NS", "TCS.NS", "HDFCBANK.NS", "INFY.NS", "SBIN.NS", "TATAMOTORS.NS", "ITC.NS"]

@app.route('/scan')
def scan_market():
    results = []
    for sym in SYMBOLS:
        ticker = yf.Ticker(sym)
        hist = ticker.history(period="5d", interval="15m")
        if len(hist) < 15:
            continue
        close = hist['Close']
        ltp = round(float(close.iloc[-1]), 2)
        
        # RSI गणना
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / loss
        rsi = round(float(100 - (100 / (1 + rs.iloc[-1]))), 1)
        
        trend = "UP" if rsi >= 60 else ("DOWN" if rsi <= 40 else "WAIT")
        clean_name = sym.replace(".NS", "").replace("^NSEI", "NIFTY 50").replace("^NSEBANK", "BANKNIFTY")
        
        results.append({
            "sym": clean_name,
            "price": ltp,
            "rsi": rsi,
            "oiChange": "Live",
            "trend": trend
        })
    return jsonify(results)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
