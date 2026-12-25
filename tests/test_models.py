"""Модуль: деректер модельдері (books, accounts, transactions)."""
from decimal import Decimal

import pytest
from django.db import IntegrityError

from accounts.models import UserLibraryAccount
from books.models import Comment
from transactions.constants import BORROWED, DEPOSIT
from transactions.models import Transaction


@pytest.mark.positive
def test_tc01_book_str_returns_title(book):
    """TC-01: Кітаптың жолдық көрінісі оның атауына тең."""
    assert str(book) == "Абай жолы"


@pytest.mark.positive
def test_tc02_comment_str_contains_body_and_author(book, reader):
    """TC-02: Пікірдің жолдық көрінісінде мәтіні мен авторы бар."""
    comment = Comment.objects.create(
        book=book, user=reader, name="Ерлан", email="ivan@test.local", body="Тамаша кітап"
    )
    assert str(comment) == "Comment Тамаша кітап by Ерлан"


@pytest.mark.positive
def test_tc03_new_account_has_zero_balance(django_user_model):
    """TC-03: Жаңа оқырман шотының бастапқы балансы 0."""
    user = django_user_model.objects.create_user("newbie", password="x")
    account = UserLibraryAccount.objects.create(
        user=user, account_number=10000 + user.id, gender="Male"
    )
    account.refresh_from_db()
    assert account.balance == Decimal("0")


@pytest.mark.positive
def test_tc04_account_str_has_username_and_number(reader):
    """TC-04: Шоттың жолдық көрінісі: «логин - шот нөмірі»."""
    assert str(reader.account) == f"reader - {10000 + reader.id}"


@pytest.mark.negative
def test_tc05_account_number_must_be_unique(reader, django_user_model):
    """TC-05: Нөмірі бірдей екі шот ашуға болмайды."""
    second_user = django_user_model.objects.create_user("twin", password="x")
    with pytest.raises(IntegrityError):
        UserLibraryAccount.objects.create(
            user=second_user,
            account_number=reader.account.account_number,
            gender="Female",
        )


@pytest.mark.positive
def test_tc06_transactions_ordered_by_time(reader):
    """TC-06: Шот операциялары жасалған ретімен қайтарылады."""
    first = Transaction.objects.create(
        account=reader.account, amount=100, balance_after_transaction=1100,
        transaction_type=DEPOSIT,
    )
    second = Transaction.objects.create(
        account=reader.account, amount=300, balance_after_transaction=800,
        transaction_type=BORROWED,
    )
    assert list(Transaction.objects.all()) == [first, second]
