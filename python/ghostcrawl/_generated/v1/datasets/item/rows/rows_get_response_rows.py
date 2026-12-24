from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .rows_get_response_rows_payload import RowsGetResponse_rows_payload

@dataclass
class RowsGetResponse_rows(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The payload property
    payload: Optional[RowsGetResponse_rows_payload] = None
    # The row_id property
    row_id: Optional[str] = None
    # The written_at property
    written_at: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> RowsGetResponse_rows:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: RowsGetResponse_rows
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return RowsGetResponse_rows()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .rows_get_response_rows_payload import RowsGetResponse_rows_payload

        from .rows_get_response_rows_payload import RowsGetResponse_rows_payload

        fields: dict[str, Callable[[Any], None]] = {
            "payload": lambda n : setattr(self, 'payload', n.get_object_value(RowsGetResponse_rows_payload)),
            "row_id": lambda n : setattr(self, 'row_id', n.get_str_value()),
            "written_at": lambda n : setattr(self, 'written_at', n.get_str_value()),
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
        writer.write_object_value("payload", self.payload)
        writer.write_str_value("row_id", self.row_id)
        writer.write_str_value("written_at", self.written_at)
        writer.write_additional_data_value(self.additional_data)
    

