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
    from ......models.problem_details import ProblemDetails
    from .start_post_response import StartPostResponse

class StartRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/recordings/{recording_-id}/visual/start
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new StartRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/recordings/{recording_%2Did}/visual/start", path_parameters)
    
    async def post(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[StartPostResponse]:
        """
        Start a visual recording of a live browser session. Purpose: begin recording the visible frames of a running session so you can review or export it later. Authentication: supply your API key as Authorization: Bearer or via the X-Api-Key header. Parameters: `session_id` (required, path) identifies the live session. Request: POST /v1/recordings/{session_id}/visual/start with no body. Success: 201 with {"recording_id": "rec_123", "session_id": "sess_123", "status": "recording"}. Errors: 401 for missing credentials, 403 when your plan does not include visual recording or the required permission is missing, and 404 when the session is not found. Billing: recording time counts toward your plan's quota. Limits: one active recording per session; call the stop endpoint to finalize it. Access is checked in three steps: authentication, an entitlement check, and Ownership verification that the session belongs to your account. Data and privacy: this operation creates a recording of your own session; captured frames are retained only for the lifetime of the recording and can be deleted at any time. See the Privacy Policy and Cookie Notice for details.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[StartPostResponse]
        """
        request_info = self.to_post_request_information(
            request_configuration
        )
        from ......models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from .start_post_response import StartPostResponse

        return await self.request_adapter.send_async(request_info, StartPostResponse, error_mapping)
    
    def to_post_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Start a visual recording of a live browser session. Purpose: begin recording the visible frames of a running session so you can review or export it later. Authentication: supply your API key as Authorization: Bearer or via the X-Api-Key header. Parameters: `session_id` (required, path) identifies the live session. Request: POST /v1/recordings/{session_id}/visual/start with no body. Success: 201 with {"recording_id": "rec_123", "session_id": "sess_123", "status": "recording"}. Errors: 401 for missing credentials, 403 when your plan does not include visual recording or the required permission is missing, and 404 when the session is not found. Billing: recording time counts toward your plan's quota. Limits: one active recording per session; call the stop endpoint to finalize it. Access is checked in three steps: authentication, an entitlement check, and Ownership verification that the session belongs to your account. Data and privacy: this operation creates a recording of your own session; captured frames are retained only for the lifetime of the recording and can be deleted at any time. See the Privacy Policy and Cookie Notice for details.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.POST, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def with_url(self,raw_url: str) -> StartRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: StartRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return StartRequestBuilder(self.request_adapter, raw_url)
    
    @dataclass
    class StartRequestBuilderPostRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

