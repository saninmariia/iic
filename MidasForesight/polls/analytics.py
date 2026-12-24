from django.db.models import Count
from .models import Response


PAIRS = [
    "EUR/USD",
    "CNY/USD",
    "GBP/USD",
    "UAH/USD",
    "JPY/USD",
    "CHF/USD"
]


def calculate_sentiment(survey_session):

    statistics = []

    for pair in PAIRS:

        responses = Response.objects.filter(
            pair=pair,
            session__survey_type=survey_session.survey_type,
            session__start_date=survey_session.start_date,
            session__end_date=survey_session.end_date
        )

        counts = {
            item["direction"]: item["total"]
            for item in responses.values("direction")
            .annotate(total=Count("id"))
        }

        up = counts.get("up", 0)
        down = counts.get("down", 0)
        flat = counts.get("flat", 0)
        unknown = counts.get("unknown", 0)

        total = up + down + flat + unknown
        valid = up + down + flat

        sentiment = (
            (up - down) / valid * 100
            if valid > 0
            else None
        )

        statistics.append({
            "pair": pair,
            "up": up,
            "down": down,
            "flat": flat,
            "unknown": unknown,
            "total": total,
            "sentiment": sentiment,

            "up_percent": up / total * 100 if total else 0,

            "down_percent": down / total * 100 if total else 0,

            "flat_percent": flat / total * 100 if total else 0,

            "unknown_percent": unknown / total * 100 if total else 0
        })

    return statistics