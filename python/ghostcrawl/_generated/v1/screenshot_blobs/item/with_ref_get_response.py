from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class WithRefGetResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The created_at property
    created_at: Optional[str] = None
    # The page_url_host property
    page_url_host: Optional[str] = None
    # The png_base64 property
    png_base64: Optional[str] = None
    # The ref property
    ref: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> WithRefGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: WithRefGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return WithRefGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "created_at": lambda n : setattr(self, 'created_at', n.get_str_value()),
            "page_url_host": lambda n : setattr(self, 'page_url_host', n.get_str_value()),
            "png_base64": lambda n : setattr(self, 'png_base64', n.get_str_value()),
            "ref": lambda n : setattr(self, 'ref', n.get_str_value()),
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
        writer.write_str_value("created_at", self.created_at)
        writer.write_str_value("page_url_host", self.page_url_host)
        writer.write_str_value("png_base64", self.png_base64)
        writer.write_str_value("ref", self.ref)
        writer.write_additional_data_value(self.additional_data)
    

