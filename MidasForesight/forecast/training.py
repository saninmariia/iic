import json
from pathlib import Path

import numpy as np
import tensorflow as tf

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from django.conf import settings
from .dataset import build_dataset, WINDOW_SIZE


MODEL_DIR = Path(settings.BASE_DIR) / "artifacts" / "forecast"


def build_model():

    model = tf.keras.Sequential([

        tf.keras.layers.Input(
            shape=(WINDOW_SIZE, 1)
        ),

        tf.keras.layers.LSTM(
            64,
            return_sequences=True
        ),

        tf.keras.layers.Dropout(0.2),

        tf.keras.layers.LSTM(32),

        tf.keras.layers.Dense(
            16,
            activation="relu"
        ),

        tf.keras.layers.Dense(1)

    ])

    model.compile(
        optimizer=tf.keras.optimizers.Adam(
            learning_rate=0.001
        ),
        loss="mse",
        metrics=["mae"]
    )

    return model


def get_direction(values):

    return np.where(
        values > 0.1,
        1,
        np.where(values < -0.1, -1, 0)
    )


def train_model(pair, epochs=30):

    tf.keras.utils.set_random_seed(42)

    print(f"\nTraining model for {pair}")

    data = build_dataset(pair)

    model = build_model()
    model.summary()

    early_stopping = tf.keras.callbacks.EarlyStopping(
        monitor="val_loss",
        patience=5,
        restore_best_weights=True
    )

    history = model.fit(
        data["X_train"],
        data["y_train"],
        validation_data=(
            data["X_val"],
            data["y_val"]
        ),
        epochs=epochs,
        batch_size=32,
        shuffle=False,
        callbacks=[early_stopping],
        verbose=1
    )

    predicted = model.predict(
        data["X_test"],
        verbose=0
    ).flatten()

    actual = data["y_test"].flatten()

    mae = float(
        np.mean(np.abs(actual - predicted))
    )

    rmse = float(
        np.sqrt(np.mean((actual - predicted) ** 2))
    )

    direction_accuracy = float(
        np.mean(
            get_direction(actual)
            == get_direction(predicted)
        ) * 100
    )

    baseline_mae = float(
        np.mean(np.abs(actual))
    )

    baseline_accuracy = float(
        np.mean(get_direction(actual) == 0) * 100
    )

    metrics = {
        "pair": pair,
        "mae": mae,
        "rmse": rmse,
        "direction_accuracy": direction_accuracy,
        "baseline_mae": baseline_mae,
        "baseline_accuracy": baseline_accuracy,
        "epochs": len(history.history["loss"]),
        "mean": data["mean"],
        "std": data["std"],
        "dataset_end": data["latest_date"].isoformat()
    }

    MODEL_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    filename = pair.replace("/", "_")

    model.save(
        MODEL_DIR / f"{filename}.keras"
    )

    with open(
        MODEL_DIR / f"{filename}_metrics.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(metrics, file, indent=4)

    save_charts(
        pair,
        history,
        actual,
        predicted
    )

    print("\n========== TEST RESULTS ==========")
    print(f"Currency pair: {pair}")
    print(f"MAE: {mae:.4f}")
    print(f"RMSE: {rmse:.4f}")
    print(f"Direction accuracy: {direction_accuracy:.2f}%")
    print(f"Baseline MAE: {baseline_mae:.4f}")
    print(f"Baseline accuracy: {baseline_accuracy:.2f}%")
    print("Model saved successfully")

    return metrics


def save_charts(pair, history, actual, predicted):

    filename = pair.replace("/", "_")

    plt.figure(figsize=(10, 5))

    plt.plot(
        history.history["loss"],
        label="Training loss"
    )

    plt.plot(
        history.history["val_loss"],
        label="Validation loss"
    )

    plt.title(f"{pair} — LSTM Training")
    plt.xlabel("Epoch")
    plt.ylabel("Loss (MSE)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        MODEL_DIR / f"{filename}_training.png",
        dpi=150
    )

    plt.close()

    plt.figure(figsize=(12, 5))

    plt.plot(
        actual,
        label="Actual change"
    )

    plt.plot(
        predicted,
        label="Predicted change"
    )

    plt.axhline(
        0,
        color="gray",
        linestyle="--"
    )

    plt.title(f"{pair} — Actual vs Predicted")
    plt.xlabel("Test sample")
    plt.ylabel("7-day change (%)")
    plt.legend()
    plt.grid(alpha=0.3)
    plt.tight_layout()

    plt.savefig(
        MODEL_DIR / f"{filename}_prediction.png",
        dpi=150
    )

    plt.close()