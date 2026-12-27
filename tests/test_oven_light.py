"""Test oven light entity discovery."""

from __future__ import annotations

from typing import TYPE_CHECKING

from custom_components.homeconnect_ws.entity_descriptions import get_available_entities
from homeconnect_websocket.entities import DeviceDescription, EntityDescription

if TYPE_CHECKING:
    from homeconnect_websocket.testutils import MockApplianceType


async def test_oven_light(mock_homeconnect_appliance: MockApplianceType) -> None:
    """Distinguish cavity lights from the light-during-operation preference."""
    prefix = "Cooking.Oven.Setting.Light.Cavity."
    for cavities in ([], ["001"], ["001", "002"]):
        settings = [EntityDescription(uid=1, name="Cooking.Oven.Setting.OvenLightDuringOperation")]
        settings.extend(
            EntityDescription(uid=i, name=f"{prefix}{cavity}.Power")
            for i, cavity in enumerate(cavities, 2)
        )
        appliance = await mock_homeconnect_appliance(
            description=DeviceDescription(setting=settings)
        )
        lights = get_available_entities(appliance)["light"]
        assert [light.entity for light in lights] == [f"{prefix}{c}.Power" for c in cavities]
        for light, cavity in zip(lights, cavities, strict=True):
            suffix = f" {int(cavity)}" if len(cavities) > 1 else ""
            assert light.translation_placeholders == {"group_name": suffix}
