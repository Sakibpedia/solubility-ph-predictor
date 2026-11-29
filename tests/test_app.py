"""Application-level tests for solubility-ph-predictor."""
from __future__ import annotations

import json

from solubilityph.app import build_parser, call_function, main


def test_parser_has_all_commands():
    parser = build_parser()
    assert "demo" in parser._subparsers._group_actions[0].choices


def test_demo_returns_json(capsys):
    assert main(["demo"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert isinstance(payload, dict) and "model" in payload


def test_functions_lists_analyze(capsys):
    assert main(["functions"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert any(item["function"] == "analyze" for item in payload)


def test_call_function_analyze():
    assert isinstance(call_function("analyze"), dict)


def test_about(capsys):
    assert main(["about"]) == 0
    out = capsys.readouterr().out
    assert "S M Nazmuz Sakib" in out and "sakibpedia@gmail.com" in out


def test_examples(capsys):
    assert main(["examples"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert any(item["command"] == "demo" for item in payload)


def test_plot_creates_png(tmp_path, capsys):
    target = tmp_path / "chart.png"
    assert main(["plot", "--png", str(target)]) == 0
    assert target.exists() and target.stat().st_size > 0


def test_interactive_quit(monkeypatch, capsys):
    answers = iter(["help", "quit"])
    monkeypatch.setattr("builtins.input", lambda prompt="": next(answers))
    assert main(["interactive"]) == 0
    assert "interactive mode" in capsys.readouterr().out
