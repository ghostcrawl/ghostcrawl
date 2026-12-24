from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import ComposedTypeWrapper, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from ...models.cancel_action import CancelAction
    from ...models.list_action import ListAction
    from ...models.resume_action import ResumeAction
    from ...models.start_action import StartAction
    from ...models.status_action import StatusAction

@dataclass
class CrawlRunsPostRequestBody(ComposedTypeWrapper, Parsable):
    """
    Composed type wrapper for classes CancelAction, ListAction, ResumeAction, StartAction, StatusAction
    """
    # Composed type representation for type CancelAction
    cancel_action: Optional[CancelAction] = None
    # Composed type representation for type ListAction
    list_action: Optional[ListAction] = None
    # Composed type representation for type ResumeAction
    resume_action: Optional[ResumeAction] = None
    # Composed type representation for type StartAction
    start_action: Optional[StartAction] = None
    # Composed type representation for type StatusAction
    status_action: Optional[StatusAction] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CrawlRunsPostRequestBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CrawlRunsPostRequestBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        try:
            child_node = parse_node.get_child_node("action")
            mapping_value = child_node.get_str_value() if child_node else None
        except AttributeError:
            mapping_value = None
        result = CrawlRunsPostRequestBody()
        return result
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from ...models.cancel_action import CancelAction
        from ...models.list_action import ListAction
        from ...models.resume_action import ResumeAction
        from ...models.start_action import StartAction
        from ...models.status_action import StatusAction

        if self.cancel_action:
            return self.cancel_action.get_field_deserializers()
        if self.list_action:
            return self.list_action.get_field_deserializers()
        if self.resume_action:
            return self.resume_action.get_field_deserializers()
        if self.start_action:
            return self.start_action.get_field_deserializers()
        if self.status_action:
            return self.status_action.get_field_deserializers()
        return {}
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        if self.cancel_action:
            writer.write_object_value(None, self.cancel_action)
        elif self.list_action:
            writer.write_object_value(None, self.list_action)
        elif self.resume_action:
            writer.write_object_value(None, self.resume_action)
        elif self.start_action:
            writer.write_object_value(None, self.start_action)
        elif self.status_action:
            writer.write_object_value(None, self.status_action)
    

