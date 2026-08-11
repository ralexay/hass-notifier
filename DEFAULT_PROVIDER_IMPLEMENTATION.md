# Default Provider Feature - Implementation Summary

## What's New ✨

The Universal Notifier integration now supports a **default provider** feature that allows you to:

1. **Mark a provider as default** during setup
2. **Use `provider: "default"` in automations** instead of hardcoded provider names
3. **Switch providers seamlessly** without updating any automations
4. **Fallback automatically** if only one provider is configured

## Problem Solved

### Before (without default provider):
```yaml
automation:
  - alias: "Motion Alert"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"  # Hardcoded!
        message: "Motion detected"

  - alias: "Temperature Alert"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"  # Hardcoded!
        message: "Temperature alert"
```

**If you want to switch to Matrix:** Update `provider: "mattermost_general"` → `provider: "matrix_alerts"` in **every automation** 😞

### After (with default provider):
```yaml
automation:
  - alias: "Motion Alert"
    action:
      service: notifier.send_message
      data:
        provider: "default"  # Smart!
        message: "Motion detected"

  - alias: "Temperature Alert"
    action:
      service: notifier.send_message
      data:
        provider: "default"  # Smart!
        message: "Temperature alert"
```

**If you want to switch to Matrix:** Just change which provider is marked as default in configuration. No automation changes needed! ✅

## Files Changed/Added

### Code Changes

**1. `custom_components/notifier/const.py`**
```python
# New constants added:
CONF_DEFAULT_PROVIDER = "default_provider"
CONF_FALLBACK_PROVIDERS = "fallback_providers"
PROVIDER_KEYWORD_DEFAULT = "default"
```

**2. `custom_components/notifier/__init__.py`**
```python
# New function added:
def _resolve_default_provider(entry: ConfigEntry) -> Optional[str]:
    """Resolve default provider from entry configuration."""
    # Implementation uses CONF_DEFAULT_PROVIDER from entry.data
    # Falls back to only configured provider if alone
    # Returns None if no default configured

# Modified:
async def _handle_send_message():
    # Now resolves "default" keyword to actual provider
    # Uses _resolve_default_provider() if provider not specified or is "default"
    # Raises error if no provider specified and no default configured
```

**3. `custom_components/notifier/config_flow.py`**
```python
# Added to all three provider steps (Mattermost, Matrix, HASS):
vol.Optional("set_default", default=False): bool,

# Each step now stores default preference:
if user_input.get("set_default"):
    entry_data[CONF_DEFAULT_PROVIDER] = user_input.get(CONF_PROVIDER_NAME)
```

**4. `custom_components/notifier/strings.json`**
```json
// Added to all provider config steps:
"set_default": "Set as default provider"

// Updated service description:
"provider": "Name of the notification provider to use. Use 'default' to use the default provider"
```

**5. `tests/test_notifier.py`**
```python
# New test class added:
class TestDefaultProvider:
    # test_resolve_default_provider_configured()
    # test_resolve_default_provider_single_provider()
    # test_resolve_default_provider_none()
    
# New async tests:
# test_send_message_with_default_keyword()
# test_send_message_no_provider_with_default()
```

### Documentation Changes

**1. `DEFAULT_PROVIDER.md` (NEW FILE)** ⭐
Comprehensive guide covering:
- Why use default provider
- How to set it up via UI
- How to use it in automations
- How to switch providers
- Multiple providers with default
- Automatic default (single provider)
- Error handling
- Best practices

**2. Updated existing documentation:**

**`README.md`**
- Added default provider to features list
- Updated service call section to show `provider: "default"`
- Added reference to DEFAULT_PROVIDER.md

**`QUICKSTART.md`**
- Updated Step 3 to use `provider: default`
- Updated all automation examples to use `provider: default`
- Added note about "Set as default provider" checkbox

**`EXAMPLES.md`**
- First example now uses `provider: default` (recommended)
- Subsequent examples show specific provider names

**`PROJECT_SUMMARY.md`**
- Updated file count to 24 files
- Updated line count to ~5,000 lines
- Added default provider info to features
- Updated documentation list to include DEFAULT_PROVIDER.md

## How It Works

### Setup (User Perspective)

1. **Add provider with default checkbox:**
   - Settings → Devices & Services → Create Integration
   - Select provider type (Mattermost/Matrix/HASS)
   - Fill in provider details
   - **Check "Set as default provider"** ✓
   - Click Create

2. **Use in automations:**
   ```yaml
   service: notifier.send_message
   data:
     provider: "default"  # ← Automatically uses the marked default
     message: "Your message"
   ```

3. **Switch providers:**
   - Add new provider with default checkbox ✓
   - All automations automatically use the new provider!
   - Old provider can be removed if no longer needed

### Implementation Details

**Resolution Flow:**
```
Service call with provider parameter
    ↓
Is provider "default" or not specified?
    ↓
Yes → Call _resolve_default_provider(entry)
    ↓
Check entry.data[CONF_DEFAULT_PROVIDER]
    ↓
If set → Use it
If not set → Use only configured provider (if alone)
If multiple and no default → Raise error
    ↓
Use resolved provider name to fetch provider instance
```

## Configuration Storage

```python
ConfigEntry.data = {
    "provider": {
        "type": "mattermost",
        "name": "mattermost_general",
        "webhook_url": "...",
        ...
    },
    "default_provider": "mattermost_general"  # ← NEW!
}
```

## Backwards Compatibility

✅ **100% backwards compatible!**

- Existing automations with explicit provider names still work
- Existing configurations without default provider still work
- Default only applies if explicitly set or as fallback for single provider
- No breaking changes to existing code

## Test Coverage

Added comprehensive tests for:
- ✅ Resolving default provider when configured
- ✅ Resolving default when only one provider
- ✅ Handling no default provider
- ✅ Sending message with "default" keyword
- ✅ Sending message without provider (uses default)
- ✅ Error when no provider and no default

## Usage Examples

### Simple Setup
```yaml
# Only one provider - automatically default
service: notifier.send_message
data:
  provider: "default"  # Works!
  message: "Message"
```

### Provider Switching
```yaml
# Original setup with Mattermost as default
service: notifier.send_message
data:
  provider: "default"
  message: "Uses Mattermost"

# Later: Add Matrix as new default
# → All automations now use Matrix automatically!
```

### Multiple Providers
```yaml
# 3 providers configured, Matrix is default
service: notifier.send_message
data:
  provider: "default"         # Uses Matrix
  message: "Via default"

service: notifier.send_message
data:
  provider: "mattermost_general"  # Specific provider
  message: "Via Mattermost"

service: notifier.send_message
data:
  provider: "hass_mobile"     # Specific provider
  message: "Via HASS"
```

## Documentation Structure

```
📖 For Users:
   DEFAULT_PROVIDER.md         ← How to use the feature
   QUICKSTART.md               ← Updated with examples
   EXAMPLES.md                 ← Updated with examples
   README.md                   ← Overview

🏗️ For Developers:
   DEVELOPMENT.md              ← Extending the integration
   ARCHITECTURE.md             ← System design
   DATA_FLOW.md                ← Message flow

📋 Reference:
   PROJECT_STRUCTURE.md        ← File structure
   FILE_TREE.md                ← Directory tree
   PROJECT_SUMMARY.md          ← Complete overview
```

## Error Handling

### Scenario: No provider specified, no default configured
```yaml
service: notifier.send_message
data:
  message: "Where should this go?"
```
**Error:** `No provider specified and no default provider configured`

**Solution:** Either:
- Specify a provider name: `provider: "mattermost_general"`
- Set a default provider in configuration

### Scenario: Provider not found
```yaml
service: notifier.send_message
data:
  provider: "nonexistent"
  message: "This won't work"
```
**Error:** `Provider not found: nonexistent`

**Solution:** Check provider name spelling (case-sensitive)

## Migration Guide

**If you have existing automations:**

1. **Option 1: Keep current behavior**
   - Automations with explicit provider names work as-is
   - No changes needed

2. **Option 2: Use default provider**
   - Update automations: `provider: "mattermost_general"` → `provider: "default"`
   - Mark provider as default in config
   - Future provider switches just need config change

3. **Recommended: Gradual migration**
   - Update new automations to use `provider: "default"`
   - Gradually update existing automations
   - Benefit from provider switching without config changes

## Benefits Summary

✨ **Flexibility** - Easily switch notification providers
✨ **Maintainability** - Update provider in one place, all automations use it
✨ **Simplicity** - Shorter automation code with `provider: "default"`
✨ **Safety** - Explicit error if provider not available
✨ **Backwards Compatible** - Old automations still work

---

**Ready to use?** Check out [DEFAULT_PROVIDER.md](DEFAULT_PROVIDER.md) for detailed examples and best practices!
