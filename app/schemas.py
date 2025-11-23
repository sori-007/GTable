from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import date


class AddressIn(BaseModel):
    street: Optional[str]
    city: Optional[str]
    state: Optional[str]
    postal_code: Optional[str]
    country: Optional[str]


class PersonIn(BaseModel):
    given_name: Optional[str]
    family_name: Optional[str]
    full_name: str
    birth_date: Optional[date]
    death_date: Optional[date]
    addresses: Optional[List[AddressIn]] = []
    source: Optional[Dict[str, Any]] = None
    raw: Optional[Dict[str, Any]] = None


class LeadOut(BaseModel):
    name: str
    last_known_address: Optional[str]
    ancestor_summary: Optional[str]
