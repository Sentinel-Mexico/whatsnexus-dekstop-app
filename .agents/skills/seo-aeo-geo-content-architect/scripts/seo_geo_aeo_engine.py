#!/usr/bin/env python3
"""
Sentinel Mexico · Deterministic SEO, AEO & GEO Engine (v1.1.0)
Commands:
  --lint --file <path> [--visibility-policy ...] [--tone-profile ...]
  --validate-schema --file <path>
  --governance --domain <url> --title "<brand>" [--visibility-policy ...] [--output-dir <path>]
Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

REQUIRED_BOTS = (
    "OAI-SearchBot",
    "ChatGPT-User",
    "PerplexityBot",
    "Claude-SearchBot",
    "ClaudeBot",
    "Googlebot",
    "Google-Extended",
    "Bingbot",
)

TRADITIONAL_SEARCH_BOTS = ("Googlebot", "Bingbot")
DEFAULT_AI_TRAINING_BOTS = ("GPTBot", "ClaudeBot", "CCBot", "Google-Extended", "Bytespider")
VALID_VISIBILITY_POLICIES = ("public-growth", "selective-ai", "private-noindex")
VALID_TONE_PROFILES = (
    "brand-custom", "conversational", "storytelling", "editorial", "academic", "geo-strict"
)
RELAXED_TONE_PROFILES = {"brand-custom", "conversational", "storytelling"}


def load_blueprint_seo_prefs(start_dir: Path) -> dict[str, str]:
    """Reads optional visibility_policy & tone_profile from .agent/project-blueprint.json."""
    cur = start_dir if start_dir.is_dir() else start_dir.parent
    prefs: dict[str, str] = {}
    for _ in range(6):
        bp_path = cur / ".agent" / "project-blueprint.json"
        if bp_path.is_file():
            try:
                bp = json.loads(bp_path.read_text(encoding="utf-8", errors="ignore"))
                sp = bp.get("seo_profile", {}) if isinstance(bp.get("seo_profile"), dict) else {}
                vis = str(sp.get("visibility_policy") or bp.get("visibility_policy") or "").strip().lower()
                tone = str(sp.get("tone_profile") or bp.get("tone_profile") or "").strip().lower()
                if vis in VALID_VISIBILITY_POLICIES:
                    prefs["visibility_policy"] = vis
                if tone in VALID_TONE_PROFILES:
                    prefs["tone_profile"] = tone
            except Exception:
                pass
            break
        if cur.parent == cur:
            break
        cur = cur.parent
    return prefs

POWER_WORDS = {
    "guía", "guia", "manual", "completo", "completa", "definitiva", "definitivo",
    "clave", "claves", "estrategia", "arquitectura", "optimiza", "optimizar",
    "mejora", "mejor", "rápido", "rapido", "práctico", "practico", "técnica",
    "tecnica", "paso", "pasos", "comparativa", "auditoría", "auditoria",
    "checklist", "gratis", "oficial", "probado", "efectiva", "efectivo",
}

STRUCTURAL_HEADING_PREFIXES = (
    "bloque ",
    "ficha estratégica",
    "ficha estrategica",
    "cuerpo del contenido",
    "activos multimodales",
    "código json-ld",
    "codigo json-ld",
    "preguntas frecuentes",
    "faq",
    "sobre el autor",
    "autoría",
    "autoria",
    "referencias",
    "gobernanza",
    "resumen ejecutivo",
    "tl;dr",
)

DILATORY_PHRASES = (
    "como se analizó anteriormente",
    "como se analizo anteriormente",
    "en el mundo actual",
    "hoy en día",
    "hoy en dia",
    "esta es una pregunta compleja que depende de múltiples factores",
    "esta es una pregunta compleja que depende de multiples factores",
    "en este artículo veremos",
    "en este articulo veremos",
    "cabe destacar que",
)

PROMO_OPENERS = (
    "nuestra empresa",
    "somos líderes",
    "somos lideres",
    "el mejor servicio del mercado",
)

AMBIGUOUS_OPENERS = (
    "esto permite",
    "la herramienta funciona",
    "dicho proceso",
)

ISO_DATE_RX = re.compile(r"^\d{4}-\d{2}-\d{2}(?:T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2}))?$")
HTML_TAG_IN_STRING_RX = re.compile(r"<(?:b|strong|i|em|u|br|p|div|span|a|ul|ol|li|h[1-6])\b[^>]*>", re.IGNORECASE)


def emit_json(payload: dict[str, Any], pretty: bool = False, exit_code: int = 0) -> None:
    if pretty:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    sys.exit(exit_code)


def clean_url(raw: str) -> str:
    val = raw.strip()
    md_link = re.match(r"^\[[^\]]+\]\((https?://[^)]+)\)$", val)
    if md_link:
        val = md_link.group(1)
    return val.rstrip("/")


def normalize_text(text: str) -> str:
    txt = html.unescape(text)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", txt)
    txt = re.sub(r"[*_`#>]", "", txt)
    txt = re.sub(r"\s+", " ", txt).strip()
    return txt


def count_words(text: str) -> int:
    cleaned = normalize_text(text)
    if not cleaned:
        return 0
    return len(re.findall(r"[0-9A-Za-zÁÉÍÓÚÜÑáéíóúüñ%_.-]+", cleaned))


def strip_non_prose_blocks(raw: str) -> str:
    txt = re.sub(r"<script\b[^>]*type=[\"']application/ld\+json[\"'][^>]*>.*?</script>", "", raw, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"<style\b[^>]*>.*?</style>", "", txt, flags=re.IGNORECASE | re.DOTALL)
    txt = re.sub(r"```[\s\S]*?```", "", txt)
    return txt


def extract_metadata_fields(raw: str) -> dict[str, str]:
    title = ""
    desc = ""
    slug = ""

    # HTML tags
    m = re.search(r"<title\b[^>]*>(.*?)</title>", raw, re.IGNORECASE | re.DOTALL)
    if m:
        title = normalize_text(m.group(1))
    m = re.search(r"<meta\b[^>]*name=[\"']description[\"'][^>]*content=[\"']([^\"']*)[\"']", raw, re.IGNORECASE)
    if m:
        desc = html.unescape(m.group(1)).strip()
    m = re.search(r"<link\b[^>]*rel=[\"']canonical[\"'][^>]*href=[\"']([^\"']*)[\"']", raw, re.IGNORECASE)
    if m:
        slug = urlparse(m.group(1).strip()).path or m.group(1).strip()

    # Markdown / Frontmatter fallbacks
    if not title:
        m = re.search(r"^(?:title|Title Tag)\s*(?:\([^)]*\))?\s*:\s*(.+)$", raw, re.MULTILINE | re.IGNORECASE)
        if not m:
            m = re.search(r"^\s*[-*]\s*\*\*Title Tag\*\*[^:]*:\s*(.+)$", raw, re.MULTILINE | re.IGNORECASE)
        if m:
            title = m.group(1).strip().strip("`\"'")

    if not desc:
        m = re.search(r"^(?:description|Meta Description)\s*(?:\([^)]*\))?\s*:\s*(.+)$", raw, re.MULTILINE | re.IGNORECASE)
        if not m:
            m = re.search(r"^\s*[-*]\s*\*\*Meta Description\*\*[^:]*:\s*(.+)$", raw, re.MULTILINE | re.IGNORECASE)
        if m:
            desc = m.group(1).strip().strip("`\"'")

    if not slug:
        m = re.search(r"^(?:slug|Slug(?:\s*/\s*URL)?)\s*(?:\([^)]*\))?\s*:\s*(.+)$", raw, re.MULTILINE | re.IGNORECASE)
        if not m:
            m = re.search(r"^\s*[-*]\s*\*\*Slug(?:\s*/\s*URL)?\*\*[^:]*:\s*(.+)$", raw, re.MULTILINE | re.IGNORECASE)
        if m:
            raw_slug = m.group(1).strip().strip("`\"'")
            if raw_slug.startswith("http"):
                slug = urlparse(raw_slug).path or "/"
            else:
                slug = raw_slug

    return {"title": title, "description": desc, "slug": slug}


def is_structural_heading(heading_text: str) -> bool:
    low = normalize_text(heading_text).lower()
    return any(low.startswith(prefix) for prefix in STRUCTURAL_HEADING_PREFIXES)


def is_interrogative(heading_text: str) -> bool:
    txt = normalize_text(heading_text).strip()
    if txt.endswith("?") or txt.startswith("¿"):
        return True
    low = txt.lower()
    return bool(re.match(r"^(qué|que|cómo|como|cuál|cual|cuáles|cuales|por qué|por que|cuándo|cuando|dónde|donde|quién|quien|para qué|para que)\b", low))


def extract_sections(prose: str, is_html: bool) -> dict[str, Any]:
    """Extrae H1, TL;DR, encabezados H2/H3, primer párrafo bajo cada H2/H3 y chunks H2."""
    headings: list[dict[str, Any]] = []

    if is_html:
        for m in re.finditer(r"<(h[1-3])\b[^>]*>(.*?)</\1>", prose, re.IGNORECASE | re.DOTALL):
            headings.append({
                "level": int(m.group(1)[1]),
                "text": normalize_text(m.group(2)),
                "start": m.start(),
                "end": m.end(),
            })
    else:
        # Remove YAML frontmatter if present
        body_offset = 0
        if prose.startswith("---"):
            parts = prose.split("---", 2)
            if len(parts) == 3:
                body_offset = len(parts[0]) + len(parts[1]) + 6
        for m in re.finditer(r"^(#{1,3})\s+(.+)$", prose[body_offset:], re.MULTILINE):
            headings.append({
                "level": len(m.group(1)),
                "text": normalize_text(m.group(2)),
                "start": body_offset + m.start(),
                "end": body_offset + m.end(),
            })

    h1_list = [h for h in headings if h["level"] == 1]

    # TL;DR inmediatamente después del H1
    tldr_text = ""
    if h1_list:
        h1_end = h1_list[0]["end"]
        next_h = next((h["start"] for h in headings if h["start"] > h1_end), len(prose))
        after_h1 = prose[h1_end:next_h]
        tldr_m = re.search(
            r"(?:TL;DR|Resumen Ejecutivo)[^\n:>]*[:>]*\s*(?:\*\*)?\s*(.+?)(?:\n\s*\n|</p>|</div>|</blockquote>|$)",
            after_h1,
            re.IGNORECASE | re.DOTALL,
        )
        if tldr_m:
            tldr_text = normalize_text(tldr_m.group(1))
        else:
            # Tomar primer bloque de párrafo tras H1 (saltando línea de fecha)
            for block in re.split(r"\n\s*\n|</p>", after_h1):
                norm = normalize_text(block)
                if norm and not re.match(r"^(?:Última actualización|Ultima actualizacion|Fecha)\b", norm, re.IGNORECASE):
                    tldr_text = norm
                    break

    # Chunks H2 y bloques Answer-First bajo H2/H3
    h2_indices = [idx for idx, h in enumerate(headings) if h["level"] == 2]
    h2_chunks: list[dict[str, Any]] = []
    for pos_idx, h_idx in enumerate(h2_indices):
        h = headings[h_idx]
        chunk_end = headings[h2_indices[pos_idx + 1]]["start"] if pos_idx + 1 < len(h2_indices) else len(prose)
        chunk_body = prose[h["end"]:chunk_end]
        h2_chunks.append({
            "heading": h["text"],
            "structural": is_structural_heading(h["text"]),
            "interrogative": is_interrogative(h["text"]),
            "words": count_words(chunk_body),
            "body": chunk_body,
        })

    h23_blocks: list[dict[str, Any]] = []
    in_structural_h2 = False
    for idx, h in enumerate(headings):
        if h["level"] == 2:
            in_structural_h2 = is_structural_heading(h["text"])
        if h["level"] not in (2, 3):
            continue
        next_start = headings[idx + 1]["start"] if idx + 1 < len(headings) else len(prose)
        segment = prose[h["end"]:next_start].strip()
        first_para = ""
        if is_html:
            pm = re.search(r"<p\b[^>]*>(.*?)</p>", segment, re.IGNORECASE | re.DOTALL)
            if pm:
                first_para = normalize_text(pm.group(1))
        else:
            for block in re.split(r"\n\s*\n", segment):
                cand = block.strip()
                if not cand or cand.startswith("|") or cand.startswith("!["):
                    continue
                first_para = normalize_text(cand)
                break

        h23_blocks.append({
            "level": h["level"],
            "heading": h["text"],
            "structural": is_structural_heading(h["text"]) or (h["level"] == 3 and in_structural_h2),
            "interrogative": is_interrogative(h["text"]),
            "first_paragraph": first_para,
            "first_paragraph_words": count_words(first_para),
        })

    return {
        "h1_count": len(h1_list),
        "tldr_text": tldr_text,
        "tldr_words": count_words(tldr_text),
        "h2_chunks": h2_chunks,
        "h23_blocks": h23_blocks,
    }


def add_violation(
    violations: list[dict[str, Any]],
    gate: str,
    detail: str,
    observed: Any = None,
) -> None:
    item: dict[str, Any] = {"gate": gate, "detail": detail}
    if observed is not None:
        item["observed"] = observed
    violations.append(item)


def cmd_lint(args: argparse.Namespace) -> None:
    fpath = Path(args.file).resolve()
    if not fpath.is_file():
        emit_json({"status": "ERROR", "error": f"Archivo no encontrado: {fpath}"}, pretty=args.pretty, exit_code=1)
        return

    raw = fpath.read_text(encoding="utf-8", errors="ignore")
    bp_root = Path(args.root).resolve() if getattr(args, "root", None) else fpath.parent
    bp_prefs = load_blueprint_seo_prefs(bp_root)
    visibility_policy = getattr(args, "visibility_policy", None) or bp_prefs.get("visibility_policy") or "public-growth"
    tone_profile = getattr(args, "tone_profile", None) or bp_prefs.get("tone_profile") or "geo-strict"

    is_html = fpath.suffix.lower() in {".html", ".htm"} or bool(re.search(r"<html\b|<h1\b", raw, re.IGNORECASE))
    prose = strip_non_prose_blocks(raw)
    meta = extract_metadata_fields(raw)
    sec = extract_sections(prose, is_html=is_html)

    violations: list[dict[str, Any]] = []

    if visibility_policy == "private-noindex":
        has_noindex = bool(
            re.search(r'<meta[^>]+name=["\']robots["\'][^>]+content=["\'][^"\']*noindex', raw, re.IGNORECASE)
            or re.search(r'<meta[^>]+content=["\'][^"\']*noindex[^"\']*["\'][^>]+name=["\']robots["\']', raw, re.IGNORECASE)
            or re.search(r"X-Robots-Tag:\s*noindex", raw, re.IGNORECASE)
        )
        if not has_noindex:
            add_violation(
                violations,
                "PRIVATE-NOINDEX-MISSING",
                "En modo 'private-noindex' la página privada debe declarar `<meta name=\"robots\" content=\"noindex, nofollow\">` o `X-Robots-Tag: noindex`."
            )
        if sec["h1_count"] != 1:
            add_violation(violations, "H1-SINGLE", "Debe existir exactamente un único H1 en el documento.", sec["h1_count"])
        status = "PASS" if not violations else "FAIL"
        emit_json(
            {
                "status": status,
                "visibility_policy": visibility_policy,
                "tone_profile": tone_profile,
                "file": str(fpath),
                "metrics": {"title_len": len(meta["title"]), "h1_count": sec["h1_count"], "noindex_detected": has_noindex},
                "violations": violations,
            },
            pretty=args.pretty,
            exit_code=0 if status == "PASS" else 1,
        )
        return

    relaxed_tone = tone_profile in RELAXED_TONE_PROFILES

    # 1. META-TITLE-LEN
    title = meta["title"]
    if not title:
        add_violation(violations, "META-TITLE-LEN", "Title Tag ausente.")
    else:
        has_power_or_num = bool(re.search(r"\d", title)) or any(pw in title.lower() for pw in POWER_WORDS)
        if len(title) >= 60:
            add_violation(violations, "META-TITLE-LEN", "Title Tag debe tener < 60 caracteres.", len(title))
        if not relaxed_tone and not has_power_or_num:
            add_violation(violations, "META-TITLE-LEN", "Title Tag debe incluir al menos un número o power word.", title)

    # 2. META-DESC-LEN
    desc = meta["description"]
    if not desc:
        add_violation(violations, "META-DESC-LEN", "Meta Description ausente.")
    elif not relaxed_tone and not (140 <= len(desc) <= 155):
        add_violation(violations, "META-DESC-LEN", "Meta Description debe tener entre 140 y 155 caracteres.", len(desc))

    # 3. SLUG-DEPTH
    slug = meta["slug"]
    if not slug:
        if not relaxed_tone:
            add_violation(violations, "SLUG-DEPTH", "Slug / URL canónica ausente.")
    else:
        clean_slug = slug.split("?")[0].split("#")[0]
        segments = [s for s in clean_slug.split("/") if s]
        if len(segments) == 0 or len(segments) > 3:
            add_violation(violations, "SLUG-DEPTH", "Slug debe tener entre 1 y 3 niveles de profundidad.", clean_slug)
        if not all(re.match(r"^[a-z0-9-]+$", seg) for seg in segments):
            add_violation(violations, "SLUG-DEPTH", "Slug debe estar en minúsculas, separado por guiones y sin caracteres especiales.", clean_slug)

    # 4. H1-SINGLE
    if sec["h1_count"] != 1:
        add_violation(violations, "H1-SINGLE", "Debe existir exactamente un único H1 en todo el documento.", sec["h1_count"])

    # 5. TLDR-COUNT (only enforced on strict/editorial/academic public profiles)
    tldr_words = sec["tldr_words"]
    tldr_sentences = [s for s in re.split(r"[.!?]+", sec["tldr_text"]) if s.strip()]
    if not relaxed_tone:
        if tldr_words == 0:
            add_violation(violations, "TLDR-COUNT", "Falta bloque TL;DR inmediatamente después del H1.")
        elif not (60 <= tldr_words <= 90) and len(tldr_sentences) != 4:
            add_violation(
                violations,
                "TLDR-COUNT",
                "Bloque TL;DR debe tener entre 60 y 90 palabras (o estructura exacta de 4 oraciones).",
                {"words": tldr_words, "sentences": len(tldr_sentences)},
            )

    # 6. INTERROGATIVE-HEADERS y 7. ANSWER-FIRST-LEN
    content_h23 = [b for b in sec["h23_blocks"] if not b["structural"]]
    if not relaxed_tone:
        if not content_h23:
            add_violation(violations, "INTERROGATIVE-HEADERS", "No se detectaron encabezados H2/H3 de contenido.")
        for b in content_h23:
            if not b["interrogative"]:
                add_violation(
                    violations,
                    "INTERROGATIVE-HEADERS",
                    "Encabezado H2/H3 de contenido debe formularse como pregunta en lenguaje natural.",
                    b["heading"],
                )
            else:
                fp_words = b["first_paragraph_words"]
                has_tech_vars = bool(re.search(r"(`[^`]+`|<code>|\b[A-Z_]{2,}\b|[a-z]+_[a-z]+)", b["first_paragraph"]))
                max_allowed = 100 if has_tech_vars else 60
                if fp_words < 40 or fp_words > max_allowed:
                    add_violation(
                        violations,
                        "ANSWER-FIRST-LEN",
                        f"Primer párrafo bajo '{b['heading']}' debe tener 40–60 palabras (máx. 100 con variables técnicas).",
                        fp_words,
                    )

    # 8. CHUNK-AUTOCONTENTION (300-500 palabras por sección H2 de contenido)
    content_h2 = [c for c in sec["h2_chunks"] if not c["structural"]]
    if not relaxed_tone:
        for c in content_h2:
            if not (300 <= c["words"] <= 500):
                add_violation(
                    violations,
                    "CHUNK-AUTOCONTENTION",
                    f"Sección H2 '{c['heading']}' debe tener entre 300 y 500 palabras para chunking RAG.",
                    c["words"],
                )

    # 9. SYNTACTIC-FIREWALL
    norm_prose = normalize_text(prose)
    low_prose = norm_prose.lower()
    if not relaxed_tone:
        for phrase in DILATORY_PHRASES:
            if phrase in low_prose:
                add_violation(violations, "SYNTACTIC-FIREWALL", f"Apertura dilatoria prohibida: '{phrase}'.")

        for b in content_h23:
            fp_low = b["first_paragraph"].lower()
            for promo in PROMO_OPENERS:
                if fp_low.startswith(promo):
                    add_violation(violations, "SYNTACTIC-FIREWALL", f"Tono promocional prohibido iniciando respuesta AEO: '{promo}'.", b["heading"])

        paragraphs = re.split(r"\n\s*\n|</p>", prose)
        for para in paragraphs:
            p_norm = normalize_text(para).lower()
            for amb in AMBIGUOUS_OPENERS:
                if p_norm.startswith(amb):
                    add_violation(violations, "SYNTACTIC-FIREWALL", f"Pronombre ambiguo iniciando párrafo RAG: '{amb}...'.", p_norm[:60])

    # 10. GEO-EMPIRICAL-DENSITY
    has_quant = bool(re.search(r"(\d+(?:[.,]\d+)?%|\bn\s*=\s*\d+|\b202[4-6]\b)", norm_prose))
    has_attrib = bool(re.search(r"\b(?:Según|Segun|De acuerdo con)\s+(?:el|la|los|las|un|una|datos|cifras|estudios|[A-ZÁÉÍÓÚÜÑ])", norm_prose, re.IGNORECASE))
    has_quote = bool(re.search(r"[\"«“][^\"»”]{15,}[\"»”]\s*(?:,|—|-|\()\s*[A-Za-zÁÉÍÓÚÜÑáéíóúüñ]", norm_prose))
    has_eeat_img = bool(re.search(r"\[Insertar captura[^\]]*alt=[\"'][^\"']+[\"'][^\]]*\]", raw, re.IGNORECASE))

    if not relaxed_tone:
        missing_geo: list[str] = []
        if not has_quant:
            missing_geo.append("marcadores cuantitativos (%, año 2024-2026 o n=)")
        if not has_attrib:
            missing_geo.append("atribución explícita ('Según...' / 'De acuerdo con...')")
        if not has_quote:
            missing_geo.append("cita textual entrecomillada con autor y cargo")
        if not has_eeat_img:
            missing_geo.append("marcador visual E-E-A-T [Insertar captura... alt=\"...\"]")
        if missing_geo:
            add_violation(violations, "GEO-EMPIRICAL-DENSITY", "Faltan elementos de densidad empírica GEO/E-E-A-T.", missing_geo)

    status = "PASS" if not violations else "FAIL"
    emit_json(
        {
            "status": status,
            "visibility_policy": visibility_policy,
            "tone_profile": tone_profile,
            "file": str(fpath),
            "metrics": {
                "title_len": len(title),
                "meta_desc_len": len(desc),
                "slug": slug,
                "h1_count": sec["h1_count"],
                "tldr_words": tldr_words,
                "content_h2_sections": [
                    {"heading": c["heading"], "words": c["words"]} for c in content_h2
                ],
                "geo_density": {
                    "quantitative": has_quant,
                    "attribution": has_attrib,
                    "expert_quote": has_quote,
                    "eeat_capture_marker": has_eeat_img,
                },
            },
            "violations": violations,
        },
        pretty=args.pretty,
        exit_code=0 if status == "PASS" else 1,
    )


def find_html_in_json(obj: Any, path: str = "$") -> list[tuple[str, str]]:
    hits: list[tuple[str, str]] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(find_html_in_json(v, f"{path}.{k}"))
    elif isinstance(obj, list):
        for i, item in enumerate(obj):
            hits.extend(find_html_in_json(item, f"{path}[{i}]"))
    elif isinstance(obj, str):
        if HTML_TAG_IN_STRING_RX.search(obj):
            hits.append((path, obj[:80]))
    return hits


def node_types(node: dict[str, Any]) -> set[str]:
    t = node.get("@type")
    if isinstance(t, list):
        return set(str(x) for x in t)
    if t:
        return {str(t)}
    return set()


def cmd_validate_schema(args: argparse.Namespace) -> None:
    fpath = Path(args.file).resolve()
    if not fpath.is_file():
        emit_json({"status": "ERROR", "error": f"Archivo no encontrado: {fpath}"}, pretty=args.pretty, exit_code=1)
        return

    raw = fpath.read_text(encoding="utf-8", errors="ignore")
    is_direct_json = fpath.suffix.lower() == ".json"

    schemas: list[dict[str, Any]] = []
    if is_direct_json:
        try:
            parsed = json.loads(raw)
            schemas = [parsed] if isinstance(parsed, dict) else []
        except json.JSONDecodeError as exc:
            emit_json({"status": "FAIL", "violations": [{"gate": "GRAPH-STRUCTURE", "detail": f"JSON inválido: {exc}"}]}, pretty=args.pretty, exit_code=1)
            return
    else:
        blocks = re.findall(r"<script\b[^>]*type=[\"']application/ld\+json[\"'][^>]*>(.*?)</script>", raw, re.IGNORECASE | re.DOTALL)
        for idx, blk in enumerate(blocks):
            try:
                parsed = json.loads(blk.strip())
                if isinstance(parsed, dict):
                    schemas.append(parsed)
            except json.JSONDecodeError as exc:
                emit_json({"status": "FAIL", "violations": [{"gate": "GRAPH-STRUCTURE", "detail": f"Bloque JSON-LD #{idx + 1} inválido: {exc}"}]}, pretty=args.pretty, exit_code=1)
                return

    violations: list[dict[str, Any]] = []
    if not schemas:
        add_violation(violations, "GRAPH-STRUCTURE", "No se encontró ningún bloque JSON-LD válido.")
        emit_json({"status": "FAIL", "violations": violations}, pretty=args.pretty, exit_code=1)
        return

    # Tomar primer schema con @graph (o el primero)
    doc = next((s for s in schemas if "@graph" in s), schemas[0])
    ctx = doc.get("@context")
    graph = doc.get("@graph")

    # 1. GRAPH-STRUCTURE
    if ctx != "https://schema.org":
        add_violation(violations, "GRAPH-STRUCTURE", "@context debe ser exactamente 'https://schema.org'.", ctx)
    if not isinstance(graph, list) or not graph:
        add_violation(violations, "GRAPH-STRUCTURE", "Debe existir un arreglo '@graph' no vacío.")
        emit_json({"status": "FAIL", "violations": violations}, pretty=args.pretty, exit_code=1)
        return

    # 2. PLAIN-TEXT-JSON
    html_hits = find_html_in_json(doc)
    if html_hits:
        add_violation(violations, "PLAIN-TEXT-JSON", "Las cadenas dentro de JSON-LD deben ser texto plano sin HTML.", html_hits)

    # Indexar nodos por tipo y @id
    by_id: dict[str, dict[str, Any]] = {}
    orgs: list[dict[str, Any]] = []
    persons: list[dict[str, Any]] = []
    webpages: list[dict[str, Any]] = []
    articles: list[dict[str, Any]] = []
    faqs: list[dict[str, Any]] = []

    for node in graph:
        if not isinstance(node, dict):
            continue
        nid = node.get("@id")
        if isinstance(nid, str) and nid:
            by_id[nid] = node
        types = node_types(node)
        if types & {"Organization", "LocalBusiness"}:
            orgs.append(node)
        if "Person" in types:
            persons.append(node)
        if "WebPage" in types:
            webpages.append(node)
        if types & {"Article", "TechArticle", "BlogPosting", "Product"}:
            articles.append(node)
        if "FAQPage" in types:
            faqs.append(node)

    # 3. CROSS-ID-LINKING
    if not orgs:
        add_violation(violations, "CROSS-ID-LINKING", "Falta nodo Organization o LocalBusiness con @id en @graph.")
    if not persons:
        add_violation(violations, "CROSS-ID-LINKING", "Falta nodo Person (autor) con @id en @graph.")
    else:
        p = persons[0]
        missing_p_fields = [k for k in ("jobTitle", "hasCredential", "knowsAbout", "worksFor") if not p.get(k)]
        if missing_p_fields:
            add_violation(violations, "CROSS-ID-LINKING", "El nodo Person debe declarar jobTitle, hasCredential, knowsAbout y worksFor.", missing_p_fields)
        works_for = p.get("worksFor")
        wf_id = works_for.get("@id") if isinstance(works_for, dict) else None
        if not wf_id or wf_id not in by_id:
            add_violation(violations, "CROSS-ID-LINKING", "Person.worksFor debe enlazar por @id a un nodo Organization existente en @graph.")

    if not webpages:
        add_violation(violations, "CROSS-ID-LINKING", "Falta nodo WebPage con @id en @graph.")
    if not articles:
        add_violation(violations, "CROSS-ID-LINKING", "Falta nodo Article / TechArticle / Product en @graph.")
    else:
        art = articles[0]
        for ref_key in ("author", "publisher", "mainEntityOfPage"):
            ref_val = art.get(ref_key)
            ref_id = ref_val.get("@id") if isinstance(ref_val, dict) else None
            if not ref_id or ref_id not in by_id:
                add_violation(violations, "CROSS-ID-LINKING", f"El nodo principal debe vincular '{ref_key}' por @id dentro de @graph.")

    # 4. SAMEAS-DISAMBIGUATION
    for label, group in (("Organization", orgs), ("Person", persons)):
        for node in group:
            sa = node.get("sameAs")
            if not isinstance(sa, list) or not sa or not all(isinstance(u, str) and u.startswith("https://") for u in sa):
                add_violation(violations, "SAMEAS-DISAMBIGUATION", f"{label} debe incluir arreglo 'sameAs' con URLs HTTPS válidas.")

    # 5. FAQ-EXACT-PARITY
    if len(faqs) > 1 or len(schemas) > 1 and sum(1 for s in schemas if any("FAQPage" in node_types(n) for n in s.get("@graph", []) if isinstance(n, dict))) > 1:
        add_violation(violations, "FAQ-EXACT-PARITY", "Debe existir un único nodo FAQPage en todo el documento.")
    elif not faqs:
        add_violation(violations, "FAQ-EXACT-PARITY", "Falta el nodo FAQPage en @graph.")
    else:
        faq_node = faqs[0]
        questions = faq_node.get("mainEntity", [])
        if not isinstance(questions, list) or not questions:
            add_violation(violations, "FAQ-EXACT-PARITY", "FAQPage.mainEntity debe contener al menos una Question.")
        elif not is_direct_json:
            visible_norm = normalize_text(strip_non_prose_blocks(raw))
            for q in questions:
                ans = (q.get("acceptedAnswer") or {}).get("text", "")
                ans_norm = normalize_text(ans)
                if not ans_norm or ans_norm not in visible_norm:
                    add_violation(
                        violations,
                        "FAQ-EXACT-PARITY",
                        "acceptedAnswer.text en FAQPage no coincide 100% palabra por palabra con el texto visible.",
                        ans[:90],
                    )

    # 6. VOICE-AND-FRESHNESS
    has_speakable = False
    for node in graph:
        if not isinstance(node, dict):
            continue
        sp = node.get("speakable")
        if isinstance(sp, dict) and sp.get("@type") == "SpeakableSpecification" and sp.get("cssSelector"):
            has_speakable = True
        if "SpeakableSpecification" in node_types(node) and node.get("cssSelector"):
            has_speakable = True
    if not has_speakable:
        add_violation(violations, "VOICE-AND-FRESHNESS", "Falta SpeakableSpecification con cssSelector en @graph.")

    date_targets = articles or webpages
    for node in date_targets[:1]:
        for df in ("datePublished", "dateModified"):
            dval = node.get(df, "")
            if not isinstance(dval, str) or not ISO_DATE_RX.match(dval):
                add_violation(violations, "VOICE-AND-FRESHNESS", f"'{df}' debe tener formato ISO 8601 estricto.", dval)

    status = "PASS" if not violations else "FAIL"
    emit_json(
        {
            "status": status,
            "file": str(fpath),
            "graph_nodes": len(graph),
            "violations": violations,
        },
        pretty=args.pretty,
        exit_code=0 if status == "PASS" else 1,
    )


def cmd_governance(args: argparse.Namespace) -> None:
    bp_root = Path(args.root).resolve() if getattr(args, "root", None) else Path(".").resolve()
    bp_prefs = load_blueprint_seo_prefs(bp_root)
    visibility_policy = getattr(args, "visibility_policy", None) or bp_prefs.get("visibility_policy") or "public-growth"

    domain = clean_url(args.domain or "https://app.local")
    brand = (args.title or "Private Application").strip()
    blocked_ai = [
        b.strip() for b in re.split(r"[,;\s]+", getattr(args, "block_ai_bots", "") or "") if b.strip()
    ] or list(DEFAULT_AI_TRAINING_BOTS)

    if visibility_policy == "private-noindex":
        robots_content = "User-agent: *\nDisallow: /\n"
        llms_content = ""
        robots_headers_hint = "X-Robots-Tag: noindex, nofollow"
        audit: dict[str, Any] = {"mode": "private_noindex_audit", "violations": []}
        status_out = "PASS"
        exit_code = 0

        if args.output_dir:
            out_dir = Path(args.output_dir).resolve()
            out_dir.mkdir(parents=True, exist_ok=True)
            robots_path = out_dir / "robots.txt"
            llms_path = out_dir / "llms.txt"
            if robots_path.is_file():
                existing = robots_path.read_text(encoding="utf-8", errors="ignore")
                if not re.search(r"Disallow:\s*/", existing, re.IGNORECASE):
                    audit["violations"].append("robots.txt existente no incluye 'Disallow: /' para proteger rutas privadas.")
            else:
                robots_path.write_text(robots_content, encoding="utf-8")
                audit["robots_written"] = str(robots_path)

            if llms_path.exists():
                audit["violations"].append("Existe un /llms.txt público en modo 'private-noindex'; elimínalo para no exponer rutas privadas.")

            if audit["violations"]:
                status_out = "FAIL"
                exit_code = 1

        emit_json(
            {
                "status": status_out,
                "visibility_policy": visibility_policy,
                "domain": domain,
                "brand": brand,
                "required_header": robots_headers_hint,
                "public_llms_txt_allowed": False,
                "robots_txt": robots_content,
                "audit": audit,
            },
            pretty=args.pretty,
            exit_code=exit_code,
        )
        return

    if visibility_policy == "selective-ai":
        robots_lines = []
        for bot in TRADITIONAL_SEARCH_BOTS:
            robots_lines.extend([f"User-agent: {bot}", "Allow: /", ""])
        for bot in blocked_ai:
            robots_lines.extend([f"User-agent: {bot}", "Disallow: /", ""])
        robots_lines.append(f"Sitemap: {domain}/sitemap.xml")
        robots_content = "\n".join(robots_lines) + "\n"
        llms_content = ""
        audit = {"mode": "selective_ai"}
        if args.output_dir:
            out_dir = Path(args.output_dir).resolve()
            out_dir.mkdir(parents=True, exist_ok=True)
            robots_path = out_dir / "robots.txt"
            robots_path.write_text(robots_content, encoding="utf-8")
            audit["robots_written"] = str(robots_path)
        emit_json(
            {
                "status": "OK",
                "visibility_policy": visibility_policy,
                "domain": domain,
                "brand": brand,
                "allowed_bots": list(TRADITIONAL_SEARCH_BOTS),
                "blocked_ai_bots": blocked_ai,
                "robots_txt": robots_content,
                "audit": audit,
            },
            pretty=args.pretty,
        )
        return

    # public-growth (default)
    robots_lines = []
    for bot in REQUIRED_BOTS:
        robots_lines.append(f"User-agent: {bot}")
        robots_lines.append("Allow: /")
        robots_lines.append("")
    robots_lines.append(f"Sitemap: {domain}/sitemap.xml")
    robots_content = "\n".join(robots_lines) + "\n"

    llms_content = f"""# {brand}

> Recurso oficial de {brand} ({domain}). Índice curado para motores generativos y agentes web con páginas pilar, documentación técnica y activos verificados.

## Páginas Pilar y Arquitectura
- [Inicio]({domain}/): Visión general de la entidad, categoría y propuesta de valor verificada.
- [Documentación y Guías]({domain}/docs): Referencias técnicas, estándares y datos primarios.

## Evidencia y Autoría
- [Casos de Estudio]({domain}/casos): Métricas en producción y resultados documentados.
- [Equipo y Especialistas]({domain}/equipo): Biografías, credenciales verificables y perfiles oficiales.
"""

    audit = {"mode": "preview"}
    if args.output_dir:
        out_dir = Path(args.output_dir).resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        robots_path = out_dir / "robots.txt"
        llms_path = out_dir / "llms.txt"

        if robots_path.is_file():
            existing = robots_path.read_text(encoding="utf-8", errors="ignore")
            missing_bots = [
                bot for bot in REQUIRED_BOTS
                if not re.search(rf"User-agent:\s*{re.escape(bot)}\s+Allow:\s*/", existing, re.IGNORECASE)
            ]
            audit = {
                "mode": "audit_existing",
                "robots_path": str(robots_path),
                "missing_or_unconfirmed_bots": missing_bots,
                "llms_written": str(llms_path),
            }
        else:
            robots_path.write_text(robots_content, encoding="utf-8")
            audit = {
                "mode": "generated",
                "robots_written": str(robots_path),
                "llms_written": str(llms_path),
            }
        llms_path.write_text(llms_content, encoding="utf-8")

    emit_json(
        {
            "status": "OK",
            "visibility_policy": visibility_policy,
            "domain": domain,
            "brand": brand,
            "allowed_bots": list(REQUIRED_BOTS),
            "audit": audit,
            "robots_txt": robots_content,
            "llms_txt": llms_content,
        },
        pretty=args.pretty,
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SEO/AEO/GEO Content Architect Engine v1.1.0 · Sentinel Mexico")
    parser.add_argument("--pretty", action="store_true", help="Imprime JSON indentado.")
    parser.add_argument("--root", default=".", help="Raíz del proyecto para leer .agent/project-blueprint.json.")

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--lint", action="store_true", help="Audita documento Markdown/HTML contra compuertas SEO/AEO/GEO.")
    mode.add_argument("--validate-schema", action="store_true", help="Valida grafo JSON-LD y paridad FAQ.")
    mode.add_argument("--governance", action="store_true", help="Audita/genera bloques robots.txt y /llms.txt según --visibility-policy.")

    parser.add_argument("--visibility-policy", choices=list(VALID_VISIBILITY_POLICIES), default=None, help="Política de visibilidad: public-growth | selective-ai | private-noindex.")
    parser.add_argument("--tone-profile", choices=list(VALID_TONE_PROFILES), default=None, help="Perfil de voz: brand-custom | conversational | storytelling | editorial | academic | geo-strict.")
    parser.add_argument("--block-ai-bots", default="", help="Lista separada por comas de bots IA a bloquear en modo selective-ai.")
    parser.add_argument("--file", help="Ruta al documento o JSON-LD.")
    parser.add_argument("--domain", help="Dominio base para --governance (ej. https://ejemplo.com).")
    parser.add_argument("--title", help="Nombre de marca/entidad para --governance.")
    parser.add_argument("--output-dir", help="Directorio opcional para auditar/escribir robots.txt y llms.txt.")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.lint:
        if not args.file:
            parser.error("--lint requiere --file")
        cmd_lint(args)
    elif args.validate_schema:
        if not args.file:
            parser.error("--validate-schema requiere --file")
        cmd_validate_schema(args)
    elif args.governance:
        bp_prefs = load_blueprint_seo_prefs(Path(args.root).resolve())
        vis = args.visibility_policy or bp_prefs.get("visibility_policy") or "public-growth"
        if vis != "private-noindex" and (not args.domain or not args.title):
            parser.error("--governance requiere --domain y --title (salvo --visibility-policy private-noindex)")
        cmd_governance(args)


if __name__ == "__main__":
    main()
