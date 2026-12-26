"""Split patients so that each hospital takes a turn as the unseen one."""

HELD_BACK_SHARE = 0.2
SEED = 42


def hospital_rounds(data):
    """Yield (unseen hospital, train, held_back, unseen) for each hospital.

    train:     80% of patients from the other three hospitals
    held_back: the remaining 20% from those same three hospitals
    unseen:    every patient from the hospital the model never sees
    """
    for hospital in sorted(data["dataset"].unique()):
        unseen = data[data["dataset"] == hospital]
        familiar = data[data["dataset"] != hospital]

        # Take 20% from each hospital's sick and healthy patients separately,
        # so both parts have a similar mix.
        has_disease = familiar["num"] > 0
        held_back = familiar.groupby(["dataset", has_disease]).sample(
            frac=HELD_BACK_SHARE, random_state=SEED
        )
        train = familiar.drop(held_back.index)
        yield hospital, train, held_back, unseen
