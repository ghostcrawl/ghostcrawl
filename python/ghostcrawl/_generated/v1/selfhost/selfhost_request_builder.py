from __future__ import annotations
from collections.abc import Callable
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.request_adapter import RequestAdapter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .byo.byo_request_builder import ByoRequestBuilder
    from .confirm.confirm_request_builder import ConfirmRequestBuilder
    from .confirm_new_key.confirm_new_key_request_builder import ConfirmNewKeyRequestBuilder
    from .request_key.request_key_request_builder import RequestKeyRequestBuilder
    from .request_new_key.request_new_key_request_builder import RequestNewKeyRequestBuilder

class SelfhostRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/selfhost
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new SelfhostRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/selfhost", path_parameters)
    
    @property
    def byo(self) -> ByoRequestBuilder:
        """
        The byo property
        """
        from .byo.byo_request_builder import ByoRequestBuilder

        return ByoRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def confirm(self) -> ConfirmRequestBuilder:
        """
        The confirm property
        """
        from .confirm.confirm_request_builder import ConfirmRequestBuilder

        return ConfirmRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def confirm_new_key(self) -> ConfirmNewKeyRequestBuilder:
        """
        The confirmNewKey property
        """
        from .confirm_new_key.confirm_new_key_request_builder import ConfirmNewKeyRequestBuilder

        return ConfirmNewKeyRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def request_key(self) -> RequestKeyRequestBuilder:
        """
        The requestKey property
        """
        from .request_key.request_key_request_builder import RequestKeyRequestBuilder

        return RequestKeyRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def request_new_key(self) -> RequestNewKeyRequestBuilder:
        """
        The requestNewKey property
        """
        from .request_new_key.request_new_key_request_builder import RequestNewKeyRequestBuilder

        return RequestNewKeyRequestBuilder(self.request_adapter, self.path_parameters)
    

