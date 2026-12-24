import requests
from datetime import date
from decimal import Decimal


API_URL = "https://bank.gov.ua/NBU_Exchange/exchange_site?json"

CURRENCIES = [
    "EUR",
    "CNY",
    "GBP",
    "UAH",
    "JPY",
    "CHF"
]


def fetch_rates(day=None):

    if day is None:
        day = date.today()

    params = {
        "start": day.strftime("%Y%m%d"),
        "end": day.strftime("%Y%m%d"),
        "sort": "exchangedate",
        "order": "asc"
    }

    response = requests.get(
        API_URL,
        params=params,
        timeout=30
    )

    response.raise_for_status()

    data = response.json(parse_float=Decimal)

    uah_rates = {
        item["cc"]: Decimal(str(item["rate_per_unit"]))
        for item in data
    }

    uah_rates["UAH"] = Decimal("1")

    usd_rate = uah_rates["USD"]

    result = {}

    for currency in CURRENCIES:

        result[f"{currency}/USD"] = round(
            uah_rates[currency] / usd_rate,
            8
        )

    return result
def import_history(start_date, end_date):

    from datetime import datetime, timedelta
    from collections import defaultdict
    from .models import ExchangeRate

    current_date = start_date
    total_records = 0

    while current_date <= end_date:

        batch_end = min(
            current_date + timedelta(days=89),
            end_date
        )

        params = {
            "start": current_date.strftime("%Y%m%d"),
            "end": batch_end.strftime("%Y%m%d"),
            "sort": "exchangedate",
            "order": "asc"
        }

        response = requests.get(
            API_URL,
            params=params,
            timeout=60
        )

        response.raise_for_status()

        data = response.json(parse_float=Decimal)

        daily_rates = defaultdict(dict)

        for item in data:

            day = datetime.strptime(
                item["exchangedate"],
                "%d.%m.%Y"
            ).date()

            daily_rates[day][item["cc"]] = Decimal(
                str(item["rate_per_unit"])
            )

        records = []

        for day, currencies in daily_rates.items():

            usd_rate = currencies.get("USD")

            if not usd_rate or usd_rate <= 0:
                continue

            currencies["UAH"] = Decimal("1")

            for currency in CURRENCIES:

                if currency not in currencies:
                    continue

                rate = round(
                    currencies[currency] / usd_rate,
                    8
                )

                records.append(
                    ExchangeRate(
                        pair=f"{currency}/USD",
                        date=day,
                        rate=rate
                    )
                )

        ExchangeRate.objects.bulk_create(
            records,
            update_conflicts=True,
            update_fields=["rate"],
            unique_fields=["pair", "date"]
        )

        total_records += len(records)

        print(
            f"{current_date} - {batch_end}: "
            f"{len(records)} records processed"
        )

        current_date = batch_end + timedelta(days=1)

    print(f"Total records processed: {total_records}")

    return total_records