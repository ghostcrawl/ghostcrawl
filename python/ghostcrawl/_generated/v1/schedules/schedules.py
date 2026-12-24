from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class Schedules(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The cron property
    cron: Optional[str] = None
    # The id property
    id: Optional[str] = None
    # The last_run_status property
    last_run_status: Optional[str] = None
    # The url property
    url: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> Schedules:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: Schedules
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return Schedules()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "cron": lambda n : setattr(self, 'cron', n.get_str_value()),
            "id": lambda n : setattr(self, 'id', n.get_str_value()),
            "last_run_status": lambda n : setattr(self, 'last_run_status', n.get_str_value()),
            "url": lambda n : setattr(self, 'url', n.get_str_value()),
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
        writer.write_str_value("cron", self.cron)
        writer.write_str_value("id", self.id)
        writer.write_str_value("last_run_status", self.last_run_status)
        writer.write_str_value("url", self.url)
        writer.write_additional_data_value(self.additional_data)
    

