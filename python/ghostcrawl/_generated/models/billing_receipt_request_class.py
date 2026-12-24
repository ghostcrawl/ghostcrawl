from enum import Enum

class BillingReceipt_request_class(str, Enum):
    Standard = "standard",
    Premium = "premium",

