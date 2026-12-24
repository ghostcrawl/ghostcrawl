from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .create_key_request_target_tier_member1 import CreateKeyRequest_target_tierMember1

@dataclass
class CreateKeyRequest_target_tier(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes CreateKeyRequest_target_tierMember1, str
    """
    # Composed type representation for type CreateKeyRequest_target_tierMember1
    create_key_request_target_tier_member1: Optional[CreateKeyRequest_target_tierMember1] = None
    # Composed type representation for type str
    string: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CreateKeyRequest_target_tier:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CreateKeyRequest_target_tier
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = CreateKeyRequest_target_tier()
        if string_value := parse_node.get_str_value():
            result.string = string_value
        else:
            from .create_key_request_target_tier_member1 import CreateKeyRequest_target_tierMember1

            result.create_key_request_target_tier_member1 = CreateKeyRequest_target_tierMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .create_key_request_target_tier_member1 import CreateKeyRequest_target_tierMember1

        if self.create_key_request_target_tier_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.create_key_request_target_tier_member1)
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
            writer.write_object_value(None, self.create_key_request_target_tier_member1)
    

