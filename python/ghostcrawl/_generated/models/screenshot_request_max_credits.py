from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, ParseNodeHelper, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .screenshot_request_max_credits_member1 import ScreenshotRequest_max_creditsMember1

@dataclass
class ScreenshotRequest_max_credits(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes float, ScreenshotRequest_max_creditsMember1
    """
    # Composed type representation for type float
    double: Optional[float] = None
    # Composed type representation for type ScreenshotRequest_max_creditsMember1
    screenshot_request_max_credits_member1: Optional[ScreenshotRequest_max_creditsMember1] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ScreenshotRequest_max_credits:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ScreenshotRequest_max_credits
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        result = ScreenshotRequest_max_credits()
        if double_value := parse_node.get_float_value():
            result.double = double_value
        else:
            from .screenshot_request_max_credits_member1 import ScreenshotRequest_max_creditsMember1

            result.screenshot_request_max_credits_member1 = ScreenshotRequest_max_creditsMember1()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .screenshot_request_max_credits_member1 import ScreenshotRequest_max_creditsMember1

        if self.screenshot_request_max_credits_member1:
            return ParseNodeHelper.merge_deserializers_for_intersection_wrapper(self.screenshot_request_max_credits_member1)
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
            writer.write_object_value(None, self.screenshot_request_max_credits_member1)
    

