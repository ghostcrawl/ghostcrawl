from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .ghostcrawl__api__routes__account_routes__profile_update_r_0c19f170 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_0c19f170
    from .ghostcrawl__api__routes__account_routes__profile_update_r_30aa80f3 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_30aa80f3
    from .ghostcrawl__api__routes__account_routes__profile_update_r_49ed7e33 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_49ed7e33
    from .ghostcrawl__api__routes__account_routes__profile_update_r_ee72207f import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_ee72207f

@dataclass
class Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest(AdditionalDataHolder, Parsable):
    """
    Body for PATCH /v1/me. Both fields optional, send only what changed.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The current_password property
    current_password: Optional[Ghostcrawl__api__routes__account_routes__ProfileUpdateR_30aa80f3] = None
    # The email property
    email: Optional[Ghostcrawl__api__routes__account_routes__ProfileUpdateR_49ed7e33] = None
    # The name property
    name: Optional[Ghostcrawl__api__routes__account_routes__ProfileUpdateR_0c19f170] = None
    # The totp_code property
    totp_code: Optional[Ghostcrawl__api__routes__account_routes__ProfileUpdateR_ee72207f] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .ghostcrawl__api__routes__account_routes__profile_update_r_0c19f170 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_0c19f170
        from .ghostcrawl__api__routes__account_routes__profile_update_r_30aa80f3 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_30aa80f3
        from .ghostcrawl__api__routes__account_routes__profile_update_r_49ed7e33 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_49ed7e33
        from .ghostcrawl__api__routes__account_routes__profile_update_r_ee72207f import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_ee72207f

        from .ghostcrawl__api__routes__account_routes__profile_update_r_0c19f170 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_0c19f170
        from .ghostcrawl__api__routes__account_routes__profile_update_r_30aa80f3 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_30aa80f3
        from .ghostcrawl__api__routes__account_routes__profile_update_r_49ed7e33 import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_49ed7e33
        from .ghostcrawl__api__routes__account_routes__profile_update_r_ee72207f import Ghostcrawl__api__routes__account_routes__ProfileUpdateR_ee72207f

        fields: dict[str, Callable[[Any], None]] = {
            "current_password": lambda n : setattr(self, 'current_password', n.get_object_value(Ghostcrawl__api__routes__account_routes__ProfileUpdateR_30aa80f3)),
            "email": lambda n : setattr(self, 'email', n.get_object_value(Ghostcrawl__api__routes__account_routes__ProfileUpdateR_49ed7e33)),
            "name": lambda n : setattr(self, 'name', n.get_object_value(Ghostcrawl__api__routes__account_routes__ProfileUpdateR_0c19f170)),
            "totp_code": lambda n : setattr(self, 'totp_code', n.get_object_value(Ghostcrawl__api__routes__account_routes__ProfileUpdateR_ee72207f)),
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
        writer.write_object_value("current_password", self.current_password)
        writer.write_object_value("email", self.email)
        writer.write_object_value("name", self.name)
        writer.write_object_value("totp_code", self.totp_code)
        writer.write_additional_data_value(self.additional_data)
    

