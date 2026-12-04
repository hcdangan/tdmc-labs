"""Thin async client for OpenAI-compatible chat-completions endpoints.

Keeping this dependency-free (httpx only) means any compatible provider works —
including LongCat 2.5 behind a custom ``LLM_BASE_URL``.
"""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from tdmc_labs.config import Settings
from tdmc_labs.core.errors import LLMError


class LLMClient:
    """Minimal chat-completions client with JSON-mode helpers."""

    def __init__(self, settings: Settings, model: str | None = None) -> None:
        self._settings = settings
        self.model = model or settings.llm_model

    @property
    def _url(self) -> str:
        base = self._settings.llm_base_url.rstrip("/")
        return f"{base}/chat/completions"

    @property
    def _headers(self) -> dict[str, str]:
        return {
            "Authorization": f"Bearer {self._settings.llm_api_key}",
            "Content-Type": "application/json",
        }

    async def complete_json(self, system: str, user: str) -> dict[str, Any]:
        """Send a chat completion request and parse a JSON object response."""
        if not self._settings.llm_configured:
            raise LLMError(
                "LLM is not configured. Set LLM_BASE_URL and LLM_API_KEY in the service .env.",
                details={"model": self.model},
            )

        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self._settings.llm_temperature,
            "response_format": {"type": "json_object"},
        }

        try:
            async with httpx.AsyncClient(
                timeout=self._settings.llm_timeout_seconds,
                follow_redirects=True,
            ) as client:
                response = await client.post(self._url, headers=self._headers, json=payload)
                response.raise_for_status()
                content = response.json()["choices"][0]["message"]["content"]
        except httpx.HTTPError as exc:
            detail = str(exc) or exc.__class__.__name__
            raise LLMError(
                f"LLM request failed: {detail}", details={"model": self.model}
            ) from exc
        except (KeyError, IndexError, ValueError) as exc:
            raise LLMError(f"Unexpected LLM response shape: {exc}") from exc

        return self._parse_json(content)

    @staticmethod
    def _parse_json(content: Any) -> dict[str, Any]:
        if isinstance(content, list):
            # Some providers return a list of content parts.
            content = "".join(
                part.get("text", "") for part in content if isinstance(part, dict)
            )
        if not isinstance(content, str):
            raise LLMError("LLM returned non-textual content.")

        text = content.strip()
        if text.startswith("```"):
            text = text.split("```", 2)[1]
            if text.startswith("json"):
                text = text[4:]
        try:
            parsed = json.loads(text.strip())
        except json.JSONDecodeError:
            # Some providers wrap the object in prose despite JSON mode.
            match = re.search(r"\{.*\}", text, re.DOTALL)
            if match:
                try:
                    parsed = json.loads(match.group(0))
                except json.JSONDecodeError as exc:
                    raise LLMError(f"Could not parse LLM JSON output: {exc}") from exc
            else:
                raise LLMError("Could not locate a JSON object in LLM output.") from None

        if not isinstance(parsed, dict):
            raise LLMError("LLM JSON output was not an object.")
        return parsed
