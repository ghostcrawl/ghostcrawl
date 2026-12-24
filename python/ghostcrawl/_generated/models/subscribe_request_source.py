from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .subscribe_request_source_member1 import SubscribeRequest_sourceMember1

@dataclass
class SubscribeRequest_source(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes str, SubscribeRequest_sourceMember1
    """
    # Composed type representation for type str
    string: Optional[str] = None
    # Composed type representation for type SubscribeRequest_sourceMember1
    subscribe_request_source_member1: Optional[SubscribeRequest_sourceMember1] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> SubscribeRequest_source:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: SubscribeRequest_source
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = SubscribeRequest_source()
        if string_value := parse_node.get_str_value():
            result.string = string_value
        else:
            from .subscribe_request_source_member1 import SubscribeRequest_sourceMember1

            result.subscribe_request_source_member1 = SubscribeRequest_sourceMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .subscribe_request_source_member1 import SubscribeRequest_sourceMember1

        if self.subscribe_request_source_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.subscribe_request_source_member1)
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
            writer.write_object_value(None, self.subscribe_request_source_member1)
    

