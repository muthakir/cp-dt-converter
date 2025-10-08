from fastapi import FastAPI,  HTTPException, status
from app.monitors_model import Monitor, MonitorType, ClickPathScript
from app.providers import CatchPointScript,  CatchPointJsonCollection, MonitorsJsonCollection
from app.logic.converters.catchpoint import to_clickpath, convert_json_collection_to_clickPath
from motor.motor_asyncio import AsyncIOMotorClient 
from app.db_models import MonitorObject
import os 
from dotenv import load_dotenv
from uuid import UUID
from fastapi.middleware.cors import CORSMiddleware
from bson.objectid import ObjectId


MONGODB_CONNECTION_STRING = os.environ["MONGODB_CONNECTION_STRING"]

client = AsyncIOMotorClient(MONGODB_CONNECTION_STRING, uuidRepresentation= 'standard')
db = client.synthetics
monitors_collection = db.monitors
app = FastAPI()
origins = [
    "http://localhost",
    "http://localhost:5173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)



@app.get('/monitors/{monitor_id}')
async def get_monitor(monitor_id: str ) -> dict[ str, MonitorObject] : 
    
    monitor = await monitors_collection.find_one({"_id": ObjectId(monitor_id)})
    if monitor['type'] == MonitorType.Browser:
        script = ClickPathScript(**monitor.pop('script'))
        monitor['script'] = script
    return {'monitor': MonitorObject( **monitor)}

@app.post('/catchpoint/convert/')
async def convert_monitor( script: CatchPointScript ) -> MonitorObject:
    print('focus here')
    dt_monitor = await to_clickpath(script.script)
    if 'error' in dt_monitor:
        raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail= dt_monitor['error']
            )
    print(dt_monitor)
    print("end")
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
    result =  await monitors_collection.insert_one(raw_monitor.model_dump(by_alias=True))
    print('focus here')
    re = MonitorObject(id = str(result.inserted_id), **monitor)
    print(result.inserted_id)
    print(result)
    
    return re


@app.post( '/catchpoint/collection/json') 
async def convert_catchpoint_collection(catchpoint_collection: CatchPointJsonCollection)-> MonitorsJsonCollection | list: 
    print(catchpoint_collection)
    
    dt_monitors =   await convert_json_collection_to_clickPath(catchpoint_collection.monitors)
    monitors = []
    for script in  dt_monitors: 
        monitors.append(Monitor(**script))
    return monitors