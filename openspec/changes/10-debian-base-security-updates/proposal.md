# Apply Debian security updates to runtime images

## Why

CI `container-supply-chain` on `main` (run after PR #64) blocked API and UI images because of
CVE-2025-6020 (`pam`, HIGH). Debian published `1.5.2-6+deb12u3`, but the pinned
`python:3.12.16-slim-bookworm` digest, and the republished tag of 2026-11-24, still ship
`1.5.2-6+deb12u2`. A local scan of the same image also reported CVE-2026-124851 (`libzstd1`, HIGH),
so a per-package fix would only postpone the next failure.

## Scope

- Run `apt-get update && apt-get upgrade` in the shared `runtime-base` stage, before creating the
  non-root user, and remove the apt lists in the same layer.
- Keep the base image pinned by digest; keep the vulnerability policy and exceptions unchanged.

## Out of scope

- Changing the vulnerability policy, adding exceptions, or changing the gateway image (Alpine,
  already upgraded with `apk upgrade`).
- Publishing images or changing runtime behavior.
