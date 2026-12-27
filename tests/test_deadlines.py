from datetime import date

from nkcheck.deadlines import deadlines, end_of_month_after
from nkcheck.parse import parse

from .helpers import example, statement


def test_end_of_twelfth_month():
    assert end_of_month_after(date(2025, 12, 31)) == date(2026, 12, 31)
    assert end_of_month_after(date(2025, 6, 30)) == date(2026, 6, 30)
    assert end_of_month_after(date(2026, 3, 15)) == date(2027, 3, 31)
    assert end_of_month_after(date(2023, 2, 10)) == date(2024, 2, 29)   # leap year


def test_late_statement_after_twelve_months():
    d = deadlines(parse(example("problem-statement.txt")), today=date(2026, 2, 1))
    assert d.billing_deadline == date(2025, 12, 31)
    assert d.received == date(2026, 1, 8) and d.received_is_estimate
    assert d.late is True
    assert d.objection_deadline == date(2027, 1, 31)


def test_on_time_and_days_left_to_object():
    st = parse(statement("Grundsteuer 4.820,00 € Wohnfläche 72/1.240 m² 279,87 €", issued="20.06.2026"))
    d = deadlines(st, received=date(2026, 6, 25), today=date(2026, 12, 16))
    assert d.late is False and not d.received_is_estimate
    assert d.objection_deadline == date(2027, 6, 30)
    assert d.days_left == 196


def test_last_day_still_counts():
    st = parse(statement("Grundsteuer 279,87 €", issued="31.12.2026"))
    assert deadlines(st).late is False
    assert deadlines(st, received=date(2027, 1, 1)).late is True


def test_unknown_without_dates():
    d = deadlines(parse("Grundsteuer 279,87 €"))
    assert d.late is None and d.billing_deadline is None and d.objection_deadline is None
