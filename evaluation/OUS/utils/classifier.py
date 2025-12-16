from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from xgboost import XGBClassifier
import pandas as pd
import numpy as np
from sklearn.metrics import roc_curve, auc


def xgboost_train_cross_val_old(X, Y, num_trees, learning_rate=None):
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
    print("XGboost Mean score of %0.2f with a standard deviation of %0.2f with cv of 10"
        % (scores.mean(), scores.std())
    )

    score_10 = scores.mean()

    return max(score_10, score_5)


def old_xgboost_cross_val_wrapper(real_data, sampled_data, columns_to_drop = []):
    real_data_classifying = real_data.copy()
    real_data_classifying["label"] = 0

    sampled_data_classifying = sampled_data.copy()
    sampled_data_classifying["label"] = 1

    combined_df = pd.concat([real_data_classifying, sampled_data_classifying], ignore_index=True)

    combined_df = combined_df.sample(frac=1).reset_index(drop=True)

    y = combined_df["label"]

    final_columns_to_drop = ["label", 'id']
    final_columns_to_drop.extend(columns_to_drop)

    X = combined_df.drop(columns=final_columns_to_drop)

    xgboost_train_cross_val_old(X, y, 2000)


def xgboost_get_roc_values(X_train, y_train, X_test, y_test, print_importance=False):
    model = XGBClassifier()
    model.fit(X_train, y_train)

    feature_importances = pd.DataFrame({
    'feature': X_train.columns,
    'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)

    if print_importance:
        print(feature_importances)

    y_score = model.predict_proba(X_test)[:, 1]

    fpr, tpr, _ = roc_curve(y_test, y_score)
    roc_auc = auc(fpr, tpr)
    return fpr, tpr, roc_auc


def custom_random_cross_val(real_data, sampled_data, cv=5, split_ratio=0.50, columns_to_drop=[], seed=None):
    assert len(real_data) == len(sampled_data), "Error: data lengths don't match!"

    final_columns_to_drop = ["label"]
    final_columns_to_drop.extend(columns_to_drop)

    real_data_classifying = real_data.copy()
    real_data_classifying["label"] = 0

    sampled_data_classifying = sampled_data.copy()
    sampled_data_classifying["label"] = 1

    fprs = []
    tprs = []
    roc_aucs = []

    for j in range(cv):
        temp_real_data_classifying = real_data_classifying.copy()
        temp_sampled_data_classifying = sampled_data_classifying.copy()

        randomly_chosen_idx = temp_real_data_classifying.sample(frac=split_ratio, random_state=seed+j).index

        real_data_train = temp_real_data_classifying.loc[randomly_chosen_idx]
        real_data_test  = temp_real_data_classifying.drop(randomly_chosen_idx)

        sampled_data_train = temp_sampled_data_classifying.loc[randomly_chosen_idx]
        sampled_data_test  = temp_sampled_data_classifying.drop(randomly_chosen_idx)

        train_df = pd.concat([real_data_train, sampled_data_train], ignore_index=True)
        y_train = train_df['label']
        X_train = train_df.drop(columns=final_columns_to_drop)

        test_df = pd.concat([real_data_test, sampled_data_test], ignore_index=True)
        y_test = test_df['label']
        X_test = test_df.drop(columns=final_columns_to_drop)

        print_importance = (j == 0)
        fpr, tpr, roc_auc = xgboost_get_roc_values(X_train, y_train, X_test, y_test, print_importance=print_importance)
        fprs.append(fpr)
        tprs.append(tpr)
        roc_aucs.append(roc_auc)
    
    print('real_data columns: ' + str(real_data_train.columns))
    print('sampled_data columns: ' + str(sampled_data_train.columns))

    return fprs, tprs, roc_aucs




