"""可选：生成示例 ARIMA 模型到 app/trained_models/example_arima.pkl"""
from pathlib import Path
import pickle

import pandas as pd
from statsmodels.tsa.arima.model import ARIMA


def main() -> None:
    series = pd.Series([0.12, 0.13, 0.16, 0.15, 0.2, 0.22, 0.19, 0.24])
    model = ARIMA(series, order=(1, 1, 1)).fit()

    out = Path(__file__).resolve().parent.parent / "app" / "trained_models" / "example_arima.pkl"
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out, "wb") as f:
        pickle.dump(model, f)
    print(f"saved: {out}")


if __name__ == "__main__":
    main()
