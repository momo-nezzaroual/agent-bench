from parse import parse_records


def test_splits_one_line():
    assert parse_records("a,b") == [["a", "b"]]


def test_splits_several_lines():
    assert parse_records("a,b\nc,d") == [["a", "b"], ["c", "d"]]
