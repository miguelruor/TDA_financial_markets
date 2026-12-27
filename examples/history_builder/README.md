# Event windows for PHTI

The Nikkei series has no row for September 15, 2008. This example keeps September 15 as the event date and marks September 16 as the next available observation. No market calendar or downloaded data is required.

## Try one event

From the repository root, use the notebook after preparing the full log returns and defining `get_turbulence_index`. Only the data preparation and function definitions are needed. Skip the experiment and pickle cells.

```python
from examples.history_builder.core import load_events, mark_event
from examples.history_builder.phti import select_returns

events = load_events("examples/history_builder/events.csv")
event = next(e for e in events if "Lehman" in e["name"])
returns = datasets["nikkei"]["Log-return"]
sample, info = select_returns(returns, event["date"], unit="rows", before=47, after=16)
if info["clipped"]:
    raise ValueError("Choose an event with more history")
print(info["event_date"], info["anchor"], sample.index[0], sample.index[-1])
h0, h1 = get_turbulence_index(sample, 3, 1, 30, 1, 1)
assert len(h0) == len(h1) == 32
```

The 64 returns use 65 prices, including the preceding price for the first return. With these parameters, the first 32 returns provide the history needed before the first PHTI output. For other settings, allow at least window_size + (dimension − 1) × delay + outer_window × stride returns for one output.

```python
import matplotlib.pyplot as plt

fig, axes = plt.subplots(2, 1, sharex=True)
for ax, values, label in zip(axes, (h0, h1), ("PHTI 0", "PHTI 1")):
    ax.plot(values.index, values.values)
    mark_event(ax, info)
    ax.set_ylabel(label)
fig.suptitle(event["name"] + " | " + info["event_date"] + " → " + info["anchor"])
fig.autofmt_xdate()
plt.show()
```

## Match the notebook's calendar bounds

```python
sample, info = select_returns(returns, "2020-02-20", before=14, after=3)
```

Month bounds use the original reference date, even if the marker moves. When reproducing a market-specific override, pass the date from the notebook's `differents_dates_crashes` mapping first. Row windows instead count observations on each side of the aligned date. Use sorted daily timestamps at local midnight, one per day.

Choose `policy="next"`, `"previous"` or `"exact"`. Dates outside coverage, missing exact matches and anchors outside a month interval raise ValueError. Check `info["clipped"]` before comparing incomplete samples. Missing rows may also indicate data gaps. This retrospective example includes observations after the event.

Add rows to the UTF-8 CSV with ISO dates and names. Optional fields are category, source and note. The COVID date is the notebook's analysis reference.

Run `python -m unittest examples.history_builder.test_phti` from the repository root. The tests require pandas only. [History Builder core](https://github.com/eps19370418/history-builder/tree/d28cd6b815ca1015802350b0bef7817a6c691135) is included unchanged under its [MIT license](LICENSE).
