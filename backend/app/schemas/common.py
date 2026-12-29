from typing import Literal
from pydantic import BaseModel

class RootResponse(BaseModel):
    project:str
    tagline:str
    message:str
    version:str


class HealthResponse(BaseModel):
    status:Literal["healthy"]
    service:str
    environment:str

class ErrorResponse(BaseModel):
    success:Literal[False]=False
    error:str

