from sqlmodel import SQLModel, Field, Relationship
from typing import Optional, List
from datetime import date

class Project(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    description: Optional[str] = None
    start_date: Optional[date] = None
    is_completed: bool = False

    places: List["Place"] = Relationship(back_populates="project")


class Place(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    external_id: int
    notes: Optional[str] = None
    visited: bool = False

    project_id: int = Field(foreign_key="project.id")
    project: Optional[Project] = Relationship(back_populates="places")
