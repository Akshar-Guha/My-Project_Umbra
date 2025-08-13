import os
from typing import List, Optional
import logging
try:
    import google.generativeai as genai  # type: ignore
except Exception:  # pragma: no cover
    genai = None
from src.core.config import settings
from src.utils.logging_utils import setup_logging
from src.api.v1.schemas import (
    SystemContext,
    MemoryContext,
    InstructionContext,
    TaskContext,
    LLMQuery,
    LLMResponse,
)

logger = logging.getLogger(__name__)


class LLMService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if genai is None or not api_key:
            self.model = None
            logger.warning("LLM SDK or GEMINI_API_KEY not available; using stubbed responses in dev.")
            return
        genai.configure(api_key=api_key)
        # Initialize the generative model with safety settings
        self.model = genai.GenerativeModel(
            "gemini-pro",
            safety_settings=[
                {"category": "HARM_CATEGORY_HARASSMENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_HATE_SPEECH", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_SEXUALLY_EXPLICIT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
                {"category": "HARM_CATEGORY_DANGEROUS_CONTENT", "threshold": "BLOCK_MEDIUM_AND_ABOVE"},
            ],
        )

    def _build_messages(self, llm_query: LLMQuery) -> List[dict]:
        messages = []

        if llm_query.system_context:
            messages.append(
                {"role": "user", "parts": [llm_query.system_context.content]}
            )
            messages.append({"role": "model", "parts": ["Understood."]})

        for memory in llm_query.memory_context:
            messages.append({"role": memory.role, "parts": [memory.content]})

        if llm_query.instruction_context:
            messages.append(
                {"role": "user", "parts": [llm_query.instruction_context.content]}
            )
            messages.append({"role": "model", "parts": ["Understood."]})

        if llm_query.task_context:
            messages.append({"role": "user", "parts": [llm_query.task_context.content]})
            messages.append({"role": "model", "parts": ["Understood."]})

        messages.append({"role": "user", "parts": [llm_query.user_question]})
        return messages

    async def generate_content(self, llm_query: LLMQuery) -> LLMResponse:
        messages = self._build_messages(llm_query)
        if self.model is None:
            preview = llm_query.user_question[:80]
            return LLMResponse(generated_content=f"[stubbed LLM response] {preview}...", model_id="stubbed-dev")
        try:
            response = await self.model.generate_content_async(messages)
            return LLMResponse(
                generated_content=response.text,
                # token_usage=response.usage_metadata.to_dict(), # Uncomment if usage_metadata is available and desired
                model_id=self.model.model_name,
            )
        except Exception as e:
            logger.error(f"Error generating content from LLM: {e}", exc_info=True)
            raise
