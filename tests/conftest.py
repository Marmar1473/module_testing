"""Ортақ фикстуралар: дайын оқырмандар, кітаптар және жүйеге кірген клиент.

Фикстура дегеніміз тест алдында деректерді дайындау (AAA сызбасындағы Arrange бөлігі).
Әр тест таза дерекқор алады, сондықтан тесттер бір-біріне әсер етпейді.
"""
from decimal import Decimal

import pytest
from django.contrib.auth.models import User

from accounts.models import UserAddress, UserLibraryAccount
from books.models import Book


def make_reader(username, balance=Decimal("0"), email=None):
    """Пайдаланушыны оқырман шотымен және мекенжайымен бірге жасайды."""
    user = User.objects.create_user(
        username=username,
        password="StrongPass123!",
        email=email or f"{username}@test.local",
        first_name="Ерлан",
        last_name="Әлиев",
    )
    UserLibraryAccount.objects.create(
        user=user,
        account_number=10000 + user.id,
        gender="Male",
        balance=Decimal(balance),
    )
    UserAddress.objects.create(
        user=user,
        street_address="Абай к-сі 1",
        city="Алматы",
        postal_code=50000,
        country="Қазақстан",
    )
    return user


@pytest.fixture
def reader(db):
    """Балансы 1000 оқырман."""
    return make_reader("reader", balance=Decimal("1000"))


@pytest.fixture
def poor_reader(db):
    """Балансы 10 оқырман: ақшасы ешбір кітапқа жетпейді."""
    return make_reader("poor", balance=Decimal("10"))


@pytest.fixture
def exact_reader(db):
    """Балансы дәл 300 оқырман, кітаптың бағасымен бірдей."""
    return make_reader("exact", balance=Decimal("300"))


@pytest.fixture
def other_reader(db):
    """Екінші оқырман, деректердің оқшаулануын тексеруге керек."""
    return make_reader("other", balance=Decimal("5000"))


@pytest.fixture
def book(db):
    """Бағасы 300 кітап."""
    return Book.objects.create(
        categories="Fiction",
        title="Абай жолы",
        description="Роман-эпопея",
        price=300.0,
    )


@pytest.fixture
def logged_client(client, reader):
    """reader оқырманы ретінде жүйеге кірген HTTP-клиент."""
    client.force_login(reader)
    return client
