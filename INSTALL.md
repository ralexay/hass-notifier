# Installation Guide

## Prerequisites

- Home Assistant 2023.12 or later
- YAML editing capabilities (for manual configuration)
- Network access to your notification service providers

## Installation Methods

### Method 1: Manual Installation

1. **Locate your custom_components directory:**
   ```
   <config>
   ├── automations.yaml
   ├── configuration.yaml
   ├── custom_components/  ← This folder
   ├── scenes.yaml
   └── ...
   ```

2. **Create the notifier integration folder:**
   ```bash
   mkdir -p custom_components/notifier
   ```

3. **Copy all files from the repository:**
   ```bash
   cd /path/to/repository
   cp -r custom_components/notifier/* <HA_CONFIG>/custom_components/notifier/
   ```

4. **Restart Home Assistant:**
   - Settings → System → Restart Home Assistant

5. **Add integration via UI:**
   - Settings → Devices & Services → Create Automation
   - Search for "Universal Notifier"

### Method 2: HACS Installation (if published)

1. Open HACS
2. Click "Integrations"
3. Click the menu (three dots) → "Custom repositories"
4. Add `https://github.com/yourusername/hass-notifier` with category "Integration"
5. Find "Universal Notifier" and click Install
6. Restart Home Assistant

## Configuration

### Via Web UI (Recommended)

1. Go to **Settings → Devices & Services**
2. Click **Create Integration** or **Add Integration**
3. Search for "Universal Notifier"
4. Follow the configuration wizard for each provider

### Via configuration.yaml

Add to your `configuration.yaml`:

```yaml
notifier:
  providers:
    - type: mattermost
      name: "mattermost_general"
      webhook_url: "https://your-mattermost.com/hooks/xxx"
      username: "Home Assistant"
      icon_url: "https://www.home-assistant.io/images/favicon-192x192.png"
```

Then restart Home Assistant.

## Provider Configuration

### Mattermost

**Requirements:**
- Incoming Webhook URL from Mattermost

**Get your webhook URL:**
1. Go to Mattermost → Integrations → Incoming Webhooks
2. Create a new webhook
3. Copy the URL

**Configuration:**
```yaml
notifier:
  providers:
    - type: mattermost
      name: "mattermost_general"
      webhook_url: "https://your-instance.com/hooks/xxx"
      username: "Home Assistant Bot"  # Optional
      icon_url: "https://example.com/icon.png"  # Optional
```

### Matrix

**Requirements:**
- Matrix homeserver URL
- User account (can be a bot account)
- Room ID where messages should be sent

**Get your credentials:**
1. Register on your Matrix server
2. Get your user ID (format: `@username:homeserver.org`)
3. Get the room ID (format: `!roomid:homeserver.org`)

**Configuration:**
```yaml
notifier:
  providers:
    - type: matrix
      name: "matrix_alerts"
      homeserver: "https://matrix.org"
      user_id: "@bot:matrix.org"
      password: "your_secure_password"
      room_id: "!roomid:matrix.org"
```

**Security Note:** Use a dedicated bot account for Home Assistant. Consider using environment variables for sensitive data:

```yaml
notifier:
  providers:
    - type: matrix
      name: "matrix_alerts"
      homeserver: !env_var MATRIX_HOMESERVER
      user_id: !env_var MATRIX_USER_ID
      password: !env_var MATRIX_PASSWORD
      room_id: !env_var MATRIX_ROOM_ID
```

Then set environment variables:
```bash
export MATRIX_HOMESERVER="https://matrix.org"
export MATRIX_USER_ID="@bot:matrix.org"
export MATRIX_PASSWORD="secure_password"
export MATRIX_ROOM_ID="!roomid:matrix.org"
```

### Home Assistant Built-in

**Requirements:**
- A configured notify service in Home Assistant

**Configuration:**
```yaml
notifier:
  providers:
    - type: hass
      name: "hass_mobile"
```

First, configure a notify service in Home Assistant:

```yaml
# For mobile app notifications
notify:
  - name: mobile_app
    platform: mobile_app
```

Or use an existing notify service configuration.

## Verification

### Test via Services

1. Go to **Developer Tools → Services**
2. Select **notifier.send_message**
3. Fill in the service call:
   ```yaml
   provider: "mattermost_general"  # Use your provider name
   title: "Test Title"
   message: "Test message from Home Assistant"
   ```
4. Click **Call Service**

### Check Logs

Go to **Settings → System → Logs** and look for:
```
Successfully sent message via mattermost_general
```

## Troubleshooting

### Integration not appearing

- Restart Home Assistant
- Check `configuration.yaml` for YAML syntax errors
- Look at logs: Settings → System → Logs

### Connection failed

- Verify webhook URL/credentials are correct
- Check your firewall allows outbound connections
- Test connectivity from your Home Assistant host
- Check provider service is online

### Message not sending

- Verify provider is loaded: `hass.data['notifier']`
- Check logs for specific error messages
- Test with simpler messages first
- Verify provider name in service call matches configuration

### For Matrix issues

- Verify homeserver URL is accessible
- Confirm user credentials are correct
- Check room ID format (should start with `!`)
- Ensure bot has permission to send messages in room

### For Mattermost issues

- Verify webhook URL is correct
- Check if webhook is active in Mattermost
- Verify team/channel still exists
- Test webhook with curl:
  ```bash
  curl -X POST -H 'Content-type: application/json' \
    --data '{"text":"Test"}' \
    YOUR_WEBHOOK_URL
  ```

## Support

For issues and questions:
- Check the [Examples](EXAMPLES.md) for usage patterns
- Read the [Development Guide](DEVELOPMENT.md) for extending
- Check Home Assistant logs for error details
- Open an issue on GitHub

## Next Steps

1. Create your first automation using `notifier.send_message`
2. Check [EXAMPLES.md](EXAMPLES.md) for automation patterns
3. Set up automations for your use cases
4. Consider adding notification data for more context
