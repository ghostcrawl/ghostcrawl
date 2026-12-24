from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .agent_completed_envelope_payload_extracted import AgentCompletedEnvelope_payload_extracted
    from .agent_completed_envelope_payload_status import AgentCompletedEnvelope_payload_status
    from .agent_completed_envelope_payload_steps import AgentCompletedEnvelope_payload_steps
    from .probe_timing import ProbeTiming

@dataclass
class AgentCompletedEnvelope_payload(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The extracted property
    extracted: Optional[AgentCompletedEnvelope_payload_extracted] = None
    # The status property
    status: Optional[AgentCompletedEnvelope_payload_status] = None
    # The steps property
    steps: Optional[list[AgentCompletedEnvelope_payload_steps]] = None
    # The steps_executed property
    steps_executed: Optional[int] = None
    # Single-probe timing entry attached to sync /v1/scrape and /v1/agent response payloads. Both fields are nullable: null indicates the in-page timing marker was missing or malformed for this probe.
    timing: Optional[ProbeTiming] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> AgentCompletedEnvelope_payload:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: AgentCompletedEnvelope_payload
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return AgentCompletedEnvelope_payload()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .agent_completed_envelope_payload_extracted import AgentCompletedEnvelope_payload_extracted
        from .agent_completed_envelope_payload_status import AgentCompletedEnvelope_payload_status
        from .agent_completed_envelope_payload_steps import AgentCompletedEnvelope_payload_steps
        from .probe_timing import ProbeTiming

        from .agent_completed_envelope_payload_extracted import AgentCompletedEnvelope_payload_extracted
        from .agent_completed_envelope_payload_status import AgentCompletedEnvelope_payload_status
        from .agent_completed_envelope_payload_steps import AgentCompletedEnvelope_payload_steps
        from .probe_timing import ProbeTiming

        fields: dict[str, Callable[[Any], None]] = {
            "extracted": lambda n : setattr(self, 'extracted', n.get_object_value(AgentCompletedEnvelope_payload_extracted)),
            "status": lambda n : setattr(self, 'status', n.get_enum_value(AgentCompletedEnvelope_payload_status)),
            "steps": lambda n : setattr(self, 'steps', n.get_collection_of_object_values(AgentCompletedEnvelope_payload_steps)),
            "steps_executed": lambda n : setattr(self, 'steps_executed', n.get_int_value()),
            "timing": lambda n : setattr(self, 'timing', n.get_object_value(ProbeTiming)),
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
        writer.write_object_value("extracted", self.extracted)
        writer.write_enum_value("status", self.status)
        writer.write_collection_of_object_values("steps", self.steps)
        writer.write_int_value("steps_executed", self.steps_executed)
        writer.write_object_value("timing", self.timing)
        writer.write_additional_data_value(self.additional_data)
    

