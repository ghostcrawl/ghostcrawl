from enum import Enum

class GetPeriodQueryParameterType(str, Enum):
    Day = "day",
    Week = "week",
    Month = "month",

