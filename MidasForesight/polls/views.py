from .analytics import calculate_sentiment
from django.shortcuts import render, get_object_or_404, redirect
from django.db.models import F
from django.views.decorators.http import require_POST
from .models import Question, Choice


def index(request):
    questions = Question.objects.order_by("-pub_date")

    return render(request, "polls/index.html", {
        "questions": questions
    })


def detail(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    return render(request, "polls/detail.html", {
        "question": question
    })


@require_POST
def vote(request, question_id):
    question = get_object_or_404(Question, pk=question_id)

    try:
        selected_choice = question.choice_set.get(
            pk=request.POST.get("choice")
        )
    except (Choice.DoesNotExist, ValueError, TypeError):
        return render(request, "polls/detail.html", {
            "question": question,
            "error_message": "Оберіть варіант відповіді."
        })

    selected_choice.votes = F("votes") + 1
    selected_choice.save(update_fields=["votes"])

    return redirect("polls:results", question_id=question.id)


def results(request, question_id):
    question = get_object_or_404(Question, pk=question_id)
    choices = list(question.choice_set.all())
    total_votes = sum(choice.votes for choice in choices)

    for choice in choices:
        choice.percentage = round(
            choice.votes / total_votes * 100, 1
        ) if total_votes > 0 else 0

    return render(request, "polls/results.html", {
        "question": question,
        "choices": choices,
        "total_votes": total_votes
    })
from datetime import date, timedelta
from decimal import Decimal
from django.db import transaction
from django.db.models import Count
from django.http import HttpResponse
from .models import SurveySession, Response
from market.models import ExchangeRate


CURRENCY_PAIRS = [
    "EUR/USD",
    "CNY/USD",
    "GBP/USD",
    "UAH/USD",
    "JPY/USD",
    "CHF/USD"
]


def survey(request):

    if request.method == "GET":

        latest = (
            ExchangeRate.objects
            .filter(pair__in=CURRENCY_PAIRS)
            .values("date")
            .annotate(total=Count("pair", distinct=True))
            .filter(total=6)
            .order_by("-date")
            .first()
        )

        if not latest:
            return HttpResponse(
                "Валютні дані недоступні.",
                status=503
            )

        end_date = latest["date"]
        start_date = end_date - timedelta(days=7)

        request.session["survey_start"] = start_date.isoformat()
        request.session["survey_end"] = end_date.isoformat()

    else:

        if "survey_start" not in request.session:
            return redirect("polls:survey")

        start_date = date.fromisoformat(
            request.session["survey_start"]
        )

        end_date = date.fromisoformat(
            request.session["survey_end"]
        )

        answers = {
            pair: request.POST.get(pair)
            for pair in CURRENCY_PAIRS
        }

        valid_directions = [
            "up", "flat", "down", "unknown"
        ]

        if all(
            answer in valid_directions
            for answer in answers.values()
        ):

            with transaction.atomic():

                session = SurveySession.objects.create(
                    survey_type="perception",
                    start_date=start_date,
                    end_date=end_date
                )

                Response.objects.bulk_create([
                    Response(
                        session=session,
                        pair=pair,
                        direction=direction
                    )
                    for pair, direction in answers.items()
                ])

            return redirect(
                "polls:survey_results",
                session_id=session.id
            )

    return render(request, "polls/survey.html", {
        "pairs": CURRENCY_PAIRS,
        "start_date": start_date,
        "end_date": end_date,
        "error": request.method == "POST"
    })


def survey_results(request, session_id):

    session = get_object_or_404(
        SurveySession,
        pk=session_id
    )

    rows = []
    correct = 0
    evaluated = 0

    for answer in session.responses.all():

        start = ExchangeRate.objects.filter(
            pair=answer.pair,
            date=session.start_date
        ).first()

        end = ExchangeRate.objects.filter(
            pair=answer.pair,
            date=session.end_date
        ).first()

        actual = None
        change = None
        is_correct = None

        if start and end and start.rate > 0:

            change = (
                (end.rate - start.rate)
                / start.rate * 100
            )

            if change > Decimal("0.1"):
                actual = "up"

            elif change < Decimal("-0.1"):
                actual = "down"

            else:
                actual = "flat"

            if answer.direction != "unknown":

                evaluated += 1
                is_correct = answer.direction == actual

                if is_correct:
                    correct += 1

        rows.append({
            "pair": answer.pair,
            "user_direction": answer.direction,
            "actual": actual,
            "change": change,
            "correct": is_correct
        })

    accuracy = (
        correct / evaluated * 100
        if evaluated > 0
        else None
    )

    return render(request, "polls/survey_results.html", {
        "survey_session": session,
        "rows": rows,
        "correct": correct,
        "evaluated": evaluated,
        "accuracy": accuracy,
        "sentiment_data": calculate_sentiment(session)
    })