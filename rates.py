from fastapi import APIRouter, Query
import requests

router = APIRouter()

@router.api_route("/rates", methods=["GET", "POST"], summary="Get Live USD to LKR & Global Exchange Rates")
async def get_lkr_rates(base: str = Query("USD", description="Base currency code e.g. USD, EUR, GBP")):
    domain = "https://er-api.com"
    url = f"https://{domain}/v6/latest/{base.upper()}"
    data = requests.get(url, timeout=10).json()
    return {
        "base": base.upper(),
        "LKR": data["rates"].get("LKR"),
        "EUR": data["rates"].get("EUR"),
        "GBP": data["rates"].get("GBP"),
        "INR": data["rates"].get("INR")
    }
