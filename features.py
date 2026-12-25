"""Choose what the model can see and what it has to predict."""

# Measured amounts
NUMBER_COLUMNS = ["age", "trestbps", "chol", "thalch", "oldpeak"]

# Categories and yes/no answers
CATEGORY_COLUMNS = ["sex", "cp", "fbs", "restecg", "exang"]

# Left out: ca, thal and slope (mostly blank outside Cleveland), plus id and
# dataset (the hospital name), which say nothing useful about a new patient.


def split_inputs_and_answer(data):
    """Return the 10 input columns and whether each patient has disease."""
    inputs = data[NUMBER_COLUMNS + CATEGORY_COLUMNS]
    has_disease = data["num"] > 0
    return inputs, has_disease
