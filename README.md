# MidasForesight

AI-Powered Currency Forecasting & Crowd Intelligence

**Where human intuition meets artificial intelligence.**

MidasForesight — експериментальна інтелектуальна
інформаційно-аналітична система прогнозування валютних
курсів та аналізу колективних економічних уявлень.

## Author

Sanin Mariia

Kyiv Polytechnic Institute

2026

## Features

- Currency exchange rate analytics.
- National Bank of Ukraine API integration.
- Historical exchange rate visualization.
- Django-based polling system.
- Personal currency perception surveys.
- Expectation vs Reality analysis.
- Currency Sentiment Index.
- LSTM-based currency forecasting.
- AI vs Baseline performance evaluation.
- Automated functional testing.

## Supported currency pairs

- EUR/USD
- CNY/USD
- GBP/USD
- UAH/USD
- JPY/USD
- CHF/USD

## Technologies

- Python 3.14
- Django 5.2
- SQLite
- TensorFlow 2.22.1
- Keras
- NumPy
- Pandas
- Matplotlib
- Chart.js
- HTML / CSS / JavaScript

## Dataset

Source: National Bank of Ukraine (NBU).

https://bank.gov.ua/

Historical period:

January 1, 2023 — December 24, 2026.

- 6 currency pairs
- 1,454 daily records per currency pair
- 8,724 total exchange rate records

The original exchange rates are normalized to USD.

## Machine Learning

Six independent LSTM models were trained.

Model architecture:

- Input: 60 daily observations
- LSTM: 64 units
- Dropout: 0.2
- LSTM: 32 units
- Dense: 16 units
- Output: 1 unit

Forecast horizon: 7 days.

Chronological dataset split:

- Training: 70%
- Validation: 15%
- Testing: 15%

Boundary samples are excluded to prevent future
target information from crossing dataset splits.

The models are evaluated using MAE, RMSE,
direction accuracy and a zero-change baseline.

## Installation

Open a terminal in the project directory.

### 1. Create a virtual environment

```powershell
python -m venv .venv
```

### 2. Activate the environment

```powershell
.\.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Initialize a new database

```powershell
python manage.py migrate
```

### 5. Load exchange rate data and initial polls

```powershell
python manage.py loaddata data/exchange_rates.json
python manage.py loaddata data/polls_seed.json
```

Use these fixtures for initial setup of a fresh database.

### 6. Create an administrator

```powershell
python manage.py createsuperuser
```

### 7. Start the development server

```powershell
python manage.py runserver
```

Open:

http://127.0.0.1:8000/

## Application Modules

| Module | URL |
|---|---|
| Home | / |
| Currency Market | /market/ |
| AI Forecast | /forecast/ |
| Polls | /polls/ |
| Midas Pulse | /polls/survey/ |
| Administration | /admin/ |

## Testing

```powershell
python manage.py test polls market
```

11 automated tests passed successfully.

## Retraining a model

```powershell
python manage.py shell
```

```python
from forecast.training import train_model

train_model("EUR/USD")
```

## Project Status

Educational MVP.

The application demonstrates:

- Web application development.
- Database integration.
- External API integration.
- Machine learning.
- Currency data visualization.
- Collective sentiment analysis.

## Limitations

Currency prediction is an experimental task.

The trained neural networks do not consistently
outperform the baseline model.

Survey statistics represent submitted responses,
not verified unique respondents.

Midas Pulse evaluates perceptions of historical
currency changes.

Chart.js requires internet access because it is
loaded through a CDN.

This project is intended for local educational
use and is not configured for production deployment.

It must not be used as a financial advisory service.
