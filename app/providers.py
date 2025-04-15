from pydantic import BaseModel
from enum import Enum
from app.monitors_model import MonitorType

class CatchPointScript(BaseModel):
    name : str 
    freq : int = 5 
    locations : list[str]
    manuallyAssignedApps : list[str]
    script : str
    tags : list[dict]
    type : MonitorType