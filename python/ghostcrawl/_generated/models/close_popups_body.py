from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .close_popups_body_keep_host import ClosePopupsBody_keep_host
    from .close_popups_body_profile_id import ClosePopupsBody_profile_id

@dataclass
class ClosePopupsBody(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The detect_only property
    detect_only: Optional[bool] = False
    # The interact property
    interact: Optional[bool] = False
    # The keep_host property
    keep_host: Optional[ClosePopupsBody_keep_host] = None
    # The profile_id property
    profile_id: Optional[ClosePopupsBody_profile_id] = None
    # The session_id property
    session_id: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ClosePopupsBody:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ClosePopupsBody
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ClosePopupsBody()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .close_popups_body_keep_host import ClosePopupsBody_keep_host
        from .close_popups_body_profile_id import ClosePopupsBody_profile_id

        from .close_popups_body_keep_host import ClosePopupsBody_keep_host
        from .close_popups_body_profile_id import ClosePopupsBody_profile_id

        fields: dict[str, Callable[[Any], None]] = {
            "detect_only": lambda n : setattr(self, 'detect_only', n.get_bool_value()),
            "interact": lambda n : setattr(self, 'interact', n.get_bool_value()),
            "keep_host": lambda n : setattr(self, 'keep_host', n.get_object_value(ClosePopupsBody_keep_host)),
            "profile_id": lambda n : setattr(self, 'profile_id', n.get_object_value(ClosePopupsBody_profile_id)),
            "session_id": lambda n : setattr(self, 'session_id', n.get_str_value()),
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
        writer.write_bool_value("detect_only", self.detect_only)
        writer.write_bool_value("interact", self.interact)
        writer.write_object_value("keep_host", self.keep_host)
        writer.write_object_value("profile_id", self.profile_id)
        writer.write_str_value("session_id", self.session_id)
        writer.write_additional_data_value(self.additional_data)
    

