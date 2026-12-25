"""Модуль: шотқа ақша салу және операциялар есебі (transactions.views)."""
from decimal import Decimal

import pytest
from django.core import mail
from django.urls import reverse

from transactions.constants import BORROWED, DEPOSIT
from transactions.models import Transaction


# ---------- Ақша салу ----------

@pytest.mark.positive
def test_tc29_deposit_increases_balance(logged_client, reader):
    """TC-29: 500 салу балансты көбейтеді, операция мен хат жасалады."""
    response = logged_client.post(
        reverse("deposit_money"), {"amount": "500", "transaction_type": DEPOSIT}
    )

    assert response.status_code == 302
    reader.account.refresh_from_db()
    assert reader.account.balance == Decimal("1500")
    t = Transaction.objects.get()
    assert t.transaction_type == DEPOSIT
    assert len(mail.outbox) == 1


@pytest.mark.negative
def test_tc30_deposit_below_minimum_changes_nothing(logged_client, reader):
    """TC-30: 50 салу қабылданбайды, баланс пен тарих өзгермейді."""
    response = logged_client.post(
        reverse("deposit_money"), {"amount": "50", "transaction_type": DEPOSIT}
    )

    assert response.status_code == 200          # форма қатемен қайта көрсетіледі
    reader.account.refresh_from_db()
    assert reader.account.balance == Decimal("1000")
    assert not Transaction.objects.exists()


@pytest.mark.negative
def test_tc31_deposit_requires_login(client):
    """TC-31: Шотқа тек жүйеге кірген пайдаланушы ақша сала алады."""
    response = client.post(reverse("deposit_money"), {"amount": "500"})

    assert response.status_code == 302
    assert "/accounts/login/" in response.url


# ---------- Есеп ----------

def add_tx(user, amount, tx_type=DEPOSIT):
    return Transaction.objects.create(
        account=user.account, amount=amount,
        balance_after_transaction=user.account.balance, transaction_type=tx_type,
    )


@pytest.mark.positive
def test_tc32_report_shows_only_own_transactions(logged_client, reader, other_reader):
    """TC-32: Есепте оқырман тек өз операцияларын көреді."""
    mine = add_tx(reader, 200)
    add_tx(other_reader, 9000)

    response = logged_client.get(reverse("transaction_report"))

    assert list(response.context["object_list"]) == [mine]


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-06: кезең бойынша қорытынды барлық пайдаланушылардың операцияларын санайды")
def test_tc33_report_total_for_period_counts_only_own(logged_client, reader, other_reader):
    """TC-33: Кезең бойынша қорытынды сома тек осы оқырманның операцияларын санайды."""
    add_tx(reader, 200)
    add_tx(reader, 300, BORROWED)
    add_tx(other_reader, 9000)

    response = logged_client.get(
        reverse("transaction_report"),
        {"start_date": "2000-01-01", "end_date": "2100-01-01"},
    )

    assert response.context["view"].balance == Decimal("500")


@pytest.mark.negative
@pytest.mark.bug
@pytest.mark.xfail(strict=True, reason="BUG-07: есептегі қате күн форматы 500 қатесін береді")
def test_tc34_report_with_bad_date_does_not_crash(logged_client):
    """TC-34: Есеп сүзгісіндегі қате күн бетті құлатпайды."""
    logged_client.raise_request_exception = False

    response = logged_client.get(
        reverse("transaction_report"),
        {"start_date": "18.12.2026", "end_date": "abc"},
    )

    assert response.status_code in (200, 400)
