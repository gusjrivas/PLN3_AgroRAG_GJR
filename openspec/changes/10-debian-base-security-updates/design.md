# Design: Debian security updates in runtime images

## Decisions

- Upgrade all packages of the runtime base instead of naming `pam`. The scanner uses
  `ignore-unfixed`, so any newly fixed Debian package can block CI again; this mirrors the existing
  `apk upgrade` in the gateway.
- Apply it only in `runtime-base`, which is shared by `api`, `api-observability` and `ui`. The
  `builder` stage is discarded and not shipped.
- Keep the digest pin: the upgrade layer is deterministic only per build date. Reproducibility of
  the base remains by digest; the applied updates are recorded by the SBOM and scan of each build.

## Risks and rollback

A build-time upgrade can change package versions between builds. The image contract tests, the
E2E Compose job and the Trivy gate run on every build. If an upgrade breaks the image, revert the
single `RUN` step and record the blocker; do not add an exception without human triage.
