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
    from ...models.problem_details import ProblemDetails
    from .crawl_runs400_error import CrawlRuns400Error
    from .crawl_runs_get_response import CrawlRunsGetResponse
    from .crawl_runs_post_request_body import CrawlRunsPostRequestBody
    from .crawl_runs_post_response import CrawlRunsPostResponse
    from .item.with_run_item_request_builder import WithRun_ItemRequestBuilder

class CrawlRunsRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/crawl-runs
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new CrawlRunsRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/crawl-runs{?created_at_from*,created_at_to*,cursor*,limit*,tags*}", path_parameters)
    
    def by_run_id(self,run_id: str) -> WithRun_ItemRequestBuilder:
        """
        Gets an item from the ghostcrawl.v1.crawlRuns.item collection
        param run_id: Unique identifier of the item
        Returns: WithRun_ItemRequestBuilder
        """
        if run_id is None:
            raise TypeError("run_id cannot be null.")
        from .item.with_run_item_request_builder import WithRun_ItemRequestBuilder

        url_tpl_params = get_path_parameters(self.path_parameters)
        url_tpl_params["run_id"] = run_id
        return WithRun_ItemRequestBuilder(self.request_adapter, url_tpl_params)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[CrawlRunsRequestBuilderGetQueryParameters]] = None) -> Optional[CrawlRunsGetResponse]:
        """
        List crawl runs with cursor pagination. Purpose: retrieve the crawl runs in your account, newest first. Authentication: supply your API key as Authorization: Bearer or via the X-Api-Key header. Parameters: `limit` (optional, default 20) sets page size; `cursor` (optional) continues a previous page, omit it on the first request and pass the returned `next_cursor` to fetch the next page; `created_at_from` and `created_at_to` (optional) filter by creation time. Request: GET /v1/crawl-runs?limit=20. Success: 200 with a cursor-paginated page {"items": [.], "next_cursor": "<opaque>", "total_count": 42}, where each item is a crawl-run object with id, status, seed_url, and timestamps. Errors: 401 for missing credentials, 403 if your key lacks read permission, and 400 when `created_at_from` is later than `created_at_to` (an inverted date range). Billing: listing is free and counts as a read request toward your quota. Limits: page size is capped and cursors are opaque, do not construct them. Data and privacy: this read-only operation returns crawl-run metadata from your own account; GhostCrawl retains run metadata for the life of your account. See the Privacy Policy and Cookie Notice.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[CrawlRunsGetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from ...models.problem_details import ProblemDetails
        from .crawl_runs400_error import CrawlRuns400Error

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .crawl_runs_get_response import CrawlRunsGetResponse

        return await self.request_adapter.send_async(request_info, CrawlRunsGetResponse, error_mapping)
    
    async def post(self,body: CrawlRunsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[CrawlRunsPostResponse]:
        """
        Start a crawl run
        param body: The request body
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[CrawlRunsPostResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_post_request_information(
            body, request_configuration
        )
        from ...models.problem_details import ProblemDetails
        from .crawl_runs400_error import CrawlRuns400Error

        error_mapping: dict[str, type[ParsableFactory]] = {
            "400": CrawlRuns400Error,
            "401": ProblemDetails,
            "402": ProblemDetails,
            "404": ProblemDetails,
            "422": ProblemDetails,
            "429": ProblemDetails,
            "500": ProblemDetails,
            "503": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .crawl_runs_post_response import CrawlRunsPostResponse

        return await self.request_adapter.send_async(request_info, CrawlRunsPostResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[CrawlRunsRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        List crawl runs with cursor pagination. Purpose: retrieve the crawl runs in your account, newest first. Authentication: supply your API key as Authorization: Bearer or via the X-Api-Key header. Parameters: `limit` (optional, default 20) sets page size; `cursor` (optional) continues a previous page, omit it on the first request and pass the returned `next_cursor` to fetch the next page; `created_at_from` and `created_at_to` (optional) filter by creation time. Request: GET /v1/crawl-runs?limit=20. Success: 200 with a cursor-paginated page {"items": [.], "next_cursor": "<opaque>", "total_count": 42}, where each item is a crawl-run object with id, status, seed_url, and timestamps. Errors: 401 for missing credentials, 403 if your key lacks read permission, and 400 when `created_at_from` is later than `created_at_to` (an inverted date range). Billing: listing is free and counts as a read request toward your quota. Limits: page size is capped and cursors are opaque, do not construct them. Data and privacy: this read-only operation returns crawl-run metadata from your own account; GhostCrawl retains run metadata for the life of your account. See the Privacy Policy and Cookie Notice.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_post_request_information(self,body: CrawlRunsPostRequestBody, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Start a crawl run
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
    
    def with_url(self,raw_url: str) -> CrawlRunsRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: CrawlRunsRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return CrawlRunsRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class CrawlRunsRequestBuilderGetQueryParameters():
        """
        List crawl runs with cursor pagination. Purpose: retrieve the crawl runs in your account, newest first. Authentication: supply your API key as Authorization: Bearer or via the X-Api-Key header. Parameters: `limit` (optional, default 20) sets page size; `cursor` (optional) continues a previous page, omit it on the first request and pass the returned `next_cursor` to fetch the next page; `created_at_from` and `created_at_to` (optional) filter by creation time. Request: GET /v1/crawl-runs?limit=20. Success: 200 with a cursor-paginated page {"items": [.], "next_cursor": "<opaque>", "total_count": 42}, where each item is a crawl-run object with id, status, seed_url, and timestamps. Errors: 401 for missing credentials, 403 if your key lacks read permission, and 400 when `created_at_from` is later than `created_at_to` (an inverted date range). Billing: listing is free and counts as a read request toward your quota. Limits: page size is capped and cursors are opaque, do not construct them. Data and privacy: this read-only operation returns crawl-run metadata from your own account; GhostCrawl retains run metadata for the life of your account. See the Privacy Policy and Cookie Notice.
        """
        created_at_from: Optional[str] = None

        created_at_to: Optional[str] = None

        cursor: Optional[str] = None

        limit: Optional[int] = None

        tags: Optional[str] = None

    
    @dataclass
    class CrawlRunsRequestBuilderGetRequestConfiguration(RequestConfiguration[CrawlRunsRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class CrawlRunsRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

