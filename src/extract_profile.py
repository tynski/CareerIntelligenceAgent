"""Extract structured profile.yaml from resume.md."""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import yaml


def extract_name(lines: Iterable[str]) -> str:
    """Extract the name from the first non empty H1 Markdown heading.

    Raises:
        ValueError: If no valid name heading is found.
    """
    for line in lines:
        if line.startswith("# "):
            name = line.removeprefix("# ").strip()
            if name:
                return name
    raise ValueError("No name heading found in the document.")


def parse_resume_markdown(markdown_text: str) -> dict[str, Any]:
    """Parse resume markdown into structured sections."""
    lines = [line.rstrip() for line in markdown_text.splitlines()]

    # Extract name and contact from top lines
    name = extract_name(lines)

    contact_info = {"phone": "", "email": "", "github": ""}
    for line in lines:
        if "@" in line and "|" in line:
            parts = [p.strip() for p in line.split("|")]
            for part in parts:
                if re.match(r"^\+?\d[\d\s]+$", part):
                    contact_info["phone"] = part
                elif "@" in part:
                    contact_info["email"] = part
                elif "github.com" in part:
                    contact_info["github"] = part

    # Section extraction
    sections: dict[str, list[str]] = {}
    current_section = ""
    for line in lines:
        if line.startswith("## "):
            current_section = line.replace("## ", "").strip().lower()
            sections[current_section] = []
        elif current_section:
            sections[current_section].append(line)

    summary_text = " ".join([line.strip() for line in sections.get("summary", []) if line.strip()])

    # Skills parsed from the Skills section
    skills_lines = sections.get("skills", [])
    raw_skills: dict[str, list[str]] = {}
    for line in skills_lines:
        line = line.strip()
        if line.startswith("**") and ":**" in line:
            cat_match = re.match(r"\*\*(.+?):\*\*\s*(.*)", line)
            if cat_match:
                cat_name = cat_match.group(1).strip().lower()
                items = [item.strip() for item in cat_match.group(2).split(",") if item.strip()]
                raw_skills[cat_name] = items

    # Certifications
    certs: list[dict[str, Any]] = []
    for line in sections.get("certifications", []):
        line = line.strip()
        if line.startswith("- "):
            cert_text = line.replace("- ", "").strip()
            year_match = re.search(r"\((\d{4})\)", cert_text)
            year = int(year_match.group(1)) if year_match else None
            clean_name = re.sub(r"\s*\(\d{4}\)", "", cert_text).strip()
            certs.append({"name": clean_name, "year": year})

    # Education
    education: list[dict[str, Any]] = []
    for line in sections.get("education", []):
        line = line.strip()
        if line.startswith("- "):
            edu_text = line.replace("- ", "").strip()
            # Format: Degree – Institution | Year
            parts = [p.strip() for p in edu_text.split("–")]
            degree = parts[0] if parts else edu_text
            institution = ""
            year = None
            if len(parts) > 1:
                inst_parts = [p.strip() for p in parts[1].split("|")]
                institution = inst_parts[0]
                if len(inst_parts) > 1 and inst_parts[1].isdigit():
                    year = int(inst_parts[1])
            education.append({"degree": degree, "institution": institution, "year": year})

    return {
        "candidate": {"name": name, "contact": contact_info, "headline": summary_text},
        "targets": {"roles": [], "work_types": [], "locations": []},
        "skills": {
            group: [{"name": skill} for skill in items] for group, items in raw_skills.items()
        },
        "certifications": certs,
        "education": education,
    }


def extract_profile(resume_path: Path | str) -> dict[str, Any]:
    """Read resume and return parsed profile dictionary."""
    path = Path(resume_path)
    if not path.exists():
        raise FileNotFoundError(f"Resume not found at {path}")
    text = path.read_text(encoding="utf-8")
    return parse_resume_markdown(text)


def save_profile(profile: dict[str, Any], output_path: Path | str) -> None:
    """Save profile dictionary to YAML file."""
    path = Path(output_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        yaml.safe_dump(profile, f, sort_keys=False, allow_unicode=True)


def main() -> None:
    project_root = Path(__file__).resolve().parent.parent
    resume_file = project_root / "data" / "resume.md"
    output_file = project_root / "data" / "profile.yaml"

    profile = extract_profile(resume_file)
    save_profile(profile, output_file)
    print(f"Successfully extracted profile to {output_file}")


if __name__ == "__main__":
    main()
