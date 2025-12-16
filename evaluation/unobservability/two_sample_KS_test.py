import os
from scipy.stats import ks_2samp


def extract_times(name, run_id, country, total_requests=100):
    times = []
    for req in range(total_requests):
        filepath = f"results_{country}_obs/{name}_run_{run_id}/{name}_request_{run_id}_{req}.csv"
        with open(filepath, "r") as f:
            times.append(float(f.readlines()[-2].split(",")[0]))
    return times

def get_two_sample_KS_value(country):
    benign_times = []
    huma_times = []

    for run in range(4):
        benign_times.extend(extract_times("benign", run, country, 100))
        huma_times.extend(extract_times("huma", run, country, 100))

    stats, p_value = ks_2samp(benign_times, huma_times, alternative="two-sided")

    print(f"KS statistic: {stats}")
    print(f"P-value: {p_value}")

if __name__ == "__main__":
    get_two_sample_KS_value('us')
