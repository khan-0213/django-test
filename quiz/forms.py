from django import forms
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.contrib.auth.models import User
from django.forms import BaseInlineFormSet, inlineformset_factory

from .models import Question, Quiz


class RegisterForm(UserCreationForm):
    email = forms.EmailField(
        label="Email",
        required=False,
        widget=forms.EmailInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "email@example.com",
                "autocomplete": "email",
            }
        ),
    )

    class Meta:
        model = User
        fields = ("username", "email")
        labels = {
            "username": "Foydalanuvchi nomi",
        }
        widgets = {
            "username": forms.TextInput(
                attrs={
                    "class": "form-control form-control-lg",
                    "placeholder": "Masalan: ali_1990",
                    "autocomplete": "username",
                    "autofocus": True,
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["username"].help_text = (
            "Harflar, raqamlar va @/./+/-/_ belgilaridan foydalaning."
        )
        self.fields["password1"].label = "Parol"
        self.fields["password2"].label = "Parolni tasdiqlash"
        self.fields["password1"].widget.attrs.update(
            {
                "class": "form-control form-control-lg",
                "placeholder": "Kamida 8 ta belgi",
                "autocomplete": "new-password",
            }
        )
        self.fields["password2"].widget.attrs.update(
            {
                "class": "form-control form-control-lg",
                "placeholder": "Parolni qayta kiriting",
                "autocomplete": "new-password",
            }
        )
        self.fields["password1"].help_text = (
            "Parol kamida 8 ta belgidan iborat bo'lsin va juda oddiy bo'lmasin."
        )
        self.fields["password2"].help_text = "Tekshirish uchun parolni qayta kiriting."


class LoginForm(AuthenticationForm):
    username = forms.CharField(
        label="Foydalanuvchi nomi",
        widget=forms.TextInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "Foydalanuvchi nomingiz",
                "autocomplete": "username",
                "autofocus": True,
            }
        ),
    )
    password = forms.CharField(
        label="Parol",
        widget=forms.PasswordInput(
            attrs={
                "class": "form-control form-control-lg",
                "placeholder": "Parolingiz",
                "autocomplete": "current-password",
            }
        ),
    )

    error_messages = {
        "invalid_login": (
            "Foydalanuvchi nomi yoki parol noto'g'ri kiritildi. "
            "Iltimos, qayta urinib ko'ring."
        ),
        "inactive": "Bu hisob faol emas.",
    }


class QuizForm(forms.ModelForm):
    class Meta:
        model = Quiz
        fields = ("title", "description")
        widgets = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control form-control-lg",
                    "placeholder": "Masalan: Python asoslari",
                }
            ),
            "description": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 3,
                    "placeholder": "Test haqida qisqacha ma'lumot yozing...",
                }
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["title"].label = "Test nomi"
        self.fields["description"].label = "Tavsif (ixtiyoriy)"


class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = (
            "text",
            "option1",
            "option2",
            "option3",
            "option4",
            "correct_option",
        )
        widgets = {
            "text": forms.Textarea(
                attrs={
                    "class": "form-control",
                    "rows": 2,
                    "placeholder": "Savol matnini yozing...",
                }
            ),
            "option1": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "A javob"}
            ),
            "option2": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "B javob"}
            ),
            "option3": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "C javob"}
            ),
            "option4": forms.TextInput(
                attrs={"class": "form-control", "placeholder": "D javob"}
            ),
            "correct_option": forms.RadioSelect(
                attrs={"class": "form-check-input"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if not self.instance.pk:
            self.fields["correct_option"].initial = None
        self.fields["text"].label = "Savol matni"
        self.fields["option1"].label = "A varianti"
        self.fields["option2"].label = "B varianti"
        self.fields["option3"].label = "C varianti"
        self.fields["option4"].label = "D varianti"
        self.fields["correct_option"].label = "To'g'ri javob"
        self.fields["text"].error_messages["required"] = "Savol matnini kiriting."
        for field_name in ("option1", "option2", "option3", "option4"):
            self.fields[field_name].error_messages["required"] = (
                "Bu variantni to'ldiring."
            )


class BaseQuestionFormSet(BaseInlineFormSet):
    def clean(self):
        super().clean()
        if any(self.errors):
            return

        active_forms = 0
        for form in self.forms:
            if self.can_delete and self._should_delete_form(form):
                continue
            if form.instance.pk or form.has_changed():
                active_forms += 1

        if active_forms < 1:
            raise forms.ValidationError(
                "Testda kamida bitta savol bo'lishi kerak."
            )


QuestionFormSet = inlineformset_factory(
    Quiz,
    Question,
    form=QuestionForm,
    formset=BaseQuestionFormSet,
    extra=2,
    can_delete=True,
)

QuestionFormSetEdit = inlineformset_factory(
    Quiz,
    Question,
    form=QuestionForm,
    formset=BaseQuestionFormSet,
    extra=1,
    can_delete=True,
)
