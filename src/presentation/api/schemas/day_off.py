from datetime import date

from pydantic import BaseModel


class DayOffCreate(BaseModel):
    day: date


class DayOffRead(BaseModel):
    day: date
