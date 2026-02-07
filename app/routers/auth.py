from fastapi import APIRouter

router = APIRouter()

@router.get("/login")
def login_page():
    return {"message": "Login Page"}

@router.post("/auth/token")
def login_token():
    return {"message": "Token Endpoint"}
