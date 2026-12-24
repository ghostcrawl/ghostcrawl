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
    from ....models.api_key_create_request import ApiKeyCreateRequest
    from ....models.api_key_create_response import ApiKeyCreateResponse
    from ....models.api_key_response import ApiKeyResponse
    from ....models.problem_details import ProblemDetails
    from .item.with_key_item_request_builder import WithKey_ItemRequestBuilder

class ApiKeysRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/me/api-keys
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new ApiKeysRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/me/api-keys", path_parameters)
    
    def by_key_id(self,key_id: str) -> WithKey_ItemRequestBuilder:
        """
        Gets an item from the ghostcrawl.v1.me.apiKeys.item collection
        param key_id: Unique identifier of the item
        Returns: WithKey_ItemRequestBuilder
        """
        if key_id is None:
            raise TypeError("key_id cannot be null.")
        from .item.with_key_item_request_builder import WithKey_ItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["key_id"] = key_id
        return WithKey_ItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[list[ApiKeyResponse]]:
        """
        List caller's API keys (hashed-only; no plaintext ever returned here).
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[list[ApiKeyResponse]]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from ....models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from ....models.api_key_response import ApiKeyResponse

        return await self.request_adapter.send_collection_async(request_info, ApiKeyResponse, error_mapping)
    
    async def post(self,body: ApiKeyCreateRequest, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ApiKeyCreateResponse]:
        """
        Create a new API key. Plaintext returned exactly once (displayed_once=true). Enforces tier api_keys_max quota gate before creation. BUG-4 fix (2026-07-03): the quota-count and the key-mint previously each ran with db=None, so create_key opened a SECOND (nested) DB session on top of the request session, under connection-pool pressure that nested acquire was the first thing to stall (20-30s), turning a create-key into a slow request while the pool was saturated. Both calls now reuse the request-bound session, so a create-key holds exactly one connection. create_key(db=.) does NOT commit (caller owns the txn), so we commit explicitly right after the INSERT, keeping the "key is durable before the audit/webhook steps" ordering the db=None path had. AUTHN-02: minting keys via /v1/me requires an interactive SESSION, a gck_ key / PAT can no longer mint more keys (persistence after a key leak).
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ApiKeyCreateResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from ....models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from ....models.api_key_create_response import ApiKeyCreateResponse

        return await self.request_adapter.send_async(request_info, ApiKeyCreateResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        List caller's API keys (hashed-only; no plaintext ever returned here).
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_post_request_information(self,body: ApiKeyCreateRequest, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Create a new API key. Plaintext returned exactly once (displayed_once=true). Enforces tier api_keys_max quota gate before creation. BUG-4 fix (2026-07-03): the quota-count and the key-mint previously each ran with db=None, so create_key opened a SECOND (nested) DB session on top of the request session, under connection-pool pressure that nested acquire was the first thing to stall (20-30s), turning a create-key into a slow request while the pool was saturated. Both calls now reuse the request-bound session, so a create-key holds exactly one connection. create_key(db=.) does NOT commit (caller owns the txn), so we commit explicitly right after the INSERT, keeping the "key is durable before the audit/webhook steps" ordering the db=None path had. AUTHN-02: minting keys via /v1/me requires an interactive SESSION, a gck_ key / PAT can no longer mint more keys (persistence after a key leak).
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = RequestInformation(Method.POST, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        request_info.set_content_from_parsable(self.request_adapter, "application/json", body)
        return request_info
    
    def with_url(self,raw_url: str) -> ApiKeysRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: ApiKeysRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return ApiKeysRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class ApiKeysRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class ApiKeysRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

