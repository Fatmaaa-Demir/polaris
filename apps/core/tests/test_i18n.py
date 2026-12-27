from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import translation

from apps.core.templatetags.polaris import po_description, po_short, score
from apps.core.tests.factories import ProgramOutcomeFactory

pytestmark = pytest.mark.django_db


def test_score_uses_decimal_comma_in_turkish():
    with translation.override("tr"):
        assert score(Decimal("84.95")) == "85,0"
    with translation.override("en"):
        assert score(Decimal("84.95")) == "85.0"
    with translation.override("tr"):
        assert score(None) == "—"


def test_language_switch_sets_cookie(client):
    response = client.post(reverse("set_language"), {"language": "tr", "next": "/me/"})
    assert response.status_code == 302
    assert response.cookies["django_language"].value == "tr"


def test_turkish_po_text_falls_back_until_official_translation_is_loaded():
    po = ProgramOutcomeFactory(
        short_name="Teamwork",
        description="Work effectively in teams.",
        short_name_tr="",
        description_tr="",
    )
    with translation.override("tr"):
        assert po_short(po) == "Teamwork"
        assert po_description(po) == "Work effectively in teams."
