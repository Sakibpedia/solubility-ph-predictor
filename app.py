"""Full command-line application for solubility-ph-predictor.

Commands: demo, functions, run, batch, report, config, about, version.
Results are JSON-serialisable and can be exported to CSV or HTML.
"""

from __future__ import annotations

import argparse
import csv
import inspect
import json
import logging
import sys
from pathlib import Path

from . import __version__, core

AUTHOR = "S M Nazmuz Sakib"
EMAIL = "sakibpedia@gmail.com"
TOOL = "solubility-ph-predictor"
LOGGER = logging.getLogger(TOOL)


def _functions():
    return {n: obj for n, obj in vars(core).items()
            if inspect.isfunction(obj) and not n.startswith("_")}


def _coerce(text):
    if text is None:
        return None
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        return text


def call_function(name, supplied=None):
    supplied = dict(supplied or {})
    registry = _functions()
    if name not in registry:
        raise ValueError("unknown function: %s. Use 'functions' to list them." % name)
    fn = registry[name]
    signature = inspect.signature(fn)
    kwargs = {}
    for parameter in signature.parameters.values():
        if parameter.name in supplied:
            kwargs[parameter.name] = _coerce(supplied[parameter.name])
        elif parameter.default is inspect.Parameter.empty:
            raise ValueError("missing required argument: %s" % parameter.name)
    LOGGER.info("calling %s with %s", name, kwargs)
    return fn(**kwargs)


def _write_json(data, path=None):
    text = json.dumps(data, indent=2, default=str)
    if path:
        target = Path(path)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(text, encoding="utf-8")
        LOGGER.info("wrote %s", path)
    else:
        print(text)


def _read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def cmd_demo(args):
    _write_json(core.analyze(), args.json)


def cmd_functions(args):
    lines = []
    for name, fn in sorted(_functions().items()):
        doc = (fn.__doc__ or "").strip().splitlines()
        lines.append({"function": name, "signature": str(inspect.signature(fn)),
                      "description": doc[0] if doc else ""})
    _write_json(lines, args.json)


def cmd_run(args):
    function = args.function or "analyze"
    values = {}
    for item in args.arg or []:
        if "=" not in item:
            raise ValueError("expected NAME=VALUE, got %s" % item)
        key, value = item.split("=", 1)
        values[key] = value
    if args.input:
        payload = _read_json(args.input)
        function = payload.get("function", function)
        values.update(payload.get("args", {}))
    _write_json(call_function(function, values), args.json)


def cmd_batch(args):
    rows = []
    with open(args.input, newline="", encoding="utf-8") as handle:
        for index, row in enumerate(csv.DictReader(handle), 1):
            values = {k: v for k, v in row.items()
                      if k != "function" and v not in (None, "")}
            function = row.get("function") or args.function
            try:
                result = call_function(function, values)
                rows.append({"row": index, "function": function,
                             "status": "ok", "result": result})
            except Exception as exc:
                rows.append({"row": index, "function": function,
                             "status": "error", "error": str(exc)})
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["row", "function", "status", "result"])
        for item in rows:
            payload = item.get("result", item.get("error"))
            writer.writerow([item["row"], item["function"], item["status"],
                             json.dumps(payload, default=str)])
    print("Processed %d rows -> %s" % (len(rows), target))


def cmd_report(args):
    payload = _read_json(args.result) if args.result else core.analyze()
    if isinstance(payload, list):
        body = "".join("<li>%s</li>" % str(item) for item in payload)
    elif isinstance(payload, dict):
        body = "".join("<h3>%s</h3><pre>%s</pre>" % (
            key, json.dumps(value, indent=2, default=str))
            for key, value in payload.items())
    else:
        body = "<pre>%s</pre>" % payload
    page = ("<!doctype html><html><head><meta charset='utf-8'>"
            "<title>" + TOOL + " report</title><style>"
            "body{font-family:system-ui,sans-serif;max-width:900px;margin:2rem auto;color:#152b3d}"
            "pre{background:#eef3f7;padding:1rem;border-radius:8px;white-space:pre-wrap}"
            "</style></head><body><h1>" + TOOL + " report</h1>" + body +
            "<p><em>" + AUTHOR + " &lt;" + EMAIL + "&gt; · research use only</em></p>"
            "</body></html>")
    target = Path(args.html)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding="utf-8")
    print("Wrote %s" % args.html)


def cmd_config(args):
    _write_json({"function": "analyze", "args": {}}, args.json)


def cmd_about(args):
    print(TOOL + " — pharmacological analytical application")
    print("Author: " + AUTHOR + " <" + EMAIL + ">")
    print("Copyright (c) 2026 S M Nazmuz Sakib. MIT licensed.")
    print("Research and teaching software only; not a medical device.")


def cmd_version(args):
    print(TOOL + " " + __version__)


def build_parser():
    parser = argparse.ArgumentParser(
        prog=TOOL, description="Full application: " + TOOL)
    parser.add_argument("--version", action="version", version="%(prog)s " + __version__)
    parser.add_argument("--log", help="Write a timestamped log file")
    parser.add_argument("--quiet", action="store_true", help="Suppress console logging")
    sub = parser.add_subparsers(dest="command")

    p = sub.add_parser("demo", help="Run the built-in demonstration")
    p.add_argument("--json", help="Write JSON result to this file")
    p.set_defaults(func=cmd_demo)

    p = sub.add_parser("functions", help="List callable functions with signatures")
    p.add_argument("--json", help="Write JSON result to this file")
    p.set_defaults(func=cmd_functions)

    p = sub.add_parser("run", help="Call a function with NAME=VALUE arguments")
    p.add_argument("--function", help="Function name (default: analyze)")
    p.add_argument("--arg", action="append", help="Argument NAME=VALUE (repeatable)")
    p.add_argument("--input", help="JSON job file with function and args")
    p.add_argument("--json", help="Write JSON result to this file")
    p.set_defaults(func=cmd_run)

    p = sub.add_parser("batch", help="Process a CSV file row by row")
    p.add_argument("--input", required=True, help="CSV with optional 'function' column")
    p.add_argument("--function", default="analyze", help="Fallback function name")
    p.add_argument("--output", required=True, help="CSV output file")
    p.set_defaults(func=cmd_batch)

    p = sub.add_parser("report", help="Render a JSON result as standalone HTML")
    p.add_argument("--result", help="JSON result file (default: demo result)")
    p.add_argument("--html", required=True, help="HTML output file")
    p.set_defaults(func=cmd_report)

    p = sub.add_parser("config", help="Write a JSON job template")
    p.add_argument("--json", required=True, help="Template output file")
    p.set_defaults(func=cmd_config)

    sub.add_parser("about", help="Author, licence and scope").set_defaults(func=cmd_about)
    sub.add_parser("version", help="Print version").set_defaults(func=cmd_version)
    return parser


def main(argv=None):
    parser = build_parser()
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.WARNING if args.quiet else logging.INFO,
        filename=args.log,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    if not getattr(args, "func", None):
        parser.print_help()
        return 0
    try:
        args.func(args)
    except Exception as exc:
        LOGGER.exception("command failed")
        print("error: %s" % exc, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
