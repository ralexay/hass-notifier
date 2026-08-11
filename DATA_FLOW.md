# Integration Data Flow & Message Flow Diagrams

## Complete Message Flow Diagram

```
┌──────────────────────────────────────────────────────────────────────────┐
│                        HOME ASSISTANT INSTANCE                           │
├──────────────────────────────────────────────────────────────────────────┤
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │ AUTOMATION / SCRIPT / DEVELOPER TOOLS                             │ │
│  │ ┌──────────────────────────────────────────────────────────────┐  │ │
│  │ │ service: notifier.send_message                              │  │ │
│  │ │ data:                                                        │  │ │
│  │ │   provider: "mattermost_general"                            │  │ │
│  │ │   title: "Alert Title"                                      │  │ │
│  │ │   message: "Message content"                                │  │ │
│  │ │   data:                                                      │  │ │
│  │ │     sensor: "temperature"                                   │  │ │
│  │ │     value: "25°C"                                            │  │ │
│  │ └──────────────────────────────────────────────────────────────┘  │ │
│  └────────────────┬───────────────────────────────────────────────────┘ │
│                   │ ServiceCall dispatched                              │
│  ┌────────────────▼───────────────────────────────────────────────────┐ │
│  │ SERVICE HANDLER (notifier.send_message)                           │ │
│  │ • Validates input (provider exists, message not empty)            │ │
│  │ • Extracts: provider, message, title, data                        │ │
│  │ • Looks up provider from registry                                 │ │
│  │ • Calls: provider.send_message()                                  │ │
│  └────────────────┬───────────────────────────────────────────────────┘ │
│                   │ Provider instance found                             │
│  ┌────────────────▼───────────────────────────────────────────────────┐ │
│  │ PROVIDER REGISTRY (hass.data['notifier'][entry_id])               │ │
│  │ ┌──────────────────────────────────────────────────────────────┐  │ │
│  │ │ "mattermost_general" → MattermostProvider instance          │  │ │
│  │ │   ├─ config: {webhook_url: "...", username: "..."}         │  │ │
│  │ │   └─ methods: send_message(), test_connection(), close()   │  │ │
│  │ │                                                              │  │ │
│  │ │ "matrix_alerts" → MatrixProvider instance                  │  │ │
│  │ │   ├─ config: {homeserver: "...", user_id: "..."}          │  │ │
│  │ │   └─ methods: send_message(), test_connection(), close()   │  │ │
│  │ │                                                              │  │ │
│  │ │ "hass_mobile" → HassProvider instance                       │  │ │
│  │ │   ├─ config: {}                                             │  │ │
│  │ │   └─ methods: send_message(), test_connection(), close()   │  │ │
│  │ └──────────────────────────────────────────────────────────────┘  │ │
│  └────────────────┬───────────────────────────────────────────────────┘ │
│                   │ provider.send_message() called                      │
│      ┌────────────┼───────────────┬─────────────────┐                  │
│      │            │               │                 │                  │
│  ┌───▼────┐ ┌─────▼──────┐ ┌─────▼──────┐   (similar)                │
│  │Mattermost   Matrix        HASS                                      │
│  │Provider     Provider      Provider                                  │
│  └───┬────┘ └─────┬──────┘ └─────┬──────┘                             │
│      │            │               │                                    │
│      │ Format msg │ Format msg    │ Format msg                        │
│      │            │               │                                    │
│      ▼            ▼               ▼                                    │
│  ┌─────────────────────────────────────────────────────────────────┐ │
│  │ EXTERNAL SERVICES                                               │ │
│  └─────────────────────────────────────────────────────────────────┘ │
│      ▲            ▲               ▲                                    │
│      │ HTTP       │ Matrix        │ HA Notify Service                 │
│      │ POST       │ Protocol      │                                    │
│      │            │               │                                    │
└──────┼────────────┼───────────────┼────────────────────────────────────┘
       │            │               │
       │            │               │
   ┌───▼──────┐ ┌───▼──────┐   ┌────▼───────┐
   │ Mattermost   Matrix.org    Home Assistant
   │ Webhook     Homeserver      Mobile App
   │ Endpoint                    Notify Service
   └──────────┘ └──────────┘   └─────────────┘
```


## Initialization Flow (on Home Assistant Startup)

```
Home Assistant Starts
    ↓
Load Custom Components
    ↓
Find 'notifier' domain
    ↓
Load custom_components/notifier/manifest.json
    ↓
Load custom_components/notifier/__init__.py
    ↓
For each ConfigEntry in 'notifier' domain:
    │
    ├─→ Call async_setup_entry()
    │   ├─→ Create hass.data['notifier'][entry_id]
    │   ├─→ For each provider in entry.data['providers']:
    │   │   ├─→ Call _create_provider(provider_type, config)
    │   │   ├─→ Provider.__init__() runs
    │   │   ├─→ Provider.validate_config() checks config validity
    │   │   └─→ Store provider in registry
    │   │
    │   └─→ Register service: notifier.send_message
    │       └─→ Sets up handle_send_message as handler
    │
    └─→ Integration ready to accept service calls

✅ Integration Ready
   Provider instances cached in hass.data
   Service handler registered
```


## Configuration Flow (User Setup)

```
User: Settings → Devices & Services → Create Integration
    ↓
Search for "Universal Notifier"
    ↓
Click "Create Integration" (config_flow.py activated)
    ↓
async_step_user() → Shows provider type selection
    ↓
User selects provider type (Mattermost/Matrix/HASS)
    ↓
Routes to provider-specific step:
    │
    ├─ async_step_mattermost()
    │  ├─ Show form: name, webhook_url, username, icon_url
    │  ├─ On submit:
    │  │  ├─ Create MattermostProvider instance
    │  │  ├─ Call validate_config() - validates webhook_url exists
    │  │  ├─ Call test_connection() - verifies webhook works
    │  │  └─ If successful → Create ConfigEntry
    │  │
    ├─ async_step_matrix()
    │  ├─ Show form: name, homeserver, user_id, password, room_id
    │  ├─ On submit:
    │  │  ├─ Create MatrixProvider instance
    │  │  ├─ Call validate_config() - validates all required fields
    │  │  ├─ Call test_connection() - attempts login
    │  │  └─ If successful → Create ConfigEntry
    │  │
    └─ async_step_hass()
       ├─ Show form: name
       └─ On submit → Create ConfigEntry
           (no validation needed)

ConfigEntry created and stored
    ↓
async_setup_entry() called immediately
    ↓
✅ Provider ready to receive messages
```


## Provider Execution Flow (Example: Sending Message)

```
User sends message via service call
    ↓
Service handler gets: provider="mattermost_general", message="..."
    ↓
Lookup provider from registry → MattermostProvider instance
    ↓
Call provider.send_message(message, title, data)
    ↓
MattermostProvider.send_message():
    │
    ├─ Try:
    │  ├─ Build payload via _build_payload()
    │  │  ├─ Include title: "**{title}**\n{message}"
    │  │  ├─ Format data as attachments if provided
    │  │  └─ Add username and icon_url
    │  │
    │  ├─ Create aiohttp session with timeout
    │  │
    │  ├─ POST to webhook_url with payload
    │  │
    │  └─ Check response status
    │     ├─ If 200-201: Success ✅
    │     └─ If other: Raise NotifierMessageError
    │
    └─ Except:
       ├─ ConnectionError → Raise NotifierConnectionError
       ├─ HTTPError → Raise NotifierMessageError
       └─ Other → Raise NotifierMessageError

Service handler returns result
    ↓
✅ Message delivery complete / ❌ Error logged
```


## Error Handling Hierarchy

```
Exception occurs in provider
    ↓
Provider raises custom exception:
    │
    ├─ NotifierConfigError
    │  └─ Raised during validation
    │     (e.g., missing webhook_url)
    │
    ├─ NotifierConnectionError
    │  └─ Raised when can't reach service
    │     (e.g., network timeout, invalid URL)
    │
    ├─ NotifierAuthenticationError
    │  └─ Raised when auth fails
    │     (e.g., wrong Matrix password)
    │
    └─ NotifierMessageError
       └─ Raised when message send fails
          (e.g., webhook returns 400)

Service handler catches exception
    ↓
Logs error with context
    ↓
Raises HomeAssistantError for caller
    ↓
Automation handles error / Home Assistant logs it
    ↓
User can check logs: Settings → System → Logs
```


## Provider Lifecycle

```
CREATION
   │
   ├─→ __init__(config, name)
   │   ├─ Store config and name
   │   └─ Call validate_config()
   │       └─ Raises NotifierConfigError if invalid
   │
   └─→ Provider ready

USAGE (multiple times)
   │
   ├─→ send_message()
   │   ├─ Format message
   │   ├─ Make API call
   │   └─ Return/raise result
   │
   └─→ async_call send_message() again...

TESTING
   │
   └─→ test_connection()
       ├─ Try to reach service
       └─ Return True/False

SHUTDOWN
   │
   └─→ close()
       ├─ Close connections
       ├─ Release resources
       └─ Provider cleanup complete
```


## Configuration Storage Hierarchy

```
Home Assistant Config
│
└─ .homeassistant/
   │
   ├─ configuration.yaml (optional YAML config)
   │
   └─ .storage/
      │
      └─ core.config_entries (JSON)
         │
         └─ "notifier" entries
            │
            ├─ entry_id: "abc123"
            │  ├─ domain: "notifier"
            │  ├─ data:
            │  │  └─ provider:
            │  │     ├─ type: "mattermost"
            │  │     ├─ name: "mattermost_general"
            │  │     ├─ webhook_url: "..."
            │  │     ├─ username: "..."
            │  │     └─ icon_url: "..."
            │  │
            │  └─ metadata:
            │     ├─ disabled: false
            │     └─ created: timestamp
            │
            └─ entry_id: "def456"
               ├─ domain: "notifier"
               ├─ data:
               │  └─ provider:
               │     ├─ type: "matrix"
               │     ├─ name: "matrix_alerts"
               │     ├─ homeserver: "..."
               │     ├─ user_id: "..."
               │     ├─ password: "..."
               │     └─ room_id: "..."
               │
               └─ metadata:
                  ├─ disabled: false
                  └─ created: timestamp
```


## Type Safety & Validation

```
Configuration Input (from UI)
    ↓
Voluptuous Schema Validation
    ├─ Check required fields exist
    ├─ Validate field types
    └─ Convert types if needed
    ↓
Provider.__init__() called
    ↓
provider.validate_config()
    ├─ Check business logic constraints
    ├─ Verify webhook URL format
    ├─ Verify credentials format
    └─ Raise NotifierConfigError if invalid
    ↓
provider.test_connection()
    ├─ Actually test connectivity
    ├─ Verify credentials work
    └─ Return True/False
    ↓
✅ Config validated and tested
   ConfigEntry created
```
