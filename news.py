from fastapi import APIRouter, Query
import requests

router = APIRouter()

@router.api_route("/news", methods=["GET", "POST"], summary="Get Top Live Tech & AI News Headlines")
async def get_tech_news(limit: int = Query(5, ge=1, le=15, description="Number of top stories (1-15)")):
    hn_host = "https://firebaseio.com"
    base_url = f"https://{hn_host}/v0"
    top_ids = requests.get(f"{base_url}/topstories.json", timeout=10).json()[:limit]
    
    stories = []
    for item_id in top_ids:
        item = requests.get(f"{base_url}/item/{item_id}.json", timeout=10).json()
        if item and "title" in item:
            stories.append({
                "title": item.get("title"),
                "url": item.get("url", f"https://ycombinator.com{item_id}"),
                "score": item.get("score", 0),
                "by": item.get("by")
            })
            
    return {
        "category": "Top Live Technology & AI News",
        "count": len(stories),
        "articles": stories
    }
