# %%
import pandas as pd
from matplotlib import pyplot as plt
import numpy as np
from matplotlib.lines import Line2D

# %%
SMALL = 0
MEDIUM = 1
LARGE = 2
SIZES = [SMALL, MEDIUM, LARGE]
#                                    S.    M.    L.
DW_RATIOS = [0.25, 0.50, 0.25]
NUMBER_REQUESTS_TO_LOAD_target = [[2, 1, 1], [4, 2, 1], [8, 4, 2]]  # S target  # M  # L


def run_simulation(target_user, user_demographic, max_dws=100, name="no_name"):
    assert max_dws % 4 == 0, "Invalid max_dws. It should be dividable by 4."
    total_visits_per_day = int(target_user["avg_total_visits_per_day"]) + 1
    unique_visits_per_day = int(target_user["avg_unique_visits_per_day"]) + 1
    average_visits_per_unique_page_per_day = (
        total_visits_per_day / unique_visits_per_day
    )

    filename = f"{name}_page_visits_{user_demographic}_per_dw_range.csv"
    with open(filename, "+w") as f:
        f.write("DW_count,small_targets,medium_targets,large_targets\n")

        for total_dws in range(4, max_dws + 4, 4):  # 4, 8, 16,...,100
            dw_counts = [
                total_dws * DW_RATIOS[SMALL],
                total_dws * DW_RATIOS[MEDIUM],
                total_dws * DW_RATIOS[LARGE],
            ]

            target_page_loads = [0, 0, 0]

            for target_size in SIZES:
                total_page_loads = 0
                number_requests_to_load_target = NUMBER_REQUESTS_TO_LOAD_target[
                    target_size
                ]

                number_of_pages_visited = 0

                for dw_size in reversed(
                    SIZES
                ):  # prioritizing larger pages for cases where DWs are more plenty than the unique requests
                    if number_of_pages_visited >= unique_visits_per_day:
                        break

                    page_visits_left = unique_visits_per_day - number_of_pages_visited
                    unique_visits_of_size = min(
                        page_visits_left,
                        dw_counts[dw_size]
                        - (
                            dw_counts[dw_size] % number_requests_to_load_target[dw_size]
                        ),
                    )
                    total_number_of_usable_requests = unique_visits_of_size * (
                        average_visits_per_unique_page_per_day - 1
                    )  # the -1 is for the first request to initiate DRR
                    page_loads_using_this_size = (
                        total_number_of_usable_requests
                        / number_requests_to_load_target[dw_size]
                    )
                    number_of_pages_visited += unique_visits_of_size

                    total_page_loads += page_loads_using_this_size

                target_page_loads[target_size] = int(total_page_loads)

            f.write(f'{total_dws},{",".join(map(str,target_page_loads))}\n')

    return True

# %%
def plot_simulation_results(name, user_demos, x_ticks=None):
    dfs = []
    for user_demo in user_demos:
        filename = f"{name}_page_visits_{user_demo}_per_dw_range.csv"
        dfs.append(pd.read_csv(filename))

    SIZE_NAMES = ["small", "medium", "large"]

    for target_size in SIZES:
        fig = plt.figure()

        ax1 = fig.add_subplot(111)

        # DW_count,small_targets,medium_targets,large_targets
        x = dfs[0]["DW_count"]
        y1 = dfs[0][f"{SIZE_NAMES[target_size]}_targets"]
        y2 = dfs[1][f"{SIZE_NAMES[target_size]}_targets"]
        y3 = dfs[2][f"{SIZE_NAMES[target_size]}_targets"]

        # labels = np.round(new_cut_labels, 1)
        # print(len(labels))
        # print(labels)

        # ratio = 2

        plt.plot(x, y1, color="#16a4f7", lw=4, label=r"lightly active", alpha=0.7, zorder=1)
        plt.plot(
            x, y2, color="#D04331", lw=4, label=r"medium active", alpha=0.7, zorder=3
        )
        plt.plot(x, y3, color="#30B331", lw=4, label=r"heavily active", alpha=0.7, zorder=2)
        # plt.scatter(x, y1, color='#F04331', alpha=.8, zorder=2)

        ax1.grid(color="black", linestyle="dotted")
        ax1.spines[["right", "top"]].set_visible(False)

        ax1.set_ylim(bottom=0)
        # ax1.set_xlim(0, x[-1] + 0.5)
        # ax1.set_xlim(0, )
        # ax1.set_xscale('log')

        if x_ticks:
            plt.xticks(x_ticks)
        else:
            plt.xticks(list((x * 2 - 4)[: len(x) // 2]) + [x[len(x) - 1]])

        plt.xlabel("# of DWs", fontsize=18)
        plt.ylabel(f"# of {SIZE_NAMES[target_size]} pages fetched per day", fontsize=14)
        plt.legend(loc="upper left", fontsize="x-large")

        plt.setp(ax1.get_xticklabels(), fontsize=12)
        plt.setp(ax1.get_yticklabels(), fontsize=16)
        plt.gcf().subplots_adjust(bottom=0.15)
        plt.gcf().subplots_adjust(left=0.12)

        fig.savefig(
            f"{name}_{SIZE_NAMES[target_size]}_pages_fetched_per_day" + ".pdf",
            bbox_inches="tight",
        )
        plt.tight_layout()
        plt.show()

# %%
def plot_simulation_results_in_one(name, user_demos, x_ticks=None, r=None, log=False):
    dfs = []
    for user_demo in user_demos:
        filename = f"{name}_page_visits_{user_demo}_per_dw_range.csv"
        dfs.append(pd.read_csv(filename))

    SIZE_NAMES = ["small", "medium", "large"]
    linestyles = [('-', '^'), ('-','o'), ('-', 's')]
    colors = ["#16a4f7", "#D04331", "#30B331"]
    fig = plt.figure()

    ax1 = fig.add_subplot(111)

    for target_size in SIZES:
        

        # DW_count,small_targets,medium_targets,large_targets
        if r is not None:
            print(r)
            x =  dfs[0].loc[r, 'DW_count']
            y1 = dfs[0].loc[r, f"{SIZE_NAMES[target_size]}_targets"]
            y2 = dfs[1].loc[r, f"{SIZE_NAMES[target_size]}_targets"]
            y3 = dfs[2].loc[r, f"{SIZE_NAMES[target_size]}_targets"]
        
        else:
            x = dfs[0]["DW_count"]
            y1 = dfs[0][f"{SIZE_NAMES[target_size]}_targets"]
            y2 = dfs[1][f"{SIZE_NAMES[target_size]}_targets"]
            y3 = dfs[2][f"{SIZE_NAMES[target_size]}_targets"]

        if log:
            y1 = y1.replace(0,1)
            y2 = y2.replace(0,1)
            y3 = y3.replace(0,1)
        # labels = np.round(new_cut_labels, 1)
        # print(len(labels))
        # print(labels)

        # ratio = 2
        if type(linestyles[target_size]) == tuple:
            plt.plot(x, y1, linestyle=linestyles[target_size][0], marker=linestyles[target_size][1], color=colors[SMALL], lw=1, label=r"lightly active", alpha=0.9, zorder=1)
            plt.plot(
                x, y2, linestyle=linestyles[target_size][0], marker=linestyles[target_size][1], color=colors[MEDIUM], lw=1, label=r"medium active", alpha=0.9, zorder=3
            )
            plt.plot(x, y3, linestyle=linestyles[target_size][0], marker=linestyles[target_size][1], color=colors[LARGE], lw=1, label=r"heavily active", alpha=0.9, zorder=2)
        else:
            plt.plot(x, y1, linestyles[target_size], color=colors[SMALL], lw=1, label=r"lightly active", alpha=0.9, zorder=1)
            plt.plot(
                x, y2, linestyles[target_size], color=colors[MEDIUM], lw=1, label=r"medium active", alpha=0.9, zorder=3
            )
            plt.plot(x, y3, linestyles[target_size], color=colors[LARGE], lw=1, label=r"heavily active", alpha=0.9, zorder=2)
        # plt.scatter(x, y1, color='#F04331', alpha=.8, zorder=2)

    ax1.grid(color="black", linestyle="dotted")
    ax1.spines[["right", "top"]].set_visible(False)

    if not log:
        ax1.set_ylim(bottom=0)
    # ax1.set_xlim(0, x[-1] + 0.5)
    # ax1.set_xlim(0, )
    if log:
        ax1.set_yscale('log')

    if x_ticks is not None:
        plt.xticks(x_ticks)
    else:
        plt.xticks(list((x * 3 - 8)[: len(x) // 3]) + [x[len(x) - 1]])

    plt.xlabel("# of DWs", fontsize=18)
    plt.ylabel(f"# of pages fetched per day", fontsize=16)
    # plt.legend(loc="upper left", fontsize="x-large")

    color_legend = [
        Line2D([0], [0], color=colors[0], lw=2, label='Lightly active'),
        Line2D([0], [0], color=colors[1], lw=2, label='Medium active'),
        Line2D([0], [0], color=colors[2], lw=2, label='Heavily active'),
    ]

    # Line style legend (Figures A–C)
    style_legend = [
        Line2D([0], [0], color='black', linestyle=linestyles[0][0], marker=linestyles[0][1], lw=2, label='Small target'),
        Line2D([0], [0], color='black', linestyle=linestyles[1][0], marker=linestyles[1][1], lw=2, label='Medium target'),
        Line2D([0], [0], color='black', linestyle=linestyles[2][0], marker=linestyles[2][1], lw=2, label='Large target'),
    ]

    # Add both legends
    legend1 = plt.legend(handles=color_legend, title='User Profiles', loc='upper left')
    legend2 = plt.legend(handles=style_legend, title='Target sizes', loc='upper center')
    plt.gca().add_artist(legend1)

    plt.setp(ax1.get_xticklabels(), fontsize=12)
    plt.setp(ax1.get_yticklabels(), fontsize=16)
    plt.gcf().subplots_adjust(bottom=0.15)
    plt.gcf().subplots_adjust(left=0.12)

    if log:
        fig.savefig(
            f"{name}_log_all_in_one_pages_fetched_per_day" + ".pdf",
            bbox_inches="tight",
        )
    else:
        fig.savefig(
            f"{name}_all_in_one_pages_fetched_per_day" + ".pdf",
            bbox_inches="tight",
        )
    plt.tight_layout()
    plt.show()

# %%
def average_active_seconds_per_day(df, panelist_id):
    user_df = df[df["panelist_id"] == panelist_id].copy()

    if user_df.empty:
        print(f"No data for panelist_id: {panelist_id}")
        return None

    # user_df["date"] = pd.to_datetime(user_df["used_at"]).dt.date

    daily_active = user_df.groupby("date")["active_seconds"].sum()

    avg_active = daily_active.mean()

    return avg_active

# %%
df = pd.read_csv("./data/web_routineness_release/raw/browsing.csv")

df.head()

# %%
columns_to_drop = ["id", "subdomain"]
df = df.drop(columns=columns_to_drop)

print(df.head())

# %%
df["used_at"] = pd.to_datetime(df["used_at"])

df["date"] = df["used_at"].dt.date

grouped = (
    df.groupby(["panelist_id", "date"])
    .agg(
        total_visits_count=("url", "count"),
        unique_visits_count=("url", "nunique"),
        active_time=("active_seconds", "sum"),
    )
    .reset_index()
)


grouped.head()

# %%
panelist_stats = (
    grouped.groupby("panelist_id")
    .agg(
        avg_total_visits_per_day=("total_visits_count", "mean"),
        avg_unique_visits_per_day=("unique_visits_count", "mean"),
        avg_active_seconds_per_day=("active_time", "mean"),
    )
    .reset_index()
)

percentiles = [0.25, 0.50, 0.75]

# Step 3: Calculate percentile values
percentile_values_total = panelist_stats["avg_total_visits_per_day"].quantile(
    percentiles
)
percentile_values_unique = panelist_stats["avg_unique_visits_per_day"].quantile(
    percentiles
)
percentile_values_active_time = panelist_stats["avg_active_seconds_per_day"].quantile(
    percentiles
)


# Step 4: Find closest panelists to each percentile
def find_closest(df, column, target_value):
    idx = (df[column] - target_value).abs().idxmin()
    return df.loc[idx]


target_users_based_on_total = []
print("Percentiles for avg total visits per day:")
for p in percentiles:
    value = percentile_values_total[p]
    row = find_closest(panelist_stats, "avg_total_visits_per_day", value)
    target_users_based_on_total.append(row)
    print(
        f"{int(p*100)}th percentile: panelist_id={row['panelist_id']}, "
        f"avg_total={row['avg_total_visits_per_day']:.2f}, "
        f"avg_unique={row['avg_unique_visits_per_day']:.2f}, "
        f"avg_active={row['avg_active_seconds_per_day']:.2f}"
    )

target_users_based_on_unique = []
print("\nPercentiles for avg unique visits per day:")
for p in percentiles:
    value = percentile_values_unique[p]
    row = find_closest(panelist_stats, "avg_unique_visits_per_day", value)
    target_users_based_on_unique.append(row)
    print(
        f"{int(p*100)}th percentile: panelist_id={row['panelist_id']}, "
        f"avg_total={row['avg_total_visits_per_day']:.2f}, "
        f"avg_unique={row['avg_unique_visits_per_day']:.2f}, "
        f"avg_active={row['avg_active_seconds_per_day']:.2f}"
    )

target_users_based_on_active_time = []
print("\nPercentiles for avg active time per day:")
for p in percentiles:
    value = percentile_values_active_time[p]
    row = find_closest(panelist_stats, "avg_active_seconds_per_day", value)
    target_users_based_on_active_time.append(row)
    print(
        f"{int(p*100)}th percentile: panelist_id={row['panelist_id']}, "
        f"avg_total={row['avg_total_visits_per_day']:.2f}, "
        f"avg_unique={row['avg_unique_visits_per_day']:.2f},"
        f"avg_active={row['avg_active_seconds_per_day']:.2f}"
    )

# %%
user_demos = ["light_user", "medium_user", "heavy_user"]
name = "raven_ous"
for i, target_user in enumerate(target_users_based_on_total):
    # print(i)
    # print(target_user)
    run_simulation(target_user, user_demos[i], max_dws=136, name=name)

# plot_simulation_results(name, user_demos)

ticks = np.array(range(4,140,12))
r = (ticks/4) - 1

plot_simulation_results_in_one(name, user_demos, ticks, r, log=False)

# %% [markdown]
# # OUStral simulation

# %%
WEIBULL_SCALE = 30
WEIBULL_SHAPE = 0.75
ACTIONS = ["link", "new_addr", "history", "download", "nop"]
ACTION_PROBABILITIES = [0.451, 0.33, 0.098, 0.012, 0.109]


def dwell():
    dwell_time = WEIBULL_SCALE * np.random.weibull(WEIBULL_SHAPE)
    # print("Dwelling for " + str(dwell_time))
    return dwell_time


def action():
    action = np.random.choice(ACTIONS, p=ACTION_PROBABILITIES)
    # print("Next action: " + action)
    seconds_taken = 0.0
    total_visits = 0
    total_unique_visits = 0

    if action == "link":
        seconds_taken += 1
        total_visits += 1
    elif action == "history":
        seconds_taken += 1
    elif action == "new_addr":
        seconds_taken += 1
        total_visits += 1
        total_unique_visits += 1
    elif action == "download":
        seconds_taken += dwell()
    elif action == "nop":
        seconds_taken += dwell()
    else:
        raise ValueError("Invalid action: " + action)
    return seconds_taken, total_visits, total_unique_visits


def run_OUStral_simlation(duration):
    seconds_elapsed = 0.0
    number_of_total_visits = 1
    number_of_unique_visits = 1

    while seconds_elapsed < duration:
        seconds, visits, uniques = action()
        seconds_elapsed += seconds
        number_of_total_visits += visits
        number_of_unique_visits += uniques

    # print(f'total time={seconds_elapsed}')
    # print(f'total={number_of_total_visits}')
    # print(f'unique={number_of_unique_visits}')
    return seconds_elapsed, number_of_total_visits, number_of_unique_visits

# %%
OUStral_users = []
for i, target_user in enumerate(target_users_based_on_total):
    print(i)
    active_times = []
    total_visits = []
    unique_visits = []
    # print(target_user)
    for i in range(100):
        active_time, visits, uniques = run_OUStral_simlation(
            target_user["avg_active_seconds_per_day"]
        )
        active_times.append(active_time)
        total_visits.append(visits)
        unique_visits.append(uniques)
    average_active_seconds = np.mean(active_times)
    average_total_visits = np.mean(total_visits)
    average_unique_visits = np.mean(uniques)
    new_user = {}
    new_user["avg_active_seconds_per_day"] = average_active_seconds
    new_user["avg_total_visits_per_day"] = average_total_visits
    new_user["avg_unique_visits_per_day"] = average_unique_visits
    OUStral_users.append(new_user)

# total_visits_per_day = int(target_user['avg_total_visits_per_day']) + 1
# unique_visits_per_day = int(target_user['avg_unique_visits_per_day']) + 1
#
name = "oustral"
max_dws = 400

user_demos = ["light_user", "medium_user", "heavy_user"]
for i, target_user in enumerate(OUStral_users):
    print(i)
    print(target_user)
    run_simulation(target_user, user_demos[i], max_dws=max_dws, name=name)

# plot_simulation_results(name, user_demos, range(4, max_dws, 32))

# %%
name = "oustral"
max_dws = 400

user_demos = ["light_user", "medium_user", "heavy_user"]
for i, target_user in enumerate(OUStral_users):
    print(i)
    print(target_user)
    run_simulation(target_user, user_demos[i], max_dws=max_dws, name=name)

ticks = np.array(range(4, max_dws, 32))
r = ticks/4 - 1
# ticks = np.array(range(4,140,12))
# r = (ticks/4) - 1

plot_simulation_results_in_one(name, user_demos, ticks, r)


