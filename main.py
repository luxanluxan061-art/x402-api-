from fastapi import FastAPI, Query, Request
from fastapi.responses import JSONResponse
import requests
import base64
import json

app = FastAPI(
    title="Live Crypto Trading Signals API",
    description="Real-time Binance market analysis and BUY/SELL signals with RSI and SMA indicators for AI trading agents.",
    version="1.0.0",
    contact={"name": "Luxan", "email": "luxan@example.com"}
)

WALLET_ADDRESS = "0x23276de7209e84bfb19cfbd020212860ad32052b"
USDC_BASE_ASSET = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"

def get_x402_v2_requirement(resource_url: str):
    payload = {
        "x402Version": 2,
        "error": "Payment Required",
        "resource": {
            "url": resource_url,
            "description": "Live Binance crypto BUY/SELL signal with RSI and SMA",
            "mimeType": "application/json"
        },
        "accepts": [
            {
                "scheme": "exact",
                "network": "eip155:8453",
                "amount": "10000",
                "maxAmountRequired": "10000",
                "asset": USDC_BASE_ASSET,
                "payTo": WALLET_ADDRESS,
                "maxTimeoutSeconds": 60,
                "extra": {
                    "name": "USD Coin",
                    "version": "2"
                }
            }
        ]
    }
    encoded = base64.b64encode(json.dumps(payload).encode()).decode()
    return JSONResponse(
        status_code=402,
        content=payload,
        headers={
            "PAYMENT-REQUIRED": encoded,
            "Access-Control-Expose-Headers": "PAYMENT-REQUIRED"
        }
    )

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

@app.get("/", openapi_extra={"security": []})
async def home():
    return {
        "service": "Luxan Live Crypto Signals (x402 v2 Enabled)",
        "paid_endpoint": "/signal?symbol=BTCUSDT",
        "price": "$0.01 USDC on Base"
    }

@app.api_route("/signal", methods=["GET", "POST"], summary="Get Live Crypto BUY/SELL Signal")
async def get_signal(
    request: Request,
    symbol: str = Query("BTCUSDT", description="Trading pair e.g. BTCUSDT, ETHUSDT, SOLUSDT")
):
    payment_header = request.headers.get("PAYMENT-SIGNATURE") or request.headers.get("X-PAYMENT")
    if not payment_header:
        return get_x402_v2_requirement(str(request.url))

    verify_url = "https://x402.org" + "/facilitator/verify"
    verify_res = requests.post(
        verify_url,
        json={"paymentHeader": payment_header},
        timeout=15
    )
    if verify_res.status_code != 200:
        return get_x402_v2_requirement(str(request.url))

    return analyze_binance_market(symbol)
