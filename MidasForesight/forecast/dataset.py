import numpy as np
from market.models import ExchangeRate


WINDOW_SIZE = 60
FORECAST_DAYS = 7


def build_dataset(pair):

    records = list(
        ExchangeRate.objects
        .filter(pair=pair)
        .order_by("date")
        .values_list("date", "rate")
    )

    dates = [record[0] for record in records]

    rates = np.array(
        [float(record[1]) for record in records],
        dtype=np.float64
    )

    if len(rates) < WINDOW_SIZE + FORECAST_DAYS + 1:
        raise ValueError("Недостатньо історичних даних.")

    if np.any(rates <= 0):
        raise ValueError("Некоректні значення курсів.")

    if any(
        (dates[i] - dates[i - 1]).days != 1
        for i in range(1, len(dates))
    ):
        raise ValueError("Виявлено пропущені дати.")

    returns = np.diff(np.log(rates)) * 100

    train_end = int(len(rates) * 0.70)
    val_end = int(len(rates) * 0.85)

    train_returns = returns[:train_end - 1]

    mean = float(np.mean(train_returns))
    std = float(np.std(train_returns))

    if std == 0:
        std = 1.0

    normalized = (returns - mean) / std

    splits = {
        "train": [[], []],
        "val": [[], []],
        "test": [[], []]
    }

    for i in range(
        WINDOW_SIZE,
        len(rates) - FORECAST_DAYS
    ):

        target_index = i + FORECAST_DAYS

        x = normalized[
            i - WINDOW_SIZE:i
        ].reshape(WINDOW_SIZE, 1)

        y = (
            rates[target_index] / rates[i] - 1
        ) * 100

        if target_index < train_end:
            split = "train"

        elif i >= train_end and target_index < val_end:
            split = "val"

        elif i >= val_end:
            split = "test"

        else:
            continue

        splits[split][0].append(x)
        splits[split][1].append(y)

    result = {}

    for name, (x, y) in splits.items():

        result[f"X_{name}"] = np.asarray(
            x, dtype=np.float32
        ).reshape(-1, WINDOW_SIZE, 1)

        result[f"y_{name}"] = np.asarray(
            y, dtype=np.float32
        ).reshape(-1, 1)

    result["mean"] = mean
    result["std"] = std

    result["latest_window"] = normalized[
        -WINDOW_SIZE:
    ].astype(np.float32).reshape(1, WINDOW_SIZE, 1)

    result["latest_rate"] = float(rates[-1])
    result["latest_date"] = dates[-1]

    return result