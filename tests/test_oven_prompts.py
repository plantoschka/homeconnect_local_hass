"""Test oven prompts entity discovery."""

from __future__ import annotations

from typing import TYPE_CHECKING

from custom_components.homeconnect_ws.entity_descriptions import get_available_entities
from homeconnect_websocket.entities import DeviceDescription, EntityDescription

if TYPE_CHECKING:
    from homeconnect_websocket.testutils import MockApplianceType


async def test_oven_prompts(mock_homeconnect_appliance: MockApplianceType) -> None:
    """Only create prompts reported for each oven cavity."""
    names = [
        "Cooking.Oven.Event.Cavity.001.InsertFoodNow",
        "Cooking.Oven.Event.Cavity.001.TurnFoodNow",
        "Cooking.Oven.Event.Cavity.002.TurnJointNow",
    ]
    description = DeviceDescription(
        event=[
            EntityDescription(
                uid=i, name=name, enumeration={"0": "Off", "1": "Present", "2": "Confirmed"}
            )
            for i, name in enumerate(names, 1)
        ]
    )
    appliance = await mock_homeconnect_appliance(description=description)
    sensors = get_available_entities(appliance)["binary_sensor"]
    assert {s.entity for s in sensors} == set(names)
    for sensor in sensors:
        assert sensor.value_on == {"Present", "Confirmed"}
        assert sensor.value_off == {"Off"}
        assert sensor.translation_placeholders == {
            "group_name": " 2" if sensor.entity == names[2] else " 1"
        }
