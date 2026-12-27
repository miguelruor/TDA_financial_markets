"""History Builder: daily observation windows with explicit alignment."""
import csv
import io
from bisect import bisect_left
from datetime import date, datetime
from math import isfinite

FIELDS = ('date', 'name', 'category', 'source', 'note')


def day(value):
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    value = str(value).strip()
    if date.fromisoformat(value).isoformat() != value:
        raise ValueError("Use YYYY-MM-DD")
    return value


def event(row):
    result = {k: str(row.get(k) or '').strip() for k in FIELDS}
    result['date'] = day(result['date'])
    if not result['name']:
        raise ValueError("Missing event name")
    return result


def read_events(text):
    reader = csv.DictReader(io.StringIO(text.lstrip('\ufeff'), newline=''), strict=True)
    fields = reader.fieldnames or []
    if not {'date', 'name'} <= set(fields) or len(fields) != len(set(fields)) or set(fields)-set(FIELDS):
        raise ValueError("Expected date,name[,category,source,note]")
    rows = []
    for row in reader:
        if None in row:
            raise ValueError("Extra fields at line %s" % reader.line_num)
        rows.append(event(row))
    return rows


def load_events(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return read_events(f.read())


def series(text):
    reader = csv.DictReader(io.StringIO(text.lstrip('\ufeff'), newline=''), strict=True)
    headers = reader.fieldnames or []
    keys = {s.strip().lower(): s for s in headers}
    value = next((keys[k] for k in ('value','price','close') if k in keys), None)
    if 'date' not in keys or not value or len(keys) != len(headers):
        raise ValueError("Expected date,value or Date,Price or Date,Close")
    result = {}
    for row in reader:
        if None in row or not row.get(keys['date']) or not row.get(value):
            raise ValueError("Invalid row %s" % reader.line_num)
        raw = row[keys['date']].strip()
        key = datetime.strptime(raw,'%m/%d/%Y').date().isoformat() if '/' in raw else day(raw)
        number = float(row[value].replace(',', ''))
        if not isfinite(number) or key in result:
            raise ValueError("Duplicate date or non-finite value: "+key)
        result[key] = number
    if not result:
        raise ValueError("No observations")
    return sorted(result.items())


class Calendar:
    """Ascending, unique observation dates. Positions refer to the input order."""
    def __init__(self, dates):
        self.days = tuple(map(day, dates))
        if not self.days or any(a >= b for a,b in zip(self.days,self.days[1:])):
            raise ValueError("Dates must be unique and ascending")

    def window(self, when, before=30, after=30, policy='next'):
        if policy not in ('next','previous','exact'):
            raise ValueError("Invalid policy")
        if any(type(n) is not int or n < 0 for n in (before,after)):
            raise ValueError("Use non-negative observation counts")
        when = day(when)
        days = self.days
        if not days[0] <= when <= days[-1]:
            return None
        i = bisect_left(days,when)
        if days[i] != when:
            if policy == 'exact':
                return None
            if policy == 'previous':
                i -= 1
        lo, hi = max(0,i-before), min(len(days),i+after+1)
        return dict(event_date=when, anchor=days[i], start=days[lo], end=days[hi-1],
                    left=lo, stop=hi, index=i, before=i-lo, after=hi-i-1,
                    clipped=lo!=i-before or hi!=i+after+1)


def mark_event(ax, window):
    """Draw on a Matplotlib date axis. The optional plotting library is caller-owned."""
    if window is None:
        raise ValueError("No matching observation")
    return ax.axvline(date.fromisoformat(window['anchor']), color='#be5427', linestyle='--')
