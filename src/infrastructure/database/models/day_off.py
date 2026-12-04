from datetime import date

from sqlalchemy import Date
from sqlalchemy.orm import Mapped, mapped_column

from infrastructure.database import Base

from .mixins import CreatedAtMixin


class DayOff(CreatedAtMixin, Base):
    __tablename__ = "day_offs"

    day: Mapped[date] = mapped_column(Date, primary_key=True)
