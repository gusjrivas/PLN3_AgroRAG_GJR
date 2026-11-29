# Tasks: Debian base security updates

Responsable: coordinador. Rama: `fix/pam-cve-2025-6020`. Base: `e3f54d9`.

- [x] 1.1 RED: architecture contract requires `apt-get upgrade` in `runtime-base` before `useradd`.
- [x] 1.2 GREEN: add the upgrade step and apt list cleanup to the Dockerfile.
- [x] 1.3 Build API (observability target) and UI images; scan with Trivy; verify UID 10001.
- [x] 1.4 Run full suite, lint and format on touched surface.
- [ ] 1.5 Remote CI green (`quality` and `container-supply-chain`) on the PR.

Do not publish images or add vulnerability exceptions as part of this change.
