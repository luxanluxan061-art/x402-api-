from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import importlib, os, base64, json, requests

app = FastAPI(
    title="Luxan Multi-Service AI API",
    description="Real-time Crypto Signals and Currency Exchange Rates for AI Agents (x402 v2)",
    version="2.0.0"
)

WALLET_ADDRESS = "0x23276de7209e84bfb19cfbd020212860ad32052b"
USDC_BASE_ASSET = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"

# கட்டணப் பக்கங்கள் (புதிய சேவை சேர்க்கும்போது இங்கே பெயரை மட்டும் சேர்த்தால் போதும்)
PAID_PATHS = ["/signal", "/rates"]

def make_402_response(url: str):
    payload = {
        "x402Version": 2,
        "error": "Payment Required",
        "resource": {"url": url, "mimeType": "application/json"},
        "accepts": [{
            "scheme": "exact",
            "network": "eip155:8453",
            "amount": "10000",
            "maxAmountRequired": "10000",
            "asset": USDC_BASE_ASSET,
            "payTo": WALLET_ADDRESS,
            "maxTimeoutSeconds": 60,
            "extra": {"name": "USD Coin", "version": "2"}
        }]
    }
    encoded = base64.b64encode(json.dumps(payload).encode()).decode()
    return JSONResponse(
        status_code=402,
        content=payload,
        headers={"PAYMENT-REQUIRED": encoded, "Access-Control-Expose-Headers": "PAYMENT-REQUIRED"}
    )

@app.middleware("http")
async def x402_payment_gate(request: Request, call_next):
    if request.url.path in PAID_PATHS:
        payment_header = request.headers.get("PAYMENT-SIGNATURE") or request.headers.get("X-PAYMENT")
        if not payment_header:
            return make_402_response(str(request.url))
        verify_url = "https://x402.org" + "/facilitator/verify"
        res = requests.post(verify_url, json={"paymentHeader": payment_header}, timeout=15)
        if res.status_code != 200:
            return make_402_response(str(request.url))
    return await call_next(request)

for file in os.listdir("."):
    if file.endswith(".py") and file != "main.py":
        module = importlib.import_module(file[:-3])
        if hasattr(module, "router"):
            app.include_router(module.router)

@app.get("/", openapi_extra={"security": []})
async def home():
    return {"service": "Luxan Multi-Service x402 API", "endpoints": PAID_PATHS}
