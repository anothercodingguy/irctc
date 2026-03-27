import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import httpx
import jwt
from datetime import datetime, timedelta
from common.logger import setup_logger
from common.otel import setup_opentelemetry
from common.chaos import ChaosMiddleware

app = FastAPI(title="Auth Service")
app.add_middleware(ChaosMiddleware)
setup_opentelemetry(app, "auth-service")
logger = setup_logger("auth-service")

SECRET_KEY = "my_super_secret_key"
USER_SERVICE_URL = os.getenv("USER_SERVICE_URL", "http://user-service:8000")

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    token: str

@app.post("/login", response_model=TokenResponse)
async def login(req: LoginRequest):
    logger.info(f"Attempting login for user: {req.username}")
    async with httpx.AsyncClient() as client:
        try:
            resp = await client.get(f"{USER_SERVICE_URL}/users/name/{req.username}")
            if resp.status_code != 200:
                logger.warning(f"User not found: {req.username}")
                raise HTTPException(status_code=401, detail="Invalid username or password")
                
            user_data = resp.json()
            if user_data["password"] != req.password:
                logger.warning(f"Invalid password for {req.username}")
                raise HTTPException(status_code=401, detail="Invalid username or password")
                
            token_data = {
                "sub": user_data["id"],
                "exp": datetime.utcnow() + timedelta(hours=24)
            }
            token = jwt.encode(token_data, SECRET_KEY, algorithm="HS256")
            logger.info("Login successful")
            return {"token": token}
        except httpx.RequestError as e:
            logger.error(f"Error contacting user-service: {e}")
            raise HTTPException(status_code=500, detail="Internal Service Error")
            
@app.get("/verify")
def verify_token(token: str):
    logger.info("Verifying token")
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return {"valid": True, "user_id": payload["sub"]}
    except jwt.ExpiredSignatureError:
        logger.warning("Expired token")
        raise HTTPException(status_code=401, detail="Token expired")
    except jwt.InvalidTokenError:
        logger.warning("Invalid token")
        raise HTTPException(status_code=401, detail="Invalid token")
