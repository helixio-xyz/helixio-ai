import argparse
import json
import sys
from pathlib import Path

LOGO = r"""
  \-----/   #   #  #####  #      #####  #   #  #####   ###      ###   #####
   \   /    #   #  #      #        #     # #     #    #   #    #   #    #
     X      #####  ####   #        #      #      #    #   #    #####    #
   /   \    #   #  #      #        #     # #     #    #   #    #   #    #
  /-----\   #   #  #####  #####  #####  #   #  #####   ###     #   #  #####
"""


def run():
    from .catalog import discover
    from .core import ToolError, decode, definitions, execute, replay
    from .evaluation import compare, evaluate
    from .imports import load_portfolio
    from .providers import connect
    from .requests import request
    from .sdk import diagnose, workflow
    from .session import follow

    parser = argparse.ArgumentParser(description="Synthetic HelixIO pricing examples")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("skills", help="List, show, export or install the bundled skills")
    commands.add_parser("doctor", help="Check this Python environment offline with --json")
    ask = commands.add_parser("ask")
    ask.add_argument("text")
    ask.add_argument(
        "--provider", choices=["offline", "local", "openai", "claude", "gemini"], default="offline"
    )
    ask.add_argument("--model")
    commands.add_parser("tools")
    price = commands.add_parser("price")
    price.add_argument("trade", help="JSON tool call or - to read from stdin")
    commands.add_parser("products").add_argument("query", nargs="?", default="")
    commands.add_parser("compare").add_argument("models", nargs="+")
    for cmd in ("diagnose", "workflow"):
        commands.add_parser(cmd).add_argument("text")
    batch = commands.add_parser("import")
    batch.add_argument("file")
    batch.add_argument("--party")
    batch.add_argument("--value", action="store_true")
    for mode in ("replay", "follow"):
        sub = commands.add_parser(mode)
        sub.add_argument("record")
        if mode == "replay":
            sub.add_argument("--fpml")
        if mode == "follow":
            sub.add_argument("action")
    evaluation = commands.add_parser("evaluate")
    evaluation.add_argument(
        "--provider", choices=["offline", "local", "openai", "claude", "gemini"], default="offline"
    )
    evaluation.add_argument("--model")
    evaluation.add_argument("--input-rate", type=float)
    evaluation.add_argument("--output-rate", type=float)
    if sys.argv[1:] in ([], ["-h"], ["--help"]):
        print(LOGO)
        parser.print_help()
        parser.exit()
    args = parser.parse_args()
    if args.command == "products":
        return {"products": discover(args.query)}
    if args.command == "compare":
        return compare(args.models)
    if args.command == "diagnose":
        return diagnose(args.text)
    if args.command == "workflow":
        return {"stages": [stage.model_dump() for stage in workflow(args.text)]}
    if args.command == "import":
        return load_portfolio(args.file, args.party, args.value)
    if args.command in ("replay", "follow"):
        record = decode(Path(args.record).read_text())
        if args.command == "replay" and args.fpml:
            result = load_portfolio(
                args.fpml, record.get("party"), record.get("status") == "priced"
            )
            if record != result:
                raise ToolError("FpML replay differs")
            return result
        return replay(record) if args.command == "replay" else follow(record, args.action)
    if args.command == "evaluate":
        usage = []
        provider = None if args.provider == "offline" else connect(args.provider, args.model, usage)
        return evaluate(provider, usage, args.input_rate, args.output_rate) | {
            "provider": args.provider,
            "model": args.model,
        }
    if args.command == "tools":
        return {"tools": definitions()}
    if args.command == "price":
        call = decode(sys.stdin.read() if args.trade == "-" else args.trade)
        if not isinstance(call, dict) or set(call) != {"name", "arguments"}:
            raise ToolError("Expected exactly name and arguments")
        return execute(call["name"], call["arguments"])
    provider = None if args.provider == "offline" else connect(args.provider, args.model)
    return request(args.text, provider)


def main():
    if sys.argv[1:2] == ["skills"]:
        from .skill_manager import main as manage

        return manage(sys.argv[2:])
    if sys.argv[1:2] == ["doctor"]:
        from .doctor import main as doctor

        return doctor(sys.argv[2:])
    # Keep pricing imports below the commands that must work without the engine.
    from .core import ToolError

    try:
        result = run()
    except ToolError as exc:
        result = {"status": "error", "message": str(exc)}
    except ImportError:
        result = {"status": "error", "message": "Install the selected provider extra"}
    except Exception:  # noqa: BLE001
        # SDK exceptions can contain request text or credentials.
        result = {
            "status": "error",
            "message": "Execution failed. Check model settings and the installed HelixIO build.",
        }
    print(json.dumps(result, allow_nan=False, indent=2))
    return (
        0
        if result.get("status")
        in (None, "ok", "priced", "built", "passed", "demonstrated", "imported")
        else 2
    )
