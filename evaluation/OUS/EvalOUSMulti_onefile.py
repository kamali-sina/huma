# %%
import pandas as pd
# from matplotlib import pyplot as plt
import numpy as np
# from matplotlib.lines import Line2D
import os
import sys
import glob
from random import random

from sdv.metadata import Metadata
from sdv.sampling import Condition
from sdv.single_table import CTGANSynthesizer, GaussianCopulaSynthesizer, TVAESynthesizer
from sdv.utils import load_synthesizer
from sklearn.model_selection import train_test_split, cross_val_score
from xgboost import XGBClassifier
import random
# import contextlib
# import io

from utils.classifier import old_xgboost_cross_val_wrapper, custom_random_cross_val
from utils.data_engineering import fix_sampled_raw_data, get_daily_summary_df
from utils.preprocessing import clean_main_dataframe, select_eligible_panelists, cap_dataset_to_days
from utils.synthesis import get_daily_summaries_metadata, get_raw_metadata, conditionally_sample
from utils.plotting import plot_roc_curve

import warnings
warnings.filterwarnings("ignore")

import os, sys
from contextlib import redirect_stdout, redirect_stderr

# %%
RUN_NAME = ''
SYNTHESIZER_DIR = f'synthesizers{RUN_NAME}/'
GEN_DFS_DIR = f'gen_dfs{RUN_NAME}/'
DATAFRAMES_DIR = f'dataframes{RUN_NAME}/'
CAP_VALUE = 18
# CAP_VALUE = None # For no cap

if not os.path.exists(SYNTHESIZER_DIR): os.mkdir(SYNTHESIZER_DIR)
if not os.path.exists(GEN_DFS_DIR): os.mkdir(GEN_DFS_DIR)

user_selection_seed=42
browsing_session_seed = 99
np.random.seed(user_selection_seed)

# %%
df = pd.read_csv("data/web_routineness_release/raw/browsing.csv")

df.head()

# %%
df = clean_main_dataframe(df)
df.head()

# %%
n = 100
selected_panelists_multi = select_eligible_panelists(df, n)

# %%
full_real_summaries = None
full_synth_summaries = None

for indx, panelist_id in enumerate(selected_panelists_multi):
    print(f'panelist {indx}, id: {panelist_id}')
    selected_panelist_df = df[df["panelist_id"].isin([panelist_id])].copy()
    selected_panelist_df = selected_panelist_df.drop(columns=['panelist_id'])
    selected_panelist_df = cap_dataset_to_days(selected_panelist_df, days=CAP_VALUE)
    selected_panelist_df['id'] = range(1, len(selected_panelist_df) + 1)
    raw_metadata = get_raw_metadata(selected_panelist_df)

    real_daily_summaries = get_daily_summary_df(selected_panelist_df)
    real_daily_summaries['id'] = range(1, len(real_daily_summaries) + 1)
    columns_to_keep_for_model = ['day_of_week', 'number_of_visits', 'unique_website_visits', 'mean_intervisit', '75th_website_visit_count', 'id']
    real_daily_summaries_for_model = real_daily_summaries[columns_to_keep_for_model]
    metadata = get_daily_summaries_metadata(real_daily_summaries_for_model)

    dataframe_path = GEN_DFS_DIR + f'panelist_{panelist_id}_cond_samp_out.csv'
    if os.path.exists(dataframe_path):
        conditionally_sampled_data = pd.read_csv(dataframe_path)
    else:
        daily_synth = TVAESynthesizer(metadata, epochs=300, verbose=True, loss_factor=1)
        daily_synth.fit(real_daily_summaries_for_model)

        synth_path = SYNTHESIZER_DIR + f'panelist_{panelist_id}_raw_tvae.pkl'
        if os.path.exists(synth_path):
            raw_synth = load_synthesizer(synth_path)
        else:
            raw_synth = TVAESynthesizer(raw_metadata, epochs=300, verbose=True)
            raw_synth.fit(selected_panelist_df)
            raw_synth.save(synth_path)

        real_daily_summaries = get_daily_summary_df(selected_panelist_df)
        

        print('sampling...')
        with open(os.devnull, "w") as devnull:
            with redirect_stdout(devnull), redirect_stderr(devnull):
                conditionally_sampled_data = conditionally_sample(real_daily_summaries, daily_synth, [raw_synth])[0]
        conditionally_sampled_data.to_csv(dataframe_path)
    
    daily_summaries_for_sampled_data = get_daily_summary_df(conditionally_sampled_data)
    real_daily_summaries = get_daily_summary_df(selected_panelist_df)

    if full_real_summaries is None:
        full_real_summaries = real_daily_summaries
        full_synth_summaries = daily_summaries_for_sampled_data
    else:
        full_real_summaries = pd.concat([full_real_summaries, real_daily_summaries], ignore_index=True)
        full_synth_summaries = pd.concat([full_synth_summaries, daily_summaries_for_sampled_data], ignore_index=True)


# %%
try:
    os.mkdir(DATAFRAMES_DIR)
except:
    pass
full_real_summaries.to_csv(f'{DATAFRAMES_DIR}/full_real_summaries.csv', index=False)
full_synth_summaries.to_csv(f'{DATAFRAMES_DIR}/full_synth_summaries.csv', index=False)

# %%
columns_to_drop = []

print('WithMeanIntervisit')

fprs, tprs, roc_aucs = custom_random_cross_val(full_real_summaries, full_synth_summaries, columns_to_drop=columns_to_drop, cv=10, split_ratio=0.5, seed=browsing_session_seed)
print(f'mean auc: {np.mean(roc_aucs)}')
plot_roc_curve(fprs, tprs, name='100users_WithMeanIntervisit_final', save=True, show=False, mean_auc=np.mean(roc_aucs))


