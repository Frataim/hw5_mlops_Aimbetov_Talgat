from pathlib import Path
import joblib
import pandas as pd
import yaml
import mlflow

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score


def main():
    with open("params.yaml", "r", encoding="utf-8") as f:
        params = yaml.safe_load(f)

    model_type = params["train"]["model_type"]
    max_iter = params["train"]["max_iter"]

    train_df = pd.read_csv("data/processed/train.csv")
    test_df = pd.read_csv("data/processed/test.csv")

    X_train = train_df.drop(columns=["target"])
    y_train = train_df["target"]

    X_test = test_df.drop(columns=["target"])
    y_test = test_df["target"]

    if model_type == "logistic_regression":
        model = LogisticRegression(max_iter=max_iter, random_state=42)
    else:
        raise ValueError(f"Unsupported model_type: {model_type}")

    mlflow.set_tracking_uri("sqlite:///mlflow.db")
    mlflow.set_experiment("hw5_reproducibility")

    with mlflow.start_run():
        model.fit(X_train, y_train)
        preds = model.predict(X_test)

        acc = accuracy_score(y_test, preds)
        f1 = f1_score(y_test, preds, average="weighted")

        model_dir = Path("models")
        model_dir.mkdir(parents=True, exist_ok=True)
        model_path = model_dir / "model.pkl"

        joblib.dump(model, model_path)

        mlflow.log_param("model_type", model_type)
        mlflow.log_param("max_iter", max_iter)
        mlflow.log_metric("accuracy", acc)
        mlflow.log_metric("f1_weighted", f1)
        mlflow.log_artifact(str(model_path))

        print(f"Accuracy: {acc:.4f}")
        print(f"F1 weighted: {f1:.4f}")
        print(f"Model saved to {model_path}")


if __name__ == "__main__":
    main()