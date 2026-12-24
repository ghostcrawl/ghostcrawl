from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .api_key_create_response_last_used_at import ApiKeyCreateResponse_last_used_at

@dataclass
class ApiKeyCreateResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The displayed_once property
    displayed_once: Optional[bool] = True
    # The is_default property
    is_default: Optional[bool] = False
    # The api_key property
    api_key: Optional[str] = None
    # The created_at property
    created_at: Optional[str] = None
    # The key_id property
    key_id: Optional[str] = None
    # The last_used_at property
    last_used_at: Optional[ApiKeyCreateResponse_last_used_at] = None
    # The name property
    name: Optional[str] = None
    # The prefix property
    prefix: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ApiKeyCreateResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ApiKeyCreateResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ApiKeyCreateResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .api_key_create_response_last_used_at import ApiKeyCreateResponse_last_used_at

        from .api_key_create_response_last_used_at import ApiKeyCreateResponse_last_used_at

        fields: dict[str, Callable[[Any], None]] = {
            "api_key": lambda n : setattr(self, 'api_key', n.get_str_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_str_value()),
            "displayed_once": lambda n : setattr(self, 'displayed_once', n.get_bool_value()),
            "is_default": lambda n : setattr(self, 'is_default', n.get_bool_value()),
            "key_id": lambda n : setattr(self, 'key_id', n.get_str_value()),
            "last_used_at": lambda n : setattr(self, 'last_used_at', n.get_object_value(ApiKeyCreateResponse_last_used_at)),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "prefix": lambda n : setattr(self, 'prefix', n.get_str_value()),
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
        writer.write_str_value("api_key", self.api_key)
        writer.write_str_value("created_at", self.created_at)
        writer.write_bool_value("displayed_once", self.displayed_once)
        writer.write_bool_value("is_default", self.is_default)
        writer.write_str_value("key_id", self.key_id)
        writer.write_object_value("last_used_at", self.last_used_at)
        writer.write_str_value("name", self.name)
        writer.write_str_value("prefix", self.prefix)
        writer.write_additional_data_value(self.additional_data)
    

