"""Exercise the real SDK serializers. No transport in this file contacts a model."""

import json
import os
from types import SimpleNamespace

import pytest

from helixio_ai import ToolError, request
from helixio_ai.providers import extract
from helixio_ai.requests import EXAMPLES, parse


@pytest.mark.parametrize(
    "text",
    [
        EXAMPLES[0],
        "Risk: " + "; ".join(EXAMPLES[:3]),
        pytest.param(
            "Native: FxOption 1 delta=0.30",
            marks=pytest.mark.skipif(
                "HELIXIO_EXAMPLES" not in os.environ, reason="requires pinned examples"
            ),
        ),
    ],
)
@pytest.mark.parametrize("provider", ["openai", "local", "claude", "gemini"])
def test_sdk_request_and_response(provider, text):
    name, args = parse(text)
    httpx = pytest.importorskip("httpx")

    def handler(req):
        body = json.loads(req.content)
        assert text in json.dumps(body)
        if name == "price_native":
            assert "FxOption" in json.dumps(body["tools"])
            assert "CreditDefaultSwap" not in json.dumps(body["tools"])
        if provider == "claude":
            assert body["tools"][0]["input_schema"]["additionalProperties"] is False
            payload = {
                "type": "message",
                "id": "message",
                "role": "assistant",
                "model": "model",
                "stop_reason": "tool_use",
                "usage": {"input_tokens": 10, "output_tokens": 20},
                "content": [{"type": "tool_use", "id": "tool", "name": name, "input": args}],
            }
        elif provider == "gemini":
            assert (
                body["tools"][0]["functionDeclarations"][0]["parameters_json_schema"][
                    "additionalProperties"
                ]
                is False
            )
            payload = {
                "candidates": [
                    {
                        "finishReason": "STOP",
                        "content": {
                            "role": "model",
                            "parts": [{"functionCall": {"name": name, "args": args}}],
                        },
                    }
                ]
            }
        else:
            assert body["parallel_tool_calls"] is False and body["store"] is False
            assert body["tools"][0]["strict"] is True
            payload = {
                "status": "completed",
                "output": [
                    {
                        "type": "function_call",
                        "call_id": "call",
                        "name": name,
                        "arguments": json.dumps(args),
                    }
                ],
            }
        return httpx.Response(200, json=payload)

    transport = httpx.MockTransport(handler)
    if provider == "claude":
        sdk = pytest.importorskip("anthropic")
        client = sdk.Anthropic(api_key="test", http_client=httpx.Client(transport=transport))
    elif provider == "gemini":
        sdk = pytest.importorskip("google.genai")
        client = sdk.Client(api_key="test", http_options={"client_args": {"transport": transport}})
    else:
        sdk = pytest.importorskip("openai")
        client = sdk.OpenAI(api_key="test", http_client=httpx.Client(transport=transport))
    try:
        result = request(text, lambda prompt: extract(provider, client, "model", prompt))
        assert result == request(text)
    finally:
        client.close()


@pytest.mark.parametrize("status,calls", [("incomplete", 1), ("completed", 2), ("completed", 0)])
def test_refusal_or_multiple_calls(status, calls):
    api = SimpleNamespace(
        create=lambda **kw: SimpleNamespace(
            status=status, output=[SimpleNamespace(type="function_call")] * calls
        )
    )
    with pytest.raises(ToolError):
        extract("openai", SimpleNamespace(responses=api), "example", EXAMPLES[0])
