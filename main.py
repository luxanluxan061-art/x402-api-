from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
import importlib.util, os, base64, json, requests

app = FastAPI(
    title="Luxan Multi-Service AI API",
    description="Real-time Crypto Signals and Currency Exchange Rates for AI Agents (x402 v2)",
    version="2.0.0"
)

WALLET_ADDRESS = "0x23276de7209e84bfb19cfbd020212860ad32052b"
USDC_BASE_ASSET = "0x833589fCD6eDb6E08f4c7C32D4f71b54bdA02913"
PAID_PATHS = ["/signal", "/rates", "/news"]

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

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

for filename in ["crypto_signal.py", "rates.py", "news.py"]:

    filepath = os.path.join(BASE_DIR, filename)
    if os.path.exists(filepath):
        spec = importlib.util.spec_from_file_location(filename[:-3], filepath)
        if spec and spec.loader:
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            app.include_router(mod.router)

@app.get("/", openapi_extra={"security": []})
async def home():
    return {"service": "Luxan Multi-Service x402 API", "endpoints": PAID_PATHS}
