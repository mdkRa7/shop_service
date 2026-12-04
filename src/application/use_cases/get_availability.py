from datetime import date, timedelta

from application.dtos import DayAvailabilityDTO
from application.exceptions import InvalidDateRangeError
from application.interfaces import DayOffRepositoryProtocol, OrderRepositoryProtocol
from domain.constants import MAX_CALENDAR_RANGE_DAYS, MAX_ORDERS_PER_DAY
from domain.services.pickup import earliest_pickup_date


class GetAvailability:
    def __init__(
        self,
        order_repo: OrderRepositoryProtocol,
        day_off_repo: DayOffRepositoryProtocol,
    ):
        self._order_repo = order_repo
        self._day_off_repo = day_off_repo

    async def execute(self, date_from: date, date_to: date) -> list[DayAvailabilityDTO]:
        if date_from > date_to or (date_to - date_from).days > MAX_CALENDAR_RANGE_DAYS:
            raise InvalidDateRangeError()

        counts = await self._order_repo.counts_by_date_range(date_from, date_to)
        day_offs = await self._day_off_repo.get_range(date_from, date_to)
        day_off_days = {item.day for item in day_offs}
        earliest = earliest_pickup_date()

        result = []
        for i in range((date_to - date_from).days + 1):
            day = date_from + timedelta(days=i)
            booked = counts.get(day, 0)
            is_day_off = day in day_off_days
            free_slots = (
                0
                if day < earliest or is_day_off
                else max(0, MAX_ORDERS_PER_DAY - booked)
            )
            result.append(
                DayAvailabilityDTO(
                    day=day,
                    free_slots=free_slots,
                    is_available=free_slots > 0,
                    is_day_off=is_day_off,
                    orders_count=booked,
                )
            )
        return result
