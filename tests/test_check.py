import json

import pytest

from prompt_var_check import check, find_placeholders, safe_render
from prompt_var_check.__main__ import main


def test_find_placeholders_basic():
    assert find_placeholders("Hi {name}, about {topic}.") == {"name", "topic"}


def test_escaped_braces_ignored():
    assert find_placeholders('Return JSON like {{"a": 1}} for {q}') == {"q"}


def test_attribute_and_index_use_root():
    assert find_placeholders("{doc.title} {items[0]}") == {"doc", "items"}


def test_positional_rejected():
    with pytest.raises(ValueError):
        find_placeholders("Hello {}")
    with pytest.raises(ValueError):
        find_placeholders("Hello {0}")


def test_check_missing_and_unused():
    r = check("{context}\nQ: {question}", {"question": "x", "extra": 1})
    assert r.missing == {"context"}
    assert r.unused == {"extra"}
    assert not r.ok
    assert r.summary() == "missing: context; unused: extra"


def test_check_ok():
    r = check("{a}{b}", {"a": 1, "b": 2})
    assert r.ok and r.summary() == "OK"


def test_safe_render():
    assert safe_render("Hi {n}", {"n": "Sam"}) == "Hi Sam"
    with pytest.raises(KeyError):
        safe_render("Hi {n}", {})
    with pytest.raises(KeyError):
        safe_render("Hi {n}", {"n": 1, "x": 2}, strict_unused=True)


def test_cli(tmp_path, capsys):
    t = tmp_path / "t.txt"
    v = tmp_path / "v.json"
    t.write_text("Answer {question} using {context}", encoding="utf-8")
    v.write_text(json.dumps({"question": "q"}), encoding="utf-8")
    assert main([str(t), str(v)]) == 1
    assert "missing: context" in capsys.readouterr().out
    v.write_text(json.dumps({"question": "q", "context": "c"}), encoding="utf-8")
    assert main([str(t), str(v)]) == 0
