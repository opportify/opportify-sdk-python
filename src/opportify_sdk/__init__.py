# src/__init__.py

from ._version import __version__
from .email_insights import EmailInsights
from .ip_insights import IpInsights

from .fraud_protection import FraudProtection

__all__ = [
    "__version__",
    "EmailInsights",
    "IpInsights",
    "FraudProtection",
]
