from __future__ import annotations
from collections.abc import Callable
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.request_adapter import RequestAdapter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .capabilities.capabilities_request_builder import CapabilitiesRequestBuilder
    from .item.with_session_item_request_builder import WithSession_ItemRequestBuilder

class RealtimeRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/realtime
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new RealtimeRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/realtime", path_parameters)
    
    def by_session_id(self,session_id: str) -> WithSession_ItemRequestBuilder:
        """
        Gets an item from the ghostcrawl.v1.realtime.item collection
        param session_id: Unique identifier of the item
        Returns: WithSession_ItemRequestBuilder
        """
        if session_id is None:
            raise TypeError("session_id cannot be null.")
        from .item.with_session_item_request_builder import WithSession_ItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["session_id"] = session_id
        return WithSession_ItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    @property
    def capabilities(self) -> CapabilitiesRequestBuilder:
        """
        The capabilities property
        """
        from .capabilities.capabilities_request_builder import CapabilitiesRequestBuilder

        return CapabilitiesRequestBuilder(self.request_adapter, self.path_parameters)
    

