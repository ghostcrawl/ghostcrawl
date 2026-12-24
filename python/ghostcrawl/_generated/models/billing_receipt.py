from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .billing_receipt_balance_remaining import BillingReceipt_balance_remaining
    from .billing_receipt_max_credits import BillingReceipt_max_credits
    from .billing_receipt_request_class import BillingReceipt_request_class
    from .billing_receipt_request_id import BillingReceipt_request_id

@dataclass
class BillingReceipt(AdditionalDataHolder, Parsable):
    """
    Per-request credit receipt (H1). Credits only, never USD.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    from .billing_receipt_request_class import BillingReceipt_request_class

    # Credit class the request was billed at.
    request_class: Optional[BillingReceipt_request_class] = BillingReceipt_request_class("standard")
    # Remaining credit balance when known; null when not derivable on this path (see GET /v1/me/usage).
    balance_remaining: Optional[BillingReceipt_balance_remaining] = None
    # Public credits debited for this request (0 on failure/rejection).
    credits_charged: Optional[float] = None
    # Caller-authorized cap, echoed when supplied.
    max_credits: Optional[BillingReceipt_max_credits] = None
    # Request id correlating the receipt, webhook and usage rows.
    request_id: Optional[BillingReceipt_request_id] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> BillingReceipt:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: BillingReceipt
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return BillingReceipt()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .billing_receipt_balance_remaining import BillingReceipt_balance_remaining
        from .billing_receipt_max_credits import BillingReceipt_max_credits
        from .billing_receipt_request_class import BillingReceipt_request_class
        from .billing_receipt_request_id import BillingReceipt_request_id

        from .billing_receipt_balance_remaining import BillingReceipt_balance_remaining
        from .billing_receipt_max_credits import BillingReceipt_max_credits
        from .billing_receipt_request_class import BillingReceipt_request_class
        from .billing_receipt_request_id import BillingReceipt_request_id

        fields: dict[str, Callable[[Any], None]] = {
            "balance_remaining": lambda n : setattr(self, 'balance_remaining', n.get_object_value(BillingReceipt_balance_remaining)),
            "credits_charged": lambda n : setattr(self, 'credits_charged', n.get_float_value()),
            "max_credits": lambda n : setattr(self, 'max_credits', n.get_object_value(BillingReceipt_max_credits)),
            "request_class": lambda n : setattr(self, 'request_class', n.get_enum_value(BillingReceipt_request_class)),
            "request_id": lambda n : setattr(self, 'request_id', n.get_object_value(BillingReceipt_request_id)),
        }
        return fields
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value("balance_remaining", self.balance_remaining)
        writer.write_float_value("credits_charged", self.credits_charged)
        writer.write_object_value("max_credits", self.max_credits)
        writer.write_enum_value("request_class", self.request_class)
        writer.write_object_value("request_id", self.request_id)
        writer.write_additional_data_value(self.additional_data)
    

