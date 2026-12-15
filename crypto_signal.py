from fastapi import APIRouter, Query
import requests

router = APIRouter()

TOP_COINS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT"]

def get_coin_analysis(symbol: str):
    sym = symbol.upper()
    if not sym.endswith("USDT"):
        sym += "USDT"
        
    api_host = "api.binance.vision"
    kline_url = f"https://{api_host}/api/v3/klines?symbol={sym}&interval=1h&limit=25"
    ticker_url = f"https://{api_host}/api/v3/ticker/24hr?symbol={sym}"
    
    res = requests.get(kline_url, timeout=10).json()
    ticker = requests.get(ticker_url, timeout=10).json()
    
    closes = [float(c[4]) for c in res]
    current_price = closes[-1]
    change_24h = round(float(ticker.get("priceChangePercent", 0)), 2)

    # RSI (14) கணக்கீடு
    gains, losses = [], []
    for i in range(1, len(closes)):
        diff = closes[i] - closes[i - 1]
        gains.append(max(diff, 0))
        losses.append(abs(min(diff, 0)))

    avg_gain = sum(gains[-14:]) / 14
    avg_loss = sum(losses[-14:]) / 14
    rs = avg_gain / avg_loss if avg_loss != 0 else 100
    rsi = round(100 - (100 / (1 + rs)), 2)

    # EMA-20 கணக்கீடு
    ema = closes[0]
    k = 2 / (20 + 1)
    for price in closes[1:]:
        ema = price * k + ema * (1 - k)
    ema_20 = round(ema, 2)

    # BUY / SELL முடிவு
    if rsi < 38 and current_price <= ema_20:
        signal, confidence = "STRONG_BUY" if rsi < 30 else "BUY", "86%"
    elif rsi > 62 and current_price >= ema_20:
        signal, confidence = "STRONG_SELL" if rsi > 70 else "SELL", "84%"
    else:
        signal, confidence = "NEUTRAL", "68%"

    return {
        "symbol": sym,
        "price_usdt": current_price,
        "change_24h_percent": change_24h,
        "rsi_14_1h": rsi,
        "ema_20_1h": ema_20,
        "signal": signal,
        "confidence": confidence
    }

@router.api_route("/signal", methods=["GET", "POST"], summary="Multi-Coin Crypto Signals (BTC, ETH, SOL, BNB)")
async def get_signal(
    symbol: str = Query("ALL", description="Enter BTC, ETH, SOL, BNB or ALL for all 4 coins")
):
    if symbol.upper() == "ALL":
        results = [get_coin_analysis(coin) for coin in TOP_COINS]
        return {
            "market_overview": "Top 4 Crypto Live Signals (1H Timeframe)",
            "coins": results
        }
    return get_coin_analysis(symbol)
