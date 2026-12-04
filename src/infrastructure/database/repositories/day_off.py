from datetime import date

from sqlalchemy import select

from infrastructure.database.models import DayOff

from .base import BaseRepository


class DayOffRepository(BaseRepository[DayOff]):
    model = DayOff

    async def get_by_day(self, day: date) -> DayOff | None:
        with self._db_errors("get_by_day"):
            return await self._session.get(self.model, day)

    async def get_range(self, date_from: date, date_to: date) -> list[DayOff]:
        with self._db_errors("get_range"):
            stmt = (
                select(self.model)
                .where(self.model.day.between(date_from, date_to))
                .order_by(self.model.day)
            )
            result = await self._session.scalars(stmt)
            return list(result)

    async def delete_by_day(self, day: date) -> bool:
        obj = await self.get_by_day(day)
        if obj is None:
            return False
        await self.delete(obj)
        return True
