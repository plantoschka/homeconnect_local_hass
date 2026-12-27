"""Test error codes entity discovery."""

from __future__ import annotations

from typing import TYPE_CHECKING
from unittest.mock import Mock

from custom_components.homeconnect_ws.entity_descriptions import get_available_entities
from custom_components.homeconnect_ws.sensor import HCSensor
from homeconnect_websocket.entities import DeviceDescription, EntityDescription

if TYPE_CHECKING:
    from homeconnect_websocket.testutils import MockApplianceType


async def test_error_codes(mock_homeconnect_appliance: MockApplianceType) -> None:
    """Do not report a missing reading as zero errors."""
    name = "BSH.Common.Status.ErrorCodesList"
    description = DeviceDescription(status=[EntityDescription(uid=1, name=name)])
    appliance = await mock_homeconnect_appliance(description=description)
    (sensor,) = get_available_entities(appliance)["sensor"]
    assert sensor.entity == name
    entity = Mock(enum=None)
    runtime = Mock()
    runtime.appliance.info = {"deviceID": "test"}
    runtime.appliance.entities = {name: entity}
    error_sensor = HCSensor(sensor, runtime)
    for codes in ([], ["E1", "E2"]):
        entity.value = {"length": len(codes), "list": codes}
        assert error_sensor.native_value == len(codes)
        assert error_sensor.extra_state_attributes == {"codes": codes}
    for value in (None, {}, {"list": "invalid"}):
        entity.value = value
        assert error_sensor.native_value is None
        assert error_sensor.extra_state_attributes == {"codes": None}
