from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .me_response_created_at import MeResponse_created_at
    from .me_response_max_concurrency import MeResponse_max_concurrency
    from .me_response_max_live_sessions import MeResponse_max_live_sessions
    from .me_response_name import MeResponse_name
    from .team_response import TeamResponse

@dataclass
class MeResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The account_id property
    account_id: Optional[str] = None
    # The created_at property
    created_at: Optional[MeResponse_created_at] = None
    # The email property
    email: Optional[str] = None
    # The email_verified property
    email_verified: Optional[bool] = None
    # The max_concurrency property
    max_concurrency: Optional[MeResponse_max_concurrency] = None
    # The max_live_sessions property
    max_live_sessions: Optional[MeResponse_max_live_sessions] = None
    # The name property
    name: Optional[MeResponse_name] = None
    # The primary_team property
    primary_team: Optional[TeamResponse] = None
    # The user_id property
    user_id: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> MeResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: MeResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return MeResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .me_response_created_at import MeResponse_created_at
        from .me_response_max_concurrency import MeResponse_max_concurrency
        from .me_response_max_live_sessions import MeResponse_max_live_sessions
        from .me_response_name import MeResponse_name
        from .team_response import TeamResponse

        from .me_response_created_at import MeResponse_created_at
        from .me_response_max_concurrency import MeResponse_max_concurrency
        from .me_response_max_live_sessions import MeResponse_max_live_sessions
        from .me_response_name import MeResponse_name
        from .team_response import TeamResponse

        fields: dict[str, Callable[[Any], None]] = {
            "account_id": lambda n : setattr(self, 'account_id', n.get_str_value()),
            "created_at": lambda n : setattr(self, 'created_at', n.get_object_value(MeResponse_created_at)),
            "email": lambda n : setattr(self, 'email', n.get_str_value()),
            "email_verified": lambda n : setattr(self, 'email_verified', n.get_bool_value()),
            "max_concurrency": lambda n : setattr(self, 'max_concurrency', n.get_object_value(MeResponse_max_concurrency)),
            "max_live_sessions": lambda n : setattr(self, 'max_live_sessions', n.get_object_value(MeResponse_max_live_sessions)),
            "name": lambda n : setattr(self, 'name', n.get_object_value(MeResponse_name)),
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
        writer.write_bool_value("email_verified", self.email_verified)
        writer.write_object_value("max_concurrency", self.max_concurrency)
        writer.write_object_value("max_live_sessions", self.max_live_sessions)
        writer.write_object_value("name", self.name)
        writer.write_object_value("primary_team", self.primary_team)
        writer.write_str_value("user_id", self.user_id)
        writer.write_additional_data_value(self.additional_data)
    

