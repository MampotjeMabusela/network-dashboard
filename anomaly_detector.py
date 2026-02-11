import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def get_features(df):
    if df is None or len(df) == 0:
        return np.empty((0, 4))
    df = df.copy()
    df['protocol_num'] = (
        df['protocol'].map({'TCP': 6, 'UDP': 17, 'ICMP': 1}).fillna(0)
    )
    features = df[['size', 'protocol_num']].copy()
    features['src_freq'] = df['source'].map(df['source'].value_counts())
    ts = pd.to_datetime(df['timestamp'])
    pps = df.groupby(ts.dt.floor('s')).transform('count')['protocol'].values
    features['pps'] = pps
    return features.fillna(0).values


class AnomalyDetector:
    def __init__(self):
        self.model = IsolationForest(
            n_estimators=100, contamination=0.05, random_state=42
        )

    def fit_predict(self, features):
        if len(features) == 0:
            return []
        return self.model.fit_predict(features)
