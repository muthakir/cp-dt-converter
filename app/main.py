from fastapi import FastAPI
from app.monitors_model import Monitor, MonitorType, ClickPathScript
from app.providers import CatchPointScript
from app.logic.converters.catchpoint import to_clickpath
from motor.motor_asyncio import AsyncIOMotorClient 
from app.db_models import MonitorObject
import os 
from dotenv import load_dotenv
from uuid import UUID
load_dotenv()

MONGODB_CONNECTION_STRING = os.environ["MONGODB_CONNECTION_STRING"]

client = AsyncIOMotorClient(MONGODB_CONNECTION_STRING, uuidRepresentation= 'standard')
db = client.synthetics
monitors_collection = db.monitors



app = FastAPI()

@app.get('/monitors/{monitor_id}')
async def get_monitor(monitor_id: UUID ) -> dict[ str, MonitorObject] : 
    monitor = await monitors_collection.find_one({"_id": monitor_id})
    if monitor['type'] == MonitorType.Browser:
        script = ClickPathScript(**monitor.pop('script'))
        monitor['script'] = script
    return {'monitor': MonitorObject( **monitor)}

@app.post('/catchpoint/convert/')
async def convert_monitor( script: CatchPointScript ) -> MonitorObject:
    dt_monitor = to_clickpath(script.script)
    monitor = {
        "name": "",
        "locations": [],
        "enabled": False,
        "frequencyMin": 5,
        "manuallyAssignedApps": [],
        "script": dt_monitor,
        "tags": [],
        "type": MonitorType.Browser
    }
    raw_monitor = MonitorObject(**monitor)
    result = await monitors_collection.insert_one(raw_monitor.model_dump(by_alias=True))
    return MonitorObject(id = result.inserted_id, **monitor)

