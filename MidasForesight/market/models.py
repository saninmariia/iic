from django.db import models


class ExchangeRate(models.Model):

    pair = models.CharField(max_length=7)
    date = models.DateField()

    rate = models.DecimalField(
        max_digits=18,
        decimal_places=8
    )

    class Meta:
        ordering = ["date", "pair"]

        constraints = [
            models.UniqueConstraint(
                fields=["pair", "date"],
                name="unique_currency_pair_date"
            )
        ]

    def __str__(self):
        return f"{self.pair} | {self.date} | {self.rate}"