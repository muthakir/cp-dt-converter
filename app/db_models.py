from pydantic import BaseModel, Field
from app.monitors_model import Monitor
from uuid import UUID, uuid4
class MonitorObject(Monitor):
    id : UUID = Field(default_factory=uuid4, alias="_id")
