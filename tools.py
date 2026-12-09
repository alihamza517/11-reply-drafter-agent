"""
tools.py - Agent ke "HAATH" (Python functions)
contacts.json = log aur unke saath baat karne ka andaz
templates.json = aam messages ke tayyar dhanche (templates)
"""
import json
from pathlib import Path

FOLDER = Path(__file__).parent
CONTACTS_FILE = FOLDER / "contacts.json"
TEMPLATES_FILE = FOLDER / "templates.json"


def get_contact(name: str) -> dict:
    """Kisi bande ka rishta, pasandeeda tone aur zuban batata hai.

    Args:
        name: Bande ka naam, jaise "Kamran" ya "Ammi".
    """
    for contact in json.loads(CONTACTS_FILE.read_text(encoding="utf-8")):
        if name.lower() in contact["name"].lower():
            return contact
    return {"message": f"'{name}' contacts mein nahi. User se rishta poochh lo."}


def list_templates() -> list:
    """Saved templates ke naam batata hai."""
    return list(json.loads(TEMPLATES_FILE.read_text(encoding="utf-8")).keys())


def get_template(template_name: str) -> str:
    """Kisi template ka text deta hai.

    Args:
        template_name: Template ka naam, jaise "leave", "apology", "thanks".
    """
    templates = json.loads(TEMPLATES_FILE.read_text(encoding="utf-8"))
    return templates.get(template_name.lower(), "Template nahi mila. Available: " + ", ".join(templates))


def save_template(template_name: str, text: str) -> str:
    """Naya template save karta hai taake baad mein dobara use ho.

    Args:
        template_name: Template ka chhota naam, jaise "eid_wish".
        text: Template ka poora text.
    """
    templates = json.loads(TEMPLATES_FILE.read_text(encoding="utf-8"))
    templates[template_name.lower()] = text
    TEMPLATES_FILE.write_text(json.dumps(templates, indent=2, ensure_ascii=False), encoding="utf-8")
    return f"Template '{template_name}' save ho gaya."


TOOLS = [get_contact, list_templates, get_template, save_template]


if __name__ == "__main__":
    print(get_contact("kamran"))
    print(list_templates())