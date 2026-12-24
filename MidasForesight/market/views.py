from django.shortcuts import render
from .models import ExchangeRate


PAIRS = [
    "EUR/USD",
    "CNY/USD",
    "GBP/USD",
    "UAH/USD",
    "JPY/USD",
    "CHF/USD"
]


def dashboard(request):

    pair = request.GET.get("pair", "EUR/USD")
    period = request.GET.get("period", "90")

    if pair not in PAIRS:
        pair = "EUR/USD"

    if period not in ["30", "90", "365", "all"]:
        period = "90"

    queryset = ExchangeRate.objects.filter(
        pair=pair
    ).order_by("-date")

    if period != "all":
        queryset = queryset[:int(period)]

    records = list(queryset)[::-1]

    dates = [
        record.date.isoformat()
        for record in records
    ]

    rates = [
        float(record.rate)
        for record in records
    ]

    latest_rate = rates[-1] if rates else 0

    change = (
        (rates[-1] - rates[0]) / rates[0] * 100
        if len(rates) > 1 and rates[0] != 0
        else 0
    )

    return render(request, "market/dashboard.html", {
        "pairs": PAIRS,
        "selected_pair": pair,
        "period": period,
        "dates": dates,
        "rates": rates,
        "latest_rate": latest_rate,
        "change": change,
        "record_count": len(records)
    })