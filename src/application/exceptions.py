from domain.exceptions import AppError


class PriceMismatchError(AppError):
    message = "Цена изменилась. Проверьте итог и попробуйте ещё раз."


class InvalidTokenTypeError(AppError):
    message = "This token type does not match"


class TokenValidationError(AppError):
    message = "Invalid token"


class DatabaseError(AppError):
    message = "Database failure"


class NotFoundError(AppError):
    message = "Not found"


class IntegrityConstraintError(AppError):
    message = "Resource conflict"


class InvalidDateRangeError(AppError):
    message = "Invalid date range"


class PickupDateTooSoonError(AppError):
    message = "На эту дату уже нельзя заказать. Выберите день начиная с завтрашнего."


class DayFullError(AppError):
    message = "На эту дату уже 3 заказа. Выберите другую дату."


class DayOffError(AppError):
    message = "Этот день — выходной. Выберите другую дату."


class DayOffHasOrdersError(AppError):
    message = (
        "На эту дату уже есть заказы. Сначала перенесите или отмените их, "
        "потом сделайте день выходным."
    )
