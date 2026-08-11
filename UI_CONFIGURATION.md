# UI Configuration Guide - Universal Notifier

## Overview

The Universal Notifier integration now provides a complete **web UI-based configuration system** for managing all notification providers. All setup and configuration happens through Home Assistant's web interface - no YAML configuration needed!

## Initial Setup (One-Time)

### Step 1: Add the Integration

1. Open Home Assistant
2. Go to **Settings → Devices & Services → Integrations**
3. Click **Create Integration** (or the **+** button)
4. Search for **"Universal Notifier"**
5. Click **Universal Notifier**
6. Click **Create** on the next screen

✅ **That's it!** The integration is now installed (with zero providers initially).

### Step 2: Manage Providers

The real magic happens in the **Options Flow**. After creating the integration:

1. Go to **Settings → Devices & Services → Integrations**
2. Find **Universal Notifier** in the list
3. Click on it
4. Click the **⚙️ Configure** button (top right)

This opens the **Provider Management Panel**.

---

## Provider Management Panel

### Main Menu

When you open the configuration screen, you see two options:

```
┌─────────────────────────────────┐
│ Universal Notifier              │
│                                 │
│ ➤ Add/Edit/Remove Providers     │
│ ➤ Set Default Provider          │
│                                 │
│ Current default: matrix_alerts  │
└─────────────────────────────────┘
```

---

## Adding a Provider

### Step 1: Choose Provider Type

1. Go to **Universal Notifier → Configure**
2. Select **"Add/Edit/Remove Providers"**
3. Select **"Add New Provider"**
4. Choose provider type:
   - **Mattermost** - For Mattermost webhooks
   - **Matrix** - For Matrix protocol
   - **HASS** - For Home Assistant notify service

### Step 2: Configure Provider Settings

#### Mattermost

```
Provider Name: mattermost_general
Webhook URL: https://mattermost.example.com/hooks/xxx
Username: (optional) Home Assistant Bot
Icon URL: (optional) https://example.com/icon.png
```

**After filling in:**
- Click **Next**
- Integration tests the connection
- ✅ If successful, provider is added!
- ❌ If failed, check your webhook URL

#### Matrix

```
Provider Name: matrix_alerts
Homeserver URL: https://matrix.example.com
User ID: @hass:matrix.example.com
Password: your_password_here
Room ID: !roomid:matrix.example.com
```

**After filling in:**
- Click **Next**
- Integration tests the connection
- ✅ If successful, provider is added!
- ❌ If failed, check your credentials

#### Home Assistant Notify

```
Provider Name: hass_mobile
```

**That's it!** No connection test needed (uses built-in HASS notify service).

---

## Editing an Existing Provider

### Modify Provider Settings

1. Go to **Universal Notifier → Configure**
2. Select **"Add/Edit/Remove Providers"**
3. Select **"Edit Existing Provider"**
4. Choose which provider to edit from the list
5. Update the settings (all fields pre-filled with current values)
6. Click **Next**
7. ✅ Provider updated!

**Use cases:**
- Change webhook URL (provider maintenance)
- Update credentials (password changed)
- Rename provider (e.g., "mattermost_general" → "mattermost_main")

---

## Removing a Provider

### Delete a Provider

1. Go to **Universal Notifier → Configure**
2. Select **"Add/Edit/Remove Providers"**
3. Select **"Remove Provider"**
4. Choose which provider to remove
5. Click **Submit**
6. ✅ Provider removed!

**Note:** If the removed provider was marked as default, the default is automatically cleared.

---

## Setting Default Provider

### Why Default Provider Matters

Instead of hardcoding provider names in automations:

❌ **Before:**
```yaml
automation:
  - alias: "Motion Alert"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"  # ← Hardcoded
```

Switch providers = Update every automation!

✅ **After:**
```yaml
automation:
  - alias: "Motion Alert"
    action:
      service: notifier.send_message
      data:
        provider: "default"  # ← Smart!
```

Switch providers = Just change config!

### How to Set Default

1. Go to **Universal Notifier → Configure**
2. Select **"Set Default Provider"**
3. Choose from the list of configured providers
4. Click **Submit**
5. ✅ Default set!

**Display:**
The provider management panel shows your current default:
```
Current default: matrix_alerts
```

### Using Default in Automations

In any automation or script, use:

```yaml
service: notifier.send_message
data:
  provider: "default"
  message: "Your message"
```

The service will use whichever provider you marked as default in configuration.

---

## Complete UI Workflow Example

### Scenario: Add Mattermost, Then Add Matrix

**Step 1: Initial Setup**
- Go to **Settings → Devices & Services → Integrations**
- Create **Universal Notifier** integration
- Now 0 providers configured

**Step 2: Add Mattermost**
- Click **Universal Notifier → Configure**
- Select **"Add/Edit/Remove Providers"**
- Select **"Add New Provider"**
- Choose **"Mattermost"**
- Fill in: name, webhook URL, username
- Click **Next**
- ✅ Mattermost added

**Step 3: Add Matrix**
- Click **Universal Notifier → Configure**
- Select **"Add/Edit/Remove Providers"**
- Select **"Add New Provider"**
- Choose **"Matrix"**
- Fill in: name, homeserver, user ID, password, room ID
- Click **Next**
- ✅ Matrix added

**Step 4: Set Default**
- Click **Universal Notifier → Configure**
- Select **"Set Default Provider"**
- Choose **"matrix_alerts"** (or "mattermost_general")
- Click **Submit**
- ✅ Default set!

**Result:** 2 providers configured, 1 marked as default. Ready to use!

---

## Common Tasks

### Change Which Provider is Default

1. **Universal Notifier → Configure**
2. **"Set Default Provider"**
3. Select new default
4. ✅ Done! All automations using "default" now use the new provider

### Rename a Provider

1. **Universal Notifier → Configure**
2. **"Add/Edit/Remove Providers"**
3. **"Edit Existing Provider"**
4. Select provider to rename
5. Change the "Provider Name" field
6. Click **Next**
7. ✅ Renamed!

### Disable a Provider

1. **Universal Notifier → Configure**
2. **"Add/Edit/Remove Providers"**
3. **"Remove Provider"**
4. Select provider to remove
5. ✅ Removed!

(Re-add it anytime using "Add New Provider")

### Migrate from One Provider to Another

**Scenario:** Currently using Mattermost, want to switch to Matrix

1. **Add new Matrix provider** with "Set Default Provider" → Done
2. All automations using `provider: "default"` now use Matrix!
3. **Remove old Mattermost provider** when ready
4. ✅ Complete migration with no automation changes!

---

## Automation Examples

### Send to Default Provider

```yaml
automation:
  - alias: "Motion Detected"
    trigger:
      platform: state
      entity_id: binary_sensor.front_door
      to: "on"
    action:
      service: notifier.send_message
      data:
        provider: "default"
        title: "Security Alert"
        message: "Motion detected at front door"
```

### Send to Specific Provider

```yaml
automation:
  - alias: "Backup Alert (Always Matrix)"
    trigger:
      platform: time
      at: "03:00:00"
    action:
      service: notifier.send_message
      data:
        provider: "matrix_alerts"  # Specific provider
        title: "Backup Complete"
        message: "Daily backup finished successfully"
```

### Send to Default, with Fallback Option

```yaml
automation:
  - alias: "Important Alert"
    trigger:
      platform: state
      entity_id: sensor.critical_system
      to: "error"
    action:
      - service: notifier.send_message
        data:
          provider: "default"
          title: "CRITICAL"
          message: "System error detected"
```

---

## Troubleshooting

### Provider Not Appearing After Adding

**Problem:** Added provider but it doesn't show in the list

**Solution:**
1. Check **Integration Status** - Look for any error messages
2. **Re-save Configuration** - Go back to Configure and just click Next
3. **Check Connection** - If using Mattermost/Matrix, verify credentials

### "Connection Test Failed" Error

**Mattermost:**
- Verify webhook URL is correct
- Check if Mattermost server is accessible
- Ensure webhook hasn't been revoked

**Matrix:**
- Check homeserver URL
- Verify username and password
- Ensure user has access to the specified room
- Check if user is actually in the room

**HASS:**
- Should not fail - built-in notify service
- If it fails, check Home Assistant notify service setup

### Can't Change Default

**Problem:** The "Set Default Provider" option doesn't appear

**Solution:**
- Make sure at least one provider is configured
- After adding a provider, wait a few seconds before configuring
- Refresh the page: Press F5

### Provider Works, but Automations Say "Provider Not Found"

**Problem:** Automation fails with "Provider not found: myname"

**Causes:**
- Provider name is case-sensitive
- You're using the wrong provider name
- Provider was deleted

**Solution:**
1. Go to **Universal Notifier → Configure**
2. Check the exact provider name in the provider list
3. Use that exact name in automation

---

## FAQ

**Q: Do I need YAML configuration anymore?**
A: No! Everything is done through the UI. YAML is completely optional.

**Q: Can I have multiple providers?**
A: Yes! Add as many as you want through the UI.

**Q: Can I use multiple defaults?**
A: No, only one default at a time. But automations can use specific provider names.

**Q: What happens if I delete the default provider?**
A: Default is automatically cleared. Set a new default through the UI.

**Q: Can I migrate from old YAML setup?**
A: If you were using YAML before, manually add your providers through the UI.

**Q: Can I edit a provider's name?**
A: Yes! Use the Edit Provider option and change the name.

**Q: What if I want to use a provider without making it default?**
A: Just reference its specific name in automations: `provider: "mattermost_general"`

---

## Summary

✨ **UI Configuration Advantages:**

- ✅ No need to edit YAML files
- ✅ Connection testing before saving
- ✅ Easy provider switching
- ✅ Default provider for simplified automations
- ✅ Add/Edit/Remove providers anytime
- ✅ Visual feedback and error messages
- ✅ All in one place: **Settings → Devices & Services → Integrations**

🚀 **Ready to configure?**

1. **Add** Universal Notifier integration
2. **Add** your first provider
3. **Set** it as default
4. **Use** `provider: "default"` in automations

That's it! Enjoy seamless notification provider management! 🎉
