import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi import FastAPI
from pydantic import BaseModel
from common.logger import setup_logger
from common.otel import setup_opentelemetry
from common.chaos import ChaosMiddleware

app = FastAPI(title="Notification Service")
app.add_middleware(ChaosMiddleware)
setup_opentelemetry(app, "notification-service")
logger = setup_logger("notification-service")

class NotificationReq(BaseModel):
    user_id: str
    message: str

@app.post("/notify")
def handle_notify(req: NotificationReq):
    logger.info(f"Sending notification to user {req.user_id}: {req.message}")
    return {"status": "sent"}
