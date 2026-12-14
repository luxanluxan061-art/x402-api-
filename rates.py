from fastapi import APIRouter
import requests

router = APIRouter()

@router.api_route("/rates", methods=["GET", "POST"], summary="Get Live USD to LKR & Global Exchange Rates")
async def get_lkr_rates():
    url = "https://" + "https://er-api.com"
    data = requests.get(url, timeout=10).json()
    return {
        "base": "USD",
        "LKR": data["rates"].get("LKR"),
        "EUR": data["rates"].get("EUR"),
        "GBP": data["rates"].get("GBP"),
        "INR": data["rates"].get("INR")
    }
