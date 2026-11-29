# Debian base security updates

## ADDED Requirements

### Requirement: IMG-SEC-01 Runtime images apply available Debian security updates

The shared runtime base of the API and UI images MUST apply the Debian security updates available
at build time before creating the non-root user, and MUST NOT keep apt package lists in the image.

#### Scenario: IMG-SEC-01-pam-and-zstd

- **GIVEN** the pinned base image contains `pam 1.5.2-6+deb12u2` and `libzstd1 1.5.4+dfsg2-5`.
- **WHEN** the API and UI images are built and scanned with Trivy (`HIGH,CRITICAL`, unfixed ignored).
- **THEN** the images contain the fixed packages, report no Debian findings, still run as UID 10001
  and the vulnerability policy gate passes without new exceptions.
