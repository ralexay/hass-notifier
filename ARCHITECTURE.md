# Architecture Overview

## System Design

The Universal Notifier integration uses a **modular provider-based architecture** that allows switching between different notification services seamlessly.

```
┌─────────────────────────────────────────────────────────────────┐
│                    Home Assistant Instance                      │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Automation / Service Call                              │   │
│  │  service: notifier.send_message                         │   │
│  │  data:                                                  │   │
│  │    provider: "mattermost_general"                       │   │
│  │    title: "Alert"                                       │   │
│  │    message: "Something happened"                        │   │
│  │    data: {...}                                          │   │
│  └────────────────────┬────────────────────────────────────┘   │
│                       │                                          │
│  ┌────────────────────▼────────────────────────────────────┐   │
│  │     Integration Entry Point (__init__.py)              │   │
│  │  - Service Registration                                │   │
│  │  - Entry Point Initialization                          │   │
│  │  - Provider Lifecycle Management                       │   │
│  └────────────────────┬────────────────────────────────────┘   │
│                       │                                          │
│  ┌────────────────────▼────────────────────────────────────┐   │
│  │     Service Handler (handle_send_message)              │   │
│  │  - Validates input                                     │   │
│  │  - Looks up provider from registry                     │   │
│  │  - Delegates to provider                               │   │
│  │  - Error handling                                      │   │
│  └────────────────────┬────────────────────────────────────┘   │
│                       │                                          │
│  ┌────────────────────▼────────────────────────────────────┐   │
│  │     Provider Registry                                  │   │
│  │  ┌──────────────────────────────────────────────────┐ │   │
│  │  │ "mattermost_general" → MattermostProvider        │ │   │
│  │  │ "matrix_alerts"      → MatrixProvider            │ │   │
│  │  │ "hass_mobile"        → HassProvider              │ │   │
│  │  └──────────────────────────────────────────────────┘ │   │
│  └────────────────────┬────────────────────────────────────┘   │
│                       │                                          │
│          ┌────────────┴────────────┬──────────────┐             │
│          │                         │              │             │
│  ┌───────▼─────────┐   ┌──────────▼────────┐  ┌──▼───────────┐ │
│  │ Mattermost      │   │ Matrix            │  │ HASS         │ │
│  │ Provider        │   │ Provider          │  │ Provider     │ │
│  │                 │   │                   │  │              │ │
│  │ - validate()    │   │ - validate()      │  │ - validate() │ │
│  │ - send()        │   │ - send()          │  │ - send()     │ │
│  │ - test_conn()   │   │ - test_conn()     │  │ - test_conn()│ │
│  │ - close()       │   │ - close()         │  │ - close()    │ │
│  └──────┬──────────┘   └─────────┬─────────┘  └──┬───────────┘ │
│         │                        │               │             │
└─────────┼────────────────────────┼───────────────┼─────────────┘
          │                        │               │
          │                        │               │
┌─────────▼──────┐    ┌────────────▼─────┐  ┌─────▼──────────┐
│  Mattermost    │    │  Matrix Server   │  │ Home Assistant │
│  Webhook API   │    │  (matrix.org)    │  │ Notify Service │
└────────────────┘    └──────────────────┘  └────────────────┘
```

## Component Hierarchy

```
notifier/
├── __init__.py                 # Integration setup & service handlers
├── config_flow.py             # Configuration UI flow
├── const.py                   # Constants, enums, config keys
├── errors.py                  # Custom exceptions
├── manifest.json              # Integration metadata
├── strings.json               # UI translations
└── providers/
    ├── __init__.py           # Provider exports
    ├── base.py               # Abstract base provider class
    ├── mattermost.py         # Mattermost implementation
    ├── matrix.py             # Matrix implementation
    └── hass.py               # HASS built-in implementation
```

## Data Flow

### 1. **Configuration Phase**

```
User Input (Web UI)
    ↓
config_flow.py: async_step_[provider_type]()
    ↓
Provider.validate_config()  ← Check config is valid
    ↓
Provider.test_connection()  ← Test connectivity
    ↓
Store in ConfigEntry.data
    ↓
async_setup_entry() - Load providers into registry
```

### 2. **Message Send Phase**

```
Automation/Script
    ↓
Service call: notifier.send_message
    ↓
handle_send_message() service handler
    ↓
Lookup provider from registry
    ↓
Provider.send_message()
    ├─→ Format message
    ├─→ Make API call
    └─→ Handle response
    ↓
Return result / raise error
    ↓
Automation continues or fails
```

## Class Hierarchy

```
BaseNotificationProvider (Abstract Base)
├── MattermostProvider
│   └── Uses: aiohttp, webhook API
├── MatrixProvider
│   └── Uses: matrix-client.py library
└── HassProvider
    └── Uses: Home Assistant notify service
```

## Provider Interface Contract

Every provider must implement:

```python
class BaseNotificationProvider(ABC):
    
    def __init__(self, config: Dict[str, Any], name: str):
        """Initialize with config and name"""
        pass
    
    @abstractmethod
    def validate_config(self) -> None:
        """Raise NotifierConfigError if invalid"""
        pass
    
    @abstractmethod
    async def send_message(
        self,
        message: str,
        title: Optional[str] = None,
        data: Optional[Dict[str, Any]] = None,
    ) -> None:
        """Send message, raise NotifierMessageError on failure"""
        pass
    
    @abstractmethod
    async def test_connection(self) -> bool:
        """Test connectivity, return True/False"""
        pass
    
    async def close(self) -> None:
        """Optional: cleanup resources"""
        pass
```

## Configuration Entry Structure

```python
ConfigEntry(
    domain="notifier",
    data={
        "provider": {
            "type": "mattermost|matrix|hass",
            "name": "provider_instance_name",
            # type-specific fields
            "webhook_url": "...",        # for mattermost
            "homeserver": "...",         # for matrix
            # etc.
        }
    }
)
```

## Service Call Structure

```python
ServiceCall(
    domain="notifier",
    service="send_message",
    data={
        "provider": "mattermost_general",  # Required
        "message": "Hello World",           # Required
        "title": "Optional Title",          # Optional
        "data": {                           # Optional
            "key1": "value1",
            "key2": "value2"
        }
    }
)
```

## Error Handling Chain

```
Provider Implementation
    ↓
Specific Exception (NotifierConnectionError, NotifierAuthenticationError, etc.)
    ↓
Service Handler
    ↓
Logs error
    ↓
Raises HomeAssistantError to caller
    ↓
Automation handles error or fails gracefully
```

## Extension Points

### Adding a new provider:

1. Create `providers/slack.py` with `SlackProvider(BaseNotificationProvider)`
2. Add constants to `const.py`
3. Add config flow step to `config_flow.py`
4. Add UI strings to `strings.json`
5. Register in `__init__.py._create_provider()`

### Customizing behavior:

- Override `validate_config()` for validation logic
- Override `send_message()` for sending logic
- Override `test_connection()` for connectivity testing
- Override `close()` for cleanup

## Async/Await Pattern

All I/O operations are async:

```python
# Correct - async operation
async def send_message(...):
    async with aiohttp.ClientSession() as session:
        async with session.post(url, json=data) as resp:
            ...

# In service handler
await provider.send_message(message, title, data)
```

## State Management

```
Home Assistant
├── hass.data['notifier']
│   ├── entry_id_1
│   │   ├── providers
│   │   │   ├── "mattermost_general" → MattermostProvider instance
│   │   │   └── "matrix_alerts" → MatrixProvider instance
│   │   └── entry → ConfigEntry reference
│   └── entry_id_2
│       ├── providers
│       │   └── "hass_mobile" → HassProvider instance
│       └── entry → ConfigEntry reference
```

Providers are kept alive for the duration of the integration and closed when:
- Home Assistant stops
- Integration is unloaded
- Configuration entry is deleted

## Performance Considerations

- Providers are instantiated once at startup
- Provider instances are cached and reused
- Network calls are async (non-blocking)
- Connection tests have reasonable timeouts
- Error handling prevents cascading failures
