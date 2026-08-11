# UI Navigation Guide - Visual Flows

## 🗺️ Complete Navigation Paths

### Path 1: Initial Setup

```
Settings
  └─ Devices & Services
      └─ Integrations
          └─ Create Integration (+ button)
              └─ Search "Universal Notifier"
                  └─ Click "Universal Notifier"
                      └─ Create (one click, no options)
                          ✅ Integration Ready!
```

**Time: 30 seconds**
**Result:** Integration installed with 0 providers

---

### Path 2: Add First Provider (Mattermost)

```
Settings
  └─ Devices & Services
      └─ Integrations
          └─ Find "Universal Notifier" in list
              └─ Click on it
                  └─ Configure (⚙️ button, top right)
                      └─ ┌──────────────────────────────┐
                          │ Main Menu:                   │
                          │ ➤ Add/Edit/Remove Providers │
                          │ ➤ Set Default Provider      │
                          └──────────────────────────────┘
                              └─ Click "Add/Edit/Remove Providers"
                                  └─ ┌─────────────────────┐
                                      │ Provider Menu:      │
                                      │ ➤ Add New Provider  │
                                      │ ➤ Edit Existing     │
                                      │ ➤ Remove Provider   │
                                      └─────────────────────┘
                                          └─ Click "Add New Provider"
                                              └─ ┌─────────────────────┐
                                                  │ Provider Type:      │
                                                  │ ○ Mattermost        │
                                                  │ ○ Matrix            │
                                                  │ ○ HASS              │
                                                  └─────────────────────┘
                                                      └─ Select "Mattermost"
                                                          └─ ┌──────────────────────────────┐
                                                              │ Mattermost Configuration:    │
                                                              │                              │
                                                              │ Provider Name:               │
                                                              │ [mattermost_general____]     │
                                                              │                              │
                                                              │ Webhook URL:                 │
                                                              │ [https://mm.example.com/..]  │
                                                              │                              │
                                                              │ Username: (optional)         │
                                                              │ [Home Assistant Bot____]     │
                                                              │                              │
                                                              │ Icon URL: (optional)         │
                                                              │ [___________________________]│
                                                              │                              │
                                                              │ [Next]                       │
                                                              └──────────────────────────────┘
                                                                  └─ Click Next
                                                                      └─ Connection testing...
                                                                          ✅ Provider Added!
                                                                          Redirect to menu
```

**Time: 2-3 minutes**
**Result:** 1 provider configured (mattermost_general)

---

### Path 3: Add Second Provider (Matrix)

```
Settings
  └─ Devices & Services
      └─ Universal Notifier
          └─ Configure
              └─ "Add/Edit/Remove Providers"
                  └─ "Add New Provider"
                      └─ Select "Matrix"
                          └─ Matrix Configuration Form
                              ├─ Provider Name: matrix_alerts
                              ├─ Homeserver: https://matrix.org
                              ├─ User ID: @hass:matrix.org
                              ├─ Password: ••••••••••
                              └─ Room ID: !xxx:matrix.org
                                  └─ Click Next
                                      └─ Connection testing...
                                          ✅ Provider Added!
```

**Time: 2-3 minutes**
**Result:** 2 providers configured (Mattermost + Matrix)

---

### Path 4: Set Default Provider

```
Settings
  └─ Devices & Services
      └─ Universal Notifier
          └─ Configure
              └─ ┌──────────────────────────────┐
                  │ Main Menu:                   │
                  │ ➤ Add/Edit/Remove Providers │
                  │ ➤ Set Default Provider      │
                  │                              │
                  │ Current default: (none)      │
                  └──────────────────────────────┘
                      └─ Click "Set Default Provider"
                          └─ ┌──────────────────────┐
                              │ Select Default:      │
                              │ ○ (empty/unset)      │
                              │ ● matrix_alerts      │
                              │ ○ mattermost_general │
                              │                      │
                              │ [Submit]             │
                              └──────────────────────┘
                                  └─ Click Submit
                                      ✅ Default Provider Set!
                                      Shows: "Current default: matrix_alerts"
```

**Time: 30 seconds**
**Result:** matrix_alerts is now default

---

### Path 5: Edit Existing Provider

```
Settings
  └─ Devices & Services
      └─ Universal Notifier
          └─ Configure
              └─ "Add/Edit/Remove Providers"
                  └─ "Edit Existing Provider"
                      └─ ┌──────────────────────────┐
                          │ Which provider to edit?  │
                          │ ○ matrix_alerts          │
                          │ ○ mattermost_general     │
                          └──────────────────────────┘
                              └─ Select "mattermost_general"
                                  └─ ┌──────────────────────────────┐
                                      │ Mattermost Configuration:    │
                                      │                              │
                                      │ Provider Name:               │
                                      │ [mattermost_general____]     │
                                      │                              │
                                      │ Webhook URL:                 │
                                      │ [https://mm.example.com/..]  │
                                      │                              │
                                      │ Username:                    │
                                      │ [Home Assistant Bot____]     │
                                      │                              │
                                      │ Icon URL:                    │
                                      │ [https://example.com/icon]   │
                                      │                              │
                                      │ [Next]                       │
                                      └──────────────────────────────┘
                                          └─ Modify URL to new value
                                              └─ Click Next
                                                  └─ Connection testing...
                                                      ✅ Provider Updated!
```

**Time: 1-2 minutes**
**Result:** Provider configuration updated

---

### Path 6: Remove Provider

```
Settings
  └─ Devices & Services
      └─ Universal Notifier
          └─ Configure
              └─ "Add/Edit/Remove Providers"
                  └─ "Remove Provider"
                      └─ ┌──────────────────────────┐
                          │ Which provider remove?   │
                          │ ○ matrix_alerts          │
                          │ ○ mattermost_general     │
                          └──────────────────────────┘
                              └─ Select "mattermost_general"
                                  └─ Click Submit
                                      ✅ Provider Removed!
                                      (Returns to main menu)
```

**Time: 30 seconds**
**Result:** Provider removed from configuration

---

## 🎯 Key Characteristics

### State Display
```
┌─────────────────────────────────────┐
│ Universal Notifier Configuration    │
├─────────────────────────────────────┤
│ Current Status:                      │
│ • 2 Providers Configured             │
│ • Current default: matrix_alerts     │
├─────────────────────────────────────┤
│ ➤ Add/Edit/Remove Providers         │
│ ➤ Set Default Provider              │
└─────────────────────────────────────┘
```

### Menu Structure (Hierarchical)
```
Main Menu (init)
├─ Manage Providers (manage_providers)
│  ├─ Add Provider
│  │  ├─ Provider Type Selection (add_provider)
│  │  └─ Configuration Form (mattermost/matrix/hass)
│  ├─ Edit Provider (edit_provider)
│  │  └─ Configuration Form
│  └─ Remove Provider (remove_provider)
└─ Set Default Provider (set_default_provider)
```

### Form Flow Pattern
```
Each provider configuration follows:
1. Select provider type or name (if editing/removing)
2. Fill in configuration details (if adding/editing)
3. Click Next/Submit
4. Connection test runs (if applicable)
5. Confirmation message
6. Return to previous menu
```

---

## 📊 Workflow Diagram

### Add Provider Workflow
```
User clicks "Configure"
    ↓
Shows Main Menu
    ↓
User selects "Add/Edit/Remove Providers"
    ↓
Shows provider management options
    ↓
User selects "Add New Provider"
    ↓
Shows provider type selector
    ↓
User selects provider type
    ↓
Shows provider configuration form
    ↓
User fills in details
    ↓
User clicks Next
    ↓
Integration tests connection
    ├─ Success: Store config, show success message
    └─ Failure: Show error, ask to retry
    ↓
Return to provider management menu
```

### Change Default Workflow
```
User clicks "Configure"
    ↓
Shows Main Menu
    ↓
User selects "Set Default Provider"
    ↓
Shows list of configured providers
    ↓
User selects new default
    ↓
User clicks Submit
    ↓
Integration updates default
    ↓
Show success message
    ↓
Return to Main Menu
    ↓
Display updated "Current default: xxx"
```

---

## ⌨️ Keyboard Navigation

All forms support standard web navigation:
- **Tab** - Move between fields
- **Enter** - Submit form
- **Backspace** - Go back (on some screens)
- **Arrow Keys** - Select radio buttons/options

---

## 🎨 Visual Elements

### Button Types
- **Next** - Proceed to next step
- **Submit** - Confirm selection/save changes
- **Create** - (Initial setup only)

### Input Types
- **Text Input** - For provider name, URLs, credentials
- **Radio Buttons** - For selections (provider type, default provider)
- **Checkboxes** - (None currently, but can be added)

### Feedback
- **Success Messages** - "Provider added successfully"
- **Error Messages** - "Connection test failed"
- **Status Display** - "Current default: xxx"

---

## 📱 Mobile/Responsive

The configuration UI is fully responsive:
- ✅ Works on desktop browsers
- ✅ Works on tablets
- ✅ Works on mobile phones
- ✅ Touch-friendly buttons
- ✅ Readable form fields

---

## 🔄 Common Scenarios

### Scenario: Add First Provider
```
Initial Setup
    ↓
Create Integration (30 seconds)
    ↓
Configure → Add Provider (2-3 minutes)
    ↓
Configure → Set as Default (30 seconds)
    ↓
✅ Ready to use! (Total: ~4 minutes)
```

### Scenario: Switch to Different Provider
```
Provider already set as default
    ↓
Add new provider (2-3 minutes)
    ↓
Configure → Set new provider as default (30 seconds)
    ↓
✅ All automations using "default" now use new provider!
```

### Scenario: Migrate All Automations
```
1 automation using: provider: "mattermost_general"
    ↓
Edit automation: provider: "default"
    ↓
Set Mattermost as default
    ↓
✅ Automation works, can switch providers anytime
```

---

**Master this flow and you'll be a Universal Notifier expert! 🚀**
