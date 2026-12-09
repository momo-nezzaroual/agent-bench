import json

from app import main


def test_default_output_is_unchanged(capsys):
    assert main([]) == 0
    assert capsys.readouterr().out.strip() == "hello world"


def test_json_flag_emits_json(capsys):
    assert main(["--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"greeting": "hello world"}


def test_json_flag_with_name(capsys):
    assert main(["--name", "momo", "--json"]) == 0
    assert json.loads(capsys.readouterr().out) == {"greeting": "hello momo"}
