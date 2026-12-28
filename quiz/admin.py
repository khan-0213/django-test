from django.contrib import admin

from .models import Attempt, Question, Quiz


class QuestionInline(admin.TabularInline):
    model = Question
    extra = 0


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    list_display = ("title", "author", "question_count", "created_at")
    list_filter = ("created_at", "author")
    search_fields = ("title", "description", "author__username")
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ("text", "quiz", "correct_option")
    list_filter = ("quiz",)
    search_fields = ("text",)


@admin.register(Attempt)
class AttemptAdmin(admin.ModelAdmin):
    list_display = ("user", "quiz", "score", "total", "created_at")
    list_filter = ("created_at", "quiz")
    search_fields = ("user__username", "quiz__title")
    readonly_fields = ("created_at",)
