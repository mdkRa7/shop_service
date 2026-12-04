from datetime import date

from pydantic import BaseModel


class DayAvailabilityBase(BaseModel):
    day: date
    is_available: bool
    free_slots: int
    is_day_off: bool = False
    orders_count: int = 0


class DayAvailabilityRead(DayAvailabilityBase):
    pass
