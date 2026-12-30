# CRM and web analytics

I wanted to see how repeat visits affect conversion rates. I counted each visitor once per traffic source and used only unambiguous CRM statuses to calculate conversion. Both inputs are synthetic — [60 CRM records](data/crm_data.csv) and [100 web sessions](data/web_tracking.csv).

[Read the one-page findings in English or German](bi/CRM_Channel_Analysis_EN_DE.pdf) · [Explore the newsletter scenario](https://ruslan-sadyrbekov.github.io/#crm)

## Why the newsletter rate is 53.33%

Newsletter brought in 26 visitors across 30 sessions. Five had conflicting statuses and six had no known status. Of the 15 visitors I could classify, eight converted (53.33%). That means the rate covers only 15 of 26 visitors (57.69%).

![Conversion by traffic source on synthetic data](conversion.png)

I count Converted, Prospect and Lost as known statuses. If nobody with a known status converted, the rate is 0%. If nobody has a known status, the rate is undefined. The report shows a blank CSV cell, JSON `null` and N/A on the chart.

A visitor can appear under several sources, so these rates cannot tell me which visit caused a conversion.

## Why the totals change

![Coverage and two conversion measures by source, with a deduplicated total](bi/overview.svg)

The four channel counts add up to 85. I found 22 people in more than one channel, so the overall total is 61 distinct visitors. Of those, 39 have a clear status, eight have conflicting records and 14 have no known status. Counting each source as a separate audience would also overstate the number of conversions.

For the newsletter I would review the five conflicts first. Eight confirmed conversions put the minimum at 30.77% of all 26 visitors. If the other eleven all converted, the rate would be 73.08%. These are possible extremes, not forecasts.

## Run with Python 3.13

Use a virtual environment.

~~~sh
python -m pip install -r requirements.txt
python run.py
python export_bi.py
python -m unittest -v
~~~

The script writes `channel_metrics.csv`, `metrics.json` and `conversion.png` to `outputs/`.

The second script runs a [SQLite query](bi/visitors.sql) and writes a separate table to `outputs/Visits.csv`. I group CRM rows by visitor before joining them to visits. A missing CRM row stays in the result. Without an event timestamp I cannot choose the latest of two conflicting statuses. The tests compare the SQL result to the pandas analysis and check the distinct total.

## Which records need review?

The [review query](bi/review.sql) counts each visitor’s channels using a window function, then lists unresolved cases with conflicts first. Import the exported CSV into a SQLite table named Visits to run it. There are 22 people with an unclear status. Separately, 22 people visited more than one channel. Those groups only partially overlap.

## Power BI

1. Import `Visits.csv` as **Visits**. Set **user_id**, **source** and **status** to text and **sessions** to whole number.
2. Add the nine [DAX measures](bi/measures.dax) individually. Format Coverage, Conversion rate and Confirmed share as percentages.
3. Put source in a slicer. Use Visitors, Known visitors and Conversions on cards. In a table by source, compare Coverage, Conversion rate and Confirmed share with Unknown and Conflicts.
4. Choose newsletter to check 8 / 15, 15 / 26 and 8 / 26. Clear the filter to check 17 / 39, 39 / 61 and 17 / 61. The total must be recalculated from unique people. Summing channel counts or averaging rates gives a different result.

The chart above is a static reference calculated from the fictional data. It can be checked without Power BI.
