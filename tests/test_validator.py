import copy
import hashlib
import json
from pathlib import Path

from scripts.validate_claims import check_editorial_rules, load_validator, validate_claims_dir

SCHEMA_PATH = Path("schema/claim.schema.json")


def base_sandbox_claim() -> dict:
    return {
        "id": "LC-006",
        "slug": "fila-exames-pedra-azul",
        "environment": "sandbox_sintetico",
        "version": "1.0.0",
        "status_workflow": "publicado",
        "verdict": "parcial",
        "confidence_note": "Cenário fictício baseado em planilha sintética de exemplo.",
        "theme": "saude",
        "claim": {
            "statement": "Fila média de exames laboratoriais caiu para 12 dias na rede de Pedra Azul (fictício).",
            "author_or_origin": "Perfil fictício @saude_pedraazul",
            "channel": "Redes sociais (simulado)",
            "stated_date": "2026-12-01",
            "summary": "O recorte sintético considera apenas coleta simples e omite exames de imagem com espera maior."
        },
        "dates": {
            "published_at": "2026-12-05T09:00:00-03:00",
            "valid_until": "2027-03-31"
        },
        "editorial": {
            "author": "Ana Costa (persona fictícia)",
            "reviewer": "Bruno Lima (persona fictícia)",
            "legal_check": False,
            "lgpd_scrubbed": True,
            "right_of_reply": {
                "requested": True,
                "status": "respondido",
                "deadline": "2026-12-03",
                "summary": "Resposta sintética enviada para fins de demonstração."
            }
        },
        "sources": [
            {
                "title": "Planilha Sintética de Filas — Pedra Azul",
                "type": "primaria",
                "url": "https://labarboza14.github.io/lastro-checagem/mock-sources/lc-006.html",
                "accessed_at": "2026-12-02",
                "http_expected": 200,
                "link_check_mode": "auto"
            }
        ],
        "evidence_files": [],
        "revisions": [
            {
                "version": "1.0.0",
                "date": "2026-12-05",
                "type": "publicacao_inicial",
                "note": "Publicação inicial no sandbox após revisão dupla.",
                "approved_by": "Bruno Lima (persona fictícia)"
            }
        ]
    }


def base_fln_claim() -> dict:
    claim = base_sandbox_claim()
    claim["id"] = "LC-001"
    claim["slug"] = "leitura-empenhado-pago-fln"
    claim["environment"] = "publico_florianopolis"
    claim["theme"] = "orcamento_publico"
    claim["editorial"]["right_of_reply"] = {
        "requested": False,
        "status": "nao_aplicavel"
    }
    claim["sources"][0]["link_check_mode"] = "manual_check"
    return claim


def test_schema_accepts_valid_sandbox_and_fln():
    validator = load_validator(SCHEMA_PATH)
    for item in (base_sandbox_claim(), base_fln_claim()):
        assert list(validator.iter_errors(item)) == []
        assert check_editorial_rules(item) == []


def test_blocks_same_author_and_reviewer():
    claim = base_sandbox_claim()
    claim["editorial"]["reviewer"] = "  ana costa (persona fictícia) "
    errors = check_editorial_rules(claim)
    assert any("Autor e revisor" in e for e in errors)


def test_blocks_published_without_primary_or_official_source():
    claim = base_sandbox_claim()
    claim["sources"][0]["type"] = "secundaria"
    errors = check_editorial_rules(claim)
    assert any("primaria" in e for e in errors)


def test_blocks_fln_without_lgpd_scrubbed():
    claim = base_fln_claim()
    claim["editorial"]["lgpd_scrubbed"] = False
    errors = check_editorial_rules(claim)
    assert any("lgpd_scrubbed" in e for e in errors)


def test_blocks_fln_right_of_reply_without_real_contact_summary():
    claim = base_fln_claim()
    claim["editorial"]["right_of_reply"] = {
        "requested": True,
        "status": "sem_retorno"
    }
    errors = check_editorial_rules(claim)
    assert any("Contato real" in e for e in errors)


def test_blocks_requested_true_with_nao_aplicavel():
    claim = base_sandbox_claim()
    claim["editorial"]["right_of_reply"] = {
        "requested": True,
        "status": "nao_aplicavel"
    }
    errors = check_editorial_rules(claim)
    assert any("não pode ser" in e for e in errors)


def test_blocks_retificado_without_errata_diff():
    claim = base_sandbox_claim()
    claim["status_workflow"] = "retificado"
    errors = check_editorial_rules(claim)
    assert any("errata" in e for e in errors)


def test_accepts_valid_retificado_with_diff():
    claim = base_sandbox_claim()
    claim["status_workflow"] = "retificado"
    claim["verdict"] = "confirmado"
    claim["version"] = "1.1.0"
    claim["revisions"].append({
        "version": "1.1.0",
        "date": "2026-12-07",
        "type": "errata",
        "field_changed": "verdict",
        "before": "parcial",
        "after": "confirmado",
        "note": "Tabela atualizada incorporou exames de imagem faltantes.",
        "approved_by": "Bruno Lima (persona fictícia)"
    })
    validator = load_validator(SCHEMA_PATH)
    assert list(validator.iter_errors(claim)) == []
    assert check_editorial_rules(claim) == []


def test_blocks_mismatched_version():
    claim = base_sandbox_claim()
    claim["version"] = "2.0.0"
    errors = check_editorial_rules(claim)
    assert any("Versão atual" in e for e in errors)


def test_blocks_corrupted_evidence_hash(tmp_path: Path):
    ev_dir = tmp_path / "evidence"
    ev_dir.mkdir()
    sample = ev_dir / "tabela_sintetica.csv"
    sample.write_text("col1,col2\n1,2\n", encoding="utf-8")

    claim = base_sandbox_claim()
    claim["evidence_files"] = [{
        "filename": "tabela_sintetica.csv",
        "sha256": "0" * 64,
        "description": "Hash incorreto intencional para validar bloqueio.",
        "metadata_checked": True
    }]
    errors = check_editorial_rules(claim, evidence_dir=ev_dir, require_evidence_files=True)
    assert any("divergente" in e for e in errors)

    claim["evidence_files"][0]["sha256"] = hashlib.sha256(sample.read_bytes()).hexdigest()
    assert check_editorial_rules(claim, evidence_dir=ev_dir, require_evidence_files=True) == []


def test_validate_claims_dir_blocks_duplicate_ids(tmp_path: Path):
    claims_dir = tmp_path / "claims"
    claims_dir.mkdir()
    first = base_sandbox_claim()
    second = copy.deepcopy(first)
    second["slug"] = "outro-slug-unico"

    (claims_dir / "a.json").write_text(json.dumps(first), encoding="utf-8")
    (claims_dir / "b.json").write_text(json.dumps(second), encoding="utf-8")
    errors = validate_claims_dir(claims_dir, SCHEMA_PATH)
    assert any("ID duplicado" in e for e in errors)
