from typing import Literal
from pydantic import BaseModel, Field, ConfigDict

class Appointment(BaseModel):
    model_config = ConfigDict(extra='forbid')
    name: str = Field(min_length=1, pattern=r'^Demo\s+\S.*$')
    department: Literal['cardiology','dermatology','general medicine','pediatrics']
    qty: int = Field(ge=1, le=10)
    date: str = Field(min_length=1)
    consent: Literal[True]

class Extracted(BaseModel):
    name: str | None = None
    department: str | None = None
    qty: int | None = None
    date: str | None = None
    consent: bool = False
