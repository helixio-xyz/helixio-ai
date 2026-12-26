"""Local-only HTTP interface with offline, bounded tool access."""

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import Field

from .catalog import discover
from .core import NativeBook, Terms, ToolError, definitions
from .sdk import Stage, Valuation, ask, diagnose, native, steps

app = FastAPI(title="HelixIO AI", version="0.3.4")


class Prompt(Terms):
    text: str = Field(min_length=1, max_length=2000)


@app.exception_handler(ToolError)
async def rejected(_request: Request, error: ToolError):
    return JSONResponse({"status": "error", "reason": str(error)}, status_code=422)


@app.get("/products")
def products(q: str = ""):
    return discover(q)


@app.get("/tools")
def tools():
    return definitions()


@app.post("/ask", response_model_exclude_unset=True)
def value(body: Prompt) -> Valuation:
    return ask(body.text)


@app.post("/native", response_model_exclude_unset=True)
def portfolio(body: NativeBook) -> Valuation:
    return native(body.positions)


@app.post("/diagnose")
def diagnostics(body: Prompt):
    return diagnose(body.text)


@app.post("/workflow")
def stream(body: Prompt):
    iterator = steps(body.text)
    first = next(iterator)

    def events():
        yield first.model_dump_json() + "\n"
        try:
            for stage in iterator:
                yield stage.model_dump_json() + "\n"
        except ToolError as exc:
            yield Stage(stage="diagnostic", data={"reason": str(exc)}).model_dump_json() + "\n"

    return StreamingResponse(events(), media_type="application/x-ndjson")


def main():
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8765)
