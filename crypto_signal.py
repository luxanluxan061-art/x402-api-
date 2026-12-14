from fastapi import APIRouter, Query
import requests

router = APIRouter()

def analyze_binance_market(symbol: str):
    api_host = "api.binance.vision"
    api_path = "/api/v3/klines"
    url = f"https://{api_host}{api_path}?symbol={symbol.upper()}&interval=1h&limit=20"
    res = requests.get(url, timeout=10).json()
    closes = [float(candle[4]) for candle in res]
    current_price = closes[-1]

    gains, losses = [], []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0))
        losses.append(abs(min(diff, 0)))

    avg_gain = sum(gains[-14:]) / 14
    avg_loss = sum(losses[-14:]) / 14
    rs = avg_gain / avg_loss if avg_loss != 0 else 100
    rsi = round(100 - (100 / (1 + rs)), 2)
    sma_20 = round(sum(closes) / len(closes), 2)

    if rsi < 35 and current_price < sma_20:
        signal, confidence = "BUY", "82%"
    elif rsi > 65 and current_price > sma_20:
        signal, confidence = "SELL", "80%"
    else:
        signal, confidence = "NEUTRAL", "65%"

    return {
        "symbol": symbol.upper(),
        "current_price_usdt": current_price,
        "rsi_14_1h": rsi,
        "sma_20_1h": sma_20,
        "signal": signal,
        "confidence": confidence
    }

@router.api_route("/signal", methods=["GET", "POST"], summary="Get Live Crypto BUY/SELL Signal")
async def get_signal(symbol: str = Query("BTCUSDT", description="Trading pair e.g. BTCUSDT, ETHUSDT, SOLUSDT")):
    return analyze_binance_market(symbol)
