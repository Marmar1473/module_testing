"""Жүйені браузерде қолмен тексеруге арналған баптаулар.

Тестілердегідей, хаттар нақты жіберілмейді, консольге шығады.
Дерекқор жобаның түбіндегі demo.sqlite3 файлында сақталады.
"""
import os
from pathlib import Path

os.environ.setdefault("SECRET_KEY", "demo-secret-key")
os.environ.setdefault("HOST_USER", "library@demo.local")
os.environ.setdefault("HOST_PASSWORD", "demo-password")

from Library_Management_System.settings import *  # noqa: E402,F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": Path(__file__).resolve().parent / "demo.sqlite3",
    }
}

EMAIL_BACKEND = "django.core.mail.backends.console.EmailBackend"
DEBUG = True
