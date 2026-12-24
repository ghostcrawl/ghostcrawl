from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .signup_request_name import SignupRequest_name

@dataclass
class SignupRequest(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The accepted_terms_version property
    accepted_terms_version: Optional[str] = None
    # The email property
    email: Optional[str] = None
    # The name property
    name: Optional[SignupRequest_name] = None
    # The password property
    password: Optional[str] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> SignupRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: SignupRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return SignupRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .signup_request_name import SignupRequest_name

        from .signup_request_name import SignupRequest_name

        fields: dict[str, Callable[[Any], None]] = {
            "accepted_terms_version": lambda n : setattr(self, 'accepted_terms_version', n.get_str_value()),
            "email": lambda n : setattr(self, 'email', n.get_str_value()),
            "name": lambda n : setattr(self, 'name', n.get_object_value(SignupRequest_name)),
            "password": lambda n : setattr(self, 'password', n.get_str_value()),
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
        writer.write_str_value("accepted_terms_version", self.accepted_terms_version)
        writer.write_str_value("email", self.email)
        writer.write_object_value("name", self.name)
        writer.write_str_value("password", self.password)
        writer.write_additional_data_value(self.additional_data)
    

