# Evidencia TDD: SEC-IMG-01 actualizaciones de seguridad Debian

Fecha: 2026-11-29. Rama: `fix/pam-cve-2025-6020`. Base: `e3f54d9`.
Revisión realizada por la misma sesión.

## Incidente

Tras el merge del PR #64, el job `build-test-scan-publish` falló en "Enforce vulnerability policy":
`api:CVE-2025-6020:HIGH` y `ui:CVE-2025-6020:HIGH` (`pam` 1.5.2-6+deb12u2; corregido en
`1.5.2-6+deb12u3`). El digest fijado y la etiqueta republicada el 2026-11-24 siguen con `deb12u2`.
El escaneo local de la imagen también reportó `libzstd1` CVE-2026-124851 (corregido en
`1.5.4+dfsg2-5+deb12u1`).

## RED

```text
pytest tests/architecture/test_container_image_contract.py -q
# 1 failed, 6 passed: runtime-base no ejecuta apt-get upgrade.
```

## GREEN

Se agregó `apt-get update && apt-get upgrade --yes` y la limpieza de listas en `runtime-base`,
antes de `groupadd/useradd`.

```text
pytest tests/architecture -q                 # 33 passed
pytest -q                                    # 357 passed, 4 skipped, 3 deselected
ruff check / ruff format --check (src tests scripts)   # limpios
docker build --target ui / api-observability # ok
trivy image --severity CRITICAL,HIGH --ignore-unfixed  # debian: 0 hallazgos en api y ui
docker run ... id                            # uid=10001(app)
dpkg-query                                   # libpam0g 1.5.2-6+deb12u3, libzstd1 ...+deb12u1
```

## Límites

- `apt-get upgrade` hace que los paquetes aplicados dependan de la fecha del build; la base sigue
  fijada por digest y cada build registra SBOM y escaneo.
- No se añadieron excepciones ni se cambió la política de vulnerabilidades.
- CI remota: ver PR.
