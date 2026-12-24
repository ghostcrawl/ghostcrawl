from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .profile_update_response_created_at import ProfileUpdateResponse_created_at
    from .profile_update_response_max_concurrency import ProfileUpdateResponse_max_concurrency
    from .profile_update_response_max_live_sessions import ProfileUpdateResponse_max_live_sessions
    from .profile_update_response_name import ProfileUpdateResponse_name
    from .profile_update_response_pending_email import ProfileUpdateResponse_pending_email
    from .team_response import TeamResponse

@dataclass
class ProfileUpdateResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The email_verification_sent property
    email_verification_sent: Optional[bool] = False
    # The account_id property
    account_id: Optional[str] = None
    # The created_at property
    created_at: Optional[ProfileUpdateResponse_created_at] = None
    # The email property
    email: Optional[str] = None
    # The email_verified property
    email_verified: Optional[bool] = None
    # The max_concurrency property
    max_concurrency: Optional[ProfileUpdateResponse_max_concurrency] = None
    # The max_live_sessions property
    max_live_sessions: Optional[ProfileUpdateResponse_max_live_sessions] = None
    # The name property
    name: Optional[ProfileUpdateResponse_name] = None
    # The pending_email property
    pending_email: Optional[ProfileUpdateResponse_pending_email] = None
    # The primary_team property
    primary_team: Optional[TeamResponse] = None
    # The user_id property
    user_id: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ProfileUpdateResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ProfileUpdateResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ProfileUpdateResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .profile_update_response_created_at import ProfileUpdateResponse_created_at
        from .profile_update_response_max_concurrency import ProfileUpdateResponse_max_concurrency
        from .profile_update_response_max_live_sessions import ProfileUpdateResponse_max_live_sessions
        from .profile_update_response_name import ProfileUpdateResponse_name
        from .profile_update_response_pending_email import ProfileUpdateResponse_pending_email
        from .team_response import TeamResponse

        from .profile_update_response_created_at import ProfileUpdateResponse_created_at
        from .profile_update_response_max_concurrency import ProfileUpdateResponse_max_concurrency
        from .profile_update_response_max_live_sessions import ProfileUpdateResponse_max_live_sessions
        from .profile_update_response_name import ProfileUpdateResponse_name
        from .profile_update_response_pending_email import ProfileUpdateResponse_pending_email
        from .team_response import TeamResponse

        fields: dict[str, Callable[[Any], None]] = {
            "account_id": lambda n : setattr(self, 'account_id', n.get_str_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_object_value(ProfileUpdateResponse_created_at)),
            "email": lambda n : setattr(self, 'email', n.get_str_value()),
            "email_verification_sent": lambda n : setattr(self, 'email_verification_sent', n.get_bool_value()),
            "email_verified": lambda n : setattr(self, 'email_verified', n.get_bool_value()),
            "max_concurrency": lambda n : setattr(self, 'max_concurrency', n.get_object_value(ProfileUpdateResponse_max_concurrency)),
            "max_live_sessions": lambda n : setattr(self, 'max_live_sessions', n.get_object_value(ProfileUpdateResponse_max_live_sessions)),
            "name": lambda n : setattr(self, 'name', n.get_object_value(ProfileUpdateResponse_name)),
            "pending_email": lambda n : setattr(self, 'pending_email', n.get_object_value(ProfileUpdateResponse_pending_email)),
            "primary_team": lambda n : setattr(self, 'primary_team', n.get_object_value(TeamResponse)),
            "user_id": lambda n : setattr(self, 'user_id', n.get_str_value()),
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
        writer.write_str_value("account_id", self.account_id)
        writer.write_object_value("created_at", self.created_at)
        writer.write_str_value("email", self.email)
        writer.write_bool_value("email_verification_sent", self.email_verification_sent)
        writer.write_bool_value("email_verified", self.email_verified)
        writer.write_object_value("max_concurrency", self.max_concurrency)
        writer.write_object_value("max_live_sessions", self.max_live_sessions)
        writer.write_object_value("name", self.name)
        writer.write_object_value("pending_email", self.pending_email)
        writer.write_object_value("primary_team", self.primary_team)
        writer.write_str_value("user_id", self.user_id)
        writer.write_additional_data_value(self.additional_data)
    

