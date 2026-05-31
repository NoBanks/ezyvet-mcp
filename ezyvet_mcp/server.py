"""ezyVet MCP Server."""

import asyncio
import json
import os
from typing import Any

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from .client import EzyVetClient, EzyVetAPIError
from .schemas import (
    ListAnimalsInput,
    GetAnimalInput,
    ListContactsInput,
    ListAppointmentsInput,
    CreateAppointmentInput,
    ListConsultsInput,
    ListInvoicesInput,
    ListProductsInput,
)


APP_NAME = "ezyvet-mcp"
server = Server(APP_NAME)


def _check_write_enabled() -> tuple[bool, str | None]:
    enabled = os.environ.get("EZYVET_ALLOW_WRITE", "false")
    if enabled.lower() != "true":
        return False, "write_disabled"
    return True, None


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(name="list_animals", description="Inventory animals on the operator's ezyVet account. Standard read path for triaging cases.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="get_animal", description="Get full metadata for a single animal by id.", inputSchema={"type": "object", "properties": {"id": {"type": "integer", "minimum": 1}}, "required": ["id"]}),
        Tool(name="list_contacts", description="Inventory contacts (pet owners + suppliers + staff).", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_appointments", description="List appointments with optional date range filter.", inputSchema={"type": "object", "properties": {"from_date": {"type": "string"}, "to_date": {"type": "string"}, "limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="create_appointment", description="Create a new appointment on the operator's ezyVet account. Gated by EZYVET_ALLOW_WRITE=true because every created appointment shows up on a real vet's calendar.", inputSchema={"type": "object", "properties": {"animal_id": {"type": "integer", "minimum": 1}, "contact_id": {"type": "integer", "minimum": 1}, "appointment_type_id": {"type": "integer", "minimum": 1}, "start_at": {"type": "string"}, "end_at": {"type": "string"}}, "required": ["animal_id", "contact_id", "appointment_type_id", "start_at"]}),
        Tool(name="list_consults", description="Inventory clinical consultation records.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_invoices", description="Inventory invoices.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
        Tool(name="list_products", description="Inventory the product / service catalog billable on invoices.", inputSchema={"type": "object", "properties": {"limit": {"type": "integer", "minimum": 1, "maximum": 500}}, "required": []}),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: Any) -> list[TextContent]:
    client = EzyVetClient()
    try:
        if name == "list_animals":
            validated = ListAnimalsInput(**arguments)
            result = await client.list_animals(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "get_animal":
            validated = GetAnimalInput(**arguments)
            result = await client.get_animal(animal_id=validated.id)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_contacts":
            validated = ListContactsInput(**arguments)
            result = await client.list_contacts(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_appointments":
            validated = ListAppointmentsInput(**arguments)
            result = await client.list_appointments(from_date=validated.from_date, to_date=validated.to_date, limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "create_appointment":
            enabled, error = _check_write_enabled()
            if not enabled:
                return [TextContent(type="text", text=json.dumps({"error": error, "message": "EZYVET_ALLOW_WRITE must be set to 'true' to enable appointment creation."}))]
            validated = CreateAppointmentInput(**arguments)
            result = await client.create_appointment(
                animal_id=validated.animal_id,
                contact_id=validated.contact_id,
                appointment_type_id=validated.appointment_type_id,
                start_at=validated.start_at,
                end_at=validated.end_at,
            )
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_consults":
            validated = ListConsultsInput(**arguments)
            result = await client.list_consults(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_invoices":
            validated = ListInvoicesInput(**arguments)
            result = await client.list_invoices(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        elif name == "list_products":
            validated = ListProductsInput(**arguments)
            result = await client.list_products(limit=validated.limit)
            return [TextContent(type="text", text=json.dumps(result))]

        else:
            return [TextContent(type="text", text=json.dumps({"error": "unknown_tool", "name": name}))]

    except EzyVetAPIError as e:
        return [TextContent(type="text", text=json.dumps({"error": "ezyvet_api_error", "status_code": e.status_code, "message": e.message}))]
    except Exception as e:
        return [TextContent(type="text", text=json.dumps({"error": "internal_error", "message": str(e)}))]
    finally:
        await client.close()


async def main() -> None:
    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())


def main_sync() -> None:
    asyncio.run(main())


if __name__ == "__main__":
    main_sync()
