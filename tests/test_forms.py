"""Модуль: формалар (шотқа ақша салу, тіркелу, кітаптар, пікірлер)."""
from decimal import Decimal

import pytest

from accounts.forms import UserRegistrationForm
from accounts.models import UserAddress, UserLibraryAccount
from books.forms import BookForm, CommentForm
from transactions.constants import DEPOSIT
from transactions.forms import DepositForm


def deposit_form(account, amount):
    return DepositForm(
        data={"amount": amount, "transaction_type": DEPOSIT},
        initial={"transaction_type": DEPOSIT},
        account=account,
    )


# ---------- Ақша салу: шекаралық мәндер ----------

@pytest.mark.positive
@pytest.mark.parametrize("amount", ["100", "100.01", "999999.99"])
def test_tc07_deposit_amount_from_100_is_valid(reader, amount):
    """TC-07: 100 және одан көп соманы салу қабылданады (шекара 100)."""
    form = deposit_form(reader.account, amount)
    assert form.is_valid(), form.errors


@pytest.mark.negative
@pytest.mark.parametrize("amount", ["99.99", "0", "-50"])
def test_tc08_deposit_amount_below_100_is_rejected(reader, amount):
    """TC-08: 100-ден аз, нөл және теріс соманы салу қабылданбайды."""
    form = deposit_form(reader.account, amount)
    assert not form.is_valid()
    assert "at least 100" in form.errors["amount"][0]


@pytest.mark.negative
@pytest.mark.parametrize("amount", ["", "abc", "1e400"])
def test_tc09_deposit_amount_not_a_number_is_rejected(reader, amount):
    """TC-09: Бос сома мен сан емес мән бағдарламаны құлатпай қабылданбайды."""
    form = deposit_form(reader.account, amount)
    assert not form.is_valid()


@pytest.mark.positive
def test_tc10_deposit_form_save_links_account(reader):
    """TC-10: Сақталған операция оқырман шотына байланған."""
    form = deposit_form(reader.account, "500")
    assert form.is_valid()
    transaction = form.save()
    assert transaction.account == reader.account
    assert transaction.transaction_type == DEPOSIT
    assert transaction.amount == Decimal("500")


# ---------- Тіркелу ----------

def registration_data(**overrides):
    data = {
        "username": "aliya",
        "first_name": "Алия",
        "last_name": "Серикова",
        "email": "aliya@test.local",
        "password1": "VeryStrong!Pass42",
        "password2": "VeryStrong!Pass42",
        "gender": "Female",
        "birthdate": "2004-05-17",
        "street_address": "Достық даңғ. 5",
        "city": "Алматы",
        "postal_code": "50010",
        "country": "Қазақстан",
    }
    data.update(overrides)
    return data


@pytest.mark.positive
def test_tc11_registration_creates_account_and_address(db):
    """TC-11: Тіркелу пайдаланушыны, шотты (нөмірі 10000+id) және мекенжайды жасайды."""
    form = UserRegistrationForm(data=registration_data())
    assert form.is_valid(), form.errors
    user = form.save()
    account = UserLibraryAccount.objects.get(user=user)
    assert account.account_number == 10000 + user.id
    assert account.balance == 0
    assert UserAddress.objects.get(user=user).city == "Алматы"


@pytest.mark.negative
@pytest.mark.parametrize(
    "field, value",
    [
        ("password2", "Different!Pass42"),   # құпиясөздер сәйкес емес
        ("email", "not-an-email"),            # email қате
        ("postal_code", "ABC"),               # индекс сан емес
        ("gender", "Unknown"),                # жынысы тізімде жоқ
        ("birthdate", "31-02-2004"),          # мұндай күн жоқ
    ],
)
def test_tc12_registration_with_invalid_field_is_rejected(db, field, value):
    """TC-12: Өрісі қате толтырылған тіркелу қабылданбайды."""
    form = UserRegistrationForm(data=registration_data(**{field: value}))
    assert not form.is_valid()
    assert field in form.errors


# ---------- Кітаптар және пікірлер ----------

@pytest.mark.positive
def test_tc13_book_form_valid_data(db):
    """TC-13: Деректері дұрыс кітап тексерістен өтеді."""
    form = BookForm(data={
        "categories": "History", "title": "Қазақстан тарихы",
        "description": "Оқулық", "price": "250",
    })
    assert form.is_valid(), form.errors


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-05: кітап формасы теріс бағаны қабылдайды")
def test_tc14_book_form_rejects_negative_price(db):
    """TC-14: Кітап бағасы теріс бола алмайды."""
    form = BookForm(data={
        "categories": "History", "title": "Кітап", "description": "-", "price": "-500",
    })
    assert not form.is_valid()


@pytest.mark.positive
def test_tc15_comment_form_prefills_user_data(reader):
    """TC-15: Пікір формасы кірген оқырманның аты мен email-ын өзі толтырады."""
    form = CommentForm(initial={"user": reader})
    assert form.fields["name"].initial == "Ерлан Әлиев"
    assert form.fields["email"].initial == "reader@test.local"
