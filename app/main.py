from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from .database import SessionLocal, engine
from . import models, schemas, crud

models.Base.metadata.create_all(engine)

app = FastAPI(title="Genealogy Processing Engine")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.post("/ingest/person", response_model=schemas.LeadOut)
def ingest_person(payload: schemas.PersonIn, db: Session = Depends(get_db)):
    p, _ = crud.upsert_person(db, payload.dict())
    return {
        "name": p.full_name,
        "last_known_address": None if not p.last_known_address else ", ".join(
            [x for x in [
                p.last_known_address.street,
                p.last_known_address.city,
                p.last_known_address.state,
                p.last_known_address.postal_code,
                p.last_known_address.country] if x]
        ),
        "ancestor_summary": crud.ancestor_born_germany(p)
    }


@app.get("/leads")
def leads(limit: int = 100, db: Session = Depends(get_db)):
    return crud.get_leads(db, limit)
