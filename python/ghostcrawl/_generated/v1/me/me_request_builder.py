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
    from ...models.ghostcrawl__api__routes__account_routes__profile_update_request import Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest
    from ...models.me_response import MeResponse
    from ...models.problem_details import ProblemDetails
    from ...models.profile_update_response import ProfileUpdateResponse
    from .api_keys.api_keys_request_builder import ApiKeysRequestBuilder
    from .usage.usage_request_builder import UsageRequestBuilder

class MeRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/me
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new MeRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/me", path_parameters)
    
    async def get(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[MeResponse]:
        """
        Return current user profile + primary team.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[MeResponse]
        """
        request_info = self.to_get_request_information(
            request_configuration
        )
        from ...models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from ...models.me_response import MeResponse

        return await self.request_adapter.send_async(request_info, MeResponse, error_mapping)
    
    async def patch(self,body: Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> Optional[ProfileUpdateResponse]:
        """
        Edit the caller's own profile (display name and/or email). Security (+ AUTHN-02): - Requires an interactive SESSION credential (403 session_required for a gck_ api key / PAT). An email change additionally requires step-up (current password or TOTP; OAuth-only: recent sign-in). - AUTHN-02: an email change is a PENDING change, users.email is untouched until the owner confirms from the NEW inbox (POST /v1/auth/verify-email-change); the OLD address is notified; confirmation revokes every interactive session. - The user id is ALWAYS the auth-context user, never read from the body. - Writes go through SECURITY DEFINER fns (gc_update_user_name / gc_request_user_email_change), never a raw - The new address is unverified until confirmed, verification is never bypassed (gc_request_user_email_change parks it in users.pending_email). - A colliding email returns 409 (email_taken), mirroring the shape of the rest of this surface (no 500 on a unique-violation).
        param body: Body for PATCH /v1/me. Both fields optional, send only what changed.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: Optional[ProfileUpdateResponse]
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = self.to_patch_request_information(
            body, request_configuration
        )
        from ...models.problem_details import ProblemDetails

        error_mapping: dict[str, type[ParsableFactory]] = {
            "422": ProblemDetails,
        }
        if not self.request_adapter:
            raise Exception("Http core is null") 
        from ...models.profile_update_response import ProfileUpdateResponse

        return await self.request_adapter.send_async(request_info, ProfileUpdateResponse, error_mapping)
    
    def to_get_request_information(self,request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Return current user profile + primary team.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        request_info = RequestInformation(Method.GET, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        return request_info
    
    def to_patch_request_information(self,body: Ghostcrawl__api__routes__account_routes__ProfileUpdateRequest, request_configuration: Optional[RequestConfiguration[QueryParameters]] = None) -> RequestInformation:
        """
        Edit the caller's own profile (display name and/or email). Security (+ AUTHN-02): - Requires an interactive SESSION credential (403 session_required for a gck_ api key / PAT). An email change additionally requires step-up (current password or TOTP; OAuth-only: recent sign-in). - AUTHN-02: an email change is a PENDING change, users.email is untouched until the owner confirms from the NEW inbox (POST /v1/auth/verify-email-change); the OLD address is notified; confirmation revokes every interactive session. - The user id is ALWAYS the auth-context user, never read from the body. - Writes go through SECURITY DEFINER fns (gc_update_user_name / gc_request_user_email_change), never a raw - The new address is unverified until confirmed, verification is never bypassed (gc_request_user_email_change parks it in users.pending_email). - A colliding email returns 409 (email_taken), mirroring the shape of the rest of this surface (no 500 on a unique-violation).
        param body: Body for PATCH /v1/me. Both fields optional, send only what changed.
        param request_configuration: Configuration for the request such as headers, query parameters, and middleware options.
        Returns: RequestInformation
        """
        if body is None:
            raise TypeError("body cannot be null.")
        request_info = RequestInformation(Method.PATCH, self.url_template, self.path_parameters)
        request_info.configure(request_configuration)
        request_info.headers.try_add("Accept", "application/json")
        request_info.set_content_from_parsable(self.request_adapter, "application/json", body)
        return request_info
    
    def with_url(self,raw_url: str) -> MeRequestBuilder:
        """
        Returns a request builder with the provided arbitrary URL. Using this method means any other path or query parameters are ignored.
        param raw_url: The raw URL to use for the request builder.
        Returns: MeRequestBuilder
        """
        if raw_url is None:
            raise TypeError("raw_url cannot be null.")
        return MeRequestBuilder(self.request_adapter, raw_url)
    
    @property
    def api_keys(self) -> ApiKeysRequestBuilder:
        """
        The apiKeys property
        """
        from .api_keys.api_keys_request_builder import ApiKeysRequestBuilder

        return ApiKeysRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def usage(self) -> UsageRequestBuilder:
        """
        The usage property
        """
        from .usage.usage_request_builder import UsageRequestBuilder

        return UsageRequestBuilder(self.request_adapter, self.path_parameters)
    
    @dataclass
    class MeRequestBuilderGetRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    
    @dataclass
    class MeRequestBuilderPatchRequestConfiguration(RequestConfiguration[QueryParameters]):
        """
        Configuration for the request such as headers, query parameters, and middleware options.
        """
        warn("This class is deprecated. Please use the generic RequestConfiguration class generated by the generator.", DeprecationWarning)
    

