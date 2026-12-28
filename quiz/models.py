from django.conf import settings
from django.db import models
from django.urls import reverse


class Quiz(models.Model):
    """Foydalanuvchi yaratadigan test."""

    title = models.CharField("Nomi", max_length=200)
    description = models.TextField("Tavsif", blank=True)
    author = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="quizzes",
        verbose_name="Muallif",
    )
    created_at = models.DateTimeField("Yaratilgan vaqt", auto_now_add=True)
    updated_at = models.DateTimeField("Tahrirlangan vaqt", auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Test"
        verbose_name_plural = "Testlar"

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse("quiz_detail", args=[self.pk])

    @property
    def question_count(self):
        return self.questions.count()

    @property
    def attempt_count(self):
        return self.attempts.count()


class Question(models.Model):
    """Test savoli. Har bir savol 4 ta variantdan iborat."""

    ANSWER_CHOICES = [
        (1, "A javob"),
        (2, "B javob"),
        (3, "C javob"),
        (4, "D javob"),
    ]

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="questions",
        verbose_name="Test",
    )
    text = models.TextField("Savol matni")
    option1 = models.CharField("A varianti", max_length=300)
    option2 = models.CharField("B varianti", max_length=300)
    option3 = models.CharField("C varianti", max_length=300)
    option4 = models.CharField("D varianti", max_length=300)
    correct_option = models.PositiveSmallIntegerField(
        "To'g'ri javob",
        choices=ANSWER_CHOICES,
        default=1,
    )
    created_at = models.DateTimeField("Yaratilgan vaqt", auto_now_add=True)

    class Meta:
        ordering = ["id"]
        verbose_name = "Savol"
        verbose_name_plural = "Savollar"

    def __str__(self):
        return self.text[:60]

    @property
    def options(self):
        """[(1, option1), (2, option2), ...] ko'rinishidagi variantlar."""
        return [
            (1, self.option1),
            (2, self.option2),
            (3, self.option3),
            (4, self.option4),
        ]

    @property
    def correct_answer(self):
        return self.options[self.correct_option - 1][1]

    def option_text(self, value):
        try:
            value = int(value)
        except (TypeError, ValueError):
            return ""
        if 1 <= value <= 4:
            return self.options[value - 1][1]
        return ""


class Attempt(models.Model):
    """Foydalanuvchining test topshirish natijasi."""

    quiz = models.ForeignKey(
        Quiz,
        on_delete=models.CASCADE,
        related_name="attempts",
        verbose_name="Test",
    )
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="attempts",
        verbose_name="Foydalanuvchi",
    )
    score = models.PositiveSmallIntegerField("To'g'ri javoblar", default=0)
    total = models.PositiveSmallIntegerField("Savollar soni", default=0)
    answers = models.JSONField("Javoblar", default=dict, blank=True)
    created_at = models.DateTimeField("Topshirilgan vaqt", auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Natija"
        verbose_name_plural = "Natijalar"

    def __str__(self):
        return f"{self.user.username} — {self.quiz.title} ({self.score}/{self.total})"

    @property
    def percentage(self):
        if not self.total:
            return 0
        return round((self.score / self.total) * 100)

    @property
    def progress_class(self):
        percentage = self.percentage
        if percentage >= 80:
            return "bg-success"
        if percentage >= 60:
            return "bg-info"
        if percentage >= 40:
            return "bg-warning"
        return "bg-danger"
