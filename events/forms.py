from django import forms
from django.conf import settings
from django.utils import timezone

from .models import Comment, Event

DT_FORMAT = "%Y-%m-%dT%H:%M"


class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ("title", "description", "category", "kind", "location", "start_at", "end_at", "capacity", "price", "poster")
        widgets = {
            "description": forms.Textarea(attrs={"rows": 6}),
            "start_at": forms.DateTimeInput(format=DT_FORMAT, attrs={"type": "datetime-local"}),
            "end_at": forms.DateTimeInput(format=DT_FORMAT, attrs={"type": "datetime-local"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for name in ("start_at", "end_at"):
            self.fields[name].input_formats = [DT_FORMAT]
        self.fields["poster"].help_text = "JPG/PNG/WebP، حداکثر ۲ مگابایت"

    def clean_capacity(self):
        capacity = self.cleaned_data["capacity"]
        if self.instance.pk:
            taken = self.instance.count_confirmed()
            if capacity < taken:
                raise forms.ValidationError(f"هم‌اکنون {taken} نفر ثبت‌نام کرده‌اند؛ ظرفیت نمی‌تواند کمتر از آن باشد.")
        return capacity

    def clean_poster(self):
        poster = self.cleaned_data.get("poster")
        if poster and hasattr(poster, "size") and poster.size > settings.POSTER_MAX_BYTES:
            raise forms.ValidationError("حجم پوستر نباید بیشتر از ۲ مگابایت باشد.")
        return poster

    def clean(self):
        data = super().clean()
        start, end = data.get("start_at"), data.get("end_at")
        if start and end:
            if end <= start:
                self.add_error("end_at", "زمان پایان باید بعد از زمان شروع باشد.")
            if not self.instance.pk and start < timezone.now():
                self.add_error("start_at", "زمان شروع نمی‌تواند در گذشته باشد.")
        return data


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ("body",)
        widgets = {"body": forms.Textarea(attrs={"rows": 3, "placeholder": "نظر یا پرسش خود را بنویسید..."})}
        labels = {"body": ""}

    def clean_body(self):
        body = self.cleaned_data["body"].strip()
        if not body:
            raise forms.ValidationError("متن نمی‌تواند خالی باشد.")
        return body
