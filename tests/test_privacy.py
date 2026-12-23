"""Guard against reintroducing personal contacts in examples and test data."""

import re
from pathlib import Path


def test_fixture_contacts_are_synthetic():
    root = Path(__file__).resolve().parents[1]
    fixtures = [
        root / "profile.example.yaml",
        *root.glob("tests/test_*.py"),
        *root.glob("tests/fixtures/*.json"),
    ]
    allowed_numbers = {
        "12025550142",
        "442079460958",
        "48000000123",
        "48000000789",
        "000000123",
        "000000789",
    }
    violations = []
    for path in fixtures:
        text = path.read_text(encoding="utf-8")
        for domain in re.findall(r"[\w.+-]+@([\w.-]+\.[a-z]+)", text, re.I):
            if domain.lower() not in {"example.test", "sub.example.test", "example.com"}:
                violations.append((path.name, "email"))
        for phone in re.findall(
            r"\+\d{1,3} [\d ()-]{8,}\d|(?<!\d)\d{3}[ -]\d{3}[ -]\d{3}(?!\d)", text
        ):
            if re.sub(r"\D", "", phone) not in allowed_numbers:
                violations.append((path.name, "phone"))
    assert not violations, "Review fixture contact types and files only"
