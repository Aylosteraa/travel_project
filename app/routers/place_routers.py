from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from app.database import engine
from typing import List
from app.schemas.place_schemas import PlaceCreate, PlaceRead, PlaceNotesUpdate, PlaceVisitedUpdate
from app.utils import check_place_exists
from sqlalchemy.orm import selectinload
from app.models import Project, Place

router = APIRouter(prefix="/projects/{project_id}/places", tags=["Places"])


@router.post("/", response_model=PlaceRead)
def add_place(project_id: int, place: PlaceCreate):
    with Session(engine) as session:
        statement = (
            select(Project)
            .where(Project.id == project_id)
            .options(selectinload(Project.places))
        )
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        if len(project.places) >= 10:
            raise HTTPException(status_code=400, detail="Project cannot have more than 10 places")

        for p in project.places:
            if p.external_id == place.external_id:
                raise HTTPException(
                    status_code=400,
                    detail="This place is already added to the project"
                )

        if not check_place_exists(place.external_id):
            raise HTTPException(status_code=400, detail="Place does not exist in ART API")

        db_place = Place(
            external_id=place.external_id,
            notes=place.notes,
            project_id=project.id
        )
        session.add(db_place)
        session.commit()
        session.refresh(db_place)

        return db_place


@router.get("/", response_model=list[PlaceRead])
def list_places(project_id: int):
    with Session(engine) as session:
        statement = (select(Project).where(Project.id == project_id).options(selectinload(Project.places)))
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        return project.places


@router.get("/{place_id}", response_model=PlaceRead)
def get_place(project_id: int, place_id: int):
    with Session(engine) as session:
        statement = (select(Project).where(Project.id == project_id).options(selectinload(Project.places)))
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        place = next((p for p in project.places if p.id == place_id), None)

        if not place:
            raise HTTPException(status_code=404, detail="Place not found in this project")

        return place


@router.put("/{place_id}/notes", response_model=PlaceRead)
def update_place_notes(project_id: int, place_id: int, data: PlaceNotesUpdate):
    with Session(engine) as session:
        statement = (
            select(Project)
            .where(Project.id == project_id)
            .options(selectinload(Project.places))
        )
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        place = next((p for p in project.places if p.id == place_id), None)
        if not place:
            raise HTTPException(status_code=404, detail="Place not found in this project")

        place.notes = data.notes
        session.add(place)
        session.commit()
        session.refresh(place)

        return place
    
    
@router.put("/{place_id}/visited", response_model=PlaceRead)
def update_place_visited(project_id: int, place_id: int, data: PlaceVisitedUpdate):
    with Session(engine) as session:
        statement = (
            select(Project)
            .where(Project.id == project_id)
            .options(selectinload(Project.places))
        )
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        place = next((p for p in project.places if p.id == place_id), None)
        if not place:
            raise HTTPException(status_code=404, detail="Place not found in this project")

        place.visited = data.visited
        session.add(place)
        session.commit()
        session.refresh(place)

        if all(p.visited for p in project.places):
            project.is_completed = True
            session.add(project)
            session.commit()

        return place