"""Read a German service-charge statement (Nebenkosten- or Betriebskostenabrechnung).

Statements come as text copied from a PDF or typed in. Layouts differ, but nearly
every statement has the same parts, and this module finds them:

* the billing period ("Abrechnungszeitraum 01.01.2025 - 31.12.2025"),
* the date of the statement,
* one line per cost item: name, total for the building, distribution key, tenant's share,
* the advance payments the tenant made ("Vorauszahlungen"),
* the result: amount owed ("Nachzahlung") or refund ("Guthaben").

Anything the parser can't find stays None, so the checks can say what is missing
instead of guessing.
"""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date
from typing import Optional

AMOUNT = re.compile(r"(?<![\d.,])-?\d{1,3}(?:\.\d{3})*,\d{2}(?![\d,])|(?<![\d.,])-?\d+,\d{2}(?![\d,])")
DATE = re.compile(r"\b(\d{1,2})\.(\d{1,2})\.(\d{4})\b")

KEYS = [  # (key id, words that name it)
    ("area", ("wohnflaeche", "flaeche", "m2", "qm")),
    ("persons", ("personen", "pers.", "kopf")),
    ("consumption", ("verbrauch", "zaehler", "messung")),
    ("units", ("wohneinheit", "einheiten", "wohnungen")),
    ("shares", ("miteigentum", "mea")),
    ("direct", ("direkt", "einzelabrechnung")),
]

FRACTION = re.compile(r"(\d{1,3}(?:\.\d{3})*(?:,\d+)?)\s*/\s*(\d{1,3}(?:\.\d{3})*(?:,\d+)?)")
HEADER = ("mieter", "mietobjekt", "objekt", "wohnung", "lage", "ihre wohnflaeche", "wohnflaeche:", "anschrift")

SUMMARY = ("summe", "gesamt ihr", "ihr anteil gesamt", "zwischensumme", "vorauszahlung", "nachzahlung",
           "guthaben", "abschlag", "zu zahlen", "erstattung", "saldo", "ergebnis")


def fold(s: str) -> str:
    """Lower case, umlauts spelled out, superscripts flattened: one form to match on."""
    s = s.lower().replace("ä", "ae").replace("ö", "oe").replace("ü", "ue").replace("ß", "ss")
    return s.replace("²", "2").replace("m^2", "m2")


def euro(text: str) -> float:
    return float(text.replace(".", "").replace(",", "."))


def amounts(line: str) -> list[float]:
    return [euro(m.group()) for m in AMOUNT.finditer(line)]


def dates(line: str) -> list[date]:
    out = []
    for d, m, y in DATE.findall(line):
        try:
            out.append(date(int(y), int(m), int(d)))
        except ValueError:
            pass
    return out


@dataclass
class Item:
    name: str
    line: int
    total: Optional[float]   # cost for the whole building or billing unit
    share: Optional[float]   # the tenant's part
    key: Optional[str]       # distribution key id, see KEYS
    text: str
    fraction: Optional[tuple[float, float]] = None  # tenant units / all units, e.g. 72 m² of 1,240 m²

    @property
    def folded(self) -> str:
        return fold(self.name)


@dataclass
class Statement:
    period_start: Optional[date] = None
    period_end: Optional[date] = None
    issued: Optional[date] = None
    items: list[Item] = field(default_factory=list)
    advances: Optional[float] = None
    stated_total: Optional[float] = None
    balance: Optional[float] = None   # > 0: tenant pays (Nachzahlung), < 0: refund (Guthaben)

    @property
    def share_sum(self) -> float:
        return round(sum(i.share or 0 for i in self.items), 2)

    @property
    def period_days(self) -> Optional[int]:
        if self.period_start and self.period_end:
            return (self.period_end - self.period_start).days + 1
        return None


def _key(f: str) -> Optional[str]:
    for k, words in KEYS:
        if any(w in f for w in words):
            return k
    return None


def _fraction(line: str) -> Optional[tuple[float, float]]:
    m = FRACTION.search(line)
    if not m:
        return None
    a, b = (float(x.replace(".", "").replace(",", ".")) for x in m.groups())
    return (a, b) if 0 < a <= b else None


def _name(line: str) -> str:
    cut = AMOUNT.search(line)
    name = line[: cut.start()] if cut else line
    name = re.split(r"\s{2,}|\t|\|", name.strip())[0]
    return re.sub(r"\s*(€|eur)\s*$", "", name, flags=re.I).strip(" .:-|")


def parse(text: str) -> Statement:
    st = Statement()
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line:
            continue
        f = fold(line)
        ds, am = dates(line), amounts(line)
        if st.period_start is None and len(ds) >= 2 and ("zeitraum" in f or "abrechnungsjahr" in f or "periode" in f):
            st.period_start, st.period_end = ds[0], ds[1]
            continue
        if st.issued is None and ds and re.search(r"\b(datum|erstellt|ausgestellt|den)\b", f) and "zeitraum" not in f:
            st.issued = ds[-1]
            continue
        if not am:
            continue
        if "vorauszahlung" in f or "abschlag" in f:
            st.advances = abs(am[-1])
        elif "nachzahlung" in f or "zu zahlen" in f:
            st.balance = abs(am[-1])
        elif "guthaben" in f or "erstattung" in f:
            st.balance = -abs(am[-1])
        elif f.startswith("summe") or "gesamt ihr" in f or "ihr anteil gesamt" in f:
            st.stated_total = am[-1]
        elif not any(f.startswith(s) for s in SUMMARY + HEADER):
            name = _name(line)
            if not name or not re.search(r"[a-zäöü]", name, re.I):
                continue
            total = am[0] if len(am) >= 2 else None
            st.items.append(Item(name, n, total, am[-1], _key(f), line, _fraction(line)))
    if st.issued is None:  # a lone date near the top is usually the statement date
        for raw in text.splitlines()[:8]:
            ds = dates(raw)
            if len(ds) == 1:
                st.issued = ds[0]
                break
    return st
