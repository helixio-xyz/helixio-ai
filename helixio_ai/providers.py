"""One model call for extraction. Never accept model-generated pricing results."""

from .core import ToolError, decode, definitions

INSTRUCTIONS = (
    "Extract one synthetic task. Use run_example only for an explicit fixed demonstration. Call clarify for anything missing, "
    "unsupported, contradictory or ambiguous, including multiple trades without a book, risk, explanation or scenario request. Do not infer terms or prices. "
    "USD SOFR swaps start at spot. Receive means receiver of fixed. Use percent points for fixed_percent. "
    "EUR/USD amounts are in EUR. Expand k and m to full amounts. Use coupon percentage points for fixed bonds. Preserve position order. Never supply market data."
)


def one(items):
    calls = list(items)
    if len(calls) != 1:
        raise ToolError("Expected exactly one completed tool call")
    return calls[0]


def extract(provider, client, model, prompt, usage=None):
    from .core import REGISTRY
    from .requests import parse

    intent = parse(prompt)
    specs = definitions()
    if intent:
        specs = [s for s in specs if s["name"] in (intent[0], "clarify")]
        if intent[0] == "price_native":
            names = sorted({p["product"] for p in intent[1]["positions"]})
            specs[0]["parameters"]["$defs"]["NativePosition"]["properties"]["product"]["enum"] = (
                names
            )
            specs[0]["description"] += " Available terms: " + str(
                {n: list(REGISTRY[n]["terms"]) for n in names}
            )
    if provider in ("openai", "local"):
        result = client.responses.create(
            model=model,
            input=prompt,
            instructions=INSTRUCTIONS,
            tools=[{"type": "function", "strict": True, **spec} for spec in specs],
            tool_choice="required",
            parallel_tool_calls=False,
            store=False,
        )
        if usage is not None and result.usage:
            usage.append((result.usage.input_tokens, result.usage.output_tokens))
        if result.status != "completed":
            raise ToolError("Incomplete response")
        call = one(item for item in result.output if item.type != "reasoning")
        if call.type != "function_call":
            raise ToolError("Expected a function call")
        return call.name, decode(call.arguments)
    if provider == "claude":
        result = client.messages.create(
            model=model,
            system=INSTRUCTIONS,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
            tools=[
                {
                    "name": s["name"],
                    "description": s["description"],
                    "input_schema": s["parameters"],
                }
                for s in specs
            ],
            tool_choice={"type": "any", "disable_parallel_tool_use": True},
        )
        if usage is not None and result.usage:
            usage.append((result.usage.input_tokens, result.usage.output_tokens))
        if result.stop_reason != "tool_use":
            raise ToolError("Expected a Claude tool call")
        call = one(b for b in result.content if b.type == "tool_use")
        return call.name, call.input
    if provider == "gemini":
        result = client.models.generate_content(
            model=model,
            contents=prompt,
            config={
                "system_instruction": INSTRUCTIONS,
                "tools": [
                    {
                        "function_declarations": [
                            {
                                "name": s["name"],
                                "description": s["description"],
                                "parameters_json_schema": s["parameters"],
                            }
                            for s in specs
                        ]
                    }
                ],
                "tool_config": {"function_calling_config": {"mode": "ANY"}},
                "automatic_function_calling": {"disable": True},
            },
        )
        if usage is not None and result.usage_metadata:
            meta = result.usage_metadata
            if meta.prompt_token_count is not None and meta.total_token_count is not None:
                usage.append(
                    (meta.prompt_token_count, meta.total_token_count - meta.prompt_token_count)
                )
        if one(result.candidates or []).finish_reason != "STOP":
            raise ToolError("Incomplete Gemini response")
        call = one(result.function_calls or [])
        return call.name, call.args
    raise ToolError("Unknown model provider")


def connect(provider, model, usage=None):
    if not model:
        raise ToolError("Supply a model identifier with --model")
    if provider in ("openai", "local"):
        from openai import OpenAI

        if provider == "local":
            import httpx

            client = OpenAI(
                base_url="http://127.0.0.1:8000/v1",
                api_key="local",
                http_client=httpx.Client(trust_env=False, follow_redirects=False),
            )
        else:
            client = OpenAI()
    elif provider == "claude":
        from anthropic import Anthropic

        client = Anthropic()
    elif provider == "gemini":
        from google import genai

        client = genai.Client()
    else:
        raise ToolError("Unknown model provider")
    return lambda prompt: extract(provider, client, model, prompt, usage)
