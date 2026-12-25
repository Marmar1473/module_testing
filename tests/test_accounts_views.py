"""Модуль: тіркелу, шығу, профильді өзгерту және құпиясөзді ауыстыру (accounts.views)."""
import pytest
from django.contrib.auth.models import User
from django.urls import reverse

from accounts.models import UserLibraryAccount

from .test_forms import registration_data


def profile_data(**overrides):
    data = {
        "first_name": "Ерлан",
        "last_name": "Омаров",
        "email": "new@test.local",
        "birthdate": "2003-01-15",
        "gender": "Male",
        "street_address": "Сәтбаев к-сі 22",
        "city": "Астана",
        "postal_code": "10000",
        "country": "Қазақстан",
    }
    data.update(overrides)
    return data


# ---------- Тіркелу және шығу ----------

@pytest.mark.positive
def test_tc42_registration_page_creates_user_and_logs_in(client, db):
    """TC-42: Тіркелгеннен кейін пайдаланушы мен шот жасалады, ол бірден жүйеге кіреді."""
    response = client.post(reverse("register"), registration_data())

    assert response.status_code == 302
    user = User.objects.get(username="aliya")
    assert UserLibraryAccount.objects.filter(user=user).exists()
    assert int(client.session["_auth_user_id"]) == user.id


@pytest.mark.negative
def test_tc43_registration_with_existing_username(client, reader):
    """TC-43: Бұрыннан бар логинмен тіркелуге болмайды."""
    response = client.post(reverse("register"), registration_data(username="reader"))

    assert response.status_code == 200
    assert User.objects.filter(username="reader").count() == 1


@pytest.mark.positive
def test_tc44_logout(logged_client):
    """TC-44: Шығу сессияны аяқтап, басты бетке апарады."""
    response = logged_client.get(reverse("logout"))

    assert response.url == reverse("home")
    assert "_auth_user_id" not in logged_client.session


# ---------- Профиль ----------

@pytest.mark.positive
def test_tc45_update_profile_saves_name_and_birthdate(logged_client, reader):
    """TC-45: Аты, email және туған күні өзгерістері сақталады."""
    logged_client.post(reverse("update_profile"), profile_data())

    reader.refresh_from_db()
    reader.account.refresh_from_db()
    assert reader.last_name == "Омаров"
    assert reader.email == "new@test.local"
    assert str(reader.account.birthdate) == "2003-01-15"


@pytest.mark.positive
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-08: профильдегі жаңа мекенжай сақталмайды")
def test_tc46_update_profile_saves_address(logged_client, reader):
    """TC-46: Өзгертілген мекенжай дерекқорға сақталады."""
    logged_client.post(reverse("update_profile"), profile_data())

    reader.address.refresh_from_db()
    assert reader.address.city == "Астана"


@pytest.mark.negative
def test_tc47_update_profile_with_bad_email(logged_client, reader):
    """TC-47: Email-ы қате профиль сақталмайды."""
    response = logged_client.post(reverse("update_profile"), profile_data(email="bad"))

    assert response.status_code == 200
    reader.refresh_from_db()
    assert reader.email == "reader@test.local"


@pytest.mark.positive
def test_tc48_update_profile_page_shows_current_data(logged_client):
    """TC-48: Профиль формасы оқырманның қазіргі деректерімен толтырылған."""
    response = logged_client.get(reverse("update_profile"))

    form = response.context["form"]
    assert form.fields["city"].initial == "Алматы"
    assert form.fields["gender"].initial == "Male"


# ---------- Құпиясөзді ауыстыру ----------

@pytest.mark.positive
def test_tc49_change_password(logged_client, reader):
    """TC-49: Ескі құпиясөз дұрыс болса, құпиясөз ауысады, сессия сақталады."""
    response = logged_client.post(reverse("password_change"), {
        "old_password": "StrongPass123!",
        "new_password1": "BrandNew!Pass77",
        "new_password2": "BrandNew!Pass77",
    })

    assert response.url == reverse("profile")
    reader.refresh_from_db()
    assert reader.check_password("BrandNew!Pass77")


@pytest.mark.negative
def test_tc50_change_password_with_wrong_old_password(logged_client, reader):
    """TC-50: Ескі құпиясөз қате болса, құпиясөз өзгермейді."""
    response = logged_client.post(reverse("password_change"), {
        "old_password": "wrong",
        "new_password1": "BrandNew!Pass77",
        "new_password2": "BrandNew!Pass77",
    })

    assert response.status_code == 200
    reader.refresh_from_db()
    assert reader.check_password("StrongPass123!")


@pytest.mark.negative
def test_tc51_change_password_requires_login(client, db):
    """TC-51: Жүйеге кірмей құпиясөзді ауыстыру мүмкін емес."""
    response = client.get(reverse("password_change"))

    assert response.status_code == 302
