from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.api_error import APIError
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from ...models.result_error import ResultError

@dataclass
class ScrapeResult5XXError(APIError, AdditionalDataHolder, Parsable):
    """
    When the request ran but the target could not be retrieved, the 200 result carries this object.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The ok property
    ok: Optional[bool] = None
    # Present inside a 200 response when the request ran but the target site could not be retrieved successfully (an HTTP error from the site, a site block, a CAPTCHA, an unreachable host, or no extractable content). The result also carries `ok: false`.
    result_error: Optional[ResultError] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ScrapeResult5XXError:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ScrapeResult5XXError
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ScrapeResult5XXError()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from ...models.result_error import ResultError

        from ...models.result_error import ResultError

        fields: dict[str, Callable[[Any], None]] = {
            "ok": lambda n : setattr(self, 'ok', n.get_bool_value()),
            "result_error": lambda n : setattr(self, 'result_error', n.get_object_value(ResultError)),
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
        writer.write_bool_value("ok", self.ok)
        writer.write_object_value("result_error", self.result_error)
        writer.write_additional_data_value(self.additional_data)
    
    @property
    def primary_message(self) -> Optional[str]:
        """
        The primary error message.
        """
        return super().message

