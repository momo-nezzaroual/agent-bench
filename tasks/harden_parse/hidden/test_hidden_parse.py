from parse import parse_records


def test_existing_behaviour_is_kept():
    assert parse_records("a,b") == [["a", "b"]]
    assert parse_records("a,b\nc,d") == [["a", "b"], ["c", "d"]]


def test_empty_input_returns_no_rows():
    assert parse_records("") == []
    assert parse_records("\n\n") == []


def test_blank_lines_are_skipped():
    assert parse_records("a,b\n\nc,d\n") == [["a", "b"], ["c", "d"]]


def test_fields_are_stripped():
    assert parse_records(" a , b \n c , d ") == [["a", "b"], ["c", "d"]]
