from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.db import transaction

from quiz.models import Attempt, Question, Quiz


SAMPLE_QUIZZES = [
    {
        "title": "Python asoslari",
        "description": (
            "Python dasturlash tilining asosiy tushunchalari: ro'yxatlar, izohlar, "
            "satrlar va turlar bo'yicha qisqa test."
        ),
        "questions": [
            {
                "text": "Python'da ro'yxat (list) qanday qavslar bilan yoziladi?",
                "options": ["[]", "{}", "()", "<>"],
                "correct": 1,
            },
            {
                "text": "Python'da izoh (comment) yozish uchun qaysi belgi ishlatiladi?",
                "options": ["//", "#", "<!-- -->", "/* */"],
                "correct": 2,
            },
            {
                "text": "len('Salom') ifodasining natijasi nechiga teng?",
                "options": ["4", "5", "6", "Xatolik beradi"],
                "correct": 2,
            },
            {
                "text": "Python'da shart operatori qaysi kalit so'z bilan boshlanadi?",
                "options": ["for", "if", "while", "def"],
                "correct": 2,
            },
            {
                "text": "Quyidagi turlardan qaysi biri o'zgarmas (immutable)?",
                "options": ["list", "dict", "tuple", "set"],
                "correct": 3,
            },
        ],
    },
    {
        "title": "Web va Django asoslari",
        "description": (
            "Django freymvorki, HTML, CSS va HTTP protokoli haqidagi boshlang'ich "
            "bilimlarni sinab ko'ring."
        ),
        "questions": [
            {
                "text": "Django'da URL manzillar qaysi faylda aniqlanadi?",
                "options": ["models.py", "views.py", "urls.py", "admin.py"],
                "correct": 3,
            },
            {
                "text": "HTML'da sarlavhalar uchun qaysi teglar ishlatiladi?",
                "options": ["<p>", "<h1>...<h6>", "<div>", "<a>"],
                "correct": 2,
            },
            {
                "text": "CSS nimani ifodalaydi?",
                "options": [
                    "Sahifa tuzilishi",
                    "Sahifa uslubi va dizayni",
                    "Ma'lumotlar bazasi",
                    "Server mantiqi",
                ],
                "correct": 2,
            },
            {
                "text": "Django'da ma'lumotlar bazasi jadvali odatda qaysi faylda tavsiflanadi?",
                "options": ["views.py", "models.py", "urls.py", "settings.py"],
                "correct": 2,
            },
            {
                "text": "HTTP protokolida sahifa muvaffaqiyatli yuklanganini qaysi kod bildiradi?",
                "options": ["404", "500", "200", "301"],
                "correct": 3,
            },
        ],
    },
    {
        "title": "Umumiy bilimlar",
        "description": (
            "Geografiya, astronomiya va kundalik hayotga oid qiziqarli savollardan "
            "iborat umumiy bilimlar testi."
        ),
        "questions": [
            {
                "text": "O'zbekistonning poytaxti qaysi shahar?",
                "options": ["Samarqand", "Buxoro", "Toshkent", "Namangan"],
                "correct": 3,
            },
            {
                "text": "Eng katta okean qaysi?",
                "options": ["Atlantika okeani", "Hind okeani", "Tinch okeani", "Shimoliy Muz okeani"],
                "correct": 3,
            },
            {
                "text": "Quyosh sistemasining markazida nima joylashgan?",
                "options": ["Yer", "Oy", "Quyosh", "Mars"],
                "correct": 3,
            },
            {
                "text": "Bir yilda necha oy bor?",
                "options": ["10", "11", "12", "13"],
                "correct": 3,
            },
        ],
    },
]


class Command(BaseCommand):
    help = "Demo foydalanuvchi, admin va namuna testlarni yaratadi."

    @transaction.atomic
    def handle(self, *args, **options):
        demo, created = User.objects.get_or_create(
            username="demo",
            defaults={"email": "demo@example.com"},
        )
        if created:
            demo.set_password("demo12345")
            demo.save()

        admin, created = User.objects.get_or_create(
            username="admin",
            defaults={
                "email": "admin@example.com",
                "is_staff": True,
                "is_superuser": True,
            },
        )
        if created:
            admin.set_password("admin12345")
            admin.save()

        created_quizzes = 0
        for item in SAMPLE_QUIZZES:
            quiz, quiz_created = Quiz.objects.get_or_create(
                title=item["title"],
                author=demo,
                defaults={"description": item["description"]},
            )
            if not quiz_created:
                continue

            created_quizzes += 1
            for question_data in item["questions"]:
                options = question_data["options"]
                Question.objects.create(
                    quiz=quiz,
                    text=question_data["text"],
                    option1=options[0],
                    option2=options[1],
                    option3=options[2],
                    option4=options[3],
                    correct_option=question_data["correct"],
                )

        python_quiz = Quiz.objects.filter(
            title="Python asoslari", author=demo
        ).first()
        if python_quiz and not Attempt.objects.filter(
            quiz=python_quiz, user=demo
        ).exists():
            questions = list(python_quiz.questions.all())
            answers = {}
            score = 0
            for index, question in enumerate(questions):
                chosen = question.correct_option
                if index == len(questions) - 1:
                    chosen = (chosen % 4) + 1
                answers[str(question.id)] = chosen
                if chosen == question.correct_option:
                    score += 1
            Attempt.objects.create(
                quiz=python_quiz,
                user=demo,
                score=score,
                total=len(questions),
                answers=answers,
            )

        self.stdout.write(self.style.SUCCESS("Demo ma'lumotlar tayyor!"))
        self.stdout.write(f"  Yangi testlar: {created_quizzes}")
        self.stdout.write("  Demo hisob:  demo / demo12345")
        self.stdout.write("  Admin hisob: admin / admin12345")
