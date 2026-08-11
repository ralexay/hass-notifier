# Complete Directory Tree

```
hass-notifier/
│
├── 📄 README.md                                 (Main documentation)
├── 📄 QUICKSTART.md                             (5-minute setup)
├── 📄 INSTALL.md                                (Detailed installation)
├── 📄 EXAMPLES.md                               (Usage examples)
├── 📄 DEVELOPMENT.md                            (Developer guide)
├── 📄 ARCHITECTURE.md                           (System design)
├── 📄 CHANGELOG.md                              (Version history)
├── 📄 PROJECT_STRUCTURE.md                      (File structure overview)
│
├── 📋 requirements.txt                          (Dev dependencies)
├── 🔒 .gitignore                                (Git ignore patterns)
│
└── custom_components/notifier/                  (Main integration)
    │
    ├── 🐍 __init__.py                           (1) Integration setup
    │   ├─ async_setup_entry()
    │   ├─ async_unload_entry()
    │   ├─ handle_send_message()
    │   └─ _create_provider()
    │
    ├── 🐍 config_flow.py                        (2) Configuration UI
    │   ├─ NotifierConfigFlow
    │   │  ├─ async_step_user()
    │   │  ├─ async_step_mattermost()
    │   │  ├─ async_step_matrix()
    │   │  └─ async_step_hass()
    │   └─ NotifierOptionsFlow
    │
    ├── 🐍 const.py                              (3) Constants
    │   ├─ DOMAIN = "notifier"
    │   ├─ PROVIDER_TYPE_* = enum
    │   ├─ CONF_* = configuration keys
    │   └─ SERVICE_* = service names
    │
    ├── 🐍 errors.py                             (4) Exceptions
    │   ├─ NotifierError (base)
    │   ├─ NotifierConfigError
    │   ├─ NotifierConnectionError
    │   ├─ NotifierAuthenticationError
    │   └─ NotifierMessageError
    │
    ├── 📋 manifest.json                         (5) Integration metadata
    │   ├─ domain: "notifier"
    │   ├─ version: "0.1.0"
    │   └─ requirements: [...]
    │
    ├── 📋 strings.json                          (6) UI strings & labels
    │   ├─ config.step[provider_type]
    │   ├─ error messages
    │   └─ service descriptions
    │
    └── providers/                               (7) Provider implementations
        │
        ├── 🐍 __init__.py
        │   └─ Exports: BaseNotificationProvider
        │                MattermostProvider
        │                MatrixProvider
        │                HassProvider
        │
        ├── 🐍 base.py                           (Abstract)
        │   └─ BaseNotificationProvider
        │      ├─ __init__()
        │      ├─ validate_config()              [abstract]
        │      ├─ send_message()                 [abstract]
        │      ├─ test_connection()              [abstract]
        │      └─ close()
        │
        ├── 🐍 mattermost.py                     (Webhook-based)
        │   └─ MattermostProvider
        │      ├─ uses: aiohttp
        │      ├─ webhook-based API
        │      ├─ rich message formatting
        │      └─ supports attachments
        │
        ├── 🐍 matrix.py                         (Matrix protocol)
        │   └─ MatrixProvider
        │      ├─ uses: matrix-client.py
        │      ├─ homeserver authentication
        │      ├─ room messaging
        │      └─ connection pooling
        │
        └── 🐍 hass.py                           (Built-in)
            └─ HassProvider
               ├─ delegates to hass notify
               ├─ works with existing services
               └─ minimal configuration
│
└── tests/                                       (Test suite)
    │
    └── 🐍 test_notifier.py
       ├─ TestMattermostProvider
       │  ├─ test_validate_config_missing_webhook()
       │  ├─ test_validate_config_valid()
       │  ├─ test_send_message()
       │  ├─ test_send_message_with_data()
       │  ├─ test_test_connection_success()
       │  ├─ test_test_connection_failure()
       │  ├─ test_build_payload_with_title()
       │  ├─ test_build_payload_without_title()
       │  └─ test_build_payload_with_data()
       │
       ├─ TestMatrixProvider
       │  ├─ test_validate_config_missing_fields()
       │  └─ test_validate_config_valid()
       │
       └─ Integration tests
          ├─ test_async_setup_entry()
          └─ test_send_message_service()


LEGEND:
========
📄  Documentation files
📋  Configuration/Metadata files
🐍  Python source files
🔒  Git files
(1) Numbers show load/execution order
```


## File Count Summary

```
Documentation files:     8 files
  - README.md
  - QUICKSTART.md
  - INSTALL.md
  - EXAMPLES.md
  - DEVELOPMENT.md
  - ARCHITECTURE.md
  - CHANGELOG.md
  - PROJECT_STRUCTURE.md

Integration files:      6 files
  - __init__.py
  - config_flow.py
  - const.py
  - errors.py
  - manifest.json
  - strings.json

Provider files:         5 files
  - providers/__init__.py
  - providers/base.py
  - providers/mattermost.py
  - providers/matrix.py
  - providers/hass.py

Test files:             1 file
  - tests/test_notifier.py

Configuration files:    3 files
  - requirements.txt
  - .gitignore
  - (manifest.json - counted above)

TOTAL:                 23 files
```


## Lines of Code Summary

```
Core Integration (~600 lines)
  - __init__.py:         ~130 lines
  - config_flow.py:      ~230 lines
  - const.py:            ~45 lines
  - errors.py:           ~30 lines

Providers (~650 lines)
  - base.py:             ~70 lines
  - mattermost.py:       ~160 lines
  - matrix.py:           ~150 lines
  - hass.py:             ~70 lines

Tests (~250 lines)
  - test_notifier.py:    ~250 lines

Documentation (~3000+ lines)
  - README.md:           ~100 lines
  - QUICKSTART.md:       ~200 lines
  - INSTALL.md:          ~250 lines
  - EXAMPLES.md:         ~350 lines
  - DEVELOPMENT.md:      ~400 lines
  - ARCHITECTURE.md:     ~400 lines
  - PROJECT_STRUCTURE.md: ~300 lines
  - CHANGELOG.md:        ~50 lines

TOTAL: ~4,500+ lines of code and documentation
```


## Installation Location

After user copies to Home Assistant, the structure becomes:

```
~/.homeassistant/
├── configuration.yaml
├── automations.yaml
└── custom_components/
    └── notifier/                  ← All files from custom_components/notifier/
        ├── __init__.py
        ├── config_flow.py
        ├── const.py
        ├── errors.py
        ├── manifest.json
        ├── strings.json
        └── providers/
            ├── __init__.py
            ├── base.py
            ├── mattermost.py
            ├── matrix.py
            └── hass.py
```


## Access Patterns

### Entry Point
```
Home Assistant → Integration Loader
    ↓
async_setup_entry() in __init__.py
    ↓
Load providers from ConfigEntry
    ↓
Register service: notifier.send_message
    ↓
Provider instances in hass.data['notifier'][entry_id]['providers']
```

### Service Call
```
Automation/Script
    ↓
notifier.send_message service call
    ↓
handle_send_message() in __init__.py
    ↓
Provider.send_message() → External Service
    ↓
Result to Home Assistant
```

### Configuration
```
Web UI (Settings → Devices & Services)
    ↓
config_flow.py
    ↓
Provider-specific step (async_step_mattermost, etc.)
    ↓
Validation & Test Connection
    ↓
Store in ConfigEntry.data
    ↓
Loaded on next setup
```
