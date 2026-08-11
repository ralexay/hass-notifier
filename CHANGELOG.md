# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-01-XX

### Added
- Initial release of Universal Notifier integration
- Support for Mattermost webhook notifications
- Support for Matrix protocol notifications
- Support for Home Assistant built-in notify service
- Unified `notifier.send_message` service for all providers
- Web UI configuration flow for adding/managing providers
- Provider validation and connection testing
- Comprehensive error handling with custom exceptions
- Full type hints throughout codebase
- Example configurations and automation scripts
- Development guide for adding new providers

### Features
- **Pluggable Architecture**: Easy to add new notification providers
- **Unified Interface**: Single entry point for all notification types
- **Flexible Configuration**: Configure one or multiple providers
- **Provider Switching**: Switch between providers without code changes
- **Async/await**: Full async support for all operations

## [Unreleased]

### Planned
- Telegram support
- Discord support
- Email notifications
- Webhook batching for high-volume notifications
- Message templates
- Provider health monitoring
- Notification history/logging
- Configuration export/import
