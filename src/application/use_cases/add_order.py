from dataclasses import asdict, fields
from decimal import Decimal

from application.dtos import CreateOrderDTO, OutputOrderDTO
from application.exceptions import (
    DayFullError,
    DayOffError,
    PickupDateTooSoonError,
    PriceMismatchError,
)
from application.interfaces import (
    ActiveRepositoryProtocol,
    DayOffRepositoryProtocol,
    OrderRepositoryProtocol,
    RecipeRepositoryProtocol,
)
from domain.constants import MAX_ORDERS_PER_DAY
from domain.enums import OrderStatus
from domain.services import calculate_total_price
from domain.services.pickup import earliest_pickup_date


class AddOrder:
    def __init__(
        self,
        order_repo: OrderRepositoryProtocol,
        decoration_repo: ActiveRepositoryProtocol,
        filling_repo: ActiveRepositoryProtocol,
        recipe_repo: RecipeRepositoryProtocol,
        day_off_repo: DayOffRepositoryProtocol,
    ):
        self._order_repo = order_repo
        self._decoration_repo = decoration_repo
        self._filling_repo = filling_repo
        self._recipe_repo = recipe_repo
        self._day_off_repo = day_off_repo

    async def execute(self, dto: CreateOrderDTO) -> OutputOrderDTO:
        if dto.pickup_date < earliest_pickup_date():
            raise PickupDateTooSoonError()

        if await self._day_off_repo.get_by_day(dto.pickup_date) is not None:
            raise DayOffError()

        counts = await self._order_repo.counts_by_date_range(
            dto.pickup_date, dto.pickup_date
        )
        if counts.get(dto.pickup_date, 0) >= MAX_ORDERS_PER_DAY:
            raise DayFullError()

        decoration_price = Decimal("0")

        if dto.recipe_id is not None:
            recipe = await self._recipe_repo.get_active_by_id(dto.recipe_id)

            price_per_kg = recipe.price

        else:
            filling = await self._filling_repo.get_active_by_id(dto.filling_id)

            price_per_kg = filling.price_per_kg

            if dto.decoration_id is not None:
                decoration = await self._decoration_repo.get_active_by_id(
                    dto.decoration_id
                )
                decoration_price = decoration.price

        total_price = calculate_total_price(
            weight_kg=dto.weight_kg,
            price_per_kg=price_per_kg,
            decoration=decoration_price,
        )

        if total_price != dto.expected_price:
            raise PriceMismatchError()

        data = asdict(dto)
        data.pop("expected_price")
        data.update(
            status=OrderStatus.NEW,
            total_price=total_price,
        )

        order = await self._order_repo.create(data)

        return OutputOrderDTO(
            **{f.name: getattr(order, f.name) for f in fields(OutputOrderDTO)}
        )


# class AddOrder:
#     def __init__(
#         self,
#         order_repo: OrderRepositoryProtocol,
#         decoration_repo: ActiveRepositoryProtocol,
#         filling_repo: ActiveRepositoryProtocol,
#     ):
#         self._order_repo = order_repo
#         self._decoration_repo = decoration_repo
#         self._filling_repo = filling_repo
#
#     async def execute(self, dto: CreateOrderDTO) -> OutputOrderDTO:
#         if dto.pickup_date < earliest_pickup_date():
#             raise PickupDateTooSoonError()
#
#         counts = await self._order_repo.counts_by_date_range(
#             dto.pickup_date, dto.pickup_date
#         )
#         if counts.get(dto.pickup_date, 0) >= MAX_ORDERS_PER_DAY:
#             raise DayFullError()
#
#         decoration = 0
#         if dto.decoration_id is not None:
#             decoration = await self._decoration_repo.get_active_by_id(dto.decoration_id)
#         filling = await self._filling_repo.get_active_by_id(dto.filling_id)
#         total_price = calculate_total_price(
#             weight_kg=dto.weight_kg,
#             decoration=getattr(decoration, "price", 0),
#             price_per_kg=filling.price_per_kg,
#         )
#         if total_price != dto.expected_price:
#             raise PriceMismatchError()
#
#         data = asdict(dto)
#         data.pop("expected_price")
#         data.update(status=OrderStatus.NEW, total_price=total_price)
#         order = await self._order_repo.create(data)
#         return OutputOrderDTO(
#             **{f.name: getattr(order, f.name) for f in fields(OutputOrderDTO)}
#         )
