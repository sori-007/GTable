from sqlalchemy import Column, Integer, String, Date, Text, ForeignKey, JSON, DateTime, func
from sqlalchemy.orm import relationship
from .database import Base


class Person(Base):
    __tablename__ = "persons"

    id = Column(Integer, primary_key=True, index=True)
    given_name = Column(String, index=True)
    family_name = Column(String, index=True)
    full_name = Column(String, index=True)
    normalized_name = Column(String, index=True)

    birth_date = Column(Date, nullable=True, index=True)
    death_date = Column(Date, nullable=True)

    last_known_address_id = Column(Integer, ForeignKey("addresses.id"))
    source_id = Column(Integer, ForeignKey("sources.id"))

    raw_json = Column(JSON)

    last_known_address = relationship("Address")
    source = relationship("Source")
    relationships = relationship("Relationship", back_populates="person")


class Relationship(Base):
    __tablename__ = "relationships"

    id = Column(Integer, primary_key=True, index=True)
    person_id = Column(Integer, ForeignKey("persons.id"))
    related_person_id = Column(Integer, ForeignKey("persons.id"))

    relation_type = Column(String)
    meta_data = Column(JSON)   # FIXED (was metadata)

    person = relationship("Person", foreign_keys=[person_id], back_populates="relationships")


class Source(Base):
    __tablename__ = "sources"

    id = Column(Integer, primary_key=True, index=True)
    source_type = Column(String)
    description = Column(Text)
    raw = Column(JSON)


class Address(Base):
    __tablename__ = "addresses"

    id = Column(Integer, primary_key=True, index=True)
    street = Column(String)
    city = Column(String)
    state = Column(String)
    postal_code = Column(String)
    country = Column(String)
    raw = Column(JSON)


class RawData(Base):
    __tablename__ = "raw_data"

    id = Column(Integer, primary_key=True, index=True)
    source_type = Column(String)
    payload = Column(JSON)
    ingested_at = Column(DateTime, server_default=func.now())


class ProcessingJob(Base):
    __tablename__ = "processing_jobs"

    id = Column(Integer, primary_key=True, index=True)
    job_type = Column(String)
    status = Column(String, default="pending")

    started_at = Column(DateTime, nullable=True)
    finished_at = Column(DateTime, nullable=True)

    meta_data = Column(JSON)   # FIXED (was metadata)
