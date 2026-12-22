"""The funnel dashboard (docs/criteria_dashboard_funnel.md): D1 no typed numbers, and the build's text helpers."""

import re

from study_program_intelligence.report.funnel_dashboard import CONDITIONS, CONDITION_TEXT, TEMPLATE, readable, short


def visible_text(html: str) -> str:
    html = re.sub(r"<script\b.*?</script>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<style\b.*?</style>", " ", html, flags=re.S | re.I)
    html = re.sub(r"<!--.*?-->", " ", html, flags=re.S)
    html = re.sub(r"<[^>]+>", " ", html)
    return re.sub(r"&[#a-zA-Z0-9]+;", " ", html)


def test_template_has_no_typed_numbers():
    """D1: every number on the page comes from data.js; the template's visible text has no digit."""
    text = visible_text(TEMPLATE.read_text(encoding="utf-8"))
    assert not re.findall(r"\d", text), re.findall(r".{0,30}\d.{0,30}", text)


def test_template_loads_only_pinned_scripts():
    src = re.findall(r'<script src="([^"]+)"', TEMPLATE.read_text(encoding="utf-8"))
    assert src[0] == "data.js"
    assert all(s == "data.js" or re.match(r"https://cdnjs\.cloudflare\.com/ajax/libs/[a-z]+/\d+\.\d+\.\d+/", s) for s in src)


def test_readable_reasons():
    assert readable("passes") == "Passes"
    assert readable("fails: no lab EMI lacks; at least 25 first-years") == "Fails on: No lab EMI does not have; At least 25 first-years"
    assert set(CONDITIONS) == set(CONDITION_TEXT)


def test_short_names():
    assert short("data science") == "Data science"
    assert short("Cyber Security; Internet-Sicherheit") == "Cyber Security"
