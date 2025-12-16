from sdv.metadata import Metadata
from sdv.sampling import Condition
import pandas as pd
import numpy as np
import os, sys
from contextlib import redirect_stdout, redirect_stderr

from utils.data_engineering import fix_sampled_raw_data, get_daily_summary_df, fix_sampled_day


def get_daily_summaries_metadata(daily_summaries):
    metadata = Metadata().detect_from_dataframe(data=daily_summaries,
                                            table_name='daily_summaries_real',
                                            infer_keys=None)
    metadata.update_column(
        column_name='id',
        sdtype='id')
    metadata.set_primary_key('id')

    return metadata


def get_raw_metadata(panelist_df):
    new_metadata = Metadata.detect_from_dataframe(
        data=panelist_df,
        table_name='random_table')
    new_metadata.update_column(
        column_name='id',
        sdtype='id')
    new_metadata.set_primary_key('id')

    return new_metadata

def conditionally_sample(real_daily_summaries, daily_data_synthesizer, synthesizers, samples_for_timing=10):
    assert len(synthesizers) > 0, 'ERROR: No synthesizers inputted'
    full_sampled_datas = [None] * len(synthesizers)

    ratio_all_to_unique = real_daily_summaries['unique_website_visits'] / real_daily_summaries['number_of_visits']

    mean_all_to_unique = ratio_all_to_unique.mean()
    std_all_to_unique = ratio_all_to_unique.std()

    counter = 1

    for row_index in range(len(real_daily_summaries)):
        day_of_week = real_daily_summaries.iloc[row_index]['day_of_week']
        day_condition = Condition(
            num_rows=1,
            column_values={'day_of_week': day_of_week}
        )
        
        try:
            sampled_day = daily_data_synthesizer.sample_from_conditions(conditions=[day_condition])

            fb = 0
            while sampled_day.iloc[0]['number_of_visits'] < sampled_day.iloc[0]['unique_website_visits']:
                sampled_day = daily_data_synthesizer.sample_from_conditions(conditions=[day_condition])
                fb += 1
                if fb > 10:
                    raise Exception("Can't sample this day")
            
            sampled_day = fix_sampled_day(sampled_day, mean_all_to_unique, std_all_to_unique) #using avg std
        except:
            sampled_day = real_daily_summaries[real_daily_summaries.index.isin([row_index])]

        number_of_rows = sampled_day.iloc[0]['number_of_visits']

        day_condition = Condition(
            num_rows=int(number_of_rows),
            column_values={'day_of_week': day_of_week}
            # column_values={'datenum': counter}
        )

        for i, synthesizer in enumerate(synthesizers):
            best_sampled_raw_data = None
            best_timing_diff = None
            for _ in range(samples_for_timing):
                try:
                    temp_sampled_data = synthesizer.sample_from_conditions(conditions=[day_condition], max_tries_per_batch=500)
                except:
                    temp_sampled_data = synthesizer.sample(int(number_of_rows), max_tries_per_batch=300)
                diff = abs(get_daily_summary_df(temp_sampled_data).iloc[0]['mean_intervisit'] - sampled_day.iloc[0]['mean_intervisit'])
                if best_timing_diff is None: 
                    best_timing_diff = diff
                    best_sampled_raw_data = temp_sampled_data
                elif diff < best_timing_diff:
                    best_timing_diff = diff
                    best_sampled_raw_data = temp_sampled_data
            
            sampled_raw_data = fix_sampled_raw_data(best_sampled_raw_data, sampled_day, counter, day_of_week)

            if full_sampled_datas[i] is None:
                full_sampled_datas[i] = sampled_raw_data
            else:
                full_sampled_datas[i] = pd.concat([full_sampled_datas[i], sampled_raw_data], ignore_index=True)

        counter += 1

    return full_sampled_datas