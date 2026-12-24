from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class StorageStatesGetResponse_items(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The blob_bytes property
    blob_bytes: Optional[int] = None
    # The cookie_count property
    cookie_count: Optional[int] = None
    # The created_at property
    created_at: Optional[str] = None
    # The id property
    id: Optional[str] = None
    # The name property
    name: Optional[str] = None
    # The origins_count property
    origins_count: Optional[int] = None
    # The updated_at property
    updated_at: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> StorageStatesGetResponse_items:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: StorageStatesGetResponse_items
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return StorageStatesGetResponse_items()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "blob_bytes": lambda n : setattr(self, 'blob_bytes', n.get_int_value()),
            "cookie_count": lambda n : setattr(self, 'cookie_count', n.get_int_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_str_value()),
            "id": lambda n : setattr(self, 'id', n.get_str_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "origins_count": lambda n : setattr(self, 'origins_count', n.get_int_value()),
            "updated_at": lambda n : setattr(self, 'updated_at', n.get_str_value()),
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
        writer.write_int_value("blob_bytes", self.blob_bytes)
        writer.write_int_value("cookie_count", self.cookie_count)
        writer.write_str_value("created_at", self.created_at)
        writer.write_str_value("id", self.id)
        writer.write_str_value("name", self.name)
        writer.write_int_value("origins_count", self.origins_count)
        writer.write_str_value("updated_at", self.updated_at)
        writer.write_additional_data_value(self.additional_data)
    

