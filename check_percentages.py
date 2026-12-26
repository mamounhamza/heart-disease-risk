"""Check whether the model's percentages match reality at unseen hospitals."""

import pandas as pd

from evaluate import unseen_risks

# The rule in DECISIONS.md, agreed before seeing the result.
MAX_GAP = 0.10
TOO_FEW_HEALTHY = ["Switzerland"]


def compare(risks, group):
    """Compare the average estimate with the share who really had disease."""
    table = risks.groupby(group, observed=True).agg(
        patients=("sick", "size"), estimated=("risk", "mean"), actual=("sick", "mean")
    )
    return table.assign(gap=table["estimated"] - table["actual"])


def passes_rule(by_hospital):
    return bool((by_hospital["gap"].drop(TOO_FEW_HEALTHY).abs() <= MAX_GAP).all())


if __name__ == "__main__":
    risks = unseen_risks()
    by_hospital = compare(risks, "hospital")
    print(by_hospital.round(2).to_string())

    bands = pd.cut(
        risks["risk"], [0, 0.2, 0.4, 0.6, 0.8, 1],
        labels=["0-20%", "20-40%", "40-60%", "60-80%", "80-100%"], include_lowest=True,
    ).rename("model's estimate")
    print("\nAll four hospitals together:")
    print(compare(risks, bands).round(2).to_string())

    print("\nKeep the exact percentage:", "yes" if passes_rule(by_hospital) else "no")
