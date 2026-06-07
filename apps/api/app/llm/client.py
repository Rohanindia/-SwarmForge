from __future__ import annotations
import json
import logging
from typing import Any
from tenacity import retry, stop_after_attempt, wait_exponential
from app.config import Settings

logger = logging.getLogger(__name__)

class LLMClient:
    def __init__(self, settings: Settings):
        self.settings = settings
        self._client = None
        self._model = None

        import os
        from dotenv import load_dotenv
        load_dotenv()
        if os.getenv("GROQ_API_KEY"):
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(
                    api_key=os.getenv("GROQ_API_KEY"),
                    base_url="https://api.groq.com/openai/v1",
                )
                self._model = "llama-3.3-70b-versatile"
                logger.info("Groq client initialized.")
                return
            except Exception:
                logger.exception("Groq client could not be initialized.")

        if settings.openrouter_configured:
            try:
                from openai import AsyncOpenAI
                self._client = AsyncOpenAI(
                    api_key=settings.openrouter_api_key,
                    base_url="https://openrouter.ai/api/v1",
                )
                self._model = settings.openrouter_model
                logger.info("OpenRouter client initialized.")
            except Exception:
                logger.exception("OpenRouter client could not be initialized.")

        elif settings.azure_configured:
            try:
                from openai import AsyncAzureOpenAI
                self._client = AsyncAzureOpenAI(
                    azure_endpoint=settings.azure_openai_endpoint,
                    api_key=settings.azure_openai_api_key,
                    api_version=settings.azure_openai_api_version,
                )
                self._model = settings.azure_openai_deployment
                logger.info("Azure OpenAI client initialized.")
            except Exception:
                logger.exception("Azure OpenAI client could not be initialized.")

    @property
    def available(self) -> bool:
        return self._client is not None

    async def complete_json(
        self,
        system_prompt: str,
        user_prompt: str,
        fallback: dict[str, Any],
        temperature: float = 0.2,
    ) -> dict[str, Any]:
        if not self._client or not self._model:
            return fallback
        try:
            content = await self._complete(system_prompt, user_prompt, temperature)
            return self._parse_json(content, fallback)
        except Exception:
            logger.exception("LLM completion failed; using fallback.")
            return fallback

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=0.7, min=0.7, max=4))
    async def _complete(self, system_prompt: str, user_prompt: str, temperature: float) -> str:
        response = await self._client.chat.completions.create(
            model=self._model,
            temperature=temperature,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ],
            response_format={"type": "json_object"},
        )
        return response.choices[0].message.content or "{}"

    @staticmethod
    def _parse_json(content: str, fallback: dict[str, Any]) -> dict[str, Any]:
        try:
            clean = content.strip()
            if clean.startswith("```"):
                clean = clean.split("```")[1]
                if clean.startswith("json"):
                    clean = clean[4:]
            parsed = json.loads(clean.strip())
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            logger.warning("Model returned non-JSON content.")
        return fallback
