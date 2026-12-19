"""Select a discovered trap and bind it to a single config entry."""

import voluptuous as vol

from homeassistant import config_entries
from homeassistant.components import bluetooth
from homeassistant.const import CONF_ADDRESS, CONF_NAME

from .protocol import DOMAIN, parse


class GoodnatureConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Configure a BLE trap without pairing."""

    VERSION = 1

    async def async_step_import(self, user_input):
        await self.async_set_unique_id("local_receiver")
        self._abort_if_unique_id_configured()
        return self.async_create_entry(
            title=user_input[CONF_NAME], data={"receiver": True}
        )

    async def async_step_bluetooth(self, discovery_info):
        if parse(discovery_info) is None:
            return self.async_abort(reason="unsupported")
        await self.async_set_unique_id(discovery_info.address)
        self._abort_if_unique_id_configured()
        self.context["title_placeholders"] = {"address": discovery_info.address}
        return await self.async_step_confirm()

    async def async_step_confirm(self, user_input=None):
        if user_input is not None:
            return self._create(self.unique_id)
        return self.async_show_form(
            step_id="confirm",
            description_placeholders={"address": self.unique_id},
        )

    async def async_step_user(self, user_input=None):
        addresses = sorted({
            info.address
            for info in bluetooth.async_discovered_service_info(self.hass, connectable=False)
            if parse(info) is not None
        } - self._async_current_ids())
        if not addresses:
            return self.async_abort(reason="no_devices_found")
        if user_input and user_input[CONF_ADDRESS] in addresses:
            address = user_input[CONF_ADDRESS]
            await self.async_set_unique_id(address)
            self._abort_if_unique_id_configured()
            return self._create(address)
        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({vol.Required(CONF_ADDRESS): vol.In(addresses)}),
        )

    def _create(self, address):
        return self.async_create_entry(
            title=f"Goodnature {address[-5:]}", data={CONF_ADDRESS: address}
        )
