from calc import add


def test_positive_numbers():
    assert add(2, 3) == 5
    assert add(10, 32) == 42


def test_negative_numbers():
    assert add(-2, -3) == -5
    assert add(-2, 5) == 3


def test_zero_and_floats():
    assert add(0, 7) == 7
    assert add(0.5, 0.25) == 0.75
