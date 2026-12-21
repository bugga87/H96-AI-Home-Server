# Server management application
[Русский](../ru/management.md)

## Architecture
Responsive installable PWA for Windows, Linux, Android and iOS. Shared UI; optional native wrappers later. Python/FastAPI is a provisional backend choice. Static assets hosted on H96, versioned API (/api/v1). No external cloud required.

## Features
- CPU, RAM, disk, temperature, network and NPU dashboard.
- Status, start, stop and restart of allowlisted services; secret-redacted logs.
- Media, DNS, VPN and storage management through restricted adapters.
- Update checks, configuration backups and confirmation of dangerous operations.
- AI backend selection, model status and CPU/NPU benchmark results.
- Russian and English UI, language switching and touch-friendly layout.

## Security
HTTPS, authentication, administrator/viewer roles, rate limiting, CSRF protection for cookie sessions and audit logs. No arbitrary shell, root API or Docker socket exposed to the web application. A separate local agent handles privileged operations through a fixed allowlist. Trusted network/SSH access by default; VPN for remote access. Do not cache secrets or administrative API responses in the service worker.

## Milestones
1. Read-only API and dashboard.
2. Authentication and restricted service controls.
3. PWA, localization and Windows/Android/iOS/Linux testing.
4. Backups, updates and AI module.
5. Native packages if required.

Target idle RAM budget for backend and UI server: up to 150 MiB (measurement pending). Not implemented yet.
