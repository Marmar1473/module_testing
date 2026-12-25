"""Модуль: кітап беру және қайтару (books.views.book_detail).

Әр тест AAA сызбасымен жазылған:
    Arrange: оқырман мен кітапты дайындау (фикстуралар),
    Act:     «алу» немесе «қайтару» сұрауын жіберу,
    Assert:  балансты, кітап оқырмандарының тізімін және операцияларды тексеру.
"""
from decimal import Decimal
from unittest import mock

import pytest
from django.contrib.auth.models import User
from django.core import mail
from django.urls import reverse

from books.models import Book, Comment
from transactions.constants import BORROWED, RETURN
from transactions.models import Transaction


def detail_url(book):
    return reverse("book_detail", args=[book.id])


def balance_of(user):
    user.account.refresh_from_db()
    return user.account.balance


# ---------- Кітап алу ----------

@pytest.mark.positive
def test_tc16_borrow_with_enough_balance(logged_client, reader, book):
    """TC-16: Ақша жеткілікті болса, кітап беріледі, баланс бағасына азаяды."""
    response = logged_client.post(detail_url(book), {"borrow": "1"})

    assert response.status_code == 302
    assert balance_of(reader) == Decimal("700")
    assert reader in book.borrowers.all()
    t = Transaction.objects.get(account=reader.account)
    assert t.transaction_type == BORROWED
    assert t.balance_after_transaction == Decimal("700")


@pytest.mark.positive
def test_tc17_borrow_when_balance_equals_price(client, exact_reader, book):
    """TC-17: Шекаралық мән: баланс кітап бағасына дәл тең, кітап беріледі."""
    exact = exact_reader
    client.force_login(exact)

    client.post(detail_url(book), {"borrow": "1"})

    assert balance_of(exact) == Decimal("0")
    assert exact in book.borrowers.all()


@pytest.mark.negative
def test_tc18_borrow_with_insufficient_balance_is_refused(client, poor_reader, book):
    """TC-18: Ақша жетпесе, кітап берілмейді, баланс өзгермейді."""
    client.force_login(poor_reader)

    client.post(detail_url(book), {"borrow": "1"})

    assert balance_of(poor_reader) == Decimal("10")
    assert poor_reader not in book.borrowers.all()
    assert not Transaction.objects.exists()


@pytest.mark.positive
def test_tc19_borrow_sends_email(logged_client, reader, book):
    """TC-19: Кітап берілгеннен кейін оқырманға хат жіберіледі."""
    logged_client.post(detail_url(book), {"borrow": "1"})

    assert len(mail.outbox) == 1
    assert mail.outbox[0].to == ["reader@test.local"]
    assert mail.outbox[0].subject == "Borrow Message"


@pytest.mark.positive
def test_tc20_borrow_calls_mail_function_mock(logged_client, reader, book):
    """TC-20: Mock: хат жіберу ауыстырылады, оның қандай деректермен шақырылғаны тексеріледі."""
    with mock.patch("books.views.borrowed_mail") as fake_mail:
        logged_client.post(detail_url(book), {"borrow": "1"})

    fake_mail.assert_called_once()
    args = fake_mail.call_args.args
    assert args[0] == reader
    assert args[1] == 300.0
    assert args[4] == Decimal("700")


# ---------- Кітапты қайтару ----------

@pytest.mark.positive
def test_tc21_return_borrowed_book(logged_client, reader, book):
    """TC-21: Алынған кітапты қайтарғанда ақша қайтады, оқырман тізімнен шығады."""
    logged_client.post(detail_url(book), {"borrow": "1"})

    logged_client.post(detail_url(book), {"return": "1"})

    assert balance_of(reader) == Decimal("1000")
    assert reader not in book.borrowers.all()
    types = list(Transaction.objects.values_list("transaction_type", flat=True))
    assert types == [BORROWED, RETURN]


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-01: алынбаған кітапты «қайтарып», ақша алуға болады")
def test_tc22_return_not_borrowed_book_is_refused(logged_client, reader, book):
    """TC-22: Оқырман алмаған кітапты қайтаруға болмайды."""
    logged_client.post(detail_url(book), {"return": "1"})

    assert balance_of(reader) == Decimal("1000")


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-02: бір кітапты екі рет алып, екі рет төлеуге болады")
def test_tc23_borrow_same_book_twice_is_refused(logged_client, reader, book):
    """TC-23: Алынған кітапты қайта алуға болмайды, ақша екінші рет алынбайды."""
    logged_client.post(detail_url(book), {"borrow": "1"})
    logged_client.post(detail_url(book), {"borrow": "1"})

    assert balance_of(reader) == Decimal("700")


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-05: бағасы теріс кітап берілгенде баланс өседі")
def test_tc24_negative_price_book_does_not_add_money(logged_client, reader):
    """TC-24: Кітап беру оқырман балансын ешқашан көбейтпейді."""
    bad_book = Book.objects.create(
        categories="Fiction", title="Қате", description="-", price=-500.0
    )
    logged_client.post(detail_url(bad_book), {"borrow": "1"})

    assert balance_of(reader) <= Decimal("1000")


# ---------- Қолжетімділік және қателер ----------

@pytest.mark.negative
def test_tc25_anonymous_user_redirected_to_login(client, book):
    """TC-25: Жүйеге кірмеген пайдаланушы кіру бетіне жіберіледі."""
    response = client.post(detail_url(book), {"borrow": "1"})

    assert response.status_code == 302
    assert "/accounts/login/" in response.url
    assert not Transaction.objects.exists()


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-03: жоқ кітап 404 орнына 500 қатесін береді")
def test_tc26_unknown_book_returns_404(logged_client):
    """TC-26: Жоқ кітапты сұрағанда 404 қайтарылады."""
    logged_client.raise_request_exception = False
    response = logged_client.get(reverse("book_detail", args=[99999]))

    assert response.status_code == 404


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-04: оқырман шоты жоқ пайдаланушы 500 қатесін алады")
def test_tc27_user_without_account_gets_clear_refusal(client, book):
    """TC-27: Оқырман шоты жоқ пайдаланушы (әкімші) 500 қатесін емес, бас тартуды алады."""
    admin = User.objects.create_superuser("admin", "admin@test.local", "x")
    client.force_login(admin)
    client.raise_request_exception = False

    response = client.post(detail_url(book), {"borrow": "1"})

    assert response.status_code in (302, 403)


@pytest.mark.positive
def test_tc28_comment_is_saved(logged_client, reader, book):
    """TC-28: Кітапқа жазылған пікір сақталып, оқырманға байланады."""
    logged_client.post(detail_url(book), {
        "name": "Ерлан", "email": "ivan@test.local", "body": "Ұсынамын!",
    })

    comment = Comment.objects.get()
    assert comment.book == book
    assert comment.user == reader
