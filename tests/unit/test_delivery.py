import runpy
from pathlib import Path

import pdfplumber
import pytest

ROOT = Path(__file__).parents[2]


def test_del_01_reproduccion_validates_required_package_and_commands(capsys):
    from agro_rag.bootstrap.cli import main
    from agro_rag.evaluation.delivery import validate_delivery

    result = validate_delivery(ROOT)

    assert result.artifact_count >= 7
    assert any(
        artifact.path == "output/presentations/agro-rag-presentacion_V4.pptx"
        for artifact in result.artifacts
    )
    assert all(artifact.path != "docs/demo.md" for artifact in result.artifacts)
    assert all(len(artifact.sha256) == 64 for artifact in result.artifacts)
    assert result.commands == (
        "uv sync --frozen",
        "uv run agro-rag download",
        "uv run agro-rag ingest",
        "uv run uvicorn",
        "uv run streamlit",
        "uv run pytest",
    )
    assert main(["verify-delivery", "--root", str(ROOT)]) == 0
    output = capsys.readouterr().out
    assert '"artifact_count": 8' in output
    assert "PINECONE_API_KEY" not in output


def test_del_01_reproduccion_rejects_incomplete_or_placeholder_package(tmp_path):
    from agro_rag.evaluation.delivery import validate_delivery

    (tmp_path / "docs").mkdir()
    (tmp_path / "docs" / "run-local.md").write_text("TODO", encoding="utf-8")

    with pytest.raises(ValueError, match="faltantes|placeholder"):
        validate_delivery(tmp_path)


def test_del_01_informe_builds_a_readable_pdf(tmp_path):
    build_pdf = runpy.run_path(str(ROOT / "scripts" / "build_report.py"))["build_pdf"]

    target = tmp_path / "agro-rag-report.pdf"
    build_pdf(ROOT / "docs" / "report.md", target)

    with pdfplumber.open(target) as document:
        text = "\n".join(page.extract_text() or "" for page in document.pages)
        assert len(document.pages) >= 6
        assert len(document.pages) <= 8
        diagram_page = next(
            (
                page
                for page in document.pages
                if "Figura 1. Flujo de consulta" in page.extract_text()
            ),
            None,
        )
        assert diagram_page is not None
        diagram_text = diagram_page.extract_text()
        assert "Agente investigador" in diagram_text
        assert "Agente verificador" in diagram_text
        assert "Una revisión" in diagram_text
        assert len(diagram_page.lines) > 8
        deployment_page = next(
            (page for page in document.pages if "Figura 2. Despliegue V2" in page.extract_text()),
            None,
        )
        assert deployment_page is not None
        deployment_text = deployment_page.extract_text()
        for label in ("Gateway Caddy", "catalogue-admin", "Catálogo SQLite", "Garak", "Preflight"):
            assert label in deployment_text
        assert len(deployment_page.lines) > 8
    assert "AgroRAG" in text
    assert "Resultados y evidencia" in text
    assert "Declaración de asistencia de IA" in text
    assert "pending_human" in text
