from app import main


def test_greets_the_world_by_default(capsys):
    assert main([]) == 0
    assert capsys.readouterr().out.strip() == "hello world"


def test_uses_the_name_argument(capsys):
    assert main(["--name", "momo"]) == 0
    assert capsys.readouterr().out.strip() == "hello momo"
