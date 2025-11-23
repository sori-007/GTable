import json
from app.database import SessionLocal, engine
from app import models, crud
from dateutil import parser as dateparser
import sys


def convert(record):
    birth_date = None
    if record.get("birth_date"):
        try:
            birth_date = dateparser.parse(record["birth_date"]).date()
        except:
            pass

    return {
        "given_name": record.get("given_name"),
        "family_name": record.get("family_name"),
        "full_name": record.get("full_name") or record.get("name"),
        "birth_date": birth_date,
        "death_date": None,
        "addresses": record.get("addresses", []),
        "source": {"source_type": record.get("source_type"), "description": record.get("source")},
        "raw": record
    }


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python ingest.py file.json [...]")
        sys.exit(1)

    models.Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        for file_path in sys.argv[1:]:
            data = json.load(open(file_path, "r", encoding="utf-8"))
            records = data if isinstance(data, list) else [data]

            for r in records:
                normalized = convert(r)
                p, created = crud.upsert_person(db, normalized)
                print(("Created" if created else "Updated"), p.full_name)
    finally:
        db.close()
