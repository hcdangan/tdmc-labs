"""Async chat client supporting OpenAI-compatible and Anthropic wire formats.

``LLM_API_FORMAT=openai`` (default) uses ``<base_url>/chat/completions``.
``LLM_API_FORMAT=anthropic`` uses ``<base_url>/messages`` with Anthropic
headers and the ``x-api-key`` authentication scheme.
"""

from __future__ import annotations

import json
import re
from typing import Any

import httpx

from tdmc_labs.config import Settings
from tdmc_labs.core.errors import LLMError

ANTHROPIC_VERSION = "2023-06-01"


class LLMClient:
    """Minimal chat client with JSON-mode helpers."""

    def __init__(self, settings: Settings, model: str | None = None) -> None:
        self._settings = settings
        self.model = model or settings.llm_model
        self.api_format = (settings.llm_api_format or "openai").strip().lower()

    @property
    def _base_url(self) -> str:
        return self._settings.llm_base_url.rstrip("/")

    def _openai_request(
        self, system: str, user: str
    ) -> tuple[str, dict[str, str], dict[str, Any]]:
        url = f"{self._base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._settings.llm_api_key}",
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": self._settings.llm_temperature,
            "response_format": {"type": "json_object"},
        }
        return url, headers, payload

    def _anthropic_request(
        self, system: str, user: str
    ) -> tuple[str, dict[str, str], dict[str, Any]]:
        url = f"{self._base_url}/messages"
        headers = {
            "x-api-key": self._settings.llm_api_key,
            "anthropic-version": ANTHROPIC_VERSION,
            "Content-Type": "application/json",
        }
        payload: dict[str, Any] = {
            "model": self.model,
            "max_tokens": 4096,
            "messages": [{"role": "user", "content": user}],
            "temperature": self._settings.llm_temperature,
        }
        if system.strip():
            payload["system"] = system
        return url, headers, payload

    async def complete_json(self, system: str, user: str) -> dict[str, Any]:
        """Send a chat completion request and parse a JSON object response."""
        if not self._settings.llm_configured:
            raise LLMError(
                "LLM is not configured. Set LLM_BASE_URL and LLM_API_KEY in the service .env.",
                details={"model": self.model},
            )
        if self.api_format not in {"openai", "anthropic"}:
            raise LLMError(
                f"Unsupported LLM_API_FORMAT '{self.api_format}'. Use 'openai' or 'anthropic'.",
                details={"model": self.model},
            )

        if self.api_format == "anthropic":
            url, headers, payload = self._anthropic_request(system, user)
        else:
            url, headers, payload = self._openai_request(system, user)

        try:
            async with httpx.AsyncClient(
                timeout=self._settings.llm_timeout_seconds,
                follow_redirects=True,
            ) as client:
                response = await client.post(url, headers=headers, json=payload)
                response.raise_for_status()
                data = response.json()
                if self.api_format == "anthropic":
                    # Some providers prepend non-text blocks (e.g. "thinking").
                    parts = [
                        block.get("text")
                        for block in data["content"]
                        if isinstance(block, dict) and isinstance(block.get("text"), str)
                    ]
                    if not parts:
                        raise LLMError(
                            f"Unexpected LLM response shape: {sorted(data.keys())}"
                        )
                    content = "\n".join(parts)
                else:
                    content = data["choices"][0]["message"]["content"]
        except httpx.HTTPError as exc:
            detail = str(exc) or exc.__class__.__name__
            raise LLMError(
                f"LLM request failed: {detail}", details={"model": self.model}
            ) from exc
        except (KeyError, IndexError, TypeError, ValueError) as exc:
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
