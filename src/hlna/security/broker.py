"""Universal capability broker with exact, one-time approval tokens.

The broker is a policy boundary inside the trusted HLNA host. It is not an OS
sandbox and cannot contain hostile code running with the same process identity.
Untrusted execution must remain disabled until a separate OS isolation backend
has passed platform-specific negative tests.
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import threading
import time
from dataclasses import dataclass
from typing import Callable, TypeVar

from .audit import AuditSink
from .contracts import ActionRequest, AuditEvent, Decision, Effect
from .policy import PolicyEngine

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class ApprovalToken:
    request_id: str
    fingerprint: str
    expires_at: float
    nonce: str
    approved_by: str
    signature: str


class CapabilityBroker:
    """Central authorization point for every registered capability invocation."""

    def __init__(
        self,
        policy: PolicyEngine,
        audit: AuditSink,
        *,
        signing_key: bytes | None = None,
        clock: Callable[[], float] = time.time,
    ) -> None:
        self._policy = policy
        self._audit = audit
        self._key = signing_key or secrets.token_bytes(32)
        if len(self._key) < 32:
            raise ValueError("signing_key must contain at least 32 bytes")
        self._clock = clock
        self._used_nonces: set[str] = set()
        self._issued: dict[str, tuple[bytes, str, str]] = {}
        self._lock = threading.Lock()

    def approve(self, request: ActionRequest, *, approved_by: str, ttl_seconds: int = 90) -> ApprovalToken:
        """Mint a one-time token; expose this only to the trusted approval UI.

        Do not register this method as a model tool or expose it to plugins,
        skills, MCP servers, or background agents.
        """
        if not request.interactive:
            raise PermissionError("Unattended actions cannot receive interactive approval")
        if not approved_by.strip():
            raise ValueError("An approving user identity is required")
        if not 1 <= ttl_seconds <= 300:
            raise ValueError("Approval lifetime must be between 1 and 300 seconds")
        decision = self._policy.evaluate(request)
        if decision.effect is not Effect.ASK:
            raise PermissionError("Only an action requiring approval can be approved")
        expires_at = self._clock() + ttl_seconds
        nonce = secrets.token_urlsafe(24)
        payload = self._token_payload(
            request.request_id, decision.fingerprint, expires_at, nonce, approved_by
        )
        signature = hmac.new(self._key, payload, hashlib.sha256).hexdigest()
        self._mint_registry_entry(nonce, payload, decision.fingerprint, approved_by)
        return ApprovalToken(
            request_id=request.request_id,
            fingerprint=decision.fingerprint,
            expires_at=expires_at,
            nonce=nonce,
            approved_by=approved_by,
            signature=signature,
        )

    def authorize(
        self, request: ActionRequest, approval: ApprovalToken | None = None
    ) -> Decision:
        decision = self._policy.evaluate(request)
        approved_by = None
        if decision.effect is Effect.ASK:
            if approval is None:
                final = decision
            elif self._valid_approval(request, decision, approval):
                approved_by = approval.approved_by
                final = Decision(
                    Effect.ALLOW,
                    "Exact action approved once by the user.",
                    request.request_id,
                    decision.fingerprint,
                )
            else:
                final = Decision(
                    Effect.BLOCK,
                    "Approval is invalid, expired, already used, or bound to a different action.",
                    request.request_id,
                    decision.fingerprint,
                )
        else:
            final = decision
        self._record(request, final, approved_by=approved_by)
        return final

    def dispatch(
        self,
        request: ActionRequest,
        handler: Callable[[ActionRequest], T],
        approval: ApprovalToken | None = None,
    ) -> T:
        """Authorize immediately before invoking a handler; deny by default."""
        decision = self.authorize(request, approval)
        if decision.effect not in (Effect.ALLOW, Effect.LOG):
            raise PermissionError(decision.reason)
        return handler(request)

    def _valid_approval(
        self, request: ActionRequest, decision: Decision, token: ApprovalToken
    ) -> bool:
        if token.request_id != request.request_id:
            return False
        if not hmac.compare_digest(token.fingerprint, decision.fingerprint):
            return False
        if token.expires_at <= self._clock():
            return False
        # Approval signatures include the approving identity. Store the exact
        # minted signature payload in the broker's private one-time registry.
        with self._lock:
            record = self._issued.get(token.nonce)
            if record is None or token.nonce in self._used_nonces:
                return False
            expected_payload, approved_fingerprint, expected_approver = record
            if approved_fingerprint != decision.fingerprint or token.approved_by != expected_approver:
                return False
            expected = hmac.new(self._key, expected_payload, hashlib.sha256).hexdigest()
            if not hmac.compare_digest(expected, token.signature):
                return False
            self._used_nonces.add(token.nonce)
            self._issued.pop(token.nonce, None)
            return True

    def _record(
        self, request: ActionRequest, decision: Decision, *, approved_by: str | None
    ) -> None:
        self._audit.append(
            AuditEvent(
                occurred_at=self._clock(),
                request_id=request.request_id,
                tool_id=request.tool_id,
                operation=request.operation,
                risk=request.risk.name.lower(),
                effect=decision.effect.value,
                reason=decision.reason,
                fingerprint=decision.fingerprint,
                agent_id=request.agent_id,
                mission_id=request.mission_id,
                approved_by=approved_by,
            )
        )

    @staticmethod
    def _token_payload(
        request_id: str,
        fingerprint: str,
        expires_at: float,
        nonce: str,
        approved_by: str | None = None,
    ) -> bytes:
        approver = approved_by or ""
        return (
            f"{request_id}\n{fingerprint}\n{expires_at:.6f}\n{nonce}\n{approver}"
        ).encode("utf-8")

    def _mint_registry_entry(
        self, nonce: str, payload: bytes, fingerprint: str, approved_by: str
    ) -> None:
        with self._lock:
            self._issued[nonce] = (payload, fingerprint, approved_by)
