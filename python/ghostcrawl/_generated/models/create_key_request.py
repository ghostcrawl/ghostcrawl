from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .create_key_request_target_tier import CreateKeyRequest_target_tier
    from .create_key_request_workspace_id import CreateKeyRequest_workspace_id

@dataclass
class CreateKeyRequest(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The key_env property
    key_env: Optional[str] = None
    # The name property
    name: Optional[str] = None
    # The target_tier property
    target_tier: Optional[CreateKeyRequest_target_tier] = None
    # The workspace_id property
    workspace_id: Optional[CreateKeyRequest_workspace_id] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CreateKeyRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CreateKeyRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return CreateKeyRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .create_key_request_target_tier import CreateKeyRequest_target_tier
        from .create_key_request_workspace_id import CreateKeyRequest_workspace_id

        from .create_key_request_target_tier import CreateKeyRequest_target_tier
        from .create_key_request_workspace_id import CreateKeyRequest_workspace_id

        fields: dict[str, Callable[[Any], None]] = {
            "key_env": lambda n : setattr(self, 'key_env', n.get_str_value()),
            "name": lambda n : setattr(self, 'name', n.get_str_value()),
            "target_tier": lambda n : setattr(self, 'target_tier', n.get_object_value(CreateKeyRequest_target_tier)),
            "workspace_id": lambda n : setattr(self, 'workspace_id', n.get_object_value(CreateKeyRequest_workspace_id)),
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
        writer.write_str_value("key_env", self.key_env)
        writer.write_str_value("name", self.name)
        writer.write_object_value("target_tier", self.target_tier)
        writer.write_object_value("workspace_id", self.workspace_id)
        writer.write_additional_data_value(self.additional_data)
    

