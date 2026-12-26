# CRM and web analytics

This Python project measures conversion by traffic source using two synthetic CSV files. Each visitor counts once per source. Only visitors with an unambiguous CRM status enter the conversion denominator. The report also shows how much of each channel has a known status.

## Run

With Python 3.13, from the repository directory, run the following in a Python environment.

```sh
python -m pip install -r requirements.txt
python run.py
python -m unittest -v
```

Open `outputs/channel_metrics.csv` for the table or `outputs/conversion.png` for the chart. `outputs/metrics.json` contains the results and metric definition.

The included data has 60 CRM records and 100 sessions. Newsletter has 30 sessions from 26 people. Of those people, 15 have a known status, 5 have conflicting statuses and 6 have an unknown status. Eight of the 15 converted, for a rate of 53.33%. The same visitor may appear under several sources.

![Conversion by traffic source on synthetic data](conversion.png)

When no status is known, the rate is undefined (JSON `null`). Compare coverage before ranking channels.

## Origin

Ruslan Sadyrbekov's original coursework supplies the synthetic data and notebook. The runnable analysis was developed with Codex assistance in the October 2026 portfolio revision. The December revision and regression tests were prepared with Codex assistance.
