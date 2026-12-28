# TestLab — Django onlayn test platformasi

Foydalanuvchilar ro'yxatdan o'tishi, tizimga kirishi/chiqishi, o'z testlarini yaratishi,
tahrirlashi va o'chirishi, boshqa testlarni yechishi hamda natijalarini ko'rishi mumkin
bo'lgan Django loyihasi. Interfeys **Bootstrap 5** yordamida zamonaviy dizaynda tayyorlangan.

## Imkoniyatlar

- Ro'yxatdan o'tish, kirish va chiqish (Django auth)
- Test yaratish: nom, tavsif va bir nechta savollarni bitta sahifada qo'shish
- Har bir savol uchun 4 ta javob varianti va bitta to'g'ri javob
- O'z testlarini tahrirlash: savollarni o'zgartirish, qo'shish va o'chirish
- Faqat o'z testini o'chirish (boshqa foydalanuvchi testiga kirish taqiqlangan)
- Testlarni yechish, barcha savollarga javob berishni tekshirish
- Natijani darhol ko'rish: ball, foiz va har bir savol bo'yicha tahlil
- "Mening testlarim" va "Natijalarim" bo'limlari
- Testlarni nomi yoki muallifi bo'yicha qidirish va sahifalash
- Bootstrap 5, Bootstrap Icons va maxsus CSS bilan moslashuvchan dizayn (mobil qurilmalarga ham)
- Django admin paneli

## Ishga tushirish

Loyiha papkasiga o'ting:

```bash
cd "Django Loyhalar/tests"
```

Virtual muhit yaratib, kerakli paketlarni o'rnating:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Ma'lumotlar bazasini tayyorlang:

```bash
python manage.py migrate
python manage.py seed_demo   # ixtiyoriy: demo hisoblar va namuna testlar
python manage.py runserver
```

Brauzerda oching: <http://127.0.0.1:8000/>

## Demo hisoblar

`python manage.py seed_demo` buyrug'i quyidagi hisoblarni yaratadi:

| Rol | Login | Parol |
| --- | --- | --- |
| Demo foydalanuvchi | `demo` | `demo12345` |
| Admin | `admin` | `admin12345` |

Demo foydalanuvchida 3 ta namuna test va bitta topshirilgan natija mavjud.
Admin panel: <http://127.0.0.1:8000/admin/>

## Testlarni ishga tushirish

```bash
python manage.py test
```

## Loyiha tuzilishi

```text
tests/
├── manage.py
├── requirements.txt
├── db.sqlite3                 # migrate va seed_demo dan keyin
├── static/quiz/
│   ├── css/style.css          # maxsus dizayn
│   └── js/quiz_form.js        # savollarni dinamik qo'shish/o'chirish
├── tests/                     # Django sozlamalari
│   ├── settings.py
│   └── urls.py
└── quiz/                      # asosiy ilova
    ├── models.py              # Quiz, Question, Attempt
    ├── forms.py               # ro'yxatdan o'tish, test va savol formalari
    ├── views.py
    ├── urls.py
    ├── admin.py
    ├── tests.py
    ├── management/commands/seed_demo.py
    ├── migrations/
    └── templates/quiz/        # Bootstrap 5 shablonlari
```

## Muhim yo'nalishlar

| Yo'nalish | Tavsif |
| --- | --- |
| `/` | Bosh sahifa va testlar ro'yxati |
| `/register/`, `/login/`, `/logout/` | Autentifikatsiya |
| `/quizzes/new/` | Yangi test yaratish |
| `/quizzes/<id>/` | Test haqida ma'lumot |
| `/quizzes/<id>/take/` | Testni yechish |
| `/quizzes/<id>/edit/`, `/delete/` | Faqat muallif uchun tahrirlash/o'chirish |
| `/my/quizzes/`, `/my/results/` | Shaxsiy testlar va natijalar |
