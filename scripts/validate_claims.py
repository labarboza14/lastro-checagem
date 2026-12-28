#!/usr/bin/env python3
"""Valida checagens do projeto Lastro (JSON Schema + regras editoriais)."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

PUBLIC_STATES = {"publicado", "retificado"}
PRIMARY_SOURCE_TYPES = {"primaria", "oficial"}


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_validator(schema_path: Path) -> Draft202012Validator:
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    return Draft202012Validator(schema, format_checker=FormatChecker())


def check_editorial_rules(
    claim: dict,
    evidence_dir: Path | None = None,
    require_evidence_files: bool = False,
) -> list[str]:
    """Aplica regras de governança que vão além do JSON Schema."""
    errors: list[str] = []
    cid = claim.get("id", "sem-id")
    status = claim.get("status_workflow")
    env = claim.get("environment")

    editorial = claim.get("editorial", {})
    author = editorial.get("author", "").strip().lower()
    reviewer = editorial.get("reviewer", "").strip().lower()

    # 1. Dupla revisão obrigatória em itens publicados/retificados
    if status in PUBLIC_STATES and author and author == reviewer:
        errors.append(f"[{cid}] Autor e revisor não podem ser a mesma pessoa em '{status}'.")

    # 2. Pelo menos uma fonte primária ou oficial antes de publicar
    sources = claim.get("sources", [])
    if status in PUBLIC_STATES:
        has_primary = any(s.get("type") in PRIMARY_SOURCE_TYPES for s in sources)
        if not has_primary:
            errors.append(f"[{cid}] Checagem publicada exige ao menos uma fonte 'primaria' ou 'oficial'.")

    # 3. Salvaguarda para bases públicas reais (evitar simular direito de resposta / LGPD)
    reply = editorial.get("right_of_reply", {})
    reply_requested = reply.get("requested", False)
    reply_status = reply.get("status")
    reply_summary = (reply.get("summary") or "").strip()

    if not reply_requested and reply_status != "nao_aplicavel":
        errors.append(f"[{cid}] Se right_of_reply.requested é false, status deve ser 'nao_aplicavel'.")
    if reply_requested and reply_status == "nao_aplicavel":
        errors.append(f"[{cid}] Se right_of_reply.requested é true, status não pode ser 'nao_aplicavel'.")
    if env == "publico_florianopolis":
        if status in PUBLIC_STATES and not editorial.get("lgpd_scrubbed", False):
            errors.append(f"[{cid}] Base pública real publicada exige confirmação editorial.lgpd_scrubbed = true.")
        if reply_requested and (not reply.get("deadline") or len(reply_summary) < 15):
            errors.append(
                f"[{cid}] Contato real com órgão público exige 'deadline' e 'summary' detalhando o envio real."
            )

    # 4. Controle de versão coerente com o histórico de revisões
    revisions = claim.get("revisions", [])
    if revisions and claim.get("version") != revisions[-1].get("version"):
        errors.append(
            f"[{cid}] Versão atual ({claim.get('version')}) difere da última revisão ({revisions[-1].get('version')})."
        )

    # 5. Errata obrigatória em itens com status 'retificado'
    if status == "retificado":
        erratas = [r for r in revisions if r.get("type") == "errata"]
        if not erratas:
            errors.append(f"[{cid}] Status 'retificado' exige ao menos uma revisão do tipo 'errata'.")
        else:
            last_errata = erratas[-1]
            for field in ("field_changed", "before", "after"):
                if not (last_errata.get(field) or "").strip():
                    errors.append(f"[{cid}] Revisão 'errata' deve preencher '{field}' para gerar diff público.")

    # 6. Conferência real de SHA-256 dos anexos quando o diretório de evidências existir
    if evidence_dir is not None:
        for ev in claim.get("evidence_files", []):
            file_path = evidence_dir / ev["filename"]
            if not file_path.is_file():
                if require_evidence_files:
                    errors.append(f"[{cid}] Arquivo de evidência não encontrado: {file_path}")
                continue
            actual_hash = sha256_file(file_path)
            if actual_hash != ev["sha256"]:
                errors.append(
                    f"[{cid}] Hash SHA-256 divergente para '{ev['filename']}': "
                    f"esperado {ev['sha256']}, obtido {actual_hash}."
                )

    return errors


def validate_claims_dir(
    claims_dir: Path,
    schema_path: Path,
    evidence_dir: Path | None = None,
    require_evidence_files: bool = False,
) -> list[str]:
    validator = load_validator(schema_path)
    errors: list[str] = []
    seen_ids: set[str] = set()
    seen_slugs: set[str] = set()

    json_files = sorted(claims_dir.glob("*.json"))
    if not json_files:
        return [f"Nenhum arquivo JSON encontrado em {claims_dir}."]

    for path in json_files:
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"[{path.name}] JSON inválido: {exc}")
            continue

        schema_errors = sorted(validator.iter_errors(data), key=lambda e: list(e.path))
        if schema_errors:
            for err in schema_errors:
                location = ".".join(str(p) for p in err.path) or "(raiz)"
                errors.append(f"[{path.name}] Schema em '{location}': {err.message}")
            continue

        cid = data["id"]
        slug = data["slug"]
        if cid in seen_ids:
            errors.append(f"[{path.name}] ID duplicado: {cid}")
        if slug in seen_slugs:
            errors.append(f"[{path.name}] Slug duplicado: {slug}")
        seen_ids.add(cid)
        seen_slugs.add(slug)

        errors.extend(
            check_editorial_rules(
                data,
                evidence_dir=evidence_dir,
                require_evidence_files=require_evidence_files,
            )
        )

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida os arquivos de checagem do Lastro.")
    parser.add_argument("--claims-dir", type=Path, default=Path("content/claims"))
    parser.add_argument("--schema", type=Path, default=Path("schema/claim.schema.json"))
    parser.add_argument("--evidence-dir", type=Path, default=Path("content/evidence"))
    parser.add_argument("--require-evidence-files", action="store_true")
    args = parser.parse_args()

    errors = validate_claims_dir(
        claims_dir=args.claims_dir,
        schema_path=args.schema,
        evidence_dir=args.evidence_dir,
        require_evidence_files=args.require_evidence_files,
    )
    if errors:
        print("Validação falhou:")
        for err in errors:
            print(f"  - {err}")
        return 1

    count = len(list(args.claims_dir.glob("*.json")))
    print(f"OK: {count} arquivo(s) de checagem validado(s) sem erros.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
