from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .search_post_response_extras import SearchPostResponse_extras
    from .search_post_response_items import SearchPostResponse_items

@dataclass
class SearchPostResponse(AdditionalDataHolder, Parsable):
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    # The engine property
    engine: Optional[str] = None
    # The extras property
    extras: Optional[SearchPostResponse_extras] = None
    # The items property
    items: Optional[list[SearchPostResponse_items]] = None
    # The query property
    query: Optional[str] = None
    # The total property
    total: Optional[int] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> SearchPostResponse:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: SearchPostResponse
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return SearchPostResponse()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .search_post_response_extras import SearchPostResponse_extras
        from .search_post_response_items import SearchPostResponse_items

        from .search_post_response_extras import SearchPostResponse_extras
        from .search_post_response_items import SearchPostResponse_items

        fields: dict[str, Callable[[Any], None]] = {
            "engine": lambda n : setattr(self, 'engine', n.get_str_value()),
            "extras": lambda n : setattr(self, 'extras', n.get_object_value(SearchPostResponse_extras)),
            "items": lambda n : setattr(self, 'items', n.get_collection_of_object_values(SearchPostResponse_items)),
            "query": lambda n : setattr(self, 'query', n.get_str_value()),
            "total": lambda n : setattr(self, 'total', n.get_int_value()),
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
        writer.write_str_value("engine", self.engine)
        writer.write_object_value("extras", self.extras)
        writer.write_collection_of_object_values("items", self.items)
        writer.write_str_value("query", self.query)
        writer.write_int_value("total", self.total)
        writer.write_additional_data_value(self.additional_data)
    

