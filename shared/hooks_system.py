import asyncio
import logging
from collections import defaultdict
from typing import Any, Callable, Coroutine, Dict, List

logger = logging.getLogger(__name__)

# Type alias for a hook callback
HookCallback = Callable[..., Coroutine[Any, Any, None]]


class HooksRegistry:
    """
    Manages a registry of asynchronous hooks and allows triggering them.
    """

    def __init__(self):
        self._hooks: Dict[str, List[HookCallback]] = defaultdict(list)

    def register(self, hook_name: str) -> Callable[[HookCallback], HookCallback]:
        """
        A decorator to register a function as a callback for a specific hook.

        Args:
            hook_name (str): The name of the hook/event to register for.
        """

        def decorator(func: HookCallback) -> HookCallback:
            if not asyncio.iscoroutinefunction(func):
                raise TypeError(
                    "Hook callbacks must be async (defined with 'async def')"
                )

            self._hooks[hook_name].append(func)
            logger.info(f"Registered hook '{func.__name__}' for event '{hook_name}'.")
            return func

        return decorator

    async def trigger(self, hook_name: str, *args: Any, **kwargs: Any) -> None:
        """
        Triggers all registered callbacks for a specific hook.

        Args:
            hook_name (str): The name of the hook to trigger.
            *args: Positional arguments to pass to the hook callbacks.
            **kwargs: Keyword arguments to pass to the hook callbacks.
        """
        if hook_name not in self._hooks:
            logger.debug(
                f"No hooks registered for event '{hook_name}'. Nothing to trigger."
            )
            return

        logger.info(f"Triggering hooks for event '{hook_name}'...")

        # Gather all coroutines for the hooks
        tasks = [
            self._execute_hook(callback, hook_name, *args, **kwargs)
            for callback in self._hooks[hook_name]
        ]

        # Run all hooks concurrently and gather results
        await asyncio.gather(*tasks)
        logger.info(f"Finished triggering hooks for event '{hook_name}'.")

    async def _execute_hook(
        self, callback: HookCallback, hook_name: str, *args: Any, **kwargs: Any
    ) -> None:
        """
        Safely executes a single hook callback and logs any exceptions.
        """
        try:
            await callback(*args, **kwargs)
        except Exception as e:
            logger.error(
                f"Error executing hook '{callback.__name__}' for event '{hook_name}': {e}",
                exc_info=True,
            )


# Global instance of the hooks registry
# This can be imported and used throughout the application.
hooks = HooksRegistry()
