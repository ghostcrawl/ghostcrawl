from __future__ import annotations
from collections.abc import Callable
from kiota_abstractions.base_request_builder import BaseRequestBuilder
from kiota_abstractions.get_path_parameters import get_path_parameters
from kiota_abstractions.request_adapter import RequestAdapter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .checkout.checkout_request_builder import CheckoutRequestBuilder
    from .invoices.invoices_request_builder import InvoicesRequestBuilder
    from .portal.portal_request_builder import PortalRequestBuilder
    from .subscription.subscription_request_builder import SubscriptionRequestBuilder
    from .topup.topup_request_builder import TopupRequestBuilder
    from .usage.usage_request_builder import UsageRequestBuilder

class BillingRequestBuilder(BaseRequestBuilder):
    """
    Builds and executes requests for operations under /v1/billing
    """
    def __init__(self,request_adapter: RequestAdapter, path_parameters: Union[str, dict[str, Any]]) -> None:
        """
        Instantiates a new BillingRequestBuilder and sets the default values.
        param path_parameters: The raw url or the url-template parameters for the request.
        param request_adapter: The request adapter to use to execute the requests.
        Returns: None
        """
        super().__init__(request_adapter, "{+baseurl}/v1/billing", path_parameters)
    
    @property
    def checkout(self) -> CheckoutRequestBuilder:
        """
        The checkout property
        """
        from .checkout.checkout_request_builder import CheckoutRequestBuilder

        return CheckoutRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def invoices(self) -> InvoicesRequestBuilder:
        """
        The invoices property
        """
        from .invoices.invoices_request_builder import InvoicesRequestBuilder

        return InvoicesRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def portal(self) -> PortalRequestBuilder:
        """
        The portal property
        """
        from .portal.portal_request_builder import PortalRequestBuilder

        return PortalRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def subscription(self) -> SubscriptionRequestBuilder:
        """
        The subscription property
        """
        from .subscription.subscription_request_builder import SubscriptionRequestBuilder

        return SubscriptionRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def topup(self) -> TopupRequestBuilder:
        """
        The topup property
        """
        from .topup.topup_request_builder import TopupRequestBuilder

        return TopupRequestBuilder(self.request_adapter, self.path_parameters)
    
    @property
    def usage(self) -> UsageRequestBuilder:
        """
        The usage property
        """
        from .usage.usage_request_builder import UsageRequestBuilder

        return UsageRequestBuilder(self.request_adapter, self.path_parameters)
    

