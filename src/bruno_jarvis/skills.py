"""Read-only, allow-listed Markdown skills for JARVIS."""

from pathlib import Path

SKILLS_DIR = Path(__file__).with_name("skills")
ALLOWED_SKILLS = {
    "aerospace_research": "Aerospace Research",
    "software_engineering": "Software Engineering",
    "content_creation": "Content Creation",
}


def list_skills() -> list[dict[str, str]]:
    return [
        {"id": skill_id, "name": name}
        for skill_id, name in ALLOWED_SKILLS.items()
        if (SKILLS_DIR / f"{skill_id}.md").is_file()
    ]


def load_skill(skill_id: str) -> dict[str, str]:
    if skill_id not in ALLOWED_SKILLS:
        raise ValueError("That skill is not installed.")
    path = SKILLS_DIR / f"{skill_id}.md"
    if not path.is_file():
        raise ValueError("That skill file is unavailable.")
    return {"id": skill_id, "name": ALLOWED_SKILLS[skill_id], "instructions": path.read_text(encoding="utf-8")}
