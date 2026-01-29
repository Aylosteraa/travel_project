from fastapi import APIRouter, HTTPException
from sqlmodel import Session, select
from app.database import engine
from app.models import Project, Place
from typing import List
from app.schemas.project_schemas import ProjectCreate, ProjectRead, ProjectUpdate
from app.utils import check_place_exists
from sqlalchemy.orm import selectinload

router = APIRouter(prefix="/projects", tags=["Projects"])

@router.post("/", response_model=ProjectRead)
def create_project(project: ProjectCreate):
    if not project.places or len(project.places) == 0:
        raise HTTPException(status_code=400, detail="Project must have at least one place")

    unique_places = {}
    for p in project.places:
        if p.external_id not in unique_places:
            unique_places[p.external_id] = p

    unique_places_list = list(unique_places.values())

    if len(unique_places_list) > 10:
        raise HTTPException(status_code=400, detail="Project cannot have more than 10 places")

    for place in unique_places_list:
        if not check_place_exists(place.external_id):
            raise HTTPException(
                status_code=400,
                detail=f"Place with same id {place.external_id} does not exist in ART API"
            )

    with Session(engine) as session:
        db_project = Project(
            name=project.name,
            description=project.description,
            start_date=project.start_date,
        )
        session.add(db_project)
        session.commit()
        session.refresh(db_project)

        db_places = []
        for place in unique_places_list:
            db_place = Place(
                external_id=place.external_id,
                notes=place.notes,
                project_id=db_project.id
            )
            session.add(db_place)
            db_places.append(db_place)

        session.commit()

        db_project.places = db_places
        return db_project


@router.get("/", response_model=List[ProjectRead])
def list_projects():
    with Session(engine) as session:
        statement = select(Project).options(selectinload(Project.places))
        projects = session.exec(statement).all()
        return projects
    


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(project_id: int):
    with Session(engine) as session:
        statement = (select(Project).where(Project.id == project_id).options(selectinload(Project.places)))
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        return project

@router.put("/{project_id}", response_model=ProjectRead)
def update_project(project_id: int, project_data: ProjectUpdate):
    with Session(engine) as session:
        statement = (select(Project).where(Project.id == project_id).options(selectinload(Project.places)))
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        data = project_data.model_dump(exclude_unset=True)

        for key, value in data.items():
            setattr(project, key, value)

        session.add(project)
        session.commit()
        session.refresh(project)

        return project



@router.delete("/{project_id}")
def delete_project(project_id: int):
    with Session(engine) as session:
        statement = (select(Project).where(Project.id == project_id).options(selectinload(Project.places)))
        project = session.exec(statement).first()

        if not project:
            raise HTTPException(status_code=404, detail="Project not found")

        for place in project.places:
            if place.visited:
                raise HTTPException(
                    status_code=400,
                    detail="Cannot delete project with visited places"
                )
            
        for place in project.places:
            session.delete(place)

        session.delete(project)
        session.commit()

        return {"message": "Project deleted"}
