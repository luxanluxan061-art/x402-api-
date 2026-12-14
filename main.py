from fastapi import FastAPI, Query
from x402 import x402ResourceServer
from x402.http import HTTPFacilitatorClient, FacilitatorConfig, PaymentOption
from x402.http.types import RouteConfig
from x402.http.middleware.fastapi import PaymentMiddlewareASGI
from x402.mechanisms.evm.exact import ExactEvmServerScheme
import requests

app = FastAPI(
    title="Live Crypto Trading Signals API",
    description="Real-time Binance market analysis and BUY/SELL signals with RSI and SMA indicators for AI trading agents.",
    version="1.0.0",
    contact={"name": "Luxan", "email": "luxan@example.com"}
)

facilitator = HTTPFacilitatorClient(FacilitatorConfig(url="https://x402.org/facilitator"))
server = x402ResourceServer(facilitator)
server.register("eip155:8453", ExactEvmServerScheme())

routes = {
    "GET /signal": RouteConfig(
        accepts=[
            PaymentOption(
                scheme="exact",
                pay_to="0x23276de7209e84bfb19cfbd020212860ad32052b",
                price="$0.01",
                network="eip155:8453",
            )
        ],
        description="Get live Binance crypto BUY/SELL signal with RSI and SMA",
        mime_type="application/json",
    )
}

app.add_middleware(PaymentMiddlewareASGI, routes=routes, server=server)

def analyze_binance_market(symbol: str):
    url = f"https://binance.vision{symbol.upper()}&interval=1h&limit=20"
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

@app.get("/signal", summary="Get Live Crypto BUY/SELL Signal")
async def get_signal(symbol: str = Query("BTCUSDT", description="Trading pair e.g. BTCUSDT, ETHUSDT, SOLUSDT")):
    return analyze_binance_market(symbol)
