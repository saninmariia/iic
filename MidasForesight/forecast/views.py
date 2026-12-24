from django.shortcuts import render
from .services import generate_forecast, PAIRS


def dashboard(request):

    pair = request.GET.get("pair", "EUR/USD")

    if pair not in PAIRS:
        pair = "EUR/USD"

    result = None
    error = None

    try:
        result = generate_forecast(pair)

    except (OSError, ValueError, KeyError) as exc:
        error = str(exc)

    return render(
        request,
        "forecast/dashboard.html",
        {
            "pairs": PAIRS,
            "selected_pair": pair,
            "result": result,
            "error": error
        }
    )