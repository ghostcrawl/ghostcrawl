from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.base_request_configuration import RequestConfiguration
from kiota_abstractions.default_query_parameters import QueryParameters
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.method import Method
from kiota_abstractions.request_adapter import RequestAdapter
from kiota_abstractions.request_information import RequestInformation
from kiota_abstractions.request_option import RequestOption
from kiota_abstractions.serialization import Parsable, ParsableFactory
from typing import Any, Optional, TYPE_CHECKING, Union
from warnings import warn

if TYPE_CHECKING:
    from .....models.problem_details import ProblemDetails
    from .identity_put_request_body import IdentityPutRequestBody
    from .identity_put_response import IdentityPutResponse

class IdentityRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/selfhost/byo/identity
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new IdentityRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/selfhost/byo/identity", path_parameters)
    
    async def put(self,body: IdentityPutRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[IdentityPutResponse]:
        """
        **Self-host deployments only.** Validate + persist a BYO identity JSON, then reload the provider. Contract: the JSON MUST contain all of byo_identity._REQUIRED_KEYS (8 keys). Missing any → 422 invalid_identity_json (no write). Success → write to ``<identities_dir>/<name>.json`` (name from an optional ``name`` field, else a single ``byo`` slot) + reload via LocalIdentityProvider → {reloaded}.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[IdentityPutResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_put_request_information(
            body, request_configuration
        )
        from .....models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .identity_put_response import IdentityPutResponse

        return await self.request_adapter.send_async(request_info, IdentityPutResponse, error_mapping)
    
    def to_put_request_information(self,body: IdentityPutRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        **Self-host deployments only.** Validate + persist a BYO identity JSON, then reload the provider. Contract: the JSON MUST contain all of byo_identity._REQUIRED_KEYS (8 keys). Missing any → 422 invalid_identity_json (no write). Success → write to ``<identities_dir>/<name>.json`` (name from an optional ``name`` field, else a single ``byo`` slot) + reload via LocalIdentityProvider → {reloaded}.
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = RequestInformation(Method.PUT, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        request_info.set_content_from_parsable(self.request_adapter, "application/json", body)
        return request_info
    
    def with_url(self,raw_url: str) -> IdentityRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: IdentityRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return IdentityRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class IdentityRequestBuilderPutRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

