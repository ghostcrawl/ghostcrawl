from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .content_request_max_credits_member1 import ContentRequest_max_creditsMember1

@dataclass
class ContentRequest_max_credits(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes ContentRequest_max_creditsMember1, float
    """
    # Composed type representation for type ContentRequest_max_creditsMember1
    content_request_max_credits_member1: Optional[ContentRequest_max_creditsMember1] = None
    # Composed type representation for type float
    double: Optional[float] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ContentRequest_max_credits:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ContentRequest_max_credits
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ContentRequest_max_credits()
        if double_value := parse_node.get_float_value():
            result.double = double_value
        else:
            from .content_request_max_credits_member1 import ContentRequest_max_creditsMember1

            result.content_request_max_credits_member1 = ContentRequest_max_creditsMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .content_request_max_credits_member1 import ContentRequest_max_creditsMember1

        if self.content_request_max_credits_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.content_request_max_credits_member1)
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.double:
            writer.write_float_value(None, self.double)
        else:
            writer.write_object_value(None, self.content_request_max_credits_member1)
    

