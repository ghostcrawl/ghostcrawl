from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union
from uuid import UUID

if TYPE_CHECKING:
    from .agent_completed_envelope_headers import AgentCompletedEnvelope_headers
    from .agent_completed_envelope_lane import AgentCompletedEnvelope_lane
    from .agent_completed_envelope_payload import AgentCompletedEnvelope_payload
    from .agent_completed_envelope_route import AgentCompletedEnvelope_route

@dataclass
class AgentCompletedEnvelope(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # Optional HTTP response header hints for non-fatal warnings (for example `X-Ghostcrawl-Warning: timing-marker-missing`). Present only when the response includes header hints; omitted otherwise.
    headers: Optional[AgentCompletedEnvelope_headers] = None
    # The lane property
    lane: Optional[AgentCompletedEnvelope_lane] = None
    # The payload property
    payload: Optional[AgentCompletedEnvelope_payload] = None
    # The route property
    route: Optional[AgentCompletedEnvelope_route] = None
    # The session_id property
    session_id: Optional[UUID] = None
    # The status property
    status: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> AgentCompletedEnvelope:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: AgentCompletedEnvelope
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return AgentCompletedEnvelope()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .agent_completed_envelope_headers import AgentCompletedEnvelope_headers
        from .agent_completed_envelope_lane import AgentCompletedEnvelope_lane
        from .agent_completed_envelope_payload import AgentCompletedEnvelope_payload
        from .agent_completed_envelope_route import AgentCompletedEnvelope_route

        from .agent_completed_envelope_headers import AgentCompletedEnvelope_headers
        from .agent_completed_envelope_lane import AgentCompletedEnvelope_lane
        from .agent_completed_envelope_payload import AgentCompletedEnvelope_payload
        from .agent_completed_envelope_route import AgentCompletedEnvelope_route

        fields: dict[str, Callable[[Any], None]] = {
            "headers": lambda n : setattr(self, 'headers', n.get_object_value(AgentCompletedEnvelope_headers)),
            "lane": lambda n : setattr(self, 'lane', n.get_enum_value(AgentCompletedEnvelope_lane)),
            "payload": lambda n : setattr(self, 'payload', n.get_object_value(AgentCompletedEnvelope_payload)),
            "route": lambda n : setattr(self, 'route', n.get_enum_value(AgentCompletedEnvelope_route)),
            "session_id": lambda n : setattr(self, 'session_id', n.get_uuid_value()),
            "status": lambda n : setattr(self, 'status', n.get_int_value()),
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
        writer.write_object_value("headers", self.headers)
        writer.write_enum_value("lane", self.lane)
        writer.write_object_value("payload", self.payload)
        writer.write_enum_value("route", self.route)
        writer.write_uuid_value("session_id", self.session_id)
        writer.write_int_value("status", self.status)
        writer.write_additional_data_value(self.additional_data)
    

