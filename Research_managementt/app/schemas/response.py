from typing import Any
from pydantic import BaseModel
from datetime import datetime, timezone

class StandardResponse(BaseModel):
    statusCode: int
    message: str
    data: Any | None = None
    error: Any | None = None
    timestamp: str = datetime.now(timezone.utc).isoformat()