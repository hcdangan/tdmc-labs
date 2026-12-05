"""Wire-format tests for the OpenAI / Anthropic chat client."""

from __future__ import annotations

import asyncio
from unittest.mock import patch

import pytest

from tdmc_labs.config import Settings
from tdmc_labs.core.errors import LLMError
from tdmc_labs.llm.client import ANTHROPIC_VERSION, LLMClient


class _FakeResponse:
    def __init__(self, payload: dict) -> None:
        self._payload = payload

    def raise_for_status(self) -> None:
        return None

    def json(self) -> dict:
        return self._payload


class _FakeClient:
    payload: dict
    captured: dict

    def __init__(self, payload: dict, captured: dict) -> None:
        self.payload = payload
        self.captured = captured

    async def __aenter__(self) -> _FakeClient:
        return self

    async def __aexit__(self, *args: object) -> bool:
        return False

    async def post(self, url: str, headers: dict | None = None, json: dict | None = None):
        self.captured["url"] = url
        self.captured["headers"] = headers or {}
        self.captured["json"] = json or {}
        return _FakeResponse(self.payload)


def _settings(api_format: str) -> Settings:
    return Settings(
        environment="test",
        llm_api_format=api_format,
        llm_base_url="https://llm.example.test/v1",
        llm_api_key="secret-key",
    )


def _run(api_format: str, payload: dict) -> tuple[dict, dict]:
    captured: dict = {}
    fake = _FakeClient(payload, captured)
    with patch("tdmc_labs.llm.client.httpx.AsyncClient", lambda *a, **k: fake):
        result = asyncio.run(
            LLMClient(_settings(api_format)).complete_json("system text", "user text")
        )
    return result, captured


def test_openai_format_request_shape() -> None:
    result, captured = _run(
        "openai", {"choices": [{"message": {"content": '{"ok": true}'}}]}
    )

    assert result == {"ok": True}
    assert captured["url"] == "https://llm.example.test/v1/chat/completions"
    assert captured["headers"]["Authorization"] == "Bearer secret-key"
    body = captured["json"]
    assert body["response_format"] == {"type": "json_object"}
    assert body["messages"][0] == {"role": "system", "content": "system text"}


def test_anthropic_format_request_shape() -> None:
    result, captured = _run(
        "anthropic", {"content": [{"type": "text", "text": '{"ok": true}'}]}
    )

    assert result == {"ok": True}
    assert captured["url"] == "https://llm.example.test/v1/messages"
    headers = captured["headers"]
    assert headers["x-api-key"] == "secret-key"
    assert headers["anthropic-version"] == ANTHROPIC_VERSION
    assert "Authorization" not in headers
    body = captured["json"]
    assert body["system"] == "system text"
    assert body["max_tokens"] == 4096
    assert body["messages"] == [{"role": "user", "content": "user text"}]


def test_invalid_format_is_rejected() -> None:
    with pytest.raises(LLMError):
        _run("bedrock", {})


def test_anthropic_recovers_json_from_prose() -> None:
    result, _ = _run(
        "anthropic",
        {
            "content": [
                {"type": "text", "text": 'Here is the data:\n```json\n{"ok": true}\n```'}
            ]
        },
    )
    assert result == {"ok": True}
