import sys
import os

# Ensure common is in path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
from common.logger import setup_logger
from common.otel import setup_opentelemetry
from common.chaos import ChaosMiddleware
import uuid

app = FastAPI(title="User Service")
app.add_middleware(ChaosMiddleware)
setup_opentelemetry(app, "user-service")
logger = setup_logger("user-service")

class User(BaseModel):
    id: str = ""
    username: str
    password: str

# Mock Database
DB = {
    "1": {"id": "1", "username": "admin", "password": "password"},
    "2": {"id": "2", "username": "suyash", "password": "password"}
}

@app.get("/users", response_model=List[User])
def get_users():
    logger.info("Fetching all users")
    return list(DB.values())

@app.get("/users/{user_id}", response_model=User)
def get_user(user_id: str):
    user = DB.get(user_id)
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return user

@app.get("/users/name/{username}", response_model=User)
def get_user_by_name(username: str):
    logger.info(f"Fetching user by name: {username}")
    for user in DB.values():
        if user["username"] == username:
            return user
    raise HTTPException(status_code=404, detail="User not found")

@app.post("/users", response_model=User)
def create_user(user: User):
    new_id = str(uuid.uuid4())
    user.id = new_id
    DB[new_id] = user.model_dump()
    logger.info(f"Created user {new_id}")
    return user
