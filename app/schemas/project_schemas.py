from pydantic import BaseModel, ConfigDict
from datetime import date
from typing import Optional, List
from app.schemas.place_schemas import PlaceCreate, PlaceRead

class ProjectBase(BaseModel):
    name: str
    description: Optional[str] = None
    start_date: Optional[date] = None

    model_config = ConfigDict(from_attributes=True)


class ProjectCreate(ProjectBase):
    places: List[PlaceCreate] 


class ProjectUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    start_date: Optional[date] = None


class ProjectRead(ProjectBase):
    id: int
    is_completed: bool
    places: List[PlaceRead] = []

    model_config = ConfigDict(from_attributes=True)
