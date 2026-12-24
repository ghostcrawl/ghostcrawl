from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .checkout_request_promotion_code import CheckoutRequest_promotion_code

@dataclass
class CheckoutRequest(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The with_captcha property
    with_captcha: Optional[bool] = False
    # The with_proxy property
    with_proxy: Optional[bool] = False
    # The promotion_code property
    promotion_code: Optional[CheckoutRequest_promotion_code] = None
    # The tier property
    tier: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CheckoutRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CheckoutRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return CheckoutRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .checkout_request_promotion_code import CheckoutRequest_promotion_code

        from .checkout_request_promotion_code import CheckoutRequest_promotion_code

        fields: dict[str, Callable[[Any], None]] = {
            "promotion_code": lambda n : setattr(self, 'promotion_code', n.get_object_value(CheckoutRequest_promotion_code)),
            "tier": lambda n : setattr(self, 'tier', n.get_str_value()),
            "with_captcha": lambda n : setattr(self, 'with_captcha', n.get_bool_value()),
            "with_proxy": lambda n : setattr(self, 'with_proxy', n.get_bool_value()),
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
        writer.write_object_value("promotion_code", self.promotion_code)
        writer.write_str_value("tier", self.tier)
        writer.write_bool_value("with_captcha", self.with_captcha)
        writer.write_bool_value("with_proxy", self.with_proxy)
        writer.write_additional_data_value(self.additional_data)
    

