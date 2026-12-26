"""Build the model: fill in blanks, prepare the columns, then predict."""

from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from features import CATEGORY_COLUMNS, NUMBER_COLUMNS


def build_xgboost():
    """Return XGBoost with small, cautious trees to limit memorizing."""
    # Imported here so the main model still works if XGBoost can't load.
    from xgboost import XGBClassifier

    return XGBClassifier(
        n_estimators=200,
        max_depth=3,
        learning_rate=0.05,
        min_child_weight=5,
        subsample=0.8,
        colsample_bytree=0.8,
        random_state=42,
    )


def build_model(classifier=None):
    """Return an untrained model. Uses logistic regression unless told otherwise.

    The fill-in values are worked out when the model is trained, so they only
    ever come from the training patients.
    """
    # Fill blanks with the median, then put all numbers on a similar scale.
    numbers = make_pipeline(SimpleImputer(strategy="median"), StandardScaler())

    # Fill blanks with the most common answer, then turn each answer into its
    # own 0/1 column, because the model only understands numbers.
    categories = make_pipeline(
        SimpleImputer(strategy="most_frequent"),
        OneHotEncoder(handle_unknown="ignore"),
    )

    prepare = ColumnTransformer(
        [
            ("numbers", numbers, NUMBER_COLUMNS),
            ("categories", categories, CATEGORY_COLUMNS),
        ]
    )
    if classifier is None:
        classifier = LogisticRegression(max_iter=1000)
    return make_pipeline(prepare, classifier)
