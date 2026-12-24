from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class VisualGetResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The engine property
    engine: Optional[str] = None
    # The frame_count property
    frame_count: Optional[int] = None
    # The manifest_url property
    manifest_url: Optional[str] = None
    # The status property
    status: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> VisualGetResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: VisualGetResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return VisualGetResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "engine": lambda n : setattr(self, 'engine', n.get_str_value()),
            "frame_count": lambda n : setattr(self, 'frame_count', n.get_int_value()),
            "manifest_url": lambda n : setattr(self, 'manifest_url', n.get_str_value()),
            "status": lambda n : setattr(self, 'status', n.get_str_value()),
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
        writer.write_str_value("engine", self.engine)
        writer.write_int_value("frame_count", self.frame_count)
        writer.write_str_value("manifest_url", self.manifest_url)
        writer.write_str_value("status", self.status)
        writer.write_additional_data_value(self.additional_data)
    

