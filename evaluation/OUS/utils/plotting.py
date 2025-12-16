import numpy as np
import matplotlib.pyplot as plt


def plot_roc_curve(fprs, tprs, name='roc_plot', save=False, show=True, mean_auc=None):
    mean_fpr = np.linspace(0, 1, 500)

    # 2. Interpolate each TPR onto the common FPR grid
    interp_tprs = []
    for fpr, tpr in zip(fprs, tprs):
        interp = np.interp(mean_fpr, fpr, tpr)
        interp_tprs.append(interp)

    interp_tprs = np.vstack(interp_tprs)

    # 3. Compute statistics
    tpr_mean = np.mean(interp_tprs, axis=0)
    tpr_min  = np.min(interp_tprs, axis=0)
    tpr_max  = np.max(interp_tprs, axis=0)

    # 4. Plot with shaded region
    fig = plt.figure(figsize=(8, 4))

    # Shaded band (min–max)
    plt.fill_between(
        mean_fpr, tpr_min, tpr_max,
        color="salmon", alpha=0.3
    )

    # Mean ROC line
    plt.plot(
        mean_fpr, tpr_mean,
        color="red", alpha=0.9, linewidth=2, label=f"Mean ROC (AUC = {round(mean_auc, 2)})"
    )

    # Random baseline
    plt.plot([0, 1], [0, 1], linestyle="--", color="green", label="Random Guessing (AUC = 0.5)")
        
    plt.xlabel("False Positive Rate", fontsize=15)
    plt.ylabel("True Positive Rate", fontsize=15)
    plt.legend(loc='lower right', fontsize=14)
    plt.grid(alpha=0.3)
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=14)

    if save:
        fig.savefig(
            f"{name}_ROC_Curve" + ".pdf",
            bbox_inches="tight",
        )

    if show:
        plt.show()