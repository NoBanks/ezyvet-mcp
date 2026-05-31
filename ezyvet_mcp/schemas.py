"""Pydantic schemas for ezyVet MCP server."""

from typing import Annotated, Optional

from pydantic import BaseModel, Field


class ListAnimalsInput(BaseModel):
    """Input schema for list_animals tool."""
    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of results")] = 50


class GetAnimalInput(BaseModel):
    """Input schema for get_animal tool."""
    model_config = {"extra": "forbid"}

    id: Annotated[int, Field(gt=0, description="Animal ID")]


class ListContactsInput(BaseModel):
    """Input schema for list_contacts tool."""
    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of results")] = 50


class ListAppointmentsInput(BaseModel):
    """Input schema for list_appointments tool."""
    model_config = {"extra": "forbid"}

    from_date: Annotated[Optional[str], Field(description="Start date filter (YYYY-MM-DD)")] = None
    to_date: Annotated[Optional[str], Field(description="End date filter (YYYY-MM-DD)")] = None
    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of results")] = 50


class CreateAppointmentInput(BaseModel):
    """Input schema for create_appointment tool."""
    model_config = {"extra": "forbid"}

    animal_id: Annotated[int, Field(gt=0, description="Animal ID")]
    contact_id: Annotated[int, Field(gt=0, description="Contact/Owner ID")]
    appointment_type_id: Annotated[int, Field(gt=0, description="Appointment type ID")]
    start_at: Annotated[str, Field(description="Start time (ISO 8601 format, e.g. 2026-06-01T09:00:00Z)")]
    end_at: Annotated[Optional[str], Field(description="End time (ISO 8601 format, e.g. 2026-06-01T09:30:00Z)")] = None


class ListConsultsInput(BaseModel):
    """Input schema for list_consults tool."""
    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of results")] = 50


class ListInvoicesInput(BaseModel):
    """Input schema for list_invoices tool."""
    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of results")] = 50


class ListProductsInput(BaseModel):
    """Input schema for list_products tool."""
    model_config = {"extra": "forbid"}

    limit: Annotated[int, Field(ge=1, le=1000, description="Maximum number of results")] = 50
