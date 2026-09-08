from typing import TypedDict
from .schemas import PresentationPlan

class PPTState(TypedDict, total=False):
    user_request : str 
    presentation_plan : PresentationPlan | None  
    slide_count : int 
    output_path : str 
