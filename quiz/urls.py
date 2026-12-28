from django.urls import path

from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("register/", views.register_view, name="register"),
    path("login/", views.UserLoginView.as_view(), name="login"),
    path("logout/", views.logout_view, name="logout"),
    path("quizzes/new/", views.quiz_create, name="quiz_create"),
    path("quizzes/<int:pk>/", views.quiz_detail, name="quiz_detail"),
    path("quizzes/<int:pk>/edit/", views.quiz_edit, name="quiz_edit"),
    path("quizzes/<int:pk>/delete/", views.quiz_delete, name="quiz_delete"),
    path("quizzes/<int:pk>/take/", views.quiz_take, name="quiz_take"),
    path(
        "quizzes/<int:quiz_id>/result/<int:attempt_id>/",
        views.quiz_result,
        name="quiz_result",
    ),
    path("my/quizzes/", views.my_quizzes, name="my_quizzes"),
    path("my/results/", views.my_results, name="my_results"),
]
