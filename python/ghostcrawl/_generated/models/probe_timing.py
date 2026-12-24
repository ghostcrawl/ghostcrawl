from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class ProbeTiming(AdditionalDataHolder, Parsable):
    """
    Single-probe timing entry attached to sync /v1/scrape and /v1/agent response payloads. Both fields are nullable: null indicates the in-page timing marker was missing or malformed for this probe.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # Browser cold-spawn cost in ms; null on missing marker.
    launch_ms: Optional[int] = None
    # In-page probe work cost in ms; null on missing marker.
    probe_ms: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ProbeTiming:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ProbeTiming
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ProbeTiming()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "launch_ms": lambda n : setattr(self, 'launch_ms', n.get_int_value()),
            "probe_ms": lambda n : setattr(self, 'probe_ms', n.get_int_value()),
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
        writer.write_int_value("launch_ms", self.launch_ms)
        writer.write_int_value("probe_ms", self.probe_ms)
        writer.write_additional_data_value(self.additional_data)
    

