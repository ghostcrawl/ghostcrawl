from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .r_t_viewport_body import RTViewportBody

@dataclass
class RTOfferBody(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The sdp property
    sdp: Optional[str] = None
    # The token property
    token: Optional[str] = None
    # The viewport property
    viewport: Optional[RTViewportBody] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> RTOfferBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: RTOfferBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return RTOfferBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .r_t_viewport_body import RTViewportBody

        from .r_t_viewport_body import RTViewportBody

        fields: dict[str, Callable[[Any], None]] = {
            "sdp": lambda n : setattr(self, 'sdp', n.get_str_value()),
            "token": lambda n : setattr(self, 'token', n.get_str_value()),
            "viewport": lambda n : setattr(self, 'viewport', n.get_object_value(RTViewportBody)),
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
        writer.write_str_value("sdp", self.sdp)
        writer.write_str_value("token", self.token)
        writer.write_object_value("viewport", self.viewport)
        writer.write_additional_data_value(self.additional_data)
    

