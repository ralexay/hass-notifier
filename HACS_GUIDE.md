# HACS Compatibility Guide

## Overview

The Universal Notifier integration is fully compatible with **HACS (Home Assistant Community Store)**. This guide explains the setup and requirements.

## HACS Installation

### Method 1: Install via HACS (Recommended)

1. **Open HACS** in Home Assistant
   - Settings → Devices & Services → HACS

2. **Click "Explore & Download Repositories"**
   - Search for "Universal Notifier"
   - Click the integration
   - Click "Download"

3. **Restart Home Assistant**
   - Settings → System → Restart Home Assistant

4. **Add Integration**
   - Settings → Devices & Services → Create Integration
   - Search for "Universal Notifier"
   - Click to create

### Method 2: Manual Installation

If HACS is not available or you prefer manual installation:

1. **Download the latest release**
   ```bash
   cd ~/.homeassistant/custom_components
   git clone https://github.com/ralexay/hass-notifier.git notifier
   ```

2. **Restart Home Assistant**

3. **Add Integration**
   - Settings → Devices & Services → Create Integration
   - Search for "Universal Notifier"

## Files Required for HACS Compatibility

The following files ensure HACS compatibility:

### ✅ `hacs.json`
**Location:** `/hacs.json` (root of repository)

Defines HACS metadata:
```json
{
  "name": "Universal Notifier",
  "homeassistant": "2024.1.0",
  "content_in_root": false,
  "zip_release": true,
  "filename": "notifier.zip",
  "documentation": "https://github.com/ralexay/hass-notifier",
  "issues": "https://github.com/ralexay/hass-notifier/issues",
  "repository": "https://github.com/ralexay/hass-notifier"
}
```

### ✅ `manifest.json`
**Location:** `/custom_components/notifier/manifest.json`

Home Assistant integration metadata with HACS fields:
- `manifest_version` - Format version (must be 1)
- `domain` - Integration identifier (must be lowercase)
- `name` - Display name
- `codeowners` - GitHub usernames for accountability
- `config_flow` - UI configuration support (must be `true`)
- `documentation` - Link to documentation
- `version` - Semantic version (e.g., `0.1.0`)
- `issue_tracker` - Link to issues page
- `requirements` - Python dependencies

### ✅ `README.md`
**Location:** `/README.md` (root of repository)

Description and basic setup instructions visible on GitHub and HACS.

### ✅ License File
**Location:** `/LICENSE` (optional but recommended)

Add a license (e.g., MIT) for legal clarity.

## HACS Validation Requirements

HACS performs automated checks:

### ✓ File Structure
- Integration code in `custom_components/<domain>/`
- No Python files outside integration directory
- No hardcoded absolute paths

### ✓ Manifest Requirements
- Valid JSON format
- `manifest_version: 1`
- `domain` in lowercase (a-z, 0-9, underscore only)
- `name` present and non-empty
- `config_flow: true`
- Valid `version` (semantic versioning)

### ✓ Code Quality
- No local imports of Home Assistant internals
- Async/await for I/O operations
- Proper error handling
- Type hints (recommended)

### ✓ Python Requirements
- Python 3.9+ compatible
- All external dependencies in `requirements`
- No system-level dependencies

## Troubleshooting HACS Issues

### Issue: "Integration not found in HACS"

**Cause:** Repository not yet indexed by HACS.

**Solution:**
1. Ensure `hacs.json` is in repository root
2. Ensure repository is public on GitHub
3. Create a GitHub release with semantic version tag
4. Wait 24-48 hours for HACS to index
5. Or add manually via HACS "Custom repositories"

### Issue: "Invalid manifest"

**Cause:** `manifest.json` has errors.

**Solution:**
1. Validate JSON format: `python -m json.tool manifest.json`
2. Check all required fields present
3. Ensure `domain` is lowercase only
4. Verify `version` follows semantic versioning

### Issue: "Python dependencies not resolved"

**Cause:** External packages not in `requirements`.

**Solution:**
1. Update `manifest.json` requirements:
   ```json
   "requirements": [
     "matrix-client.py>=0.4.0",
     "aiohttp>=3.8.0"
   ]
   ```
2. Restart Home Assistant after update

### Issue: "HACS says config_flow is disabled"

**Cause:** `config_flow` field is `false` or missing.

**Solution:**
```json
{
  "config_flow": true
}
```

## HACS Repository URL

**Add to HACS via Custom Repositories:**

```
https://github.com/ralexay/hass-notifier
```

Category: `Integration`

## Version Management

HACS uses GitHub releases for version tracking:

1. **Tag releases** with semantic version:
   ```bash
   git tag v0.1.0
   git push --tags
   ```

2. **Create GitHub release** with release notes

3. **Update `manifest.json`** version before releasing

4. **HACS automatically** detects and lists new versions

## Automation Example

Enable automatic validation on each push:

```bash
# .github/workflows/hacs-validation.yml
name: HACS Validation
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: hacs/action@main
        with:
          category: integration
```

## Support

- **GitHub Issues:** https://github.com/ralexay/hass-notifier/issues
- **HACS Documentation:** https://hacs.xyz/
- **Home Assistant Docs:** https://developers.home-assistant.io/

## Compliance Checklist

- ✅ `hacs.json` in repository root
- ✅ `manifest.json` valid and complete
- ✅ `README.md` with clear description
- ✅ Integration code in `custom_components/notifier/`
- ✅ All dependencies in `requirements`
- ✅ No hardcoded paths or secrets
- ✅ Proper async/await usage
- ✅ Error handling implemented
- ✅ GitHub repository public
- ✅ Semantic versioning for releases

**Your integration is now fully HACS-compatible!** 🎉
