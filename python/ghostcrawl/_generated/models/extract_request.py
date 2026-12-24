from __future__ import annotations
from collections.abc import Callable
from dataclasses import dataclass, field
from kiota_abstractions.serialization import AdditionalDataHolder, Parsable, ParseNode, SerializationWriter
from typing import Any, Optional, TYPE_CHECKING, Union

if TYPE_CHECKING:
    from .extract_request_behavior_actions import ExtractRequest_behavior_actions
    from .extract_request_engine import ExtractRequest_engine
    from .extract_request_identity_country import ExtractRequest_identity_country
    from .extract_request_language import ExtractRequest_language
    from .extract_request_max_credits import ExtractRequest_max_credits
    from .extract_request_prompt import ExtractRequest_prompt
    from .extract_request_url import ExtractRequest_url
    from .extract_request_urls import ExtractRequest_urls

@dataclass
class ExtractRequest(AdditionalDataHolder, Parsable):
    """
    POST /v1/extract request body, schema-driven extraction (deterministic) + connected-model extraction. Two extraction modes: - Deterministic (default, model_provider absent): native structured-data extraction, reads the schema.org JSON-LD / microdata / Open Graph a page already embeds and fills the schema (no model, no third party); returns whole priced product grids. Requires 'schema'. Returns {"url","data","token_estimate"}. - Connected model (model_provider present): GhostCrawl fetches and prepares clean Markdown; your connected model performs the semantic extraction (you are not billed for model inference here, only the request quota). Returns {"urls","data","token_estimate"}. Security notes: - The 'schema' field is validated before any fetch (fail-fast input guard). - URLs are validated against private, loopback, and metadata targets before any fetch. - Error responses never echo the schema body, fetched content, or model credentials. - model_provider.api_key is request-scoped only: never persisted, logged, or returned in any response body or error message.
    """
    # Stores additional data not described in the OpenAPI description found when deserializing. Can be used for serialization as well.
    additional_data: dict[str, Any] = field(default_factory=dict)

    from .extract_request_engine import ExtractRequest_engine

    # Engine override: auto (default) | chrome | firefox | webkit.
    engine: Optional[ExtractRequest_engine] = ExtractRequest_engine("auto")
    # Advanced geo override for entitled accounts. When enabled, uses the pinned `identity_country` timezone and location even if it differs from the exit IP. Ignored when your account is not entitled. Default off, geo follows the exit; use `identity_country` for standard country pinning on plans that include it.
    geo_force: Optional[bool] = False
    # Custom page actions replayed on the loaded page instead of the built-in browser session. Sanitized + bounded server-side (max 256 actions). Available on every plan.
    behavior_actions: Optional[ExtractRequest_behavior_actions] = None
    # Optional two-letter country code to pin (geo-filters the exit and derives timezone; tier-gated). Omitted = timezone follows the exit.
    identity_country: Optional[ExtractRequest_identity_country] = None
    # Optional browser language tag (e.g. 'en-US','es-ES'). Sets the identity's locale and language headers coherently, independent of the exit country. Available on every tier.
    language: Optional[ExtractRequest_language] = None
    # Optional authorized credit cap for this request. If the charge would exceed it, the request is refused with 402 max_credits_exceeded and 0 credits are charged (never a partial debit). Estimate first via POST /v1/credits/estimate.
    max_credits: Optional[ExtractRequest_max_credits] = None
    # Free-form extraction instruction. Requires a connected model: pass it WITH model_provider to run semantic extraction on your own AI/LLM. Sent WITHOUT model_provider it returns 422 model_provider_required (connect your AI/LLM). Allowed without a schema (schema-less prose extraction). GhostCrawl prepares the content; your model does the extraction.
    prompt: Optional[ExtractRequest_prompt] = None
    # URL to fetch and extract from (single-URL mode). Required when 'urls' is not provided.
    url: Optional[ExtractRequest_url] = None
    # Multi-URL cross-page aggregation (bring-your-own-model mode only). Each URL is fetched and converted to clean Markdown, then concatenated with per-URL delimiter headers; one aggregated model call extracts across all pages. Bounded to ≤10 URLs. Cannot be combined with 'url' when both are provided.
    urls: Optional[ExtractRequest_urls] = None
    
    @staticmethod
    def create_from_discriminator_value(parse_node: ParseNode) -> ExtractRequest:
        """
        Creates a new instance of the appropriate class based on discriminator value
        param parse_node: The parse node to use to read the discriminator value and create the object
        Returns: ExtractRequest
        """
        if parse_node is None:
            raise TypeError("parse_node cannot be null.")
        return ExtractRequest()
    
    def get_field_deserializers(self,) -> dict[str, Callable[[ParseNode], None]]:
        """
        The deserialization information for the current model
        Returns: dict[str, Callable[[ParseNode], None]]
        """
        from .extract_request_behavior_actions import ExtractRequest_behavior_actions
        from .extract_request_engine import ExtractRequest_engine
        from .extract_request_identity_country import ExtractRequest_identity_country
        from .extract_request_language import ExtractRequest_language
        from .extract_request_max_credits import ExtractRequest_max_credits
        from .extract_request_prompt import ExtractRequest_prompt
        from .extract_request_url import ExtractRequest_url
        from .extract_request_urls import ExtractRequest_urls

        from .extract_request_behavior_actions import ExtractRequest_behavior_actions
        from .extract_request_engine import ExtractRequest_engine
        from .extract_request_identity_country import ExtractRequest_identity_country
        from .extract_request_language import ExtractRequest_language
        from .extract_request_max_credits import ExtractRequest_max_credits
        from .extract_request_prompt import ExtractRequest_prompt
        from .extract_request_url import ExtractRequest_url
        from .extract_request_urls import ExtractRequest_urls

        fields: dict[str, Callable[[Any], None]] = {
            "behavior_actions": lambda n : setattr(self, 'behavior_actions', n.get_object_value(ExtractRequest_behavior_actions)),
            "engine": lambda n : setattr(self, 'engine', n.get_enum_value(ExtractRequest_engine)),
            "geo_force": lambda n : setattr(self, 'geo_force', n.get_bool_value()),
            "identity_country": lambda n : setattr(self, 'identity_country', n.get_object_value(ExtractRequest_identity_country)),
            "language": lambda n : setattr(self, 'language', n.get_object_value(ExtractRequest_language)),
            "max_credits": lambda n : setattr(self, 'max_credits', n.get_object_value(ExtractRequest_max_credits)),
            "prompt": lambda n : setattr(self, 'prompt', n.get_object_value(ExtractRequest_prompt)),
            "url": lambda n : setattr(self, 'url', n.get_object_value(ExtractRequest_url)),
            "urls": lambda n : setattr(self, 'urls', n.get_object_value(ExtractRequest_urls)),
        }
        return fields
    
    def serialize(self,writer: SerializationWriter) -> None:
        """
        Serializes information the current object
        param writer: Serialization writer to use to serialize this model
        Returns: None
        """
        if writer is None:
            raise TypeError("writer cannot be null.")
        writer.write_object_value("behavior_actions", self.behavior_actions)
        writer.write_enum_value("engine", self.engine)
        writer.write_bool_value("geo_force", self.geo_force)
        writer.write_object_value("identity_country", self.identity_country)
        writer.write_object_value("language", self.language)
        writer.write_object_value("max_credits", self.max_credits)
        writer.write_object_value("prompt", self.prompt)
        writer.write_object_value("url", self.url)
        writer.write_object_value("urls", self.urls)
        writer.write_additional_data_value(self.additional_data)
    

