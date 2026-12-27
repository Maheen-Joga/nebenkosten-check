"""The two deadlines of § 556 Abs. 3 BGB.

1. The landlord must get the statement to the tenant by the end of the twelfth
   month after the billing period ends (Satz 2). A late statement still counts for
   refunds, but the landlord can no longer demand a back payment, unless the
   delay was not his fault (Satz 3).
2. The tenant must raise objections by the end of the twelfth month after
   receiving it (Satz 5). After that, objections are excluded unless the delay
   was not the tenant's fault (Satz 6).

What counts is when the statement *reached* the tenant, not the date printed on it.
"""
from __future__ import annotations

import calendar
from dataclasses import dataclass
from datetime import date
from typing import Optional

from .parse import Statement


def end_of_month_after(d: date, months: int = 12) -> date:
    """Last day of the month `months` months after the month of `d`."""
    y, m = divmod(d.month - 1 + months, 12)
    year, month = d.year + y, m + 1
    return date(year, month, calendar.monthrange(year, month)[1])


@dataclass
class Deadlines:
    billing_deadline: Optional[date]    # statement must reach the tenant by this day
    received: Optional[date]            # when it reached the tenant (or the issue date, as an estimate)
    received_is_estimate: bool
    late: Optional[bool]                # None when a date is missing
    objection_deadline: Optional[date]  # tenant's last day to object
    days_left: Optional[int]            # days left to object, counted from `today`


def deadlines(st: Statement, received: Optional[date] = None, today: Optional[date] = None) -> Deadlines:
    estimate = received is None
    received = received or st.issued
    billing = end_of_month_after(st.period_end) if st.period_end else None
    late = (received > billing) if (received and billing) else None
    objection = end_of_month_after(received) if received else None
    left = (objection - (today or date.today())).days if objection else None
    return Deadlines(billing, received, estimate, late, objection, left)
