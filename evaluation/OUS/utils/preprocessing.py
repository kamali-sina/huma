import pandas as pd
import numpy as np


def clean_main_dataframe(df):
    columns_to_drop = ["id", "subdomain", "domain", 'web_visits_id', 'active_seconds', 'used_at']

    df["used_at"] = pd.to_datetime(df["used_at"])

    df['date'] = df['used_at'].dt.date
    df['day_of_week'] = df['used_at'].dt.day_of_week
    df['time'] = df['used_at'].dt.time
    time_delta = pd.to_timedelta(df['time'].astype(str))
    df['time'] = time_delta.dt.total_seconds().astype(int)

    df = df.drop(columns=columns_to_drop)

    date_to_daynum = {d: i+1 for i, d in enumerate(sorted(df['date'].unique()))}

    df['datenum'] = df['date'].map(date_to_daynum)
    df.sort_values(by='datenum', inplace=True)

    df = df.drop(columns=['date'])

    return df


def select_eligible_panelists(df, n, unique_days=18, seed=None) -> np.ndarray:
    days_per_panelist = df.groupby("panelist_id")["datenum"].nunique()
    eligible_panelists = days_per_panelist[days_per_panelist >= unique_days].index

    print(f"Found {len(eligible_panelists)} eligible panelists with ≥18 days of data.")

    selected_panelists = np.random.choice(eligible_panelists, size=min(n, len(eligible_panelists)), replace=False)

    print(f"Selected {len(selected_panelists)} panelists for analysis.")
    print(f'first and last: {selected_panelists[0]}, {selected_panelists[-1]}')
    return selected_panelists


def cap_dataset_to_days(selected_panelist_df, days=18):
    if days is None: return selected_panelist_df

    unique_sorted = sorted(selected_panelist_df['datenum'].unique())
    keep_values = unique_sorted[:days]

    df_filtered = selected_panelist_df[selected_panelist_df['datenum'].isin(keep_values)]

    return df_filtered
