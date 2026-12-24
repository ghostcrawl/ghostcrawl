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
    from .with_job_get_response import WithJob_GetResponse

class WithJob_ItemRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/search/jobs/{job_id}
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new WithJob_ItemRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/search/jobs/{job_id}{?wait*}", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[WithJob_ItemRequestBuilderGetQueryParameters]] = None) -> Optional[WithJob_GetResponse]:
        """
        Poll an asynchronous search job. 200 with a SearchResult envelope when results are ready; 202 {status:"running"} while the search is still in progress (carrying ``deadline``/``poll_max_seconds`` so the client loop is bounded); 200 {status:"open", items:[]} when the search completed without results; 200 {status:"temporarily_unavailable"} when the deadline passes with the job still running (retryable terminal); 404 if the job is unknown, expired, or belongs to another tenant. Every poll resolves to a terminal status within the stamped deadline. A 404 is terminal: the job expired or is unknown. If you retry the query, wait for the interval in Retry-After rather than polling in a tight loop.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[WithJob_GetResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from .....models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .with_job_get_response import WithJob_GetResponse

        return await self.request_adapter.send_async(request_info, WithJob_GetResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[WithJob_ItemRequestBuilderGetQueryParameters]] = None) -> RequestInformation:
        """
        Poll an asynchronous search job. 200 with a SearchResult envelope when results are ready; 202 {status:"running"} while the search is still in progress (carrying ``deadline``/``poll_max_seconds`` so the client loop is bounded); 200 {status:"open", items:[]} when the search completed without results; 200 {status:"temporarily_unavailable"} when the deadline passes with the job still running (retryable terminal); 404 if the job is unknown, expired, or belongs to another tenant. Every poll resolves to a terminal status within the stamped deadline. A 404 is terminal: the job expired or is unknown. If you retry the query, wait for the interval in Retry-After rather than polling in a tight loop.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> WithJob_ItemRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: WithJob_ItemRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return WithJob_ItemRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class WithJob_ItemRequestBuilderGetQueryParameters():
        """
        Poll an asynchronous search job. 200 with a SearchResult envelope when results are ready; 202 {status:"running"} while the search is still in progress (carrying ``deadline``/``poll_max_seconds`` so the client loop is bounded); 200 {status:"open", items:[]} when the search completed without results; 200 {status:"temporarily_unavailable"} when the deadline passes with the job still running (retryable terminal); 404 if the job is unknown, expired, or belongs to another tenant. Every poll resolves to a terminal status within the stamped deadline. A 404 is terminal: the job expired or is unknown. If you retry the query, wait for the interval in Retry-After rather than polling in a tight loop.
        """
        # Long-poll hold (seconds, max 30): wait until the job leaves 'running' instead of returning immediately. Default 0 = immediate.
        wait: Optional[float] = None

    
    @dataclass
    class WithJob_ItemRequestBuilderGetRequestConfiguration(RequestConfiguration[WithJob_ItemRequestBuilderGetQueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

