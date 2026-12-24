from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .credit_estimate_request_routing_mode_member1 import CreditEstimateRequest_routing_modeMember1

@dataclass
class CreditEstimateRequest_routing_mode(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes CreditEstimateRequest_routing_modeMember1, str
    """
    # Composed type representation for type CreditEstimateRequest_routing_modeMember1
    credit_estimate_request_routing_mode_member1: Optional[CreditEstimateRequest_routing_modeMember1] = None
    # Composed type representation for type str
    string: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CreditEstimateRequest_routing_mode:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CreditEstimateRequest_routing_mode
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = CreditEstimateRequest_routing_mode()
        if string_value := parse_node.get_str_value():
            result.string = string_value
        else:
            from .credit_estimate_request_routing_mode_member1 import CreditEstimateRequest_routing_modeMember1

            result.credit_estimate_request_routing_mode_member1 = CreditEstimateRequest_routing_modeMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .credit_estimate_request_routing_mode_member1 import CreditEstimateRequest_routing_modeMember1

        if self.credit_estimate_request_routing_mode_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.credit_estimate_request_routing_mode_member1)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.string:
            writer.write_str_value(None, self.string)
        else:
            writer.write_object_value(None, self.credit_estimate_request_routing_mode_member1)
    

