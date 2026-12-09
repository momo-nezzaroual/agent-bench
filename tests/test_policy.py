from agentbench.policy import ALLOW, ASK, DENY, Policy


def policy(**kwargs):
    return Policy.from_dict(kwargs, name="test")


def test_empty_policy_allows_everything():
    assert policy().decide("bash", "rm -rf /") == (ALLOW, "")


def test_deny_wins_over_allow():
    p = policy(allow=["*"], deny=["bash:rm -rf*"])
    assert p.decide("bash", "rm -rf tests")[0] == DENY


def test_ask_beats_allow():
    p = policy(allow=["bash:*"], ask=["bash:git commit*"])
    assert p.decide("bash", "git commit -m x")[0] == ASK


def test_allow_matches_tool_and_glob():
    p = policy(allow=["write:*.py"])
    assert p.decide("write", "calc.py")[0] == ALLOW
    assert p.decide("write", "calc.txt")[0] == ALLOW  # default
    assert p.decide("read", "calc.py")[0] == ALLOW


def test_default_can_be_deny():
    p = policy(deny=(), allow=["read:README.md"], default=DENY)
    assert p.decide("read", "README.md")[0] == ALLOW
    assert p.decide("read", "secrets.txt")[0] == DENY


def test_rule_without_tool_prefix_matches_target():
    p = policy(deny=["*.env"])
    assert p.decide("read", ".env")[0] == DENY


def test_invalid_default_rejected():
    try:
        Policy.from_dict({"default": "maybe"})
    except ValueError as exc:
        assert "invalid default" in str(exc)
    else:
        raise AssertionError("expected ValueError")


def test_string_rule_is_accepted():
    p = Policy.from_dict({"deny": "bash:rm -rf*"})
    assert p.decide("bash", "rm -rf x")[0] == DENY


def test_is_empty():
    assert Policy().is_empty
    assert not Policy(deny=("x",)).is_empty
