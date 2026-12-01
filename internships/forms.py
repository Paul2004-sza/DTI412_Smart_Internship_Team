from django import forms

from .models import InternshipRequest


class InternshipRequestForm(forms.ModelForm):
    class Meta:
        model = InternshipRequest
        fields = ("company_name", "position", "description", "start_date", "duration_weeks")
        widgets = {
            "company_name": forms.TextInput(attrs={"placeholder": "e.g. Siam Cloud Co."}),
            "position": forms.TextInput(attrs={"placeholder": "e.g. Backend Developer Intern"}),
            "description": forms.Textarea(attrs={"rows": 4, "placeholder": "Tasks, tools, and what you hope to learn"}),
            "start_date": forms.DateInput(attrs={"type": "date"}, format="%Y-%m-%d"),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs["class"] = "input"
