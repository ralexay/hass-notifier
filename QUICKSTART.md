# Quick Start Guide (5 Minutes)

Get up and running with Universal Notifier in 5 minutes!

## Prerequisites

- Home Assistant running and accessible
- For Mattermost: Webhook URL
- For Matrix: Homeserver URL, username, password, room ID
- For HASS: (Nothing extra needed!)

---

## ⚡ Step 1: Add Integration (1 minute)

1. Open Home Assistant → **Settings → Devices & Services → Integrations**
2. Click **Create Integration** (bottom right)
3. Search for **"Universal Notifier"**
4. Click it → **Create**

✅ Integration added! (with 0 providers initially)

---

## 🔧 Step 2: Add Your First Provider (2-3 minutes)

Click **Universal Notifier → Configure** (gear icon)

### For Mattermost:

1. **"Add/Edit/Remove Providers"** → **"Add New Provider"** → **"Mattermost"**
2. Fill in:
   ```
   Provider Name: mattermost_general
   Webhook URL: https://your-mattermost.com/hooks/xxx
   Username: (leave blank or enter a name)
   Icon URL: (leave blank)
   ```
3. Click **Next** → Test runs → ✅ Added!

### For Matrix:

1. **"Add/Edit/Remove Providers"** → **"Add New Provider"** → **"Matrix"**
2. Fill in:
   ```
   Provider Name: matrix_alerts
   Homeserver URL: https://matrix.org
   User ID: @yourbot:matrix.org
   Password: your_password
   Room ID: !xxxxx:matrix.org
   ```
3. Click **Next** → Test runs → ✅ Added!

### For Home Assistant Notify:

1. **"Add/Edit/Remove Providers"** → **"Add New Provider"** → **"HASS"**
2. Fill in:
   ```
   Provider Name: hass_mobile
   ```
3. Click **Next** → ✅ Added!

---

## 🎯 Step 3: Set as Default (1 minute)

1. Click **Universal Notifier → Configure**
2. Select **"Set Default Provider"**
3. Choose the provider you just added
4. Click **Submit** → ✅ Default set!

---

## ✅ Test It!

Go to **Developer Tools → Services** and send a test message:

1. Service: **notifier.send_message**
2. Service Data:
   ```yaml
   provider: default
   title: "Test"
   message: "Universal Notifier works!"
   ```
3. Click **Call Service**

You should see the message appear in Mattermost, Matrix, or your phone!

---

## 🚀 Create an Automation

Go to **Automations & Scenes → Create Automation** and add:

```yaml
automation:
  - alias: "Test Notification"
    trigger:
      platform: time
      at: "10:00:00"
    action:
      service: notifier.send_message
      data:
        provider: default
        title: "Alert"
        message: "This is a test message"
```

That's it! Your first automation is working!

---

## 🎁 Why Use `provider: "default"`?

✨ You can now:
- Add multiple providers through the UI
- Switch which one is default without editing YAML
- Keep all automations using `provider: "default"`
- Change notification service anytime!

---

## 📚 Learn More

- **Provider Management:** [UI_CONFIGURATION.md](UI_CONFIGURATION.md) - Complete guide to adding/editing/removing providers
- **More Examples:** [EXAMPLES.md](EXAMPLES.md) - Real-world automation examples
- **Architecture:** [ARCHITECTURE.md](ARCHITECTURE.md) - How it works internally
- **Installation:** [INSTALL.md](INSTALL.md) - Detailed installation steps

---

## 🆘 Troubleshooting

| Issue | Fix |
|-------|-----|
| Provider add fails | Check credentials/URL, try again |
| Automation fails | Use exact provider name, check it exists |
| No UI appearing | Refresh browser (F5) |

---

**Next:** Read [UI_CONFIGURATION.md](UI_CONFIGURATION.md) to master provider management! 🎉
