from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .profile_update_response_max_live_sessions_member1 import ProfileUpdateResponse_max_live_sessionsMember1

@dataclass
class ProfileUpdateResponse_max_live_sessions(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes int, ProfileUpdateResponse_max_live_sessionsMember1
    """
    # Composed type representation for type int
    integer: Optional[int] = None
    # Composed type representation for type ProfileUpdateResponse_max_live_sessionsMember1
    profile_update_response_max_live_sessions_member1: Optional[ProfileUpdateResponse_max_live_sessionsMember1] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ProfileUpdateResponse_max_live_sessions:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ProfileUpdateResponse_max_live_sessions
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ProfileUpdateResponse_max_live_sessions()
        if integer_value := parse_node.get_int_value():
            result.integer = integer_value
        else:
            from .profile_update_response_max_live_sessions_member1 import ProfileUpdateResponse_max_live_sessionsMember1

            result.profile_update_response_max_live_sessions_member1 = ProfileUpdateResponse_max_live_sessionsMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .profile_update_response_max_live_sessions_member1 import ProfileUpdateResponse_max_live_sessionsMember1

        if self.profile_update_response_max_live_sessions_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.profile_update_response_max_live_sessions_member1)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.integer:
            writer.write_int_value(None, self.integer)
        else:
            writer.write_object_value(None, self.profile_update_response_max_live_sessions_member1)
    

