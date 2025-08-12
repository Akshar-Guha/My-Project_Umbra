import logging

logger = logging.getLogger(__name__)

import hmac
import logging
from typing import Any, Callable, Coroutine, Dict

from fastapi import Request, HTTPException, status


logger = logging.getLogger(__name__)

# Type alias for a webhook handler function
WebhookHandler = Callable[[Dict[str, Any]], Coroutine[Any, Any, None]]


class WebhookManager:
    """
    Manages the registration and handling of incoming webhooks, including
    signature verification.
    """

    def __init__(self, secret_key: str):
        if not secret_key:
            raise ValueError("A webhook secret key is required for security.")
        self.secret_key = secret_key.encode("utf-8")
        self._handlers: Dict[str, WebhookHandler] = {}

    def register(self, event_name: str) -> Callable[[WebhookHandler], WebhookHandler]:
        """
        A decorator to register a handler for a specific webhook event.

        Args:
            event_name (str): The name of the event to handle
                (e.g., 'pull_request.opened').
        """

        def decorator(func: WebhookHandler) -> WebhookHandler:
            self._handlers[event_name] = func
            logger.info(
                f"Registered handler '{func.__name__}' "
                f"for webhook event '{event_name}'."
            )
            return func

        return decorator

    async def verify_signature(self, request: Request) -> None:
        """
        Verifies the HMAC signature of an incoming webhook request.

        Args:
            request (Request): The incoming FastAPI request object.

        Raises:
            HTTPException: If the signature is missing or invalid.
        """
        signature_header = request.headers.get("X-Hub-Signature-256")
        if not signature_header:
            logger.warning("Webhook received without a signature header.")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing X-Hub-Signature-256 header.",
            )

        try:
            hash_algorithm, signature = signature_header.split("=", 1)
            if hash_algorithm.lower() != "sha256":
                raise ValueError("Unsupported hash algorithm.")
        except ValueError:
            logger.warning(f"Malformed signature header: {signature_header}")
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Malformed X-Hub-Signature-256 header.",
            )

        body = await request.body()
        expected_signature = hmac.new(
            self.secret_key, msg=body, digestmod=hashlib.sha256
        ).hexdigest()

        if not hmac.compare_digest(expected_signature, signature):
            logger.error("Invalid webhook signature.")
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN, detail="Invalid signature."
            )

        logger.debug("Webhook signature verified successfully.")

    async def handle_webhook(
        self, request: Request, event_name_header: str = "X-GitHub-Event"
    ) -> None:
        """
        Verifies, parses, and dispatches an incoming webhook to the correct handler.

        Args:
            request (Request): The incoming FastAPI request.
            event_name_header (str): The header containing the event name.

        Raises:
            HTTPException: If the event is unsupported or a handler is not found.
        """
        await self.verify_signature(request)

        event_name = request.headers.get(event_name_header)
        if not event_name:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Missing '{event_name_header}' header.",
            )

        handler = self._handlers.get(event_name)
        if not handler:
            logger.warning(f"No handler registered for webhook event: {event_name}")
            # Acknowledge receipt but take no action
            return

        try:
            payload = await request.json()
            await handler(payload)
            logger.info(f"Successfully handled webhook event '{event_name}'.")
        except Exception as e:
            logger.error(
                f"Error handling webhook event '{event_name}': {e}", exc_info=True
            )
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error processing webhook.",
            )


# Global instance of the webhook manager, configured with a secret from settings.
# This can be imported and used in API endpoints that receive webhooks.
webhook_manager = WebhookManager("WEBHOOK_SECRET_KEY")
