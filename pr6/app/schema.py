from typing import List, Literal, Optional
from pydantic import BaseModel, Field
Topic = Literal['delivery','payment','returns','warranty','product','support','other']
class SourceRef(BaseModel):
    number:int
    document:str
    section:str
    date:str
class AssistantResponse(BaseModel):
    answer:str
    source_numbers:List[int]=Field(default_factory=list)
    found:bool
    topic:Topic='other'
    needs_clarification:bool=False
    escalate_to_operator:bool=False
    order_number:Optional[str]=None
