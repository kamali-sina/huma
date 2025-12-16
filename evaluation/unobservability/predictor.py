import os
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import top_k_accuracy_score
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from feature_extractor import RESULT_DIR, FEATURES_FILENAME, LABELS_FILENAME
from matplotlib import pyplot as plt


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

    # top_2_accuracy = top_k_accuracy_score(test_label, prediction_scores, k=2)

    # print(f'XGboost top-2 accuracy: {top_2_accuracy}')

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

    scores = cross_val_score(model, np.array(X), np.array(Y), cv=10, n_jobs=4)
    print(
        "XGboost Mean score of %0.2f with a standard deviation of %0.2f with cv of 10"
        % (scores.mean(), scores.std())
    )
    score_10 = scores.mean()

    return max(score_10, score_5)


def load_features(folder):
    """ """
    features = np.genfromtxt(os.path.join(folder, FEATURES_FILENAME), delimiter=",")
    labels = np.genfromtxt(os.path.join(folder, LABELS_FILENAME), delimiter=",")

    X = np.vstack(features)
    labels = np.array(labels)

    # print(f"Number of objects: {len(X)}")
    # print(f"Length of a feature vector: {X.shape[1]}")

    return X, labels


def predict(
    features_dir,
    tree_count=2000,
    learning_rate=None,
    cross_val=False,
    get_feature_importance=False,
    dataset_name="default",
):
    test_size = 0.05
    seed = 666

    X, Y = load_features(features_dir)
    if cross_val:
        return xgboost_train_cross_val(X, Y, tree_count, learning_rate)

    n = len(X)
    n_test = int(n * test_size)
    n_train = n - n_test
    # print("=========|||||| Run Start ||||||=========")
    print(f"Training set size: {n_train}. Test set size: {n_test}.")
    I = range(n)  # Indexes
    Itrain, Itest = train_test_split(
        I, test_size=test_size, stratify=Y, random_state=seed
    )
    Xtest = X[Itest, :]
    Ytest = Y[Itest]
    Xtrain = X[Itrain, :]
    Ytrain = Y[Itrain]

    # result = rf_train(Xtrain, Ytrain, Xtest, Ytest, num_trees=tree_count, get_feature_importance=get_feature_importance, dataset_name=dataset_name)
    # result = rf_train_cross_val(X, Y, num_trees=tree_count)
    # result = xgboost_train_accuracy(
    #     Xtrain, Ytrain, Xtest, Ytest, num_trees=tree_count, learning_rate=learning_rate
    # )
    result = xgboost_train_cross_val(
        X, Y, num_trees=tree_count, learning_rate=learning_rate
    )
    # print(f"Results[{tree_count}]: {result}")
    # print("=========||||||| Run End |||||||=========")
    return result

def predict_wrapper(country):
    predict(f"outputs/featuresData/run_{country}", tree_count=3000)

if __name__ == "__main__":
    predict("outputs/featuresData/run_fak", tree_count=3000)
