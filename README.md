# CRM and web analytics

I wanted to see how repeat visits affect conversion rates. I counted each visitor once per traffic source and used only unambiguous CRM statuses to calculate conversion. Both inputs are synthetic — [60 CRM records](data/crm_data.csv) and [100 web sessions](data/web_tracking.csv).

## Why the newsletter rate is 53.33%

Newsletter brought in 26 visitors across 30 sessions. Five had conflicting statuses and six had no known status. Of the 15 visitors I could classify, eight converted (53.33%). That means the rate covers only 15 of 26 visitors (57.69%).

![Conversion by traffic source on synthetic data](conversion.png)

I count Converted, Prospect and Lost as known statuses. If nobody with a known status converted, the rate is 0%. If nobody has a known status, the rate is undefined. The report shows a blank CSV cell, JSON `null` and N/A on the chart.

A visitor can appear under several sources, so these rates cannot tell me which visit caused a conversion.

## Run with Python 3.13

Use a virtual environment.

~~~sh
python -m pip install -r requirements.txt
python run.py
python -m unittest -v
~~~

The script writes `channel_metrics.csv`, `metrics.json` and `conversion.png` to `outputs/`.
