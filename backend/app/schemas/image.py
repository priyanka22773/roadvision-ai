from datetime import datetime

from pydantic import BaseModel, ConfigDict


class ImageResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    original_name: str
    width: int
    height: int
    created_at: datetime
