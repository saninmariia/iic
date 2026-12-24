import uuid

from django.db import models
from django.utils import timezone


class Question(models.Model):

    question_text = models.CharField(max_length=300)
    pub_date = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.question_text


class Choice(models.Model):

    question = models.ForeignKey(
        Question,
        on_delete=models.CASCADE
    )

    choice_text = models.CharField(max_length=200)
    votes = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.choice_text


class SurveySession(models.Model):

    SURVEY_TYPES = [
        ("perception", "Perception Survey"),
        ("prediction", "Prediction Survey"),
    ]

    id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    survey_type = models.CharField(
        max_length=15,
        choices=SURVEY_TYPES
    )

    created_at = models.DateTimeField(auto_now_add=True)

    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.survey_type} | {self.created_at}"


class Response(models.Model):

    DIRECTIONS = [
        ("up", "Зростання"),
        ("flat", "Стабільність"),
        ("down", "Падіння"),
        ("unknown", "Не знаю"),
    ]

    session = models.ForeignKey(
        SurveySession,
        on_delete=models.CASCADE,
        related_name="responses"
    )

    pair = models.CharField(max_length=7)

    direction = models.CharField(
        max_length=10,
        choices=DIRECTIONS
    )

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["session", "pair"],
                name="unique_session_currency_pair"
            )
        ]

    def __str__(self):
        return f"{self.pair}: {self.direction}"