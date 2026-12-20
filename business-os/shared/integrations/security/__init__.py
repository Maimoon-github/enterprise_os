"""Security primitives for integration layer."""

from .secrets import SecretValue, load_secret
from .risk_gate import RiskTier, GateDecision, evaluate_action
from .spotlighting import sanitize_and_spotlight
from .http_client import SSRFError, validate_outbound_url, SafeHttpClient

__all__ = [
    "SecretValue",
    "load_secret",
    "RiskTier",
    "GateDecision",
    "evaluate_action",
    "sanitize_and_spotlight",
    "SSRFError",
    "validate_outbound_url",
    "SafeHttpClient"
]