from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import CustomUser

FACULTY_CHOICES = [
    ("", "Select your faculty"),
    ("Information Technology", "Information Technology"),
    ("Engineering", "Engineering"),
    ("Science", "Science"),
    ("Business Administration", "Business Administration"),
    ("Liberal Arts", "Liberal Arts"),
    ("Education", "Education"),
    ("Other", "Other"),
]


class StyledFormMixin:
    """Adds CSS classes to every widget so templates stay clean."""

    def _style(self):
        for field in self.fields.values():
            css = "input select" if isinstance(field.widget, forms.Select) else "input"
            field.widget.attrs["class"] = f"{field.widget.attrs.get('class', '')} {css}".strip()


class RegisterForm(StyledFormMixin, UserCreationForm):
    email = forms.EmailField(required=True, widget=forms.EmailInput(attrs={"placeholder": "name@university.ac.th"}))
    student_id = forms.CharField(
        max_length=10, required=True, label="Student ID",
        widget=forms.TextInput(attrs={"placeholder": "e.g. 6501234567", "inputmode": "numeric"}),
    )
    faculty = forms.ChoiceField(choices=FACULTY_CHOICES, required=True)

    class Meta(UserCreationForm.Meta):
        model = CustomUser
        fields = ("username", "first_name", "last_name", "email", "student_id", "faculty")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["first_name"].required = True
        self.fields["last_name"].required = True
        self.fields["username"].widget.attrs.update({"autofocus": True, "placeholder": "Choose a username"})
        self._style()

    def clean_student_id(self):
        value = self.cleaned_data["student_id"].strip()
        if not value.isdigit():
            raise forms.ValidationError("Student ID must contain digits only.")
        if CustomUser.objects.filter(student_id=value).exists():
            raise forms.ValidationError("This student ID is already registered.")
        return value

    def clean_email(self):
        value = self.cleaned_data["email"].strip().lower()
        if CustomUser.objects.filter(email__iexact=value).exists():
            raise forms.ValidationError("An account with this email already exists.")
        return value


class ProfileForm(StyledFormMixin, forms.ModelForm):
    faculty = forms.ChoiceField(choices=FACULTY_CHOICES, required=False)

    class Meta:
        model = CustomUser
        fields = ("first_name", "last_name", "email", "student_id", "faculty")
        labels = {"student_id": "Student ID"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._style()

    def clean_student_id(self):
        value = (self.cleaned_data.get("student_id") or "").strip()
        if value and not value.isdigit():
            raise forms.ValidationError("Student ID must contain digits only.")
        if value and CustomUser.objects.filter(student_id=value).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("This student ID is already registered.")
        return value or None
