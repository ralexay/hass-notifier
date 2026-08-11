# Default Provider Feature

The Universal Notifier integration supports a **default provider** feature that allows you to:

1. **Specify a provider once** - Mark a provider as "default"
2. **Use simpler automations** - Reference `provider: "default"` instead of a specific provider name
3. **Switch providers easily** - Change the default provider in configuration without updating any automations
4. **Fallback behavior** - If only one provider is configured, it's automatically used as default

## Why Use Default Provider?

### Before (without default provider)
```yaml
automation:
  - alias: "Motion Alert"
    trigger:
      platform: state
      entity_id: binary_sensor.motion
      to: "on"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"  # ← Hardcoded provider
        title: "Motion Detected"
        message: "Movement detected"

  - alias: "Temperature Alert"
    trigger:
      platform: numeric_state
      entity_id: sensor.temperature
      above: 30
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"  # ← Need to change all places
        title: "High Temperature"
        message: "Temperature is high"
```

**If you want to switch from Mattermost to Matrix:** You must update `provider: "mattermost_general"` to `provider: "matrix_alerts"` in every automation! 😞

### After (with default provider)
```yaml
automation:
  - alias: "Motion Alert"
    trigger:
      platform: state
      entity_id: binary_sensor.motion
      to: "on"
    action:
      service: notifier.send_message
      data:
        provider: "default"  # ← Uses default provider
        title: "Motion Detected"
        message: "Movement detected"

  - alias: "Temperature Alert"
    trigger:
      platform: numeric_state
      entity_id: sensor.temperature
      above: 30
    action:
      service: notifier.send_message
      data:
        provider: "default"  # ← Uses default provider
        title: "High Temperature"
        message: "Temperature is high"
```

**If you want to switch from Mattermost to Matrix:** Just change which provider is marked as default in the configuration! No automation changes needed! ✅

## How to Use

### Setup (UI)

1. **Add a provider** through Home Assistant UI:
   - Settings → Devices & Services → Create Integration
   - Search for "Universal Notifier"
   - Select provider type (Mattermost, Matrix, HASS)
   - Fill in provider details
   
2. **Mark as default:**
   - Check the "Set as default provider" checkbox during setup
   - Click "Create Integration"

3. **Use in automations:**
   ```yaml
   service: notifier.send_message
   data:
     provider: "default"
     title: "Alert"
     message: "Your message here"
   ```

### Setup (YAML)

If you're configuring via `configuration.yaml`:

```yaml
notifier:
  providers:
    - type: mattermost
      name: "mattermost_general"
      webhook_url: "https://your-mattermost.com/hooks/xxx"
      default: true  # ← Mark as default
```

Then in automations:
```yaml
service: notifier.send_message
data:
  provider: "default"
  message: "Uses mattermost_general provider"
```

## Switching Providers

### Scenario: Migration from Mattermost to Matrix

**Before Migration:**
```yaml
automation:
  - alias: "System Alert"
    trigger:
      platform: state
      entity_id: sensor.system_status
      to: "error"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"  # ← Currently using Mattermost
        title: "System Error"
        message: "System encountered an error"
```

**Step 1: Add Matrix provider and set as default**
- UI: Settings → Devices & Services → Create Integration → Universal Notifier
- Select "Matrix" provider
- Configure homeserver, user_id, password, room_id
- **Check "Set as default provider"** ✓
- Click Create

**Step 2: No automation changes needed!**
The automation still references `provider: "default"` and now uses Matrix! 🎉

```yaml
# No changes needed - automation works with Matrix now
automation:
  - alias: "System Alert"
    trigger:
      platform: state
      entity_id: sensor.system_status
      to: "error"
    action:
      service: notifier.send_message
      data:
        provider: "default"  # ← Now uses matrix provider automatically
        title: "System Error"
        message: "System encountered an error"
```

**Step 3: Remove old provider (optional)**
You can now remove the old Mattermost provider if no longer needed.

## Multiple Providers with Default

You can have multiple providers configured, with one marked as default:

```yaml
# Configuration example

# Providers registered:
# - "mattermost_general" (Mattermost webhook)
# - "matrix_alerts" (Matrix protocol)
# - "hass_mobile" (Home Assistant notify)

# Default provider is: "matrix_alerts"
```

### Usage:

```yaml
# Using default
service: notifier.send_message
data:
  provider: "default"        # ← Sends via matrix_alerts
  message: "Uses default"

# Using specific provider
service: notifier.send_message
data:
  provider: "mattermost_general"  # ← Sends via Mattermost (specific)
  message: "Uses Mattermost"

# Using another provider
service: notifier.send_message
data:
  provider: "hass_mobile"     # ← Sends via HASS notify (specific)
  message: "Uses HASS"
```

## Automatic Default (Single Provider)

If you only have **one provider configured**, it's automatically used as default:

```yaml
# Only one provider: "mattermost_general"

automation:
  - alias: "My Automation"
    action:
      service: notifier.send_message
      data:
        message: "This works!"
        # provider can be omitted or set to "default"
        # Either way, mattermost_general will be used
```

Both of these work:
```yaml
# Option 1: Explicit default
service: notifier.send_message
data:
  provider: "default"
  message: "Message"

# Option 2: Omit provider (auto-defaults to only configured provider)
service: notifier.send_message
data:
  message: "Message"
  # provider not specified, uses only configured provider
```

## Error Handling

### No default configured and provider not specified

```yaml
service: notifier.send_message
data:
  message: "Where should this go?"
  # No provider specified, no default configured
  # → Error: "No provider specified and no default provider configured"
```

**Solution:** Either specify a provider name or set a default provider.

### Provider not found

```yaml
service: notifier.send_message
data:
  provider: "nonexistent_provider"
  message: "This provider doesn't exist"
  # → Error: "Provider not found: nonexistent_provider"
```

**Solution:** Check the provider name spelling. Use the exact name you gave it during setup.

## Best Practices

### 1. Use "default" in automations
```yaml
# ✅ Good - flexible, easy to change
service: notifier.send_message
data:
  provider: "default"
  message: "..."

# ❌ Avoid - hardcoded, requires manual updates to switch
service: notifier.send_message
data:
  provider: "mattermost_general"
  message: "..."
```

### 2. Name providers clearly
```yaml
# ✅ Good - clear purpose
provider_name: "mattermost_general"
provider_name: "matrix_alerts"
provider_name: "hass_mobile"

# ❌ Unclear - confusing
provider_name: "notifier1"
provider_name: "notifier2"
```

### 3. Set one as default
```yaml
# ✅ Good - one primary provider
# Configure Mattermost as default
# Use "default" in most automations
# Use specific provider names only when needed

# ❌ Confusing - unclear which is primary
# Multiple providers, none marked as default
# Must specify provider name in every automation
```

### 4. Document your setup
```yaml
# In comments, document which provider is default
automation:
  - alias: "System Alerts"
    # Sends via default provider (Mattermost)
    # To switch: change default provider in config
    action:
      service: notifier.send_message
      data:
        provider: "default"
        message: "..."
```

## Advanced: Changing Default Provider

### Via UI
1. Settings → Devices & Services → Notifier
2. Click on the integration entry
3. Select the provider you want as default
4. Save

### Via YAML
If using YAML configuration:

```yaml
notifier:
  default_provider: "matrix_alerts"
  providers:
    - type: mattermost
      name: "mattermost_general"
      webhook_url: "..."
    
    - type: matrix
      name: "matrix_alerts"
      homeserver: "..."
      # This provider is now the default
```

## Related

- [README.md](README.md) - Integration overview
- [EXAMPLES.md](EXAMPLES.md) - More automation examples
- [QUICKSTART.md](QUICKSTART.md) - Getting started
