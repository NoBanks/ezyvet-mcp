"""Smoke tests for ezyvet-mcp."""

import os
from unittest.mock import patch

import pytest

from ezyvet_mcp.schemas import (
    ListAnimalsInput,
    GetAnimalInput,
    ListContactsInput,
    ListAppointmentsInput,
    CreateAppointmentInput,
    ListConsultsInput,
    ListInvoicesInput,
    ListProductsInput,
)
from ezyvet_mcp.server import _check_write_enabled, list_tools
from ezyvet_mcp.client import EzyVetClient, EzyVetAPIError


@pytest.fixture(autouse=True)
def clean_env():
    original = dict(os.environ)
    for key in list(os.environ.keys()):
        if key.startswith("EZYVET_"):
            del os.environ[key]
    yield
    os.environ.clear()
    os.environ.update(original)


@pytest.mark.asyncio
async def test_list_tools_registers_eight_tools():
    tools = await list_tools()
    names = {t.name for t in tools}
    assert names == {"list_animals", "get_animal", "list_contacts", "list_appointments", "create_appointment", "list_consults", "list_invoices", "list_products"}


@pytest.mark.asyncio
async def test_all_tools_have_descriptions():
    for t in await list_tools():
        assert t.description and len(t.description) > 10


def test_list_animals_default():
    assert ListAnimalsInput().limit == 50


def test_get_animal_valid():
    assert GetAnimalInput(id=42).id == 42


def test_get_animal_rejects_zero():
    with pytest.raises(Exception):
        GetAnimalInput(id=0)


def test_list_contacts_default():
    assert ListContactsInput().limit == 50


def test_list_appointments_default():
    assert ListAppointmentsInput().limit == 50


def test_create_appointment_valid():
    inp = CreateAppointmentInput(animal_id=1, contact_id=2, appointment_type_id=3, start_at="2026-06-01T10:00:00Z")
    assert inp.animal_id == 1


def test_list_consults_default():
    assert ListConsultsInput().limit == 50


def test_list_invoices_default():
    assert ListInvoicesInput().limit == 50


def test_list_products_default():
    assert ListProductsInput().limit == 50


def test_write_gate_disabled_default():
    enabled, err = _check_write_enabled()
    assert enabled is False
    assert err == "write_disabled"


def test_write_gate_enables_with_env():
    with patch.dict(os.environ, {"EZYVET_ALLOW_WRITE": "true"}):
        enabled, err = _check_write_enabled()
        assert enabled is True


def test_client_raises_if_credentials_missing():
    with patch.dict(os.environ, {}, clear=True):
        with pytest.raises(ValueError):
            EzyVetClient()


def test_client_with_credentials():
    with patch.dict(
        os.environ,
        {"EZYVET_PARTNER_ID": "p", "EZYVET_CLIENT_ID": "c", "EZYVET_CLIENT_SECRET": "s"},
        clear=True,
    ):
        client = EzyVetClient()
        assert client is not None


def test_ezyvet_api_error_carries_status_code():
    err = EzyVetAPIError(status_code=401, message="unauthorized")
    assert err.status_code == 401
