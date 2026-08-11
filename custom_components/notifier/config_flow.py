"""Config flow for Universal Notifier integration."""

from typing import Any, Dict, Optional

import voluptuous as vol
from homeassistant import config_entries
from homeassistant.core import HomeAssistant
from homeassistant.data_entry_flow import FlowResult

from .const import (
    CONF_DEFAULT_PROVIDER,
    CONF_HOMESERVER,
    CONF_ICON_URL,
    CONF_PASSWORD,
    CONF_PROVIDER_NAME,
    CONF_PROVIDER_TYPE,
    CONF_PROVIDERS,
    CONF_ROOM_ID,
    CONF_USER_ID,
    CONF_WEBHOOK_URL,
    CONF_USERNAME,
    DOMAIN,
    PROVIDER_TYPES,
    PROVIDER_TYPE_HASS,
    PROVIDER_TYPE_MATRIX,
    PROVIDER_TYPE_MATTERMOST,
)
from .errors import NotifierConfigError
from .providers import HassProvider, MatrixProvider, MattermostProvider


class NotifierConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    """Config flow for Universal Notifier."""

    VERSION = 1

    async def async_step_user(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle initial step - create integration entry."""
        if user_input is not None:
            # Create a single config entry for all providers
            # Providers are configured via options flow
            return self.async_create_entry(
                title="Universal Notifier",
                data={CONF_PROVIDERS: {}, CONF_DEFAULT_PROVIDER: None},
            )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema({}),
            description_placeholders={
                "setup": "Configure notification providers in the next step"
            },
        )



class NotifierOptionsFlow(config_entries.OptionsFlow):
    """Options flow for managing providers."""

    def __init__(self, config_entry: config_entries.ConfigEntry) -> None:
        """Initialize options flow."""
        self.config_entry = config_entry
        self.provider_to_edit: Optional[str] = None

    async def async_step_init(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Handle options menu."""
        return self.async_show_menu(
            step_id="init",
            menu_options=[
                "manage_providers",
                "set_default_provider",
            ],
            description_placeholders={
                "current_default": self._get_current_default_display()
            },
        )

    def _get_current_default_display(self) -> str:
        """Get display string for current default provider."""
        default = self.config_entry.data.get(CONF_DEFAULT_PROVIDER)
        if default:
            return f"Current default: {default}"
        return "No default provider set"

    async def async_step_manage_providers(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Show provider management options."""
        providers = self.config_entry.data.get(CONF_PROVIDERS, {})
        
        menu_options = ["add_provider"]
        
        if providers:
            menu_options.extend(["edit_provider", "remove_provider"])

        return self.async_show_menu(
            step_id="manage_providers",
            menu_options=menu_options,
            description_placeholders={
                "provider_count": f"Configured providers: {len(providers)}"
            },
        )

    async def async_step_add_provider(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Select provider type to add."""
        if user_input is not None:
            self.context["provider_type"] = user_input[CONF_PROVIDER_TYPE]
            return await self._async_step_provider_config("new")

        return self.async_show_form(
            step_id="add_provider",
            data_schema=vol.Schema(
                {
                    vol.Required(CONF_PROVIDER_TYPE): vol.In(PROVIDER_TYPES),
                }
            ),
        )

    async def async_step_edit_provider(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Select provider to edit."""
        providers = self.config_entry.data.get(CONF_PROVIDERS, {})
        
        if not providers:
            return self.async_abort(reason="no_providers")

        if user_input is not None:
            provider_name = user_input["provider_to_edit"]
            self.provider_to_edit = provider_name
            provider_config = providers[provider_name]
            provider_type = provider_config.get(CONF_PROVIDER_TYPE)
            self.context["provider_type"] = provider_type
            return await self._async_step_provider_config(provider_name)

        provider_names = list(providers.keys())
        
        return self.async_show_form(
            step_id="edit_provider",
            data_schema=vol.Schema(
                {
                    vol.Required("provider_to_edit"): vol.In(provider_names),
                }
            ),
        )

    async def async_step_remove_provider(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Select provider to remove."""
        providers = self.config_entry.data.get(CONF_PROVIDERS, {})
        
        if not providers:
            return self.async_abort(reason="no_providers")

        if user_input is not None:
            provider_name = user_input["provider_to_remove"]
            
            # Remove provider
            new_providers = dict(providers)
            del new_providers[provider_name]
            
            # Clear default if it was the removed provider
            default = self.config_entry.data.get(CONF_DEFAULT_PROVIDER)
            new_default = default if default != provider_name else None
            
            # Update config entry
            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data={
                    **self.config_entry.data,
                    CONF_PROVIDERS: new_providers,
                    CONF_DEFAULT_PROVIDER: new_default,
                },
            )
            
            return self.async_abort(reason="provider_removed")

        provider_names = list(providers.keys())
        
        return self.async_show_form(
            step_id="remove_provider",
            data_schema=vol.Schema(
                {
                    vol.Required("provider_to_remove"): vol.In(provider_names),
                }
            ),
        )

    async def async_step_set_default_provider(
        self, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Set the default provider."""
        providers = self.config_entry.data.get(CONF_PROVIDERS, {})
        
        if not providers:
            return self.async_abort(reason="no_providers")

        if user_input is not None:
            default_provider = user_input.get("default_provider")
            
            # Update config entry
            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data={
                    **self.config_entry.data,
                    CONF_DEFAULT_PROVIDER: default_provider,
                },
            )
            
            return self.async_abort(reason="default_provider_set")

        provider_names = list(providers.keys())
        provider_names.insert(0, "")  # Option to unset default
        
        return self.async_show_form(
            step_id="set_default_provider",
            data_schema=vol.Schema(
                {
                    vol.Required("default_provider"): vol.In(provider_names),
                }
            ),
        )

    async def _async_step_provider_config(
        self, provider_name: str
    ) -> FlowResult:
        """Route to provider-specific configuration."""
        provider_type = self.context.get("provider_type")
        
        if provider_type == PROVIDER_TYPE_MATTERMOST:
            return await self.async_step_mattermost(provider_name)
        elif provider_type == PROVIDER_TYPE_MATRIX:
            return await self.async_step_matrix(provider_name)
        elif provider_type == PROVIDER_TYPE_HASS:
            return await self.async_step_hass(provider_name)

        return self.async_abort(reason="unknown_provider")

    async def async_step_mattermost(
        self, provider_name: str, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Configure Mattermost provider."""
        errors = {}
        
        # Get existing config if editing
        existing_config = {}
        if provider_name != "new":
            providers = self.config_entry.data.get(CONF_PROVIDERS, {})
            if provider_name in providers:
                existing_config = dict(providers[provider_name])

        if user_input is not None:
            try:
                config = {
                    CONF_PROVIDER_TYPE: PROVIDER_TYPE_MATTERMOST,
                    CONF_PROVIDER_NAME: user_input.get(CONF_PROVIDER_NAME),
                    CONF_WEBHOOK_URL: user_input.get(CONF_WEBHOOK_URL),
                    CONF_USERNAME: user_input.get(CONF_USERNAME, ""),
                    CONF_ICON_URL: user_input.get(CONF_ICON_URL, ""),
                }

                # Test the provider
                provider = MattermostProvider(config, config[CONF_PROVIDER_NAME])
                if not await provider.test_connection():
                    errors["base"] = "connection_failed"
                else:
                    await provider.close()
                    
                    # Update providers dict
                    providers = self.config_entry.data.get(CONF_PROVIDERS, {})
                    new_providers = dict(providers)
                    new_name = config[CONF_PROVIDER_NAME]
                    
                    # If editing and name changed, remove old entry
                    if provider_name != "new" and provider_name != new_name and provider_name in new_providers:
                        del new_providers[provider_name]
                    
                    new_providers[new_name] = config
                    
                    # Update config entry
                    self.hass.config_entries.async_update_entry(
                        self.config_entry,
                        data={
                            **self.config_entry.data,
                            CONF_PROVIDERS: new_providers,
                        },
                    )
                    
                    return self.async_abort(reason="provider_added")

            except NotifierConfigError as err:
                errors["base"] = "invalid_config"
            except Exception as err:
                _LOGGER.error("Error testing provider: %s", err)
                errors["base"] = "connection_failed"

        return self.async_show_form(
            step_id="mattermost",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_PROVIDER_NAME,
                        default=existing_config.get(CONF_PROVIDER_NAME, ""),
                    ): str,
                    vol.Required(
                        CONF_WEBHOOK_URL,
                        default=existing_config.get(CONF_WEBHOOK_URL, ""),
                    ): str,
                    vol.Optional(
                        CONF_USERNAME,
                        default=existing_config.get(CONF_USERNAME, ""),
                    ): str,
                    vol.Optional(
                        CONF_ICON_URL,
                        default=existing_config.get(CONF_ICON_URL, ""),
                    ): str,
                }
            ),
            errors=errors,
            description_placeholders={
                "action": "Edit" if provider_name != "new" else "Add",
            },
        )

    async def async_step_matrix(
        self, provider_name: str, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Configure Matrix provider."""
        errors = {}
        
        # Get existing config if editing
        existing_config = {}
        if provider_name != "new":
            providers = self.config_entry.data.get(CONF_PROVIDERS, {})
            if provider_name in providers:
                existing_config = dict(providers[provider_name])

        if user_input is not None:
            try:
                config = {
                    CONF_PROVIDER_TYPE: PROVIDER_TYPE_MATRIX,
                    CONF_PROVIDER_NAME: user_input.get(CONF_PROVIDER_NAME),
                    CONF_HOMESERVER: user_input.get(CONF_HOMESERVER),
                    CONF_USER_ID: user_input.get(CONF_USER_ID),
                    CONF_PASSWORD: user_input.get(CONF_PASSWORD),
                    CONF_ROOM_ID: user_input.get(CONF_ROOM_ID),
                }

                # Test the provider
                provider = MatrixProvider(config, config[CONF_PROVIDER_NAME])
                if not await provider.test_connection():
                    errors["base"] = "connection_failed"
                else:
                    await provider.close()
                    
                    # Update providers dict
                    providers = self.config_entry.data.get(CONF_PROVIDERS, {})
                    new_providers = dict(providers)
                    new_name = config[CONF_PROVIDER_NAME]
                    
                    # If editing and name changed, remove old entry
                    if provider_name != "new" and provider_name != new_name and provider_name in new_providers:
                        del new_providers[provider_name]
                    
                    new_providers[new_name] = config
                    
                    # Update config entry
                    self.hass.config_entries.async_update_entry(
                        self.config_entry,
                        data={
                            **self.config_entry.data,
                            CONF_PROVIDERS: new_providers,
                        },
                    )
                    
                    return self.async_abort(reason="provider_added")

            except NotifierConfigError as err:
                errors["base"] = "invalid_config"
            except Exception as err:
                _LOGGER.error("Error testing provider: %s", err)
                errors["base"] = "connection_failed"

        return self.async_show_form(
            step_id="matrix",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_PROVIDER_NAME,
                        default=existing_config.get(CONF_PROVIDER_NAME, ""),
                    ): str,
                    vol.Required(
                        CONF_HOMESERVER,
                        default=existing_config.get(CONF_HOMESERVER, ""),
                    ): str,
                    vol.Required(
                        CONF_USER_ID,
                        default=existing_config.get(CONF_USER_ID, ""),
                    ): str,
                    vol.Required(
                        CONF_PASSWORD,
                        default=existing_config.get(CONF_PASSWORD, ""),
                    ): str,
                    vol.Required(
                        CONF_ROOM_ID,
                        default=existing_config.get(CONF_ROOM_ID, ""),
                    ): str,
                }
            ),
            errors=errors,
            description_placeholders={
                "action": "Edit" if provider_name != "new" else "Add",
            },
        )

    async def async_step_hass(
        self, provider_name: str, user_input: Optional[Dict[str, Any]] = None
    ) -> FlowResult:
        """Configure HASS provider."""
        errors = {}
        
        # Get existing config if editing
        existing_config = {}
        if provider_name != "new":
            providers = self.config_entry.data.get(CONF_PROVIDERS, {})
            if provider_name in providers:
                existing_config = dict(providers[provider_name])

        if user_input is not None:
            config = {
                CONF_PROVIDER_TYPE: PROVIDER_TYPE_HASS,
                CONF_PROVIDER_NAME: user_input.get(CONF_PROVIDER_NAME),
            }

            # Update providers dict
            providers = self.config_entry.data.get(CONF_PROVIDERS, {})
            new_providers = dict(providers)
            new_name = config[CONF_PROVIDER_NAME]
            
            # If editing and name changed, remove old entry
            if provider_name != "new" and provider_name != new_name and provider_name in new_providers:
                del new_providers[provider_name]
            
            new_providers[new_name] = config
            
            # Update config entry
            self.hass.config_entries.async_update_entry(
                self.config_entry,
                data={
                    **self.config_entry.data,
                    CONF_PROVIDERS: new_providers,
                },
            )
            
            return self.async_abort(reason="provider_added")

        return self.async_show_form(
            step_id="hass",
            data_schema=vol.Schema(
                {
                    vol.Required(
                        CONF_PROVIDER_NAME,
                        default=existing_config.get(CONF_PROVIDER_NAME, ""),
                    ): str,
                }
            ),
            errors=errors,
            description_placeholders={
                "action": "Edit" if provider_name != "new" else "Add",
            },
        )


import logging
_LOGGER = logging.getLogger(__name__)

