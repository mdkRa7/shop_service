from datetime import date

from application.exceptions import DayOffHasOrdersError, PickupDateTooSoonError
from application.interfaces import DayOffRepositoryProtocol, OrderRepositoryProtocol
from domain.services.pickup import earliest_pickup_date


def orders_word(count: int) -> str:
    if count % 10 == 1 and count % 100 != 11:
        return "заказ"
    if count % 10 in (2, 3, 4) and count % 100 not in (12, 13, 14):
        return "заказа"
    return "заказов"


class AddDayOff:
    def __init__(
        self,
        day_off_repo: DayOffRepositoryProtocol,
        order_repo: OrderRepositoryProtocol,
    ):
        self._day_off_repo = day_off_repo
        self._order_repo = order_repo

    async def execute(self, day: date):
        if day < earliest_pickup_date():
            raise PickupDateTooSoonError()

        existing = await self._day_off_repo.get_by_day(day)
        if existing is not None:
            return existing

        counts = await self._order_repo.counts_by_date_range(day, day)
        count = counts.get(day, 0)
        if count > 0:
            raise DayOffHasOrdersError(
                f"На {day.strftime('%d.%m.%Y')} уже есть {count} "
                f"{orders_word(count)}. Сначала перенесите или отмените их, "
                "потом сделайте день выходным."
            )

        return await self._day_off_repo.create({"day": day})


class RemoveDayOff:
    def __init__(self, day_off_repo: DayOffRepositoryProtocol):
        self._day_off_repo = day_off_repo

    async def execute(self, day: date) -> bool:
        return await self._day_off_repo.delete_by_day(day)
