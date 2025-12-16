import pandas as pd
import numpy as np
import random

def get_daily_summary_df(input_df):
    df_under_work = input_df.copy()

    df_under_work['time'] = pd.to_timedelta(df_under_work['time'])

    # Sort so diffs are meaningful
    df_under_work = df_under_work.sort_values(['time'])

    rows = [] 

    for day, group in df_under_work.groupby(["datenum"]):
        number_of_visits = int(len(group))
        unique_website_visits = int(group["url"].nunique())
        day_of_week = int(group["day_of_week"].iloc[0])
        url_visit_counts = group['url'].value_counts()
        url_q25, url_q50, url_q75 = url_visit_counts.quantile([0.25, 0.50, 0.75])

        sorted_grp = group.sort_values("time")

        times = sorted_grp["time"]
        times_raw = times.dt.total_seconds()
        # urls = sorted_grp["web_visits_id"]

        diffs = times.diff().dropna()

        diff_seconds = diffs.dt.total_seconds()

        try:
            summary = {
                # "total_intervisit": diff_seconds.sum(), 
                "mean_intervisit": diff_seconds.mean(),
                # "25th_percentile_intervisit": np.percentile(diff_seconds, 25),
                # "median_intervisit": diff_seconds.median(),
                # "75th_percentile_intervisit": np.percentile(diff_seconds, 75),
                # "95th_percentile_intervisit": np.percentile(diff_seconds, 95),
                # "99th_percentile_intervisit": np.percentile(diff_seconds, 99),
                # "100th_percentile_intervisit": np.percentile(diff_seconds, 100),
                # "0th_percentile_intervisit": np.percentile(diff_seconds, 0),
                
            }
        except:
            summary = {
                # "total_intervisit": diff_seconds.sum(), 
                "mean_intervisit": diff_seconds.mean(),
                "25th_percentile_intervisit": 0,
                "median_intervisit": 0,
                "75th_percentile_intervisit": 0,
                # "95th_percentile_intervisit": np.percentile(diff_seconds, 95),
                "100th_percentile_intervisit": 0,
                "0th_percentile_intervisit": 0,
            }


        summary_2 = {
            "25th_website_visit_count": url_q25,
            "50th_website_visit_count": url_q50,
            "75th_website_visit_count": url_q75,
            "avg_most_active_time_o_day": float(np.mean(times_raw)),
            "median_most_active_time_o_day": float(np.median(times_raw)),
        }


        row = {
            "day_of_week": day_of_week,
            "number_of_visits": number_of_visits,
            "unique_website_visits": unique_website_visits,
        }

        row.update(summary)
        row.update(summary_2)

        rows.append(row)

    daily_summary_df = pd.DataFrame(rows)

    return daily_summary_df


def fix_sampled_day(sampled_day, mean_all_to_unique, std_all_to_unique):
    diff = abs(sampled_day.iloc[0]['number_of_visits'] * mean_all_to_unique - sampled_day.iloc[0]['unique_website_visits'])

    if diff > std_all_to_unique:
        sampled_day.iloc['unique_website_visits'] = sampled_day['number_of_visits'] * np.random.uniform(mean_all_to_unique - std_all_to_unique, mean_all_to_unique + std_all_to_unique, size=1).astype(int)

    return sampled_day


def fix_sampled_raw_data(sampled_raw_data, sampled_day, counter, day_of_week):
    sampled_raw_data['datenum'] = counter
    sampled_raw_data['day_of_week'] = day_of_week
    unique_visits = sampled_day.iloc[0]['unique_website_visits']
    visits_count_75th = sampled_day.iloc[0]['75th_website_visit_count']
    # unique_visits = sampled_day['unique_website_visits']
    synth_data_unique_visits = int(sampled_raw_data['url'].nunique())

    accuracy = 0.02
    
    goal = max(int(accuracy * unique_visits), 1)

    while abs(unique_visits - synth_data_unique_visits) > goal:
        diff = abs(unique_visits - synth_data_unique_visits)
        if unique_visits > synth_data_unique_visits: # we need more unique visits
            unique_urls = sampled_raw_data['url'].unique()
            counts = sampled_raw_data["url"].value_counts()
            repeated_values = counts[counts > 1].index

            try:
                chosen_value = np.random.choice(repeated_values)
            except:
                print('da faq')
                print(f'repeated value len: {len(repeated_values)}')
                print(f'real unique visits: {unique_visits}')
                print(f'synth unique visits: {synth_data_unique_visits}')
                print('the first one is supposed to be larger')
                print(f'full data length: {len(sampled_raw_data)}')
                print(sampled_day)
                break

            subset = sampled_raw_data[sampled_raw_data["url"] == chosen_value]
            idxs = subset.index.tolist()

            counter = 0
            for idx in idxs:
                new_url = random.randint(1, 1000000) # TODO: This should represent the url bank of the user
                while new_url in unique_urls: new_url = random.randint(1, 1000000)
                sampled_raw_data.loc[idx, 'url'] = new_url
                counter += 1
                if counter >= diff: break

        else:                                          # we need less unique visits
            unique_urls = sampled_raw_data['url'].unique()
            two_urls = np.random.choice(unique_urls, size=2, replace=False)
            # two_urls = [unique_urls[0], unique_urls[-1]]

            sampled_raw_data.loc[sampled_raw_data['url'] == int(two_urls[0]), 'url'] = int(two_urls[1])


        synth_data_unique_visits = int(sampled_raw_data['url'].nunique())


    # PART 2

    synth_visit_counts_75th = get_daily_summary_df(sampled_raw_data).iloc[0]['75th_website_visit_count']

    while abs(synth_visit_counts_75th - visits_count_75th) > 1:
        # print('---')
        # print(f'real : {visits_count_75th}')
        # print(f'synth: {synth_visit_counts_75th}')
        sorted_url_counts = sampled_raw_data['url'].value_counts()
        # small_url = sorted_url_counts.idxmin()
        # large_url = sorted_url_counts.idxmax()
        # print(f'small url: {small_url} - count: {sorted_url_counts.min()}')
        # print(f'large url: {large_url} - count: {sorted_url_counts.max()}')
        if abs(sorted_url_counts.min() - sorted_url_counts.max()) < 2:
            print('cannot be done.')
            break
        # if synth_visit_counts_75th > visits_count_75th:
        sorted_url_counts = sampled_raw_data['url'].value_counts()
        small_url = sorted_url_counts.idxmin()
        large_url = sorted_url_counts.idxmax()
        # sorted_url_counts = sorted(sampled_raw_data['url'].unique())
        # small_url = sorted_url_counts[0]
        # large_url = sorted_url_counts[-1]

        idx = sampled_raw_data.index[sampled_raw_data['url'] == large_url][0]
        sampled_raw_data.loc[idx, 'url'] = small_url
        # else:
        #     # sorted_url_counts = sorted(sampled_raw_data['url'].unique())
        #     # small_url = next((x for x in sorted_url_counts if x != 1), 0)
        #     # large_url = sorted_url_counts[-1]
        #     print('here')
        #     sorted_url_counts = sampled_raw_data['url'].value_counts()
        #     large_url = sorted_url_counts.idxmax()
        #     counts_gt1 = sorted_url_counts[sorted_url_counts > 1]
        #     small_url = counts_gt1.idxmin()
        #     print(f'this is the actual min gt1: {small_url} - count: {counts_gt1.min()}')

        #     idx = sampled_raw_data.index[sampled_raw_data['url'] == small_url][0]
        #     sampled_raw_data.loc[idx, 'url'] = large_url
        
        synth_visit_counts_75th = get_daily_summary_df(sampled_raw_data).iloc[0]['75th_website_visit_count']

    return sampled_raw_data