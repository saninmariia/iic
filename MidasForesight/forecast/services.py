import json
from datetime import timedelta
from pathlib import Path

import numpy as np
import tensorflow as tf

from django.conf import settings
from market.models import ExchangeRate
from .dataset import WINDOW_SIZE, FORECAST_DAYS


MODEL_DIR = Path(settings.BASE_DIR) / "artifacts" / "forecast"

PAIRS = [
    "EUR/USD",
    "CNY/USD",
    "GBP/USD",
    "UAH/USD",
    "JPY/USD",
    "CHF/USD"
]


def generate_forecast(pair):

    if pair not in PAIRS:
        raise ValueError("Unsupported currency pair.")

    filename = pair.replace("/", "_")

    model_path = MODEL_DIR / f"{filename}.keras"

    metrics_path = (
        MODEL_DIR / f"{filename}_metrics.json"
    )

    with open(
        metrics_path,
        "r",
        encoding="utf-8"
    ) as file:

        metrics = json.load(file)

    model = tf.keras.models.load_model(
        model_path,
        compile=False
    )

    records = list(
        ExchangeRate.objects
        .filter(pair=pair)
        .order_by("-date")[:WINDOW_SIZE + 1]
    )[::-1]

    if len(records) != WINDOW_SIZE + 1:
        raise ValueError("Недостатньо валютних даних.")

    dates = [record.date for record in records]

    if any(
        (dates[i] - dates[i - 1]).days != 1
        for i in range(1, len(dates))
    ):
        raise ValueError("Виявлено пропущені дати.")

    rates = np.array(
        [float(record.rate) for record in records]
    )

    if np.any(rates <= 0):
        raise ValueError("Некоректні валютні дані.")

    returns = np.diff(np.log(rates)) * 100

    normalized = (
        returns - metrics["mean"]
    ) / metrics["std"]

    window = normalized.astype(np.float32).reshape(
        1, WINDOW_SIZE, 1
    )

    predicted_change = float(
        model(window, training=False).numpy().item()
    )

    if not np.isfinite(predicted_change):
        raise ValueError("Некоректний результат моделі.")

    current_rate = float(rates[-1])

    predicted_rate = current_rate * (
        1 + predicted_change / 100
    )

    if predicted_rate <= 0:
        raise ValueError("Некоректний прогноз курсу.")

    if predicted_change > 0.1:
        direction = "Зростання"

    elif predicted_change < -0.1:
        direction = "Падіння"

    else:
        direction = "Стабільність"

    return {
        "pair": pair,
        "current_rate": current_rate,
        "predicted_rate": predicted_rate,
        "predicted_change": predicted_change,
        "direction": direction,
        "current_date": dates[-1],
        "forecast_date": dates[-1] + timedelta(
            days=FORECAST_DAYS
        ),
        "metrics": metrics
    }