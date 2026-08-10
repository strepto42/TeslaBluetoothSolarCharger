"""Tests for config-entry update handling."""
from datetime import timedelta
from unittest.mock import AsyncMock, MagicMock

import pytest

from custom_components.tesla_solar_charger import async_options_update_listener


@pytest.mark.asyncio
async def test_runtime_update_does_not_reload(mock_hass, mock_config_entry):
    coordinator = MagicMock()
    coordinator.entry_data_snapshot = dict(mock_config_entry.data)
    coordinator.entry_title_snapshot = mock_config_entry.title
    coordinator.async_request_refresh = AsyncMock()
    mock_config_entry.runtime_data = coordinator
    mock_config_entry.options = {
        **mock_config_entry.options,
        "update_interval_seconds": 45,
    }

    await async_options_update_listener(mock_hass, mock_config_entry)

    mock_hass.config_entries.async_reload.assert_not_called()
    assert coordinator.update_interval == timedelta(seconds=45)
    coordinator.async_request_refresh.assert_awaited_once()


@pytest.mark.asyncio
async def test_structural_update_reloads(mock_hass, mock_config_entry):
    coordinator = MagicMock()
    coordinator.entry_data_snapshot = dict(mock_config_entry.data)
    coordinator.entry_title_snapshot = mock_config_entry.title
    coordinator.async_request_refresh = AsyncMock()
    mock_config_entry.runtime_data = coordinator
    mock_config_entry.data = {
        **mock_config_entry.data,
        "production_sensor": "sensor.new_production",
    }
    mock_hass.config_entries.async_reload = AsyncMock()

    await async_options_update_listener(mock_hass, mock_config_entry)

    mock_hass.config_entries.async_reload.assert_awaited_once_with(
        mock_config_entry.entry_id
    )
    coordinator.async_request_refresh.assert_not_called()
