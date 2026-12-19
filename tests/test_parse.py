from datetime import date

from nkcheck.parse import amounts, dates, fold, parse

from .helpers import example, statement


def test_german_amounts_and_dates():
    assert amounts("Grundsteuer 4.820,00 € Wohnfläche 72/1.240 m² 279,87 €") == [4820.0, 279.87]
    assert amounts("Summe 1.068,39") == [1068.39]
    assert amounts("Seite 1 von 2") == []
    assert dates("vom 01.01.2025 bis 31.12.2025") == [date(2025, 1, 1), date(2025, 12, 31)]
    assert dates("am 31.02.2025") == []          # not a real day
    assert fold("Müllbeseitigung, Wohnfläche m²") == "muellbeseitigung, wohnflaeche m2"


def test_reads_the_example_statement():
    st = parse(example("problem-statement.txt"))
    assert (st.period_start, st.period_end) == (date(2024, 1, 1), date(2024, 12, 31))
    assert st.issued == date(2026, 1, 8)
    assert len(st.items) == 11 and st.items[0].name == "Grundsteuer"
    g = st.items[0]
    assert (g.total, g.share, g.key, g.fraction) == (4820.0, 279.87, "area", (72.0, 1240.0))
    assert st.advances == 1920.0 and st.balance == 526.16
    assert st.stated_total == st.share_sum == 2446.16


def test_refund_is_negative_balance():
    st = parse(example("fair-statement.txt"))
    assert st.balance == -31.75 and st.advances == 2400.0
    assert {i.key for i in st.items} == {"area", "persons", "consumption"}


def test_header_lines_are_not_cost_items():
    st = parse("Mieter: Wohnung 2. OG, 64,50 m²\nAbrechnungszeitraum 01.01.2025 - 31.12.2025\n"
               "Grundsteuer 1.000,00 € Wohnfläche 64,5/900 m² 71,67 €")
    assert [i.name for i in st.items] == ["Grundsteuer"]
    assert st.items[0].fraction == (64.5, 900.0)


def test_missing_parts_stay_empty():
    st = parse("Grundsteuer 279,87 €")
    assert st.period_start is None and st.advances is None and st.balance is None
    item = st.items[0]
    assert item.total is None and item.key is None and item.share == 279.87


def test_period_length_in_days():
    st = parse(statement("Grundsteuer 4.820,00 € Wohnfläche 72/1.240 m² 279,87 €"))
    assert st.period_days == 365
