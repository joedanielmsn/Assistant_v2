"""Lightweight, provider-independent capability discovery primitives."""

from .capability_search import CapabilityDocument, normalize_tokens, search_capabilities

__all__ = ["CapabilityDocument", "normalize_tokens", "search_capabilities"]
