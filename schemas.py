from fastapi import FastAPI
from pydantic import BaseModel

class prompt(BaseModel):
        prompt :str 
