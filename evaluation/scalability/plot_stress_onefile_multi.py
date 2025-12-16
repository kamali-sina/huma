# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from matplotlib.lines import Line2D
from matplotlib import pyplot as plt

# %%
x = [1,2,4,8,16,32,64,128,256]
runs = 5
STORAGE_FOLDER = 'temp_storage'

# %%
all_the_ys = []
for run in range(runs):
    for i, client_num in enumerate(x):
        with open(f'{STORAGE_FOLDER}/run_{run}/preparation_results/client_results_{client_num}.csv', 'r') as f:
            if len(all_the_ys) < len(x):
                all_the_ys.append(list(map(float,f.read().split())))
            else:
                all_the_ys[i] = all_the_ys[i] + list(map(float,f.read().split()))

# %%
fig = plt.figure(figsize=(7,10))
ax1 = fig.add_subplot(111)

plt.boxplot(all_the_ys, patch_artist=True,  boxprops=dict(facecolor="lightblue", color="blue"))


ax1.grid(color="black", linestyle="dotted")
ax1.spines[["right", "top"]].set_visible(False)

ax1.set_ylim(bottom=0, top=50)


plt.xticks(range(1, len(x) + 1), list(map(str, list(x))))


plt.xlabel("Number of simultaneous clients", fontsize=20)
plt.ylabel("Response preparation time (s)", fontsize=20)

plt.setp(ax1.get_xticklabels(), fontsize=20)
plt.setp(ax1.get_yticklabels(), fontsize=20)
plt.gcf().subplots_adjust(bottom=0.15)
plt.gcf().subplots_adjust(left=0.12)

fig.savefig("dw_page_fetch_time_box_plot" + ".pdf", bbox_inches="tight")
plt.tight_layout()
plt.show()

# %%
print(np.median(all_the_ys[8]))

# %%
all_the_cpus = []
for run in range(runs):
    for i, client_num in enumerate(x):
        with open(f'{STORAGE_FOLDER}/run_{run}/decoy_results/client_results_{client_num}_cpu.csv', 'r') as f:
            if len(all_the_cpus) < len(x):
                all_the_cpus.append(list(map(float,f.read().split())))
            else:
                all_the_cpus[i] = all_the_cpus[i] + list(map(float,f.read().split()))


all_the_cpus_sp = []
for run in range(runs):
    for i, client_num in enumerate(x):
        with open(f'{STORAGE_FOLDER}/run_{run}/shade_results/client_results_{client_num}_cpu.csv', 'r') as f:
            if len(all_the_cpus_sp) < len(x):
                all_the_cpus_sp.append(list(map(float,f.read().split())))
            else:
                all_the_cpus_sp[i] = all_the_cpus_sp[i] + list(map(float,f.read().split()))

# %%
fig = plt.figure(figsize=(7,10))
ax1 = fig.add_subplot(111)

x2 = np.array(range(1, 10))

# plt.boxplot(all_the_cpus, positions=x2-0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="lightblue", color="blue"), whis=[0, 100])
# plt.boxplot(all_the_cpus_sp,positions=x2+0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="#ffe714", color="blue"), whis=[0, 100])

plt.boxplot(all_the_cpus, positions=x2-0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="lightblue", color="blue"))
plt.boxplot(all_the_cpus_sp,positions=x2+0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="#ffe714", color="blue"))

ax1.grid(color="black", linestyle="dotted")
ax1.spines[["right", "top"]].set_visible(False)


maaax_dw = max([max(i) for i in all_the_cpus])
maaax_sp = max([max(i) for i in all_the_cpus_sp])
maaax = max(maaax_dw, maaax_sp)


ax1.set_ylim(bottom=0, top=maaax + 2)

plt.xticks(range(1, len(x) + 1), list(map(str, list(x))))

color_legend = [
        Line2D([0], [0], color="lightblue", lw=2, label='decoy website'),
        Line2D([0], [0], color="#ffe714", lw=2, label='shade proxy'),
    ]

plt.xlabel("Number of simultaneous clients", fontsize=20)
plt.ylabel("CPU usage (%)", fontsize=20)
legend1 = plt.legend(handles=color_legend, loc='upper left', fontsize=20)

plt.setp(ax1.get_xticklabels(), fontsize=20)
plt.setp(ax1.get_yticklabels(), fontsize=20)
plt.gcf().subplots_adjust(bottom=0.15)
plt.gcf().subplots_adjust(left=0.12)

fig.savefig("all_cpu_usage_box" + ".pdf", bbox_inches="tight")
plt.tight_layout()
plt.show()

# %%
all_the_rams = []
for run in range(runs):
    for i, client_num in enumerate(x):
        with open(f'{STORAGE_FOLDER}/run_{run}/decoy_results/client_results_{client_num}_ram.csv', 'r') as f:
            if len(all_the_rams) < len(x):
                all_the_rams.append(list(map(float,f.read().split())))
            else:
                all_the_rams[i] = all_the_rams[i] + list(map(float,f.read().split()))

all_the_rams_sp = []
for run in range(runs):
    for i, client_num in enumerate(x):
        with open(f'{STORAGE_FOLDER}/run_{run}/shade_results/client_results_{client_num}_ram.csv', 'r') as f:
            if len(all_the_rams_sp) < len(x):
                all_the_rams_sp.append(list(map(float,f.read().split())))
            else:
                all_the_rams_sp[i] = all_the_rams_sp[i] + list(map(float,f.read().split()))

# %%
fig = plt.figure(figsize=(7,10))
ax1 = fig.add_subplot(111)

x2 = np.array(range(1, 10))

# plt.boxplot(all_the_rams, positions=x2-0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="lightblue", color="blue"), whis=[0, 100])
# plt.boxplot(all_the_rams_sp,positions=x2+0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="#ffe714", color="blue"), whis=[0, 100])

plt.boxplot(all_the_rams, positions=x2-0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="lightblue", color="blue"))
plt.boxplot(all_the_rams_sp,positions=x2+0.15, widths=0.15, patch_artist=True,  boxprops=dict(facecolor="#ffe714", color="blue"))


ax1.grid(color="black", linestyle="dotted")
ax1.spines[["right", "top"]].set_visible(False)

miiin_dw = min([min(i) for i in all_the_rams])
miiin_sp = min([min(i) for i in all_the_rams_sp])
miiin = min(miiin_dw, miiin_sp)

maaax_dw = max([max(i) for i in all_the_rams])
maaax_sp = max([max(i) for i in all_the_rams_sp])
maaax = max(maaax_dw, maaax_sp)

ax1.set_ylim(bottom=max(0, miiin - 2), top=maaax + 2)
ax1.set_ylim(bottom=0, top=maaax + 2)


plt.xticks(range(1, len(x) + 1), list(map(str, list(x))))

color_legend = [
        Line2D([0], [0], color="lightblue", lw=2, label='decoy website'),
        Line2D([0], [0], color="#ffe714", lw=2, label='shade proxy'),
    ]

plt.xlabel("Number of simultaneous clients", fontsize=20)
plt.ylabel("RAM usage (%)", fontsize=20)
legend1 = plt.legend(handles=color_legend, loc='upper left', fontsize=20)

plt.setp(ax1.get_xticklabels(), fontsize=20)
plt.setp(ax1.get_yticklabels(), fontsize=20)
plt.gcf().subplots_adjust(bottom=0.15)
plt.gcf().subplots_adjust(left=0.12)

fig.savefig("all_ram_usage_box" + ".pdf", bbox_inches="tight")
plt.tight_layout()
plt.show()


