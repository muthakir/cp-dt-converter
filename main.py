from fastapi import FastAPI
from monitors_model import Monitor, MonitorType
from providers import CatchPointScript
from logic.converters.catchpoint import to_clickpath
from json import dumps
app = FastAPI()

@app.get('/monitors/monitor_id')
async def get_monitor(monitor_id: int) -> Monitor : 
    return {'monitor': Monitor()}

@app.post('/catchpoint/convert/')
def convert_monitor( script: CatchPointScript ) -> Monitor:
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
    # return monitor
    return Monitor(**monitor)