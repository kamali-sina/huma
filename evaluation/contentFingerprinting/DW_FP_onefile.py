# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pickle
import os
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import top_k_accuracy_score
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from matplotlib import pyplot as plt

# %%
CHUNK_SIZES = [
    16000,
    32000,
    64000,
    128000,
    256000,
    512000,
    768000,
    1024000,
    2048000,
    3072000,
    4096000,
    8192000,
    16348000,
    32696000,
]
CHUNK_LABEL = [
    "No Chunk",
    "16KB",
    "32KB",
    "64KB",
    "128KB",
    "256KB",
    "512KB",
    "768KB",
    "1MB",
    "2MB",
    "3MB",
    "4MB",
    "8MB",
    "16MB",
    "32MB",
]

# %%
def get_size(data: dict):
    base_size = data.get("size")
    attachment_size = 0
    for resource in data.get("resource_data"):
        attachment_size += resource.get("size")
    return base_size + attachment_size

# %%
def rf_train(
    train_data,
    train_label,
    test_data,
    test_label,
    num_trees=1000,
    get_feature_importance=False,
    dataset_name="default",
):
    """Closed world RF classification of data -- only uses sk.learn classification - does not do additional k-nn."""
    model = RandomForestClassifier(
        n_jobs=4,
        n_estimators=num_trees,
        oob_score=True,
        criterion="log_loss",
        max_features=14,
    )
    model.fit(train_data, train_label)
    predictions = model.predict(test_data)
    accuracy = sum(predictions == test_label) / len(test_label)
    print(f"RF accuracy : {accuracy}")
    correct_guesses = {}
    label_counts = {}
    i = 0
    for pred, label in zip(predictions, test_label):
        if pred == label:
            correct_guesses[pred] = correct_guesses.get(pred, 0) + 1
        label_counts[label] = label_counts.get(label, 0) + 1
        i += 1

    prediction_scores = model.predict_proba(test_data)

    return accuracy


def rf_train_cross_val(X, Y, num_trees):
    model = RandomForestClassifier(
        n_jobs=4,
        n_estimators=num_trees,
        oob_score=True,
    )

    scores = cross_val_score(model, np.array(X), np.array(Y), cv=5, n_jobs=4)
    print(
        "RF Mean score of %0.2f with a standard deviation of %0.2f with cv of 5"
        % (scores.mean(), scores.std())
    )
    score_5 = scores.mean()

    scores = cross_val_score(model, np.array(X), np.array(Y), cv=10, n_jobs=4)
    print(
        "RF Mean score of %0.2f with a standard deviation of %0.2f with cv of 10"
        % (scores.mean(), scores.std())
    )
    score_10 = scores.mean()

    return max(score_10, score_5)


def xgboost_train_accuracy(
    train_data, train_label, test_data, test_label, num_trees=1000, learning_rate=None
):
    """Closed world XGBoost classification of data -- only uses sk.learn classification - does not do additional k-nn."""
    if learning_rate:
        model = XGBClassifier(
            n_jobs=4, n_estimators=num_trees, learning_rate=learning_rate
        )
    else:
        model = XGBClassifier(
            n_jobs=4,
            n_estimators=num_trees,
        )

    model.fit(train_data, train_label)
    predictions = model.predict(test_data)

    accuracy = sum(predictions == test_label) / len(test_label)
    print(f"XGboost accuracy: {accuracy}")

    prediction_scores = model.predict_proba(test_data)

    return accuracy


def xgboost_train_cross_val(X, Y, num_trees, learning_rate=None):
    if learning_rate:
        model = XGBClassifier(
            n_jobs=4, n_estimators=num_trees, learning_rate=learning_rate
        )
    else:
        model = XGBClassifier(
            n_jobs=4,
            n_estimators=num_trees,
        )

    scores = cross_val_score(model, np.array(X), np.array(Y), cv=5, n_jobs=4)
    print(
        "XGboost Mean score of %0.2f with a standard deviation of %0.2f with cv of 5"
        % (scores.mean(), scores.std())
    )
    score_5 = scores.mean()

    return score_5


def XG_test(data, chunk_size):
    X = pd.DataFrame(data)
    Y = np.array(list(range(0, 100)) * 20)

    test_size = 0.1
    n = len(X)
    n_test = int(n * test_size)
    n_train = n - n_test
    print(f"=========|||||| Run Start {chunk_size} ||||||=========")
    print(f"Training set size: {n_train}. Test set size: {n_test}.")
    I = range(n)  # Indexes
    X_train, X_test, y_train, y_test = train_test_split(X, Y, test_size=0.1)

    result = xgboost_train_accuracy(X_train, y_train, X_test, y_test, num_trees=1000)
    return xgboost_train_cross_val(X, Y, 1000)

# %%
with open("website_metadata_top100", "rb") as f:
    website_metadata = pickle.load(f)

len(website_metadata)

# %%
sizes = []
sizes_b64 = []
for website_key in website_metadata:
    data = website_metadata[website_key]
    size = get_size(data)
    sizes.append(size)
    sizes_b64.append(((size // 3) + 1) * 4)

np_sizes = np.array(sizes)
np_sizes_b64 = np.array(sizes_b64)

# %%
new_np_sizes = np.array(sizes * 20)

scores = [XG_test(new_np_sizes, 0)]
for chunk_size in CHUNK_SIZES:
    chunks_per_page = (new_np_sizes // chunk_size) + 1
    scores.append(XG_test(chunks_per_page, chunk_size))

# %%
# Calculating overhead
overheads = [0]
for chunk_size in CHUNK_SIZES:
    chunks_per_page = (np_sizes // chunk_size) + 1
    after_chunk_size = chunks_per_page.sum() * chunk_size
    normal_size = np_sizes.sum()
    overhead = ((after_chunk_size / normal_size) - 1) * 100
    overheads.append(overhead)

print(overheads)

# %%
"""
 
Over a few selected points in xx, add a label that explains how much network overhead you experience
 
For instance, for no chunking there is 0% overhead
 
For 64KB chunking there's X% overhead, for 1MB chunking there's Y%, etc
 
"""

indexes_to_remove = [7, 10]
pre_cut_chunks = [8192] + CHUNK_SIZES

new_cut_chunks = [
    val for i, val in enumerate(pre_cut_chunks) if i not in indexes_to_remove
]
print(new_cut_chunks)
new_cut_scores = [val for i, val in enumerate(scores) if i not in indexes_to_remove]
new_cut_labels = [val for i, val in enumerate(overheads) if i not in indexes_to_remove]
new_cut_chunk_labels = [
    val for i, val in enumerate(CHUNK_LABEL) if i not in indexes_to_remove
]

fig = plt.figure()
ax1 = fig.add_subplot(111)
x = np.array(new_cut_chunks) / 1000
print(len(x))
print(x)

y1 = new_cut_scores
print(len(y1))
print(y1)

labels = np.round(new_cut_labels, 1)
print(len(labels))
print(labels)

ratio = 2


plt.plot(x, y1, color="#16a4f7", lw=5, alpha=0.7, zorder=1)
plt.scatter(x, y1, color="#F04331", alpha=0.8, zorder=2)

x_tickss = []
x_tick_lables = []

for i in range(int((len(x) / ratio))):
    ax1.annotate(
        f"OH: {labels[min(int(i*ratio), len(x) - 1)]}%",
        (
            x[min(int(i * ratio), len(x) - 1)],
            y1[min(int(i * ratio), len(x) - 1)],
        ), 
        xytext=(0, 3), 
        textcoords="offset points",
        fontsize=12,
        ha="left",
        va="bottom",
    )
    x_tickss.append(x[min(int(i * ratio), len(x) - 1)])
    x_tick_lables.append(new_cut_chunk_labels[min(int(i * ratio), len(x) - 1)])

x_tickss.append(x[-1])
x_tick_lables.append(new_cut_chunk_labels[-1])
ax1.annotate(
    f"OH: {labels[-1]}%",
    (x[-1], y1[-1]),
    xytext=(0, 0),  
    textcoords="offset points",
    fontsize=12,
    ha="left",
    va="bottom",
)

ax1.grid(color="black", linestyle="dotted")
ax1.spines[["right", "top"]].set_visible(False)

ax1.set_ylim(bottom=0)
# ax1.set_xlim(0, x[-1] + 0.5)
# ax1.set_xlim(0, )
ax1.set_xscale("log")


plt.xticks(x_tickss, x_tick_lables)

plt.xlabel("Chunk Size", fontsize=18)
plt.ylabel("Fingerprinting Accuracy", fontsize=18)


plt.setp(ax1.get_xticklabels(), fontsize=12)
plt.setp(ax1.get_yticklabels(), fontsize=16)
plt.gcf().subplots_adjust(bottom=0.15)
plt.gcf().subplots_adjust(left=0.12)

fig.savefig("DW_content_FP" + ".pdf", bbox_inches="tight")
plt.tight_layout()
plt.show()

# %%
indexes_to_remove = [7, 10]
pre_cut_chunks = [8192] + CHUNK_SIZES

new_cut_chunks = [
    val for i, val in enumerate(pre_cut_chunks) if i not in indexes_to_remove
]
print(new_cut_chunks)
new_cut_scores = [val for i, val in enumerate(scores) if i not in indexes_to_remove]
new_cut_labels = [val for i, val in enumerate(overheads) if i not in indexes_to_remove]
new_cut_chunk_labels = [
    val for i, val in enumerate(CHUNK_LABEL) if i not in indexes_to_remove
]

fig = plt.figure()
ax1 = fig.add_subplot(111)
x = np.array(new_cut_chunks) / 1000
print(len(x))
print(x)

y1 = new_cut_scores
print(len(y1))
print(y1)

labels = np.round(new_cut_labels, 1)
print(len(labels))
print(labels)

ratio = 2


plt.plot(x, y1, color="#16a4f7", lw=5, alpha=0.7, zorder=1)
plt.scatter(x, y1, color="#F04331", alpha=0.8, zorder=2)

x_tickss = []
x_tick_lables = []

for i in range(int((len(x) / ratio))):
    ax1.annotate(
        f"OH: {labels[min(int(i*ratio), len(x) - 1)]}%",
        (
            x[min(int(i * ratio), len(x) - 1)],
            y1[min(int(i * ratio), len(x) - 1)],
        ), 
        xytext=(0, 3), 
        textcoords="offset points",
        fontsize=12,
        ha="left",
        va="bottom",
    )
    x_tickss.append(x[min(int(i * ratio), len(x) - 1)])
    x_tick_lables.append(new_cut_chunk_labels[min(int(i * ratio), len(x) - 1)])

x_tickss.append(x[-1])
x_tick_lables.append(new_cut_chunk_labels[-1])
ax1.annotate(
    f"OH: {labels[-1]}%",
    (x[-1], y1[-1]),
    xytext=(0, 0),  
    textcoords="offset points",
    fontsize=12,
    ha="left",
    va="bottom",
)

ax1.grid(color="black", linestyle="dotted")
ax1.spines[["right", "top"]].set_visible(False)

ax1.set_ylim(bottom=0)


plt.xlabel("Chunk Size", fontsize=18)
plt.ylabel("FP Accuracy", fontsize=18)

plt.setp(ax1.get_xticklabels(), fontsize=12)
plt.setp(ax1.get_yticklabels(), fontsize=16)
plt.gcf().subplots_adjust(bottom=0.15)
plt.gcf().subplots_adjust(left=0.12)
fig.savefig("DW_content_FP_no_log" + ".pdf", bbox_inches="tight")
plt.tight_layout()
plt.show()

# %%



