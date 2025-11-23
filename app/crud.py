from sqlalchemy.orm import Session
from . import models
import re
from rapidfuzz import fuzz


def normalize_name(name: str):
    name = name.lower()
    name = re.sub(r"[^a-z0-9\s]", " ", name)
    name = re.sub(r"\s+", " ", name).strip()
    return name


def find_person_match(db: Session, normalized_name: str, birth_date):
    candidates = db.query(models.Person).all()

    best = None
    best_score = 0

    for c in candidates:
        if not c.normalized_name:
            continue
        score = fuzz.token_sort_ratio(normalized_name, c.normalized_name)
        if score > best_score:
            best_score = score
            best = c

    if best and best_score >= 90:
        # loose DOB tolerance
        if not birth_date or not best.birth_date:
            return best
        if abs((best.birth_date - birth_date).days) <= 365:
            return best

    return None


def upsert_person(db: Session, data: dict):
    full_name = data.get("full_name")
    normalized = normalize_name(full_name)
    birth_date = data.get("birth_date")

    match = find_person_match(db, normalized, birth_date)

    # update existing
    if match:
        match.raw_json = data["raw"] or data
        match.normalized_name = normalized
        db.commit()
        db.refresh(match)
        return match, False

    # create address
    addr_id = None
    if data.get("addresses"):
        a = data["addresses"][-1]
        addr = models.Address(
            street=a.get("street"),
            city=a.get("city"),
            state=a.get("state"),
            postal_code=a.get("postal_code"),
            country=a.get("country"),
            raw=a
        )
        db.add(addr)
        db.commit()
        db.refresh(addr)
        addr_id = addr.id

    # create source
    src_id = None
    if data.get("source"):
        s = models.Source(
            source_type=data["source"].get("source_type"),
            description=data["source"].get("description"),
            raw=data["source"]
        )
        db.add(s)
        db.commit()
        db.refresh(s)
        src_id = s.id

    # create person
    p = models.Person(
        given_name=data.get("given_name"),
        family_name=data.get("family_name"),
        full_name=full_name,
        normalized_name=normalized,
        birth_date=data.get("birth_date"),
        death_date=data.get("death_date"),
        last_known_address_id=addr_id,
        source_id=src_id,
        raw_json=data.get("raw") or data
    )
    db.add(p)
    db.commit()
    db.refresh(p)
    return p, True


def ancestor_born_germany(person: models.Person):
    raw = person.raw_json or {}
    birthplace = raw.get("birthplace") or raw.get("place_of_birth")

    if birthplace and "germany" in birthplace.lower():
        return f"Ancestor born in {birthplace}"

    if person.source and person.source.raw:
        src = person.source.raw
        for v in src.values():
            if isinstance(v, str) and "germany" in v.lower():
                return "Ancestor born in Germany (from source records)"

    return None


def get_leads(db: Session, limit=100):
    people = db.query(models.Person).limit(limit).all()

    out = []
    for p in people:
        address = None
        if p.last_known_address:
            a = p.last_known_address
            parts = [a.street, a.city, a.state, a.postal_code, a.country]
            address = ", ".join([x for x in parts if x])

        out.append({
            "name": p.full_name,
            "last_known_address": address,
            "ancestor_summary": ancestor_born_germany(p)
        })

    return out
