import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def _dockerfile() -> str:
    return (ROOT / "Dockerfile").read_text(encoding="utf-8")


def test_img_v2_has_builder_and_separate_non_root_runtime_targets() -> None:
    dockerfile = _dockerfile()
    stages = set(re.findall(r"^FROM\s+\S+(?:\s+AS\s+(\S+))?", dockerfile, re.MULTILINE | re.I))

    assert {"builder", "runtime", "api", "ui"}.issubset(stages)
    assert dockerfile.count("@sha256:") >= 2
    assert "uv sync --frozen --no-dev --no-editable" in dockerfile
    assert dockerfile.count("USER 10001:10001") >= 2

    commands = [
        json.loads(value) for value in re.findall(r"^CMD\s+(\[.*\])$", dockerfile, re.MULTILINE)
    ]
    assert any(
        command[0] == "uvicorn" and "--factory" in command and "--no-access-log" in command
        for command in commands
    )
    assert any(command[:2] == ["streamlit", "run"] for command in commands)


def test_img_v2_uses_oci_labels_and_never_declares_secret_build_inputs() -> None:
    dockerfile = _dockerfile()

    assert "org.opencontainers.image.revision" in dockerfile
    assert "org.opencontainers.image.version" in dockerfile
    assert "AGRO_RELEASE_VERSION=${APP_VERSION}" in dockerfile
    assert "AGRO_COMMIT_SHA=${VCS_REF}" in dockerfile
    assert not re.search(
        r"^(?:ARG|ENV)\s+.*(?:API_KEY|READER_KEY|SECRET|TOKEN)",
        dockerfile,
        re.MULTILINE | re.IGNORECASE,
    )
    assert "apk upgrade --no-cache" in dockerfile


def test_ci_v2_03_pins_refreshed_official_base_images() -> None:
    dockerfile = _dockerfile()

    assert (
        "python:3.12.16-slim-bookworm@"
        "sha256:935c3c5b12357a7e10caa9c1e6ca5692344d97cf229832ef584be2cec9fc03df" in dockerfile
    )
    assert (
        "caddy:2.11.9-alpine@"
        "sha256:0bbb055bda6793c999bde78b1b5ce3e89f829fb031af2cf50056ea1246559fee" in dockerfile
    )
    assert (
        "sha256:e697c81897302a4c4333bade000d98038fbb21eb064f8ee1fd42d02ebcd9d337" not in dockerfile
    )
    assert (
        "sha256:eb4d35b7452d1ab6171fbdbe8d9275b2301dad6dad92115d91e19fb9b24d510f" not in dockerfile
    )


def test_runtime_base_applies_debian_security_updates() -> None:
    dockerfile = _dockerfile()
    runtime_base = dockerfile.split("AS runtime-base", maxsplit=1)[1].split(
        "FROM runtime-base AS api-base", maxsplit=1
    )[0]

    assert "apt-get update" in runtime_base
    assert "apt-get upgrade --yes" in runtime_base
    assert "rm -rf /var/lib/apt/lists/*" in runtime_base
    assert runtime_base.index("apt-get upgrade") < runtime_base.index("useradd")


def test_gateway_v2_carries_the_same_release_identity_as_api_and_ui() -> None:
    dockerfile = _dockerfile()
    gateway = dockerfile.split("FROM ${CADDY_IMAGE} AS gateway", maxsplit=1)[1]

    assert "ARG APP_VERSION=0.1.0" in gateway
    assert "ARG VCS_REF=unknown" in gateway
    assert 'org.opencontainers.image.version="${APP_VERSION}"' in gateway
    assert 'org.opencontainers.image.revision="${VCS_REF}"' in gateway


def test_gateway_replaces_caddy_with_binary_built_against_patched_xnet() -> None:
    dockerfile = _dockerfile()
    build, gateway = dockerfile.split("FROM ${CADDY_IMAGE} AS gateway", maxsplit=1)

    assert re.search(r"caddy:2\.11\.9-builder-alpine@sha256:[0-9a-f]{64}", build)
    assert "FROM ${CADDY_BUILDER_IMAGE} AS gateway-builder" in build
    assert "go get golang.org/x/net@v0.62.0" in build
    assert "go version -m /out/caddy" in build
    assert "COPY --from=gateway-builder /out/caddy /usr/bin/caddy" in gateway


def test_img_v2_build_context_excludes_private_and_development_artifacts() -> None:
    patterns = {
        line.strip()
        for line in (ROOT / ".dockerignore").read_text(encoding="utf-8").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }

    assert {
        ".git",
        ".env*",
        ".venv",
        "tests",
        "output",
        "data/raw",
        "data/processed",
        "docs/evidence/workbooks",
    }.issubset(patterns)
