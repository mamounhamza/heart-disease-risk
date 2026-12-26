"""Work out how much a score could vary with a different group of patients.

These are 95% ranges. They cover chance differences between patients at the
same hospitals, not how the model would do at a new hospital.
"""

import numpy as np

Z = 1.96  # Covers 95% of a normal curve.
DRAWS = 10_000
SEED = 42


def share_range(count, total):
    """Return the Wilson range for a share, such as 5 of 8."""
    share = count / total
    middle = (share + Z**2 / (2 * total)) / (1 + Z**2 / total)
    spread = (
        Z / (1 + Z**2 / total)
        * np.sqrt(share * (1 - share) / total + Z**2 / (4 * total**2))
    )
    return middle - spread, middle + spread


def auc_range(sick, risk):
    """Return the AUC range from redrawing the sick and healthy patients many times."""
    sick, risk = np.asarray(sick, dtype=bool), np.asarray(risk)
    # 1 where a sick patient has the higher estimate, 0.5 for a tie.
    gap = risk[sick][:, None] - risk[~sick]
    wins = (gap > 0) + 0.5 * (gap == 0)

    rng = np.random.default_rng(SEED)
    n_sick, n_healthy = wins.shape
    # How many times each patient is drawn, in every redraw.
    sick_draws = rng.multinomial(n_sick, np.full(n_sick, 1 / n_sick), DRAWS)
    healthy_draws = rng.multinomial(n_healthy, np.full(n_healthy, 1 / n_healthy), DRAWS)
    aucs = ((sick_draws @ wins) * healthy_draws).sum(axis=1) / (n_sick * n_healthy)
    low, high = np.quantile(aucs, [0.025, 0.975])
    return low, high
