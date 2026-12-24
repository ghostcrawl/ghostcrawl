from __future__ import annotations
from collections.abc import Callable
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.request_adapter import RequestAdapter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .signup.signup_request_builder import SignupRequestBuilder
    from .sign_in.sign_in_request_builder import SignInRequestBuilder
    from .verify_email.verify_email_request_builder import VerifyEmailRequestBuilder

class AuthRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/auth
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new AuthRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/auth", path_parameters)
    
    @property
    def sign_in(self) -> SignInRequestBuilder:
        """
        The signIn property
        """
        from .sign_in.sign_in_request_builder import SignInRequestBuilder

        return SignInRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def signup(self) -> SignupRequestBuilder:
        """
        The signup property
        """
        from .signup.signup_request_builder import SignupRequestBuilder

        return SignupRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def verify_email(self) -> VerifyEmailRequestBuilder:
        """
        The verifyEmail property
        """
        from .verify_email.verify_email_request_builder import VerifyEmailRequestBuilder

        return VerifyEmailRequestBuilder(self.request_adapter, self.path_parameters)
    

