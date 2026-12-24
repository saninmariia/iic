from datetime import date

from django.test import TestCase
from django.urls import reverse

from .models import ExchangeRate


class MarketTests(TestCase):

    def setUp(self):

        ExchangeRate.objects.create(
            pair="EUR/USD",
            date=date(2026, 12, 23),
            rate="1.00000000"
        )

        ExchangeRate.objects.create(
            pair="EUR/USD",
            date=date(2026, 12, 24),
            rate="1.01000000"
        )

    def test_market_dashboard(self):

        response = self.client.get(
            reverse("market:dashboard")
        )

        self.assertEqual(response.status_code, 200)

    def test_exchange_rate_count(self):

        self.assertEqual(
            ExchangeRate.objects.count(),
            2
        )

    def test_currency_change(self):

        response = self.client.get(
            reverse("market:dashboard"),
            {"pair": "EUR/USD", "period": "30"}
        )

        self.assertAlmostEqual(
            response.context["change"],
            1.0,
            places=5
        )

    def test_invalid_currency_pair(self):

        response = self.client.get(
            reverse("market:dashboard"),
            {"pair": "INVALID"}
        )

        self.assertEqual(
            response.context["selected_pair"],
            "EUR/USD"
        )