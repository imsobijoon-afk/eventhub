from django import forms
from django.core.exceptions import ValidationError

from .models import SupportTicket


class ContactForm(forms.ModelForm):
    class Meta:
        model = SupportTicket
        fields = ["subject", "message"]
        widgets = {
            "subject": forms.TextInput(attrs={"placeholder": "موضوع پیام را در یک جمله بنویسید"}),
            "message": forms.Textarea(attrs={"rows": 6, "placeholder": "متن کامل پیام خود را اینجا بنویسید..."}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.error_messages["required"] = "این فیلد را تکمیل کنید."

    def clean_message(self):
        message = self.cleaned_data["message"].strip()
        if len(message) < 10:
            raise ValidationError("متن پیام باید حداقل ۱۰ حرف باشد.")
        return message
