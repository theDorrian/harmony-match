"""Build a consented, time-separated research cohort. No prediction model."""

import pandas as pd
from sklearn.model_selection import GroupShuffleSplit


def cohorts(events: pd.DataFrame, cutoff: str, seed: int = 42):
    data = events.loc[events.consent_a & events.consent_b].copy()
    boundary = pd.Timestamp(cutoff, tz="UTC")
    for column in ["introduced", "observed", "feature_time"]:
        data[column] = pd.to_datetime(data[column], utc=True)
    data = data[
        (data.feature_time <= data.introduced) & (data.observed >= data.introduced)
    ]
    data = data.dropna(subset=["outcome"])
    train = data[data.observed < boundary]
    known = set(train.person_a) | set(train.person_b)
    future = data[data.introduced >= boundary]
    cold = future[~future.person_a.isin(known) & ~future.person_b.isin(known)]
    splitter = GroupShuffleSplit(n_splits=1, test_size=0.2, random_state=seed)
    return train, future, cold, splitter
