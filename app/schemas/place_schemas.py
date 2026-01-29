from pydantic import BaseModel, ConfigDict
from typing import Optional

class PlaceBase(BaseModel):
    external_id: int
    notes: Optional[str] = None

    model_config = ConfigDict(from_attributes=True)


class PlaceCreate(PlaceBase):
    pass


class PlaceNotesUpdate(BaseModel):
    notes: str


class PlaceVisitedUpdate(BaseModel):
    visited: bool
    

class PlaceRead(PlaceBase):
    id: int
    visited: bool
    project_id: int

    model_config = ConfigDict(from_attributes=True)
