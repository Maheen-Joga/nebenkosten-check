from pathlib import Path

EXAMPLES = Path(__file__).resolve().parent.parent / "examples"


def example(name: str) -> str:
    return (EXAMPLES / name).read_text(encoding="utf-8")


def statement(*lines: str, period="01.01.2025 - 31.12.2025", issued="20.06.2026",
              advances="1.200,00 €", balance="Nachzahlung 0,00 €") -> str:
    """A small statement with the given cost lines, for focused tests."""
    head = [f"Berlin, den {issued}", f"Abrechnungszeitraum: {period}", ""]
    tail = ["", f"Vorauszahlungen {advances}", balance]
    return "\n".join(head + list(lines) + tail)
