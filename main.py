from fastapi import FastAPI
from fastapi_x402 import init_x402, pay

app = FastAPI()

init_x402(
    app,
    pay_to="0x23276de7209e84bfb19cfbd020212869ad32052b",
    network="base",
    facilitator_url="https://x402.org"
)

@app.get("/signal")
@pay("$0.01")
async def get_signal():
    return {"pair": "BTC/USDT", "signal": "BUY", "source": "Live Analysis"}
