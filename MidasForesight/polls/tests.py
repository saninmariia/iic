from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import (
    Question,
    Choice,
    SurveySession,
    Response
)

from market.models import ExchangeRate


class PollsTests(TestCase):

    def setUp(self):

        self.question = Question.objects.create(
            question_text="Test question"
        )

        self.choice = Choice.objects.create(
            question=self.question,
            choice_text="EUR"
        )

    def test_index_page(self):

        response = self.client.get(
            reverse("polls:index")
        )

        self.assertEqual(response.status_code, 200)

        self.assertContains(
            response,
            "Test question"
        )

    def test_question_page(self):

        response = self.client.get(
            reverse(
                "polls:detail",
                args=[self.question.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_vote(self):

        response = self.client.post(
            reverse(
                "polls:vote",
                args=[self.question.id]
            ),
            {"choice": self.choice.id}
        )

        self.choice.refresh_from_db()

        self.assertEqual(self.choice.votes, 1)

        self.assertEqual(response.status_code, 302)

    def test_results_page(self):

        response = self.client.get(
            reverse(
                "polls:results",
                args=[self.question.id]
            )
        )

        self.assertEqual(response.status_code, 200)

    def test_vote_without_choice(self):

        self.client.post(
            reverse(
                "polls:vote",
                args=[self.question.id]
            ),
            {}
        )

        self.choice.refresh_from_db()

        self.assertEqual(self.choice.votes, 0)


class SurveyTests(TestCase):

    def setUp(self):

        self.pairs = [
            "EUR/USD",
            "CNY/USD",
            "GBP/USD",
            "UAH/USD",
            "JPY/USD",
            "CHF/USD"
        ]

        for pair in self.pairs:

            ExchangeRate.objects.create(
                pair=pair,
                date=date(2026, 12, 17),
                rate="1.00000000"
            )

            ExchangeRate.objects.create(
                pair=pair,
                date=date(2026, 12, 24),
                rate="1.01000000"
            )

    def test_survey_page(self):

        response = self.client.get(
            reverse("polls:survey")
        )

        self.assertEqual(response.status_code, 200)

    def test_survey_submission(self):

        self.client.get(
            reverse("polls:survey")
        )

        answers = {
            pair: "up"
            for pair in self.pairs
        }

        response = self.client.post(
            reverse("polls:survey"),
            answers,
            follow=True
        )

        self.assertEqual(response.status_code, 200)

        self.assertEqual(
            SurveySession.objects.count(),
            1
        )

        self.assertEqual(
            Response.objects.count(),
            6
        )

        self.assertEqual(
            response.context["accuracy"],
            100.0
        )

        self.assertEqual(
            response.context["sentiment_data"][0]["sentiment"],
            100.0
        )