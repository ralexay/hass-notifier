# Example Configurations

## Setup

Add the integration through Home Assistant UI or use the configuration files below.

## YAML Configuration

Place these in your `configuration.yaml`:

```yaml
# Single provider setup
notifier:
  providers:
    - type: mattermost
      name: "mattermost_general"
      webhook_url: "https://your-mattermost.com/hooks/xxx"
```

## Example Service Calls

### Send to Default Provider (Recommended)

This is the recommended approach - use "default" so you can switch providers without updating automations!

```yaml
service: notifier.send_message
data:
  provider: "default"
  title: "Alert"
  message: "This is a test message"
```

### Send to Specific Provider

If you need to send to a specific provider:

```yaml
service: notifier.send_message
data:
  provider: "mattermost_general"
  title: "Alert"
  message: "This message goes to Mattermost"
```

### Send to Matrix

```yaml
service: notifier.send_message
data:
  provider: "matrix_alerts"
  title: "System Alert"
  message: "Your system needs attention"
```

### Send to HASS Notify

```yaml
service: notifier.send_message
data:
  provider: "hass_mobile"
  title: "Notification"
  message: "This goes to your mobile app"
```

### Send with Additional Data

```yaml
service: notifier.send_message
data:
  provider: "mattermost_general"
  title: "Sensor Alert"
  message: "Temperature is high"
  data:
    temperature: "35°C"
    location: "Living Room"
    status: "Critical"
```

## Automation Examples

### On Motion Detection

```yaml
automation:
  - alias: "Notify on Motion"
    trigger:
      platform: state
      entity_id: binary_sensor.living_room_motion
      to: "on"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"
        title: "Motion Detected"
        message: "Motion detected in living room"
        data:
          sensor: "living_room_motion"
          timestamp: "{{ now() }}"
```

### On Temperature Alert

```yaml
automation:
  - alias: "Temperature Alert"
    trigger:
      platform: numeric_state
      entity_id: sensor.outdoor_temperature
      above: 35
    action:
      service: notifier.send_message
      data:
        provider: "matrix_alerts"
        title: "High Temperature Alert"
        message: "Outdoor temperature is {{ states('sensor.outdoor_temperature') }}°C"
        data:
          location: "Outdoor"
          threshold: "35°C"
```

### On Failed Automation

```yaml
automation:
  - alias: "Script Error Handler"
    trigger:
      platform: event
      event_type: call_service
      event_data:
        domain: script
    condition:
      template: "{{ trigger.event.data.service_data.error is defined }}"
    action:
      service: notifier.send_message
      data:
        provider: "hass_mobile"
        title: "Script Error"
        message: "{{ trigger.event.data.service_data.error }}"
```

### Daily Status Report

```yaml
automation:
  - alias: "Daily Status Report"
    trigger:
      platform: time
      at: "08:00:00"
    action:
      service: notifier.send_message
      data:
        provider: "mattermost_general"
        title: "Daily Status Report"
        message: |
          Morning Status:
          - System: Online
          - Sensors: {{ states | selectattr('state', 'eq', 'unavailable') | list | length }} unavailable
          - Automations: All running
        data:
          uptime: "{{ state_attr('homeassistant.home_assistant', 'uptime') }}"
```

## Python Script Examples

### Send from Python Script

```python
# Save as `scripts/send_notification.py`

data = {
    "provider": "mattermost_general",
    "title": "Python Notification",
    "message": f"Temperature is {hass.states.get('sensor.temperature').state}°C",
    "data": {
        "timestamp": str(datetime.datetime.now()),
        "source": "python_script"
    }
}

hass.services.call("notifier", "send_message", data)
```

### Conditional Multi-Provider Notification

```python
# Call different providers based on severity
severity = data.get("severity", "low")

provider_map = {
    "low": "hass_mobile",
    "medium": "matrix_alerts",
    "high": "mattermost_general",
}

provider = provider_map.get(severity, "hass_mobile")

hass.services.call("notifier", "send_message", {
    "provider": provider,
    "title": data.get("title"),
    "message": data.get("message"),
})
```

## Node-RED Integration

```json
{
  "id": "notifier_example",
  "type": "api-call-service",
  "z": "flow_id",
  "name": "Send Notification",
  "server": "home_assistant_server",
  "version": 5,
  "debugenabled": false,
  "domain": "notifier",
  "service": "send_message",
  "areaSelector": {},
  "deviceSelector": {},
  "entitySelector": {},
  "data": "{\"provider\":\"msg.provider\",\"title\":\"msg.title\",\"message\":\"msg.message\"}",
  "dataType": "jsonata",
  "mergeContext": "",
  "mustacheAltTags": false,
  "outputProperties": [],
  "queue": "none",
  "x": 400,
  "y": 100,
  "wires": [[]]
}
```
