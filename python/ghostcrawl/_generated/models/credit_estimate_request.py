from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .credit_estimate_request_byte_cap import CreditEstimateRequest_byte_cap
    from .credit_estimate_request_routing_mode import CreditEstimateRequest_routing_mode
    from .credit_estimate_request_verb import CreditEstimateRequest_verb

@dataclass
class CreditEstimateRequest(AdditionalDataHolder, Parsable):
    """
    POST /v1/credits/estimate body (H1 public credit estimator).
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The request_class property
    request_class: Optional[str] = "auto"
    # The url_count property
    url_count: Optional[int] = 1
    # The byte_cap property
    byte_cap: Optional[CreditEstimateRequest_byte_cap] = None
    # The routing_mode property
    routing_mode: Optional[CreditEstimateRequest_routing_mode] = None
    # The verb property
    verb: Optional[CreditEstimateRequest_verb] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CreditEstimateRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CreditEstimateRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return CreditEstimateRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .credit_estimate_request_byte_cap import CreditEstimateRequest_byte_cap
        from .credit_estimate_request_routing_mode import CreditEstimateRequest_routing_mode
        from .credit_estimate_request_verb import CreditEstimateRequest_verb

        from .credit_estimate_request_byte_cap import CreditEstimateRequest_byte_cap
        from .credit_estimate_request_routing_mode import CreditEstimateRequest_routing_mode
        from .credit_estimate_request_verb import CreditEstimateRequest_verb

        fields: dict[str, Callable[[Any], None]] = {
            "byte_cap": lambda n : setattr(self, 'byte_cap', n.get_object_value(CreditEstimateRequest_byte_cap)),
            "request_class": lambda n : setattr(self, 'request_class', n.get_str_value()),
            "routing_mode": lambda n : setattr(self, 'routing_mode', n.get_object_value(CreditEstimateRequest_routing_mode)),
            "url_count": lambda n : setattr(self, 'url_count', n.get_int_value()),
            "verb": lambda n : setattr(self, 'verb', n.get_object_value(CreditEstimateRequest_verb)),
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
        writer.write_object_value("byte_cap", self.byte_cap)
        writer.write_str_value("request_class", self.request_class)
        writer.write_object_value("routing_mode", self.routing_mode)
        writer.write_int_value("url_count", self.url_count)
        writer.write_object_value("verb", self.verb)
        writer.write_additional_data_value(self.additional_data)
    

