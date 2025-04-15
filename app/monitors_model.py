from pydantic import BaseModel
from enum import Enum

class MonitorType(str, Enum): 
    Browser : str = 'BROWSER'
    HTTP : str = 'HTTP'
    
class ValidationTypeType(str, Enum):
    content_match = "content_match"
    element_match = "element_match"

class RequestHeaders(BaseModel): 
    name : str 
    value : str 

class RequestConfiguration(BaseModel): 
    userAgent : str | None = None 
    followRedirects : bool | None = True
    requestHeaders : list[RequestHeaders] | None = None 

class ValidationRule(BaseModel): 
    type : str 
    passIfFound : bool = True
    value : str 

class RequestValidation(BaseModel): 
    rules : list[ValidationRule] | None = None 

class Request(BaseModel): 
    description : str | None = None 
    url : str 
    method : str | None = None
    requestBody : str
    validation : RequestValidation | None = None 
    configuration : RequestConfiguration | None = None
    preProcessingScript : str | None = None
    postProcessingScript : str | None = None 
    

class HTTPMonitorScript(BaseModel):
    version : str = "1.0"
    requests : list = []



class LocatorsType(BaseModel):
    type : str 
    value : str

class TargetType(BaseModel): 
    window : str | None = None 
    locators : list[LocatorsType] | None = None 
    
class ValidationType(BaseModel): 
    type : ValidationTypeType
    match : str | None 
    isRegex : bool | None = False
    failIfFound : bool = False
    target : TargetType | None = None 
    
class WaitCondition(BaseModel): 
    waitfor: str 
    milliseconds: int | None = None 
    timeoutInMilliseconds : int | None = None 
    validation : list[ValidationType | None ] = []

class PlainAuth(BaseModel): 
    type : str | None = 'http_authentication'
    username : str
    password : str 
    masked : bool | None = None 

class CredentialField(str, Enum): 
    username : str = "username"
    password : str = "password"
    
class Credential(BaseModel): 
    id : str 
    credentialField : CredentialField
    

    
    
class SecureAuth(BaseModel):
    type : str | None = "http_authentication"
    credits : Credential
    domain : str | None = None 
    authServerAllowlist : str | None = None 
    
    
class NavigateEvent(BaseModel):
    type : str = 'navigate'
    url : str = ''
    description : str = ''
    wait: WaitCondition | None = None 
    validate: list[ValidationType] | None = None 
    target : TargetType | None = None
    authentication : PlainAuth | SecureAuth | None = None 

class InterActionType(str, Enum): 
    click : str = 'click'
    tap : str = 'tap'
    
class InterActionEvent(BaseModel): 
    type: InterActionType
    description : str
    button : int = 0
    
    wait : WaitCondition | None = None
    target : TargetType | None = None 
    
class JavaScriptEvent (BaseModel): 
    type : str = 'javascript'
    description : str 
    javaScript : str 
    wait : WaitCondition | None = None
    target : TargetType | None = None
    validate : list[ValidationType] | None = None
    
    

class ListOptions (BaseModel): 
    index : int 
    value : str | None = None
    
class SelectOptionEvent(BaseModel): 
    type : str = 'selectOption'
    description : str 
    selections : list[ListOptions]
    wait : WaitCondition
    validate : list[ValidationType] | None = None
    target : TargetType | None = None
    
    
    
class RequestCookie(BaseModel):
    name : str 
    value : str 
    domain : str 
    path : str 
    
class CookieEvent(BaseModel):
    type : str = 'cookie'
    description : str 
    cookies : list[RequestCookie]
    
class KeystrokesEvent(BaseModel): 
    type : str = 'keystrokes'
    description : str 
    textValue : str 
    masked : bool
    simulateBlurEvent : bool 
    wait : WaitCondition | None = None 
    validate : list[ValidationType] | None = None 
    target : TargetType | None = None

class CustomDevice(BaseModel): 
    mobile : bool = False
    touchEnabled : bool = False
    width : int 
    height : int 
    scaleFactor : int

class PredefinedDevice(BaseModel): 
    deviceName : str 
    orientation : str

class Device(Enum): 
    customDevice : CustomDevice 
    predefinedDevice : PredefinedDevice

class BandwidthOptions(BaseModel): 
    latancy : int 
    download : int 
    upload : int 

class PredefinedBandwidth(BaseModel): 
    networkType : str

class Bandwidth(Enum): 
    bandwidthOptions : BandwidthOptions 
    predefinedBandwidth : PredefinedBandwidth
    
    
class ScriptConfig(BaseModel): 
    userAgent : str | None = None 
    device : Device | None = None 
    bandwidth : Bandwidth | None 
    requestHeaders : RequestHeaders | None = None 
    cookies : RequestCookie

    
class ClickPathScript(BaseModel): 
    configuration : ScriptConfig | None = None 
    version : str = '1.0'
    type : str = "clickpath"
    events : list[NavigateEvent | InterActionEvent | SelectOptionEvent | CookieEvent | KeystrokesEvent | JavaScriptEvent]


    
class Monitor(BaseModel):
    name : str  = ''
    locations : list[str] | None = []
    enabled : bool = False
    frequencyMin : int | None = None 
    manuallyAssignedApps : list[str | None] = []
    script : ClickPathScript | HTTPMonitorScript
    tags : list[dict | None] = []
    type : MonitorType
     