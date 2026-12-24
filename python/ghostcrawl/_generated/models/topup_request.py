from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .topup_request_gb import TopupRequest_gb
    from .topup_request_pack import TopupRequest_pack
    from .topup_request_res_gb import TopupRequest_res_gb

@dataclass
class TopupRequest(AdditionalDataHolder, Parsable):
    """
    The pack selector for a top-up purchase. ``pack`` is a SERVER-SIDE enum: fixed catalog entry the tenant can never tamper. Defaults to the pre-selected Pro-parity pack (50k / $30) so an empty body still buys the recommended portion.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    from .topup_request_pack import TopupRequest_pack

    # The pack property
    pack: Optional[TopupRequest_pack] = TopupRequest_pack("50k")
    # The gb property
    gb: Optional[TopupRequest_gb] = None
    # The res_gb property
    res_gb: Optional[TopupRequest_res_gb] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> TopupRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: TopupRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return TopupRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .topup_request_gb import TopupRequest_gb
        from .topup_request_pack import TopupRequest_pack
        from .topup_request_res_gb import TopupRequest_res_gb

        from .topup_request_gb import TopupRequest_gb
        from .topup_request_pack import TopupRequest_pack
        from .topup_request_res_gb import TopupRequest_res_gb

        fields: dict[str, Callable[[Any], None]] = {
            "gb": lambda n : setattr(self, 'gb', n.get_object_value(TopupRequest_gb)),
            "pack": lambda n : setattr(self, 'pack', n.get_enum_value(TopupRequest_pack)),
            "res_gb": lambda n : setattr(self, 'res_gb', n.get_object_value(TopupRequest_res_gb)),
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
        writer.write_object_value("gb", self.gb)
        writer.write_enum_value("pack", self.pack)
        writer.write_object_value("res_gb", self.res_gb)
        writer.write_additional_data_value(self.additional_data)
    

