from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

@dataclass
class CrawlRunsPostResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The completed_at property
    completed_at: Optional[int] = None
    # The pages_crawled property
    pages_crawled: Optional[int] = None
    # The pages_failed property
    pages_failed: Optional[int] = None
    # The run_id property
    run_id: Optional[str] = None
    # The started_at property
    started_at: Optional[int] = None
    # The status property
    status: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> CrawlRunsPostResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: CrawlRunsPostResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return CrawlRunsPostResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        fields: dict[str, Callable[[Any], None]] = {
            "completed_at": lambda n : setattr(self, 'completed_at', n.get_int_value()),
            "pages_crawled": lambda n : setattr(self, 'pages_crawled', n.get_int_value()),
            "pages_failed": lambda n : setattr(self, 'pages_failed', n.get_int_value()),
            "run_id": lambda n : setattr(self, 'run_id', n.get_str_value()),
            "started_at": lambda n : setattr(self, 'started_at', n.get_int_value()),
            "status": lambda n : setattr(self, 'status', n.get_str_value()),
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
        writer.write_int_value("completed_at", self.completed_at)
        writer.write_int_value("pages_crawled", self.pages_crawled)
        writer.write_int_value("pages_failed", self.pages_failed)
        writer.write_str_value("run_id", self.run_id)
        writer.write_int_value("started_at", self.started_at)
        writer.write_str_value("status", self.status)
        writer.write_additional_data_value(self.additional_data)
    

