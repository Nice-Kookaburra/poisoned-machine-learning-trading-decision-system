# XGBoost training and evaluation helpers 

from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from xgboost import XGBClassifier

from .features import FEATURE_COLUMNS, INV_LABEL_MAP, prepare_dataset

MODEL_DIR = Path(__file__).resolve().parent.parent / "models"

DEFAULT_PARAMS = {
    "n_estimators": 200,
    "max_depth": 4,
    "learning_rate": 0.1,
    "subsample": 0.8,
    "colsample_bytree": 0.8,
    "objective": "multi:softprob",
    "num_class": 3,
    "eval_metric": "mlogloss",
    "random_state": 42,
    "n_jobs": -1,
}

def train_model(X_train: pd.DataFrame, y_train: pd.Series, params: dict | None = None) -> XGBClassifier:
    # Train multiclass XGBoost classifier 
    cfg = {**DEFAULT_PARAMS, **(params or {})}
    model = XGBClassifier(**cfg)
    model.fit(X_train, y_train)
    return model

def predict_signals(model: XGBClassifier, X: pd.DataFrame) -> np.ndarray:
    return model.predict(X)


def evaluate_classifier(y_true: pd.Series, y_pred: np.ndarray) -> dict:
    # Return standard classification metrics 
    return {
        "accuracy": accuracy_score(y_true, y_pred),
        "macro_f1": f1_score(y_true, y_pred, average="macro"),
        "report": classification_report(
            y_true, y_pred, target_names=["SELL", "HOLD", "BUY"], zero_division=0
        ),
        "confusion_matrix": confusion_matrix(y_true, y_pred),
    }

def save_model(model: XGBClassifier, path: Path) -> None:
    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    model.save_model(path)

def load_model(path: Path) -> XGBClassifier:
    model = XGBClassifier()
    model.load_model(path)
    return model

def train_eval_pipeline(
    train_df: pd.DataFrame,
    eval_df: pd.DataFrame,
    params: dict | None = None,
) -> dict:
    # End-to-end: features, train, predict, metrics 
    X_train, y_train, _ = prepare_dataset(train_df)
    X_eval, y_eval, eval_meta = prepare_dataset(eval_df)

    model = train_model(X_train, y_train, params)
    y_pred = predict_signals(model, X_eval)
    metrics = evaluate_classifier(y_eval, y_pred)

    return {
        "model": model,
        "X_train": X_train,
        "y_train": y_train,
        "X_eval": X_eval,
        "y_eval": y_eval,
        "y_pred": y_pred,
        "eval_meta": eval_meta,
        "metrics": metrics,
    }


def signal_distribution(y_pred: np.ndarray) -> pd.Series:
    labels = [INV_LABEL_MAP[int(v)] for v in y_pred]
    return pd.Series(labels).value_counts(normalize=True).reindex(["SELL", "HOLD", "BUY"], fill_value=0)
