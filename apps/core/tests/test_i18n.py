from decimal import Decimal

import pytest
from django.urls import reverse
from django.utils import translation

from apps.core.templatetags.polaris import score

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
