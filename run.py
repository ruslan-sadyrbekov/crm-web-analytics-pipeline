"""Reproducible user-level channel analysis of the supplied synthetic data."""
from pathlib import Path
import json
import math
import pandas as pd

BASE = Path(__file__).resolve().parent


def analyse(crm, web):
    crm = crm[['user_id', 'lead_status']].drop_duplicates()
    if crm.user_id.isna().any():
        raise ValueError('CRM user ID is required.')

    # There is no timestamp to tell which status came last.
    def get_status(statuses):
        if statuses.nunique(dropna=False) == 1:
            return statuses.iloc[0]
        return 'Conflict'

    crm = crm.groupby('user_id')['lead_status'].agg(get_status).reset_index()

    web = web.copy()
    if web[['user_id', 'session_id']].isna().any().any():
        raise ValueError('Every session needs a user and session ID.')
    web['time_spent_sec'] = pd.to_numeric(web.time_spent_sec, errors='raise')
    if (web.time_spent_sec.isna().any() or not web.time_spent_sec.map(math.isfinite).all()
            or (web.time_spent_sec < 0).any()):
        raise ValueError('Session duration must be finite, non-negative and present.')
    # Exact duplicates are safe to remove; conflicting session records need review.
    web = web.drop_duplicates()
    if web.duplicated(['user_id', 'session_id']).any():
        raise ValueError('Conflicting duplicate sessions must be resolved at source.')
    web['utm_source'] = web.utm_source.fillna('Unknown')
    merged = web.merge(crm, on='user_id', how='left', validate='many_to_one')
    merged['lead_status'] = merged.lead_status.fillna('Unknown')

    people = merged[['utm_source', 'user_id', 'lead_status']].drop_duplicates()
    people['converted'] = people.lead_status.eq('Converted')
    people['known'] = people.lead_status.isin(['Converted', 'Prospect', 'Lost'])
    people['conflict'] = people.lead_status.eq('Conflict')

    summary = people.groupby('utm_source').agg(
        unique_users=('user_id', 'nunique'),
        converted_users=('converted', 'sum'),
        known_users=('known', 'sum'),
        conflicting_users=('conflict', 'sum')
    )
    sessions = merged.groupby('utm_source')
    summary['sessions'] = sessions.size()
    summary['total_time_spent_sec'] = sessions['time_spent_sec'].sum()
    summary['unknown_users'] = (
        summary.unique_users - summary.known_users - summary.conflicting_users
    )

    # A source without known statuses has no conversion rate.
    denominator = summary.known_users.replace(0, float('nan'))
    summary['conversion_rate_pct'] = (100 * summary.converted_users / denominator).round(2)
    coverage = 100 * summary.known_users / summary.unique_users
    summary['status_coverage_pct'] = coverage.round(2)
    order = ['conversion_rate_pct', 'unique_users']
    return summary.sort_values(order, ascending=False).reset_index()


def main(base=BASE):
    df_crm = pd.read_csv(base / 'data/crm_data.csv', dtype={'user_id': 'string'})
    df_web = pd.read_csv(
        base / 'data/web_tracking.csv',
        dtype={'user_id': 'string', 'session_id': 'string', 'utm_source': 'string'}
    )
    result = analyse(df_crm, df_web)
    out = base / 'outputs'
    out.mkdir(exist_ok=True)
    channels = result.to_dict(orient='records')
    for channel in channels:
        # A rate of 0% requires a nonzero denominator. Missing evidence is different.
        if channel['known_users'] == 0:
            channel['conversion_rate_pct'] = None
    metadata = {
        'input_crm_rows': len(df_crm),
        'input_web_rows': len(df_web),
        'synthetic_data': True,
        'metric': 'Converted unique users / users with an unambiguous known CRM status within each UTM source',
        'limitation': 'Users can appear in multiple sources; this is not causal or last-touch attribution.',
        'undefined_rate': 'null when known_users is zero',
        'channels': channels
    }
    encoded = json.dumps(metadata, indent=2, allow_nan=False, ensure_ascii=False)
    result.to_csv(out / 'channel_metrics.csv', index=False, na_rep='')
    (out / 'metrics.json').write_text(encoded, encoding='utf-8')

    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(figsize=(8, 4.5))
    for i, row in enumerate(result.iloc[: : -1].itertuples()):
        rate = row.conversion_rate_pct
        if row.known_users:
            ax.barh(i, rate, color='#0e766e', height=0.62)
            inside = rate > 80
            ax.text(rate - 2 if inside else rate + 2, i, f'{rate:.2f}%',
                    ha='right' if inside else 'left', va='center',
                    color='white' if inside else '#133743')
        else:
            ax.text(2, i, 'N/A (no known status)', color='#64748b', va='center')
    ax.set_yticks(range(len(result)), result.utm_source.iloc[: : -1].tolist())
    ax.set_xlabel('Converted users / users with known status (%)')
    ax.set_title('Synthetic CRM data · conversion by source')
    ax.set_xlim(0, 100)
    fig.tight_layout()
    fig.savefig(out / 'conversion.png', dpi=160)
    plt.close(fig)
    print(result.to_string(index=False, na_rep='N/A'))
    return metadata


if __name__ == '__main__':
    main()
