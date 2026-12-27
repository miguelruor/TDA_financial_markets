"""Select existing notebook log returns without recomputing the first return."""
import pandas as pd

from .core import Calendar


def select_returns(returns, when, *, before=14, after=3, unit="months", policy="next"):
    """Return a Series and metadata. Month bounds follow the original event date."""
    if not isinstance(returns.index, pd.DatetimeIndex):
        raise ValueError("Expected a DatetimeIndex")
    if any(type(n) is not int or n < 0 for n in (before, after)):
        raise ValueError("Expected non-negative integer window sizes")
    cal = Calendar(returns.index)
    if unit == "rows":
        info = cal.window(when, before, after, policy)
    elif unit == "months":
        info = cal.window(when, 0, 0, policy)
    else:
        raise ValueError("Use months or rows")
    if info is None:
        raise ValueError("No matching observation for this event and policy")
    if unit == "months":
        event = pd.Timestamp(info["event_date"], tz=returns.index.tz)
        start = event - pd.DateOffset(months=before)
        end = event + pd.DateOffset(months=after)
        left = returns.index.searchsorted(start)
        stop = returns.index.searchsorted(end, side="right")
        i = info["index"]
        if not left <= i < stop:
            raise ValueError("Aligned date falls outside the requested interval")
        info.update(left=int(left), stop=int(stop), start=cal.days[left],
                    end=cal.days[stop-1], before=int(i-left), after=int(stop-i-1),
                    clipped=start < returns.index[0] or end > returns.index[-1])
    info.update(policy=policy, unit=unit, requested_before=before, requested_after=after)
    return returns.iloc[info["left"]:info["stop"]], info
