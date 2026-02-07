from fastapi import APIRouter

router = APIRouter()

@router.post("/api/analyze/{match_id}")
def analyze_match(match_id: str):
    return {"message": f"Analyzing match {match_id}"}
