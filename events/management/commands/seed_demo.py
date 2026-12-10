import random
from datetime import timedelta
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from accounts.models import User
from events.models import Category, Comment, Event, Like
from registrations.models import Registration

import os

DEMO_PASSWORD = os.environ.get("SEED_DEMO_PASSWORD", "Demo12345!")
ADMIN_PASSWORD = os.environ.get("SEED_ADMIN_PASSWORD", "Admin12345!")
BANNER_DIR = Path(settings.BASE_DIR) / "static" / "img" / "banners"

ORGANIZERS = [
    ("mohsen.rahmanian", "دکتر محسن", "رحمانیان"),
    ("mohammadjavad.parse", "دکتر محمدجواد", "پارسه"),
    ("sedaghat", "دکتر", "صداقت"),
]
ATTENDEES = [
    ("sara.mohammadi", "سارا", "محمدی"), ("amirhossein.hosseini", "امیرحسین", "حسینی"),
    ("zahra.moradi", "زهرا", "مرادی"), ("mehdi.jafari", "مهدی", "جعفری"),
    ("fatemeh.kazemi", "فاطمه", "کاظمی"), ("hamed.ghasemi", "حامد", "قاسمی"),
    ("narges.rahimi", "نرگس", "رحیمی"), ("kian.talebi", "کیان", "طالبی"),
    ("parisa.shariati", "پریسا", "شریعتی"), ("navid.azizi", "نوید", "عزیزی"),
    ("sahar.noori", "سحر", "نوری"), ("pouya.hashemi", "پویا", "هاشمی"),
]
CATEGORIES = ["برنامه‌نویسی", "هوش مصنوعی", "شبکه و امنیت", "طراحی", "DevOps"]

# day: فاصله‌ی شروع از امروز (منفی = گذشته) | created_days: چند روز پیش ثبت شده
# full: ظرفیت تکمیل | past: برگزار شده | cancelled: لغو شده | qa: (پرسش، پاسخ برگزارکننده یا None)
EVENTS = [
    dict(title="کارگاه Django از صفر تا استقرار", category="برنامه‌نویسی", kind="workshop",
         location="شیراز، پارک علم و فناوری فارس", desc="ساخت یک اپلیکیشن کامل با Django و استقرار روی سرور.",
         day=6, hours=6, capacity=30, price=450000, organizer=0, created_days=150, banner="workshop-django.jpg",
         qa=[("آیا برای این کارگاه لپ‌تاپ و Python لازم است؟", "بله، Python 3.12 و یک ویرایشگر کد کافی است."),
             ("آیا فایل‌های کارگاه بعد از پایان در دسترس قرار می‌گیرد؟", "بله، کد نهایی پروژه منتشر می‌شود."),
             ("کارگاه برای مبتدی‌ها مناسب است؟", None)]),
    dict(title="دوره جامع پایتون برای هوش مصنوعی", category="هوش مصنوعی", kind="course",
         location="آنلاین (Google Meet)", desc="آموزش پایتون، NumPy، Pandas و ورود به یادگیری ماشین.",
         day=12, hours=3, capacity=25, price=1800000, organizer=0, created_days=120, banner="course-python-ai.jpg",
         qa=[("آیا جلسات ضبط می‌شود؟", "بله، لینک ضبط بعد از هر جلسه برای ثبت‌نام‌شدگان ارسال می‌شود."),
             ("پیش‌نیاز ریاضی دارد؟", "آشنایی با جبر خطی مقدماتی مفید است ولی الزامی نیست."),
             ("امکان پرداخت قسطی هست؟", None)]),
    dict(title="وبینار امنیت وب‌اپلیکیشن‌ها (OWASP Top 10)", category="شبکه و امنیت", kind="webinar",
         location="آنلاین (Zoom)", desc="آشنایی با SQL Injection، XSS و CSRF و روش‌های مقابله.",
         day=3, hours=2, capacity=100, price=0, organizer=2, created_days=60, banner="webinar-owasp.jpg",
         qa=[("آیا برای برنامه‌نویس‌های مبتدی مناسب است؟", "بله، مفاهیم از پایه توضیح داده می‌شود."),
             ("لینک ورود به وبینار کجاست؟", "لینک Zoom یک روز قبل از برگزاری ایمیل می‌شود."),
             ("ممنون، منتظر برگزاری هستم", None)]),
    dict(title="کارگاه طراحی رابط کاربری با Figma", category="طراحی", kind="workshop",
         location="شیراز، دانشکده هنر", desc="از وایرفریم تا پروتوتایپ تعاملی.",
         day=9, hours=5, capacity=20, price=350000, organizer=1, created_days=90, banner="workshop-figma.jpg",
         qa=[("آیا نسخه رایگان Figma کافی است؟", "بله، برای تمام تمرین‌های کارگاه کافی است."),
             ("گواهی صادر می‌شود؟", "برای شرکت‌کنندگان حاضر گواهی حضور صادر می‌شود."),
             ("بیشتر تمرین‌ها گروهی است؟", None)]),
    dict(title="دوره شبکه‌های کامپیوتری (آمادگی CCNA)", category="شبکه و امنیت", kind="course",
         location="شیراز، مرکز آموزش فنی‌وحرفه‌ای", desc="لایه‌های شبکه، سوئیچینگ و مسیریابی با Packet Tracer.",
         day=14, hours=4, capacity=5, price=2500000, organizer=2, created_days=140, full=True, banner="course-ccna.jpg",
         qa=[("آیا سرفصل‌ها مطابق آزمون 200-301 است؟", "بله، سرفصل‌ها بر اساس آخرین سرفصل رسمی تنظیم شده است."),
             ("Packet Tracer رایگان است؟", "بله، نسخه رایگان Cisco Packet Tracer کافی است."),
             ("ظرفیت تکمیل شده، لیست انتظار دارید؟", None)]),
    dict(title="سمینار آینده پردازش زبان طبیعی فارسی", category="هوش مصنوعی", kind="seminar",
         location="جهرم، دانشگاه جهرم - سالن همایش", desc="مدل‌های زبانی، چالش‌های پردازش متن فارسی و فرصت‌های پژوهشی.",
         day=18, hours=3, capacity=80, price=0, organizer=1, created_days=45, banner="seminar-nlp-fa.jpg",
         qa=[("آیا ارائه‌ها به فارسی است؟", "بیشتر سخنرانی‌ها فارسی و بخشی انگلیسی است."),
             ("امکان ارائه مقاله برای دانشجویان هست؟", "بله، فراخوان ارائه پوستر به‌زودی اعلام می‌شود."),
             ("پارکینگ دانشگاه رایگان است؟", None)]),
    dict(title="کارگاه Git و GitHub برای کار تیمی", category="برنامه‌نویسی", kind="workshop",
         location="شیراز، پارک علم و فناوری فارس", desc="شاخه‌بندی، Pull Request و حل تداخل.",
         day=-14, hours=4, capacity=30, price=200000, organizer=0, created_days=160, past=True, banner="workshop-git.jpg",
         qa=[("آیا اسلایدهای کارگاه منتشر شد؟", "بله، اسلایدها و تمرین‌ها در پوشه‌ی درس قرار گرفت."),
             ("بخش حل تداخل تمرین داشت؟", "بله، بخش سوم کارگاه به حل تداخل اختصاص داشت."),
             ("کارگاه خیلی کاربردی بود، ممنون", None)]),
    dict(title="وبینار مقدمه‌ای بر بلاک‌چین", category="برنامه‌نویسی", kind="webinar",
         location="آنلاین (Google Meet)", desc="این وبینار به دلیل عدم هماهنگی مدرس لغو شد.",
         day=8, hours=2, capacity=60, price=0, organizer=0, created_days=80, cancelled=True, banner="webinar-blockchain.jpg",
         qa=[("آیا وبینار لغو شد؟ تاریخ جدید چیست؟", "متأسفانه لغو شد؛ تاریخ جدید به‌زودی اعلام می‌شود."),
             ("وجه ثبت‌نام برگشت داده می‌شود؟", "وبینار رایگان است و نیازی به بازپرداخت نیست."),
             ("ممنون از اطلاع‌رسانی", None)]),
]


def make_user(username, first, last, password, **extra):
    defaults = {"email": f"{username}@example.com", "first_name": first, "last_name": last}
    defaults.update(extra)  # اگر email در extra باشد، جایگزین مقدار پیش‌فرض می‌شود
    user, created = User.objects.get_or_create(username=username, defaults=defaults)
    if created:
        user.set_password(password)
        user.save()
    return user


def between(rnd, start, end):
    return start + (end - start) * rnd.random()


class Command(BaseCommand):
    help = "ساخت داده نمونه (--reset برای ساخت دوباره)"

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true")

    @transaction.atomic
    def handle(self, *args, **opts):
        if opts["reset"]:
            names = ["admin", *(u for u, *_ in ORGANIZERS + ATTENDEES)]
            User.objects.filter(username__in=names).delete()  # رویدادها و ثبت‌نام‌ها با CASCADE حذف می‌شوند

        rnd = random.Random(1405)
        now = timezone.now().replace(minute=0, second=0, microsecond=0)
        local_now = timezone.localtime(now)

        make_user("admin", "مدیر", "سامانه", ADMIN_PASSWORD, email="admin@eventhub.local", is_staff=True, is_superuser=True)
        organizers = [make_user(u, f, l, DEMO_PASSWORD, role=User.Role.ORGANIZER) for u, f, l in ORGANIZERS]
        attendees = [make_user(u, f, l, DEMO_PASSWORD) for u, f, l in ATTENDEES]
        categories = {name: Category.objects.get_or_create(name=name)[0] for name in CATEGORIES}

        for spec in EVENTS:
            start = (local_now + timedelta(days=spec["day"])).replace(hour=16, minute=0, second=0, microsecond=0)
            event, created = Event.objects.get_or_create(title=spec["title"], defaults=dict(
                description=spec["desc"], category=categories[spec["category"]], kind=spec["kind"],
                location=spec["location"], capacity=spec["capacity"], price=spec["price"],
                organizer=organizers[spec["organizer"]], start_at=start, end_at=start + timedelta(hours=spec["hours"]),
            ))
            if not created:
                if not event.poster or not event.poster.storage.exists(event.poster.name):  # بنر گم‌شده را دوباره می‌سازیم
                    event.poster.save(f"demo-{event.pk}.jpg", ContentFile((BANNER_DIR / spec["banner"]).read_bytes()))
                continue

            # بنر موضوعی را ذخیره می‌کنیم؛ سپس تاریخ ثبت‌نام را به گذشته برمی‌گردانیم
            event.poster.save(f"demo-{event.pk}.jpg", ContentFile((BANNER_DIR / spec["banner"]).read_bytes()))
            created_at = now - timedelta(days=spec["created_days"])
            Event.objects.filter(pk=event.pk).update(created_at=created_at)

            horizon = min(now, start)  # تا زمان برگزاری یا تا امروز
            chosen = attendees[:spec["capacity"]] if spec.get("full") else rnd.sample(attendees, rnd.randint(4, 9))
            for user in chosen:
                reg = Registration.objects.create(user=user, event=event)
                checked_in = start + timedelta(minutes=rnd.randint(0, 20)) if spec.get("past") else None
                Registration.objects.filter(pk=reg.pk).update(
                    created_at=between(rnd, created_at, horizon), checked_in_at=checked_in)

            if spec.get("cancelled"):
                Event.objects.filter(pk=event.pk).update(status=Event.Status.CANCELLED)
            else:
                event.sync_status()

            for user in rnd.sample(attendees, rnd.randint(3, 7)):
                Like.objects.get_or_create(user=user, event=event)

            members = [r.user for r in Registration.objects.filter(event=event)] or attendees
            for i, (question, answer) in enumerate(spec["qa"]):
                q_time = between(rnd, created_at, horizon)
                q = Comment.objects.create(event=event, user=members[i % len(members)], body=question)
                Comment.objects.filter(pk=q.pk).update(created_at=q_time)
                if answer:
                    reply = Comment.objects.create(event=event, user=event.organizer, body=answer, parent=q)
                    Comment.objects.filter(pk=reply.pk).update(created_at=min(q_time + timedelta(hours=rnd.randint(2, 72)), now))

        self.stdout.write(self.style.SUCCESS("داده نمونه ساخته شد."))
        self.stdout.write(f"admin / {ADMIN_PASSWORD}\nبرگزارکننده‌ها و شرکت‌کننده‌ها / {DEMO_PASSWORD}")
