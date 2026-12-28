from django.contrib import messages
from django.contrib.auth import get_user_model, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.http import require_http_methods, require_POST

from .forms import (
    LoginForm,
    QuestionFormSet,
    QuestionFormSetEdit,
    QuizForm,
    RegisterForm,
)
from .models import Attempt, Question, Quiz


class UserLoginView(LoginView):
    template_name = "quiz/login.html"
    authentication_form = LoginForm
    redirect_authenticated_user = True

    def form_valid(self, form):
        messages.success(
            self.request,
            f"Xush kelibsiz, {form.get_user().username}!",
        )
        return super().form_valid(form)


def register_view(request):
    if request.user.is_authenticated:
        return redirect("home")

    if request.method == "POST":
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(
                request,
                "Ro'yxatdan muvaffaqiyatli o'tdingiz. Endi test yaratishingiz mumkin!",
            )
            return redirect("home")
    else:
        form = RegisterForm()

    return render(request, "quiz/register.html", {"form": form})


@require_POST
def logout_view(request):
    logout(request)
    messages.info(request, "Siz tizimdan muvaffaqiyatli chiqdingiz.")
    return redirect("home")


def home(request):
    quizzes = (
        Quiz.objects.select_related("author")
        .annotate(
            question_total=Count("questions", distinct=True),
            attempt_total=Count("attempts", distinct=True),
        )
        .order_by("-created_at")
    )

    query = request.GET.get("q", "").strip()
    if query:
        quizzes = quizzes.filter(
            Q(title__icontains=query)
            | Q(description__icontains=query)
            | Q(author__username__icontains=query)
        )

    paginator = Paginator(quizzes, 6)
    page_obj = paginator.get_page(request.GET.get("page"))

    stats = {
        "quizzes": Quiz.objects.count(),
        "questions": Question.objects.count(),
        "attempts": Attempt.objects.count(),
        "users": get_user_model().objects.count(),
    }

    context = {
        "page_obj": page_obj,
        "quizzes": page_obj.object_list,
        "query": query,
        "stats": stats,
    }
    return render(request, "quiz/home.html", context)


def quiz_detail(request, pk):
    quiz = get_object_or_404(
        Quiz.objects.select_related("author").prefetch_related("questions"),
        pk=pk,
    )
    questions = list(quiz.questions.all())
    is_owner = (
        request.user.is_authenticated and quiz.author_id == request.user.id
    )

    my_attempts = []
    best_attempt = None
    if request.user.is_authenticated:
        my_attempts = list(
            Attempt.objects.filter(quiz=quiz, user=request.user).order_by(
                "-created_at"
            )
        )
        if my_attempts:
            best_attempt = max(
                my_attempts, key=lambda attempt: (attempt.percentage, attempt.created_at)
            )

    recent_attempts = []
    if is_owner:
        recent_attempts = list(
            Attempt.objects.filter(quiz=quiz)
            .select_related("user")
            .order_by("-created_at")[:5]
        )

    context = {
        "quiz": quiz,
        "questions": questions,
        "is_owner": is_owner,
        "question_count": len(questions),
        "attempt_count": Attempt.objects.filter(quiz=quiz).count(),
        "my_attempts": my_attempts[:5],
        "best_attempt": best_attempt,
        "recent_attempts": recent_attempts,
    }
    return render(request, "quiz/quiz_detail.html", context)


def _question_rows(questions, selected=None, missing_ids=None):
    selected = selected or {}
    missing_ids = missing_ids or set()
    rows = []
    for question in questions:
        raw_value = selected.get(str(question.id))
        try:
            selected_value = int(raw_value) if raw_value is not None else None
        except (TypeError, ValueError):
            selected_value = None
        rows.append(
            {
                "question": question,
                "selected": selected_value,
                "missing": question.id in missing_ids,
            }
        )
    return rows


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def quiz_create(request):
    quiz = Quiz(author=request.user)

    if request.method == "POST":
        form = QuizForm(request.POST, instance=quiz)
        formset = QuestionFormSet(
            request.POST, instance=quiz, prefix="questions"
        )
        if form.is_valid() and formset.is_valid():
            quiz = form.save(commit=False)
            quiz.author = request.user
            quiz.save()
            formset.instance = quiz
            formset.save()
            messages.success(request, "Test muvaffaqiyatli yaratildi!")
            return redirect(quiz.get_absolute_url())
    else:
        form = QuizForm(instance=quiz)
        formset = QuestionFormSet(instance=quiz, prefix="questions")

    context = {
        "form": form,
        "formset": formset,
        "quiz": None,
        "is_edit": False,
    }
    return render(request, "quiz/quiz_form.html", context)


def _get_owned_quiz(request, pk):
    quiz = get_object_or_404(
        Quiz.objects.select_related("author").prefetch_related("questions"),
        pk=pk,
    )
    if quiz.author_id != request.user.id:
        raise PermissionDenied(
            "Bu testni faqat uning muallifi tahrirlashi yoki o'chirishi mumkin."
        )
    return quiz


@login_required
@require_http_methods(["GET", "POST"])
@transaction.atomic
def quiz_edit(request, pk):
    quiz = _get_owned_quiz(request, pk)

    if request.method == "POST":
        form = QuizForm(request.POST, instance=quiz)
        formset = QuestionFormSetEdit(
            request.POST, instance=quiz, prefix="questions"
        )
        if form.is_valid() and formset.is_valid():
            form.save()
            formset.save()
            messages.success(request, "Test muvaffaqiyatli yangilandi!")
            return redirect(quiz.get_absolute_url())
    else:
        form = QuizForm(instance=quiz)
        formset = QuestionFormSetEdit(instance=quiz, prefix="questions")

    context = {
        "form": form,
        "formset": formset,
        "quiz": quiz,
        "is_edit": True,
    }
    return render(request, "quiz/quiz_form.html", context)


@login_required
@require_http_methods(["GET", "POST"])
def quiz_delete(request, pk):
    quiz = _get_owned_quiz(request, pk)

    if request.method == "POST":
        title = quiz.title
        quiz.delete()
        messages.success(request, f"«{title}» testi o'chirildi.")
        return redirect("my_quizzes")

    return render(request, "quiz/quiz_confirm_delete.html", {"quiz": quiz})


@login_required
@require_http_methods(["GET", "POST"])
def quiz_take(request, pk):
    quiz = get_object_or_404(
        Quiz.objects.select_related("author").prefetch_related("questions"),
        pk=pk,
    )
    questions = list(quiz.questions.all())

    if not questions:
        messages.warning(
            request,
            "Bu testda hali savollar yo'q. Avval savol qo'shing.",
        )
        return redirect(quiz.get_absolute_url())

    if request.method == "POST":
        selected = {}
        missing_ids = set()

        for question in questions:
            raw_value = request.POST.get(f"q_{question.id}")
            if raw_value in {"1", "2", "3", "4"}:
                selected[str(question.id)] = int(raw_value)
            else:
                missing_ids.add(question.id)

        if missing_ids:
            messages.error(
                request,
                "Iltimos, barcha savollarga javob belgilang.",
            )
            context = {
                "quiz": quiz,
                "rows": _question_rows(questions, selected, missing_ids),
                "question_count": len(questions),
            }
            return render(request, "quiz/take_quiz.html", context)

        score = sum(
            1
            for question in questions
            if selected.get(str(question.id)) == question.correct_option
        )
        attempt = Attempt.objects.create(
            quiz=quiz,
            user=request.user,
            score=score,
            total=len(questions),
            answers=selected,
        )
        messages.success(request, "Test yakunlandi! Natijangiz bilan tanishing.")
        return redirect(
            reverse(
                "quiz_result",
                kwargs={"quiz_id": quiz.id, "attempt_id": attempt.id},
            )
        )

    context = {
        "quiz": quiz,
        "rows": _question_rows(questions),
        "question_count": len(questions),
    }
    return render(request, "quiz/take_quiz.html", context)


@login_required
def quiz_result(request, quiz_id, attempt_id):
    attempt = get_object_or_404(
        Attempt.objects.select_related(
            "quiz", "quiz__author", "user"
        ).prefetch_related("quiz__questions"),
        pk=attempt_id,
        quiz_id=quiz_id,
    )

    if request.user != attempt.user and request.user != attempt.quiz.author:
        raise PermissionDenied(
            "Bu natijani ko'rish huquqiga ega emassiz."
        )

    answers = attempt.answers or {}
    review = []
    for question in attempt.quiz.questions.all():
        raw_value = answers.get(str(question.id))
        try:
            selected = int(raw_value) if raw_value is not None else None
        except (TypeError, ValueError):
            selected = None

        options = []
        for value, text in question.options:
            state = ""
            if value == question.correct_option:
                state = "correct"
            elif value == selected:
                state = "wrong"
            options.append(
                {
                    "value": value,
                    "text": text,
                    "state": state,
                    "selected": value == selected,
                }
            )

        review.append(
            {
                "question": question,
                "selected": selected,
                "selected_text": question.option_text(selected),
                "is_correct": selected == question.correct_option,
                "options": options,
            }
        )

    percentage = attempt.percentage
    if percentage >= 80:
        progress_class = "bg-success"
        ring_class = "ring-success"
        result_title = "Ajoyib natija!"
        result_message = "Siz testni juda yaxshi bajardingiz. Davom eting!"
    elif percentage >= 60:
        progress_class = "bg-info"
        ring_class = "ring-info"
        result_title = "Yaxshi natija!"
        result_message = "Bilimingiz yaxshi, yana bir oz mashq qilsangiz bo'ladi."
    elif percentage >= 40:
        progress_class = "bg-warning"
        ring_class = "ring-warning"
        result_title = "Yaxshi urinish!"
        result_message = "Mavzuni takrorlab, yana bir bor sinab ko'ring."
    else:
        progress_class = "bg-danger"
        ring_class = "ring-danger"
        result_title = "Yana urinib ko'ring!"
        result_message = "Xulosa chiqarib, mavzuni qayta o'rganib chiqing."

    context = {
        "attempt": attempt,
        "quiz": attempt.quiz,
        "review": review,
        "percentage": percentage,
        "progress_class": progress_class,
        "ring_class": ring_class,
        "result_title": result_title,
        "result_message": result_message,
    }
    return render(request, "quiz/result.html", context)


@login_required
def my_quizzes(request):
    quizzes = list(
        Quiz.objects.filter(author=request.user)
        .annotate(
            question_total=Count("questions", distinct=True),
            attempt_total=Count("attempts", distinct=True),
        )
        .order_by("-created_at")
    )
    stats = {
        "quiz_total": len(quizzes),
        "question_total": sum(quiz.question_total for quiz in quizzes),
        "attempt_total": sum(quiz.attempt_total for quiz in quizzes),
    }
    return render(
        request,
        "quiz/my_quizzes.html",
        {"quizzes": quizzes, "stats": stats},
    )


@login_required
def my_results(request):
    attempts = (
        Attempt.objects.filter(user=request.user)
        .select_related("quiz", "quiz__author")
        .order_by("-created_at")
    )
    paginator = Paginator(attempts, 10)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(
        request,
        "quiz/my_results.html",
        {"page_obj": page_obj, "attempts": page_obj.object_list},
    )
