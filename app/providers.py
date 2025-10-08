from pydantic import BaseModel, Field
from enum import Enum
from app.monitors_model import MonitorType
from app.monitors_model import Monitor
class CatchPointScript(BaseModel):
    name : str 
    frequancy : int = 5 
    locations : list[str]
    manuallyAssignedApps : list[str] | list = []
    script : str = Field( default='', examples=["// Step - 1\nopen(\"https://sysfos.test.com\")\nwaitForElementPresent(\"//*[@id=\\\"idp-discovery-username\\\" ]\", \"5000\")\ntypeKeys(\"//*[@id=\\\"idp-discovery-username\\\"]\", \"${username}\")\n\n// Step - 2\nclickAndWait(\"//*[@id=\\\"idp-discovery-submit\\\"]\")\ntypeKeys(\"//*[@id=\\\"okta-signin-password\\\"]\", \"${password}\")\nsetStepName(\"Login Page\")\n\n// Step - 3\nclickAndWait(\"//*[@id=\\\"okta-signin-submit\\\"]\")\nwaitForNoRequest(\"3000\")\nsetStepName(\"Authenticate\")\n\n// Step - 4\nclickAndWait(\"//html\")\npause(\"30000\")\nclick(\"//html\")\nwaitForNoRequest(\"5000\")\nwaitForElementPresent(\"//*[@data-selector=\\\"RateOfReturnEndOfMonth-card\\\"]\")\nassertElementPresent(\"//*[@data-selector=\\\"PositionExposureEndOfMonth-card\\\"]\")\nassertElementPresent(\"//*[@data-selector=\\\"PositionsEndOfMonth-card\\\"]\")\nassertElementPresent(\"//*[@data-selector=\\\"PEExposuresEndOfMonth-card\\\"]\")\nsetStepName(\"Home Page\")\n\n// Step - 5\nopen(\"https://sysfos.test.com/logout\")\n// clickAndWait(\"//*[contains(text(),\\\"Log Out\\\")]\")\nwaitForNoRequest(\"5000\")\nsetStepName(\"Logout\")\n"])
    tags : list[dict] | list = []
    type : MonitorType
    
class CatchPointJsonCollection (BaseModel):
    monitors: list[CatchPointScript ]
    
class MonitorsJsonCollection(BaseModel):
    monitors: list[Monitor] 
    

