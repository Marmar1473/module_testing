"""Модуль: басты беттегі кітаптар каталогы, оқырманның кіруі мен профилі."""
import pytest
from django.urls import reverse

from books.models import Book


@pytest.fixture
def catalog(db):
    Book.objects.create(categories="Fiction", title="Роман", description="-", price=100)
    Book.objects.create(categories="History", title="Шежіре", description="-", price=200)
    Book.objects.create(categories="Self-Help", title="Мотивация", description="-", price=150)


# ---------- Каталог ----------

@pytest.mark.positive
def test_tc35_home_shows_all_books(client, catalog):
    """TC-35: Басты бетте барлық кітаптар көрсетіледі."""
    response = client.get(reverse("home"))

    assert response.status_code == 200
    assert response.context["books"].count() == 3


@pytest.mark.positive
@pytest.mark.parametrize("category, title", [
    ("Fiction", "Роман"),
    ("History", "Шежіре"),
    ("Self-Help", "Мотивация"),   # сызықшасы бар санат
])
def test_tc36_filter_by_category(client, catalog, category, title):
    """TC-36: Санат сүзгісі тек сол санаттағы кітаптарды көрсетеді."""
    response = client.get(reverse("books_filter", args=[category]))

    titles = [b.title for b in response.context["books"]]
    assert titles == [title]


@pytest.mark.negative
def test_tc37_unknown_category_gives_empty_list(client, catalog):
    """TC-37: Жоқ санат қате емес, бос тізім береді."""
    response = client.get(reverse("books_filter", args=["Unknown"]))

    assert response.status_code == 200
    assert response.context["books"].count() == 0


# ---------- Кіру және профиль ----------

@pytest.mark.positive
def test_tc38_login_with_correct_password(client, reader):
    """TC-38: Дұрыс құпиясөзбен кіру профильге апарады."""
    response = client.post(reverse("login"), {
        "username": "reader", "password": "StrongPass123!",
    })

    assert response.status_code == 302
    assert response.url == reverse("profile")


@pytest.mark.negative
def test_tc39_login_with_wrong_password(client, reader):
    """TC-39: Қате құпиясөзбен кіру орындалмайды."""
    response = client.post(reverse("login"), {
        "username": "reader", "password": "wrong",
    })

    assert response.status_code == 200
    assert not response.context["user"].is_authenticated


@pytest.mark.negative
def test_tc40_profile_requires_login(client):
    """TC-40: Профиль жүйеге кірмей ашылмайды."""
    response = client.get(reverse("profile"))

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


@pytest.mark.positive
def test_tc41_profile_lists_borrowed_books(logged_client, reader):
    """TC-41: Профильде оқырман алған кітаптар көрінеді."""
    book = Book.objects.create(categories="Fiction", title="Роман", description="-", price=100)
    logged_client.post(reverse("book_detail", args=[book.id]), {"borrow": "1"})

    response = logged_client.get(reverse("profile"))

    books = [item["book"] for item in response.context["books_with_history"]]
    assert books == [book]
