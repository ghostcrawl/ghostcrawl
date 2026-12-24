from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .create_key_request_workspace_id_member1 import CreateKeyRequest_workspace_idMember1

@dataclass
class CreateKeyRequest_workspace_id(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes CreateKeyRequest_workspace_idMember1, UUID
    """
    # Composed type representation for type CreateKeyRequest_workspace_idMember1
    create_key_request_workspace_id_member1: Optional[CreateKeyRequest_workspace_idMember1] = None
    # Composed type representation for type UUID
    guid: Optional[UUID] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CreateKeyRequest_workspace_id:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CreateKeyRequest_workspace_id
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = CreateKeyRequest_workspace_id()
        if guid_value := parse_node.get_uuid_value():
            result.guid = guid_value
        else:
            from .create_key_request_workspace_id_member1 import CreateKeyRequest_workspace_idMember1

            result.create_key_request_workspace_id_member1 = CreateKeyRequest_workspace_idMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .create_key_request_workspace_id_member1 import CreateKeyRequest_workspace_idMember1

        if self.create_key_request_workspace_id_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.create_key_request_workspace_id_member1)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.guid:
            writer.write_uuid_value(None, self.guid)
        else:
            writer.write_object_value(None, self.create_key_request_workspace_id_member1)
    

