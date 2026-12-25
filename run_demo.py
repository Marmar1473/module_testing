"""Тестіленетін жүйені браузерде іске қосады.

Бірінші іске қосқанда дерекқор жасалып, оған дайын деректер қосылады:
  оқырман  oqyrman / Test12345!   (шотында 1000)
  әкімші   admin   / Admin12345!  (оқырман шоты жоқ, BUG-04 үшін)
  үш кітап, әрқайсысы 300

Іске қосу:  python run_demo.py
Сосын браузерде ашыңыз: http://127.0.0.1:8000/
Тоқтату: Ctrl+C
"""
import os
import sys
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path[:0] = [str(ROOT), str(ROOT / "sut")]
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "demo_settings")

import django  # noqa: E402

django.setup()

from django.contrib.auth.models import User  # noqa: E402
from django.core.management import call_command  # noqa: E402

from accounts.models import UserAddress, UserLibraryAccount  # noqa: E402
from books.models import Book  # noqa: E402


def seed():
    if Book.objects.exists():
        return
    reader = User.objects.create_user(
        "oqyrman", "oqyrman@demo.local", "Test12345!",
        first_name="Алишер", last_name="Ақас",
    )
    UserLibraryAccount.objects.create(
        user=reader, account_number=10000 + reader.id,
        gender="Male", balance=Decimal("1000"),
    )
    UserAddress.objects.create(
        user=reader, street_address="Абай даңғылы 1", city="Алматы",
        postal_code=50000, country="Қазақстан",
    )
    User.objects.create_superuser("admin", "admin@demo.local", "Admin12345!")
    for title, category in [
        ("Абай жолы", "Fiction"),
        ("Қазақ хандығының тарихы", "History"),
        ("Python негіздері", "Science"),
    ]:
        Book.objects.create(categories=category, title=title,
                            description="Демо кітап", price=300.0)
    print("Демо деректер қосылды: oqyrman / Test12345!, admin / Admin12345!")


if __name__ == "__main__":
    if not (ROOT / "sut" / "manage.py").exists():
        sys.exit("Алдымен жүйені жүктеңіз: python setup_sut.py")
    call_command("migrate", verbosity=0)
    seed()
    call_command("runserver", "127.0.0.1:8000", use_reloader=False)
