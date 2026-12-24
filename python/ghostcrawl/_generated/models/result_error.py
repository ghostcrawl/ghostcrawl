from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .error_code import ErrorCode

@dataclass
class ResultError(AdditionalDataHolder, Parsable):
    """
    Present inside a 200 response when the request ran but the target site could not be retrieved successfully (an HTTP error from the site, a site block, a CAPTCHA, an unreachable host, or no extractable content). The result also carries `ok: false`.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The stable, machine-readable error code.
    code: Optional[ErrorCode] = None
    # An optional sub-reason giving more detail (for example a connection or name-resolution failure when the host could not be reached).
    reason: Optional[str] = None
    # Whether retrying could succeed. For a blocked page or CAPTCHA this is `true` and means retry with a different identity; for a definitive client error from the site it is `false`.
    retryable: Optional[bool] = None
    # The HTTP status the target site returned, when known (for example `404` or `503`).
    target_status: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ResultError:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ResultError
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ResultError()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .error_code import ErrorCode

        from .error_code import ErrorCode

        fields: dict[str, Callable[[Any], None]] = {
            "code": lambda n : setattr(self, 'code', n.get_enum_value(ErrorCode)),
            "reason": lambda n : setattr(self, 'reason', n.get_str_value()),
            "retryable": lambda n : setattr(self, 'retryable', n.get_bool_value()),
            "target_status": lambda n : setattr(self, 'target_status', n.get_int_value()),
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
        writer.write_enum_value("code", self.code)
        writer.write_str_value("reason", self.reason)
        writer.write_bool_value("retryable", self.retryable)
        writer.write_int_value("target_status", self.target_status)
        writer.write_additional_data_value(self.additional_data)
    

