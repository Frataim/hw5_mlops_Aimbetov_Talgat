from pathlib import Path
from sklearn.datasets import load_iris
import pandas as pd


def main():
    data = load_iris(as_frame=True)
    df = data.frame
    out = Path("data/raw/iris.csv")
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out, index=False)
    print(f"Сохранить dataset в {out}")


if __name__ == "__main__":
    main()
