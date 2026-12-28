from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Attempt, Question, Quiz


class BaseQuizTestCase(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username="ali", password="StrongPass123!"
        )
        self.other_user = User.objects.create_user(
            username="vali", password="StrongPass123!"
        )
        self.quiz = Quiz.objects.create(
            title="Python testi",
            description="Python bo'yicha savollar",
            author=self.user,
        )
        self.question1 = Question.objects.create(
            quiz=self.quiz,
            text="2 + 2 nechiga teng?",
            option1="3",
            option2="4",
            option3="5",
            option4="6",
            correct_option=2,
        )
        self.question2 = Question.objects.create(
            quiz=self.quiz,
            text="Python fayli kengaytmasi qanday?",
            option1=".py",
            option2=".js",
            option3=".html",
            option4=".css",
            correct_option=1,
        )

    def management_data(self, total, initial=0):
        return {
            "questions-TOTAL_FORMS": str(total),
            "questions-INITIAL_FORMS": str(initial),
            "questions-MIN_NUM_FORMS": "0",
            "questions-MAX_NUM_FORMS": "1000",
        }

    def question_form_data(self, index, text="Yangi savol", correct="2"):
        return {
            f"questions-{index}-text": text,
            f"questions-{index}-option1": "A",
            f"questions-{index}-option2": "B",
            f"questions-{index}-option3": "C",
            f"questions-{index}-option4": "D",
            f"questions-{index}-correct_option": correct,
        }


class ModelTests(BaseQuizTestCase):
    def test_question_helpers(self):
        self.assertEqual(self.question1.correct_answer, "4")
        self.assertEqual(self.question1.option_text(2), "4")
        self.assertEqual(self.question1.options[0], (1, "3"))
        self.assertEqual(self.question1.option_text(9), "")

    def test_attempt_percentage_and_progress(self):
        attempt = Attempt.objects.create(
            quiz=self.quiz, user=self.user, score=1, total=2, answers={}
        )
        self.assertEqual(attempt.percentage, 50)
        self.assertEqual(attempt.progress_class, "bg-warning")
        self.assertEqual(self.quiz.question_count, 2)


class HomeAndAuthTests(BaseQuizTestCase):
    def test_home_shows_quizzes_and_bootstrap(self):
        response = self.client.get(reverse("home"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python testi")
        self.assertContains(response, "bootstrap@5.3.3")
        self.assertContains(response, "TestLab")

    def test_search_filters_quizzes(self):
        Quiz.objects.create(title="Matematika", author=self.other_user)
        response = self.client.get(reverse("home"), {"q": "Matematika"})
        self.assertContains(response, "Matematika")
        self.assertNotContains(response, "Python testi")

    def test_register_and_auto_login(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "yangi",
                "email": "yangi@example.com",
                "password1": "StrongPass123!",
                "password2": "StrongPass123!",
            },
        )
        self.assertRedirects(response, reverse("home"))
        user = User.objects.get(username="yangi")
        self.assertEqual(user.email, "yangi@example.com")
        self.assertEqual(int(self.client.session["_auth_user_id"]), user.pk)

    def test_register_password_mismatch(self):
        response = self.client.post(
            reverse("register"),
            {
                "username": "yangi",
                "password1": "StrongPass123!",
                "password2": "BoshqaParol123!",
            },
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(User.objects.filter(username="yangi").exists())

    def test_login_and_logout(self):
        response = self.client.post(
            reverse("login"),
            {"username": "ali", "password": "StrongPass123!"},
        )
        self.assertRedirects(response, reverse("home"))
        self.assertEqual(int(self.client.session["_auth_user_id"]), self.user.pk)

        self.assertEqual(self.client.get(reverse("logout")).status_code, 405)

        response = self.client.post(reverse("logout"))
        self.assertRedirects(response, reverse("home"))
        self.assertNotIn("_auth_user_id", self.client.session)

    def test_login_with_next_redirect(self):
        take_url = reverse("quiz_take", args=[self.quiz.pk])
        response = self.client.post(
            f"{reverse('login')}?next={take_url}",
            {"username": "ali", "password": "StrongPass123!", "next": take_url},
        )
        self.assertRedirects(response, take_url)


class QuizCrudTests(BaseQuizTestCase):
    def test_create_requires_login(self):
        response = self.client.get(reverse("quiz_create"))
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_create_and_edit_pages_render(self):
        self.client.force_login(self.user)
        response = self.client.get(reverse("quiz_create"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Yangi test yaratish")
        self.assertContains(response, "empty-question-template")

        response = self.client.get(reverse("quiz_edit", args=[self.quiz.pk]))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Testni tahrirlash")
        self.assertContains(response, self.question1.text)

    def test_create_ignores_blank_extra_question_form(self):
        self.client.force_login(self.user)
        data = {
            "title": "Bitta savolli test",
            "description": "",
            **self.management_data(2),
            **self.question_form_data(0, "Faqat shu savol", "2"),
        }
        response = self.client.post(reverse("quiz_create"), data)
        quiz = Quiz.objects.get(title="Bitta savolli test")
        self.assertRedirects(response, reverse("quiz_detail", args=[quiz.pk]))
        self.assertEqual(quiz.questions.count(), 1)

    def test_create_quiz_with_questions(self):
        self.client.force_login(self.user)
        data = {
            "title": "Yangi test",
            "description": "Tavsif",
            **self.management_data(2),
            **self.question_form_data(0, "Birinchi savol", "1"),
            **self.question_form_data(1, "Ikkinchi savol", "3"),
        }
        response = self.client.post(reverse("quiz_create"), data)
        quiz = Quiz.objects.get(title="Yangi test")
        self.assertRedirects(response, reverse("quiz_detail", args=[quiz.pk]))
        self.assertEqual(quiz.author, self.user)
        self.assertEqual(quiz.questions.count(), 2)
        self.assertEqual(quiz.questions.first().correct_option, 1)

    def test_create_without_questions_is_invalid(self):
        self.client.force_login(self.user)
        data = {
            "title": "Savolsiz test",
            "description": "",
            **self.management_data(1),
        }
        response = self.client.post(reverse("quiz_create"), data)
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Quiz.objects.filter(title="Savolsiz test").exists())
        self.assertContains(response, "kamida bitta savol", html=False)

    def test_edit_own_quiz_updates_and_adds_question(self):
        self.client.force_login(self.user)
        data = {
            "title": "Yangilangan test",
            "description": "Yangi tavsif",
            **self.management_data(3, initial=2),
            "questions-0-id": str(self.question1.pk),
            "questions-0-quiz": str(self.quiz.pk),
            "questions-0-text": "2 + 3 nechiga teng?",
            "questions-0-option1": "4",
            "questions-0-option2": "5",
            "questions-0-option3": "6",
            "questions-0-option4": "7",
            "questions-0-correct_option": "2",
            "questions-1-id": str(self.question2.pk),
            "questions-1-quiz": str(self.quiz.pk),
            "questions-1-text": self.question2.text,
            "questions-1-option1": ".py",
            "questions-1-option2": ".js",
            "questions-1-option3": ".html",
            "questions-1-option4": ".css",
            "questions-1-correct_option": "1",
            **self.question_form_data(2, "Uchinchi savol", "4"),
        }
        response = self.client.post(
            reverse("quiz_edit", args=[self.quiz.pk]), data
        )
        self.assertRedirects(
            response, reverse("quiz_detail", args=[self.quiz.pk])
        )
        self.quiz.refresh_from_db()
        self.question1.refresh_from_db()
        self.assertEqual(self.quiz.title, "Yangilangan test")
        self.assertEqual(self.quiz.questions.count(), 3)
        self.assertEqual(self.question1.text, "2 + 3 nechiga teng?")
        self.assertEqual(self.question1.correct_option, 2)

    def test_edit_can_delete_question_but_not_all(self):
        self.client.force_login(self.user)
        base_data = {
            "title": self.quiz.title,
            "description": self.quiz.description,
            **self.management_data(2, initial=2),
            "questions-0-id": str(self.question1.pk),
            "questions-0-quiz": str(self.quiz.pk),
            "questions-0-text": self.question1.text,
            "questions-0-option1": self.question1.option1,
            "questions-0-option2": self.question1.option2,
            "questions-0-option3": self.question1.option3,
            "questions-0-option4": self.question1.option4,
            "questions-0-correct_option": str(self.question1.correct_option),
            "questions-1-id": str(self.question2.pk),
            "questions-1-quiz": str(self.quiz.pk),
            "questions-1-text": self.question2.text,
            "questions-1-option1": self.question2.option1,
            "questions-1-option2": self.question2.option2,
            "questions-1-option3": self.question2.option3,
            "questions-1-option4": self.question2.option4,
            "questions-1-correct_option": str(self.question2.correct_option),
        }

        data = dict(base_data)
        data["questions-1-DELETE"] = "on"
        response = self.client.post(
            reverse("quiz_edit", args=[self.quiz.pk]), data
        )
        self.assertRedirects(
            response, reverse("quiz_detail", args=[self.quiz.pk])
        )
        self.assertEqual(self.quiz.questions.count(), 1)
        self.assertFalse(Question.objects.filter(pk=self.question2.pk).exists())

        data = dict(base_data)
        data["questions-0-DELETE"] = "on"
        response = self.client.post(
            reverse("quiz_edit", args=[self.quiz.pk]), data
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.quiz.questions.count(), 1)

    def test_other_user_cannot_edit_or_delete(self):
        self.client.force_login(self.other_user)
        edit_url = reverse("quiz_edit", args=[self.quiz.pk])
        delete_url = reverse("quiz_delete", args=[self.quiz.pk])
        self.assertEqual(self.client.get(edit_url).status_code, 403)
        self.assertEqual(self.client.get(delete_url).status_code, 403)
        self.assertEqual(self.client.post(delete_url).status_code, 403)
        self.assertTrue(Quiz.objects.filter(pk=self.quiz.pk).exists())

    def test_delete_own_quiz(self):
        self.client.force_login(self.user)
        delete_url = reverse("quiz_delete", args=[self.quiz.pk])
        response = self.client.get(delete_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Python testi")

        response = self.client.post(delete_url)
        self.assertRedirects(response, reverse("my_quizzes"))
        self.assertFalse(Quiz.objects.filter(pk=self.quiz.pk).exists())
        self.assertFalse(Question.objects.exists())

    def test_my_quizzes_requires_login_and_lists_only_own(self):
        Quiz.objects.create(title="Boshqa test", author=self.other_user)
        url = reverse("my_quizzes")
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)

        self.client.force_login(self.user)
        response = self.client.get(url)
        self.assertContains(response, "Python testi")
        self.assertNotContains(response, "Boshqa test")


class TakingQuizTests(BaseQuizTestCase):
    def test_take_requires_login(self):
        url = reverse("quiz_take", args=[self.quiz.pk])
        response = self.client.get(url)
        self.assertEqual(response.status_code, 302)
        self.assertIn(reverse("login"), response.url)

    def test_take_page_and_result_flow(self):
        self.client.force_login(self.user)
        take_url = reverse("quiz_take", args=[self.quiz.pk])
        response = self.client.get(take_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, self.question1.text)
        self.assertContains(response, self.question2.text)

        response = self.client.post(
            take_url,
            {
                f"q_{self.question1.pk}": str(self.question1.correct_option),
                f"q_{self.question2.pk}": "2",
            },
        )
        attempt = Attempt.objects.get(quiz=self.quiz, user=self.user)
        self.assertEqual(attempt.score, 1)
        self.assertEqual(attempt.total, 2)
        self.assertEqual(attempt.answers[str(self.question1.pk)], 2)
        result_url = reverse(
            "quiz_result", args=[self.quiz.pk, attempt.pk]
        )
        self.assertRedirects(response, result_url)

        response = self.client.get(result_url)
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "1/2")
        self.assertContains(response, "50%")
        self.assertContains(response, self.question2.text)

    def test_take_requires_all_answers(self):
        self.client.force_login(self.user)
        response = self.client.post(
            reverse("quiz_take", args=[self.quiz.pk]),
            {f"q_{self.question1.pk}": "2"},
        )
        self.assertEqual(response.status_code, 200)
        self.assertFalse(Attempt.objects.exists())
        self.assertContains(response, "barcha savollarga javob belgilang")

    def test_result_permissions(self):
        attempt = Attempt.objects.create(
            quiz=self.quiz,
            user=self.other_user,
            score=2,
            total=2,
            answers={},
        )
        result_url = reverse("quiz_result", args=[self.quiz.pk, attempt.pk])

        # Begona foydalanuvchi natijani ko'ra olmaydi.
        stranger = User.objects.create_user(
            username="begona", password="StrongPass123!"
        )
        self.client.force_login(stranger)
        self.assertEqual(self.client.get(result_url).status_code, 403)

        # Natija egasi ko'ra oladi.
        self.client.force_login(self.other_user)
        self.assertEqual(self.client.get(result_url).status_code, 200)

        # Test muallifi ham natijani ko'ra oladi.
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(result_url).status_code, 200)

    def test_my_results_requires_login(self):
        url = reverse("my_results")
        self.assertEqual(self.client.get(url).status_code, 302)
        self.client.force_login(self.user)
        response = self.client.get(url)
        self.assertEqual(response.status_code, 200)

    def test_take_empty_quiz_redirects_with_warning(self):
        empty_quiz = Quiz.objects.create(title="Bo'sh", author=self.user)
        self.client.force_login(self.user)
        response = self.client.get(
            reverse("quiz_take", args=[empty_quiz.pk]), follow=True
        )
        self.assertRedirects(response, reverse("quiz_detail", args=[empty_quiz.pk]))
        self.assertContains(response, "Bu testda hali savollar")
        self.assertContains(response, "Avval savol")
