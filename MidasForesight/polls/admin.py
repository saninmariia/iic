from django.contrib import admin

from .models import (
    Question,
    Choice,
    SurveySession,
    Response
)


class ChoiceInline(admin.TabularInline):
    model = Choice
    extra = 3


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):

    list_display = ("question_text", "pub_date")
    search_fields = ("question_text",)
    list_filter = ("pub_date",)
    inlines = [ChoiceInline]


@admin.register(Choice)
class ChoiceAdmin(admin.ModelAdmin):

    list_display = ("choice_text", "question", "votes")
    search_fields = ("choice_text",)


class ResponseInline(admin.TabularInline):
    model = Response
    extra = 0


@admin.register(SurveySession)
class SurveySessionAdmin(admin.ModelAdmin):

    list_display = (
        "id",
        "survey_type",
        "start_date",
        "end_date",
        "created_at"
    )

    list_filter = ("survey_type", "created_at")
    inlines = [ResponseInline]


@admin.register(Response)
class ResponseAdmin(admin.ModelAdmin):

    list_display = ("pair", "direction", "session")
    list_filter = ("pair", "direction")