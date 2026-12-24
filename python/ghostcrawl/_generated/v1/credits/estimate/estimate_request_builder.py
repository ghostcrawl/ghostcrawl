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
    from ....models.credit_estimate_request import CreditEstimateRequest
    from ....models.problem_details import ProblemDetails

class EstimateRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/credits/estimate
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new EstimateRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/credits/estimate", path_parameters)
    
    async def post(self,body: CreditEstimateRequest, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[bytes]:
        """
        Deterministic pre-execution credit estimate (credits only, no USD). Formula (identical to metering): per URL max(500000, egress_bytes) * class_weight * verb_uplift / 1_000_000, class_weight standard=1, premium=15. 79; verb_uplift screenshot/pdf=1. 5, behavior=2, else 1; failed/cached results charge 0. ``byte_cap`` defaults to the caller's tier per-request egress ceiling, so ``max_credits`` is the true worst case to authorize via ``max_credits`` on metered endpoints.
        param body: POST /v1/credits/estimate body (H1 public credit estimator).
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: bytes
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
        return await self.request_adapter.send_primitive_async(request_info, "bytes", error_mapping)
    
    def to_post_request_information(self,body: CreditEstimateRequest, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Deterministic pre-execution credit estimate (credits only, no USD). Formula (identical to metering): per URL max(500000, egress_bytes) * class_weight * verb_uplift / 1_000_000, class_weight standard=1, premium=15. 79; verb_uplift screenshot/pdf=1. 5, behavior=2, else 1; failed/cached results charge 0. ``byte_cap`` defaults to the caller's tier per-request egress ceiling, so ``max_credits`` is the true worst case to authorize via ``max_credits`` on metered endpoints.
        param body: POST /v1/credits/estimate body (H1 public credit estimator).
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
    
    def with_url(self,raw_url: str) -> EstimateRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: EstimateRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return EstimateRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class EstimateRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

