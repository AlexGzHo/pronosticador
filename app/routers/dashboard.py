from fastapi import APIRouter

router = APIRouter()

@router.get("/dashboard")
def dashboard_page():
    return {"message": "Dashboard Page"}
