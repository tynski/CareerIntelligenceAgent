"""Tests for extract_profile module."""

import yaml

from src.extract_profile import extract_profile, parse_resume_markdown, save_profile


def test_parse_resume_markdown():
    sample_resume = """# Example Tester
+1 202 555 0142 | tester@example.test | github.com/example-test

## Summary
Builds fictional tools.

## Skills
**Tools:** Quartz, Pebble

## Certifications
- Example Certificate (2022)

## Education
- Sample Degree – Example Academy | 2021
- Test Diploma – Example School | 2019
"""
    profile = parse_resume_markdown(sample_resume)
    assert profile["candidate"] == {
        "name": "Example Tester",
        "contact": {
            "email": "tester@example.test",
            "phone": "+1 202 555 0142",
            "github": "github.com/example-test",
        },
        "headline": "Builds fictional tools.",
    }
    assert profile["skills"] == {"tools": [{"name": "Quartz"}, {"name": "Pebble"}]}
    assert profile["certifications"] == [{"name": "Example Certificate", "year": 2022}]
    assert len(profile["education"]) == 2
    assert profile["education"][0]["degree"] == "Sample Degree"


def test_minimal_resume_adds_no_claims_or_preferences():
    assert parse_resume_markdown("# Example Tester") == {
        "candidate": {
            "name": "Example Tester",
            "contact": {"phone": "", "email": "", "github": ""},
            "headline": "",
        },
        "skills": {},
        "targets": {"roles": [], "work_types": [], "locations": []},
        "education": [],
        "certifications": [],
    }


def test_extract_profile_from_file(tmp_path):
    resume_path = tmp_path / "resume.md"
    resume_path.write_text(
        "# Test Name\n\nemail@example.com | +123 | github.com/test\n\n## Summary\n\nEngineer",
        encoding="utf-8",
    )
    profile = extract_profile(resume_path)
    assert profile["candidate"]["name"] == "Test Name"
    assert "skills" in profile
    assert "targets" in profile


def test_save_and_reload_profile(tmp_path):
    output_path = tmp_path / "profile.yaml"
    dummy_profile = {
        "candidate": {"name": "Example Tester"},
        "skills": {"languages": [{"name": "Python", "years": 4.0}]},
    }
    save_profile(dummy_profile, output_path)
    assert output_path.exists()

    with open(output_path, "r", encoding="utf-8") as f:
        loaded = yaml.safe_load(f)
    assert loaded == dummy_profile
