#!/usr/bin/env python3
# =============================================================================
# scripts/build_k8s_admin_pdf.py
# Compilación del cuaderno Training-Kubernetes-Admin de NotebookLM a PDF
# Genera el contenido con 100% de fidelidad al formato nativo (tablas, código, etc.)
# =============================================================================
import os
import re
import sys
import json
import html
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pypdf

WORKSPACE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DOCS_DIR = os.path.join(WORKSPACE_DIR, "docs")
CACHE_DIR = os.path.join(WORKSPACE_DIR, ".cache")
CACHE_AST_FILE = os.path.join(CACHE_DIR, "sources_ast.json")
HTML_PATH = os.path.join(DOCS_DIR, "k8s-admin-notebook.html")
PDF_PATH = os.path.join(WORKSPACE_DIR, "k8s-admin-notebook.pdf")

NOTEBOOK_ID = "16de0f29-ae20-4c87-868b-6a23c5ec1caf"

MODULE_TITLES = {
    "MOD01": "MOD01 - Arquitectura y Componentes del Clúster",
    "MOD02": "MOD02 - Cargas de Trabajo y Controladores (Workloads)",
    "MOD03": "MOD03 - Redes y Servicios en Kubernetes",
    "MOD04": "MOD04 - Almacenamiento Persistente y Volúmenes",
    "MOD05": "MOD05 - Gestión y Gobernanza de Recursos de Cómputo",
    "MOD06": "MOD06 - Seguridad, Control de Acceso (RBAC) y Políticas",
    "MOD07": "MOD07 - Monitorización, Logging y Troubleshooting",
    "MOD08": "MOD08 - Gestión de Paquetes y Despliegues con Helm",
    "MOD09": "MOD09 - Escalabilidad, Mantenimiento y Operaciones Avanzadas",
    "MOD10": "MOD10 - Resumen de Competencias, Certificaciones y Recursos",
}


def fetch_all_sources_ast():
    """Descarga o recupera de caché los ASTs nativos de las 93 fuentes del cuaderno."""
    os.makedirs(CACHE_DIR, exist_ok=True)
    if os.path.exists(CACHE_AST_FILE):
        print(f"Cargando ASTs desde caché local: {CACHE_AST_FILE}")
        with open(CACHE_AST_FILE, "r", encoding="utf-8") as f:
            cached_data = json.load(f)
        if len(cached_data) == 93:
            print(f"Caché válida con {len(cached_data)} ASTs.")
            return cached_data
        print(f"Caché incompleta ({len(cached_data)} fuentes). Re-descargando...")

    print(f"Consultando lista de fuentes para el cuaderno {NOTEBOOK_ID}...")
    out = subprocess.check_output(["nlm", "source", "list", NOTEBOOK_ID, "--json"])
    sources_summary = json.loads(out)
    print(f"Total de fuentes reportadas por NotebookLM: {len(sources_summary)}")

    from notebooklm_tools.mcp.tools._utils import get_client
    client = get_client()

    def fetch_single_ast(source_item):
        sid = source_item["id"]
        title = source_item.get("title", "")
        try:
            raw = client._call_rpc(client.RPC_GET_SOURCE, [[sid], [2], [2]], "/")
            blocks = raw[3][0][0] if len(raw) > 3 and raw[3] and len(raw[3]) > 0 and raw[3][0] else []
            return {"id": sid, "title": title, "blocks": blocks}
        except Exception as e:
            print(f"Error descargando AST para {sid}: {e}")
            return {"id": sid, "title": title, "blocks": []}

    print(f"Descargando ASTs de las {len(sources_summary)} fuentes en paralelo...")
    with ThreadPoolExecutor(max_workers=8) as executor:
        sources_detailed = list(executor.map(fetch_single_ast, sources_summary))

    print(f"Guardando {len(sources_detailed)} ASTs en caché...")
    with open(CACHE_AST_FILE, "w", encoding="utf-8") as f:
        json.dump(sources_detailed, f, ensure_ascii=False)

    return sources_detailed


def extract_spans(node):
    """Extrae tuplas (texto, flags) recursivamente del árbol de spans."""
    spans = []
    if isinstance(node, list):
        if len(node) == 2 and isinstance(node[0], str) and isinstance(node[1], (list, type(None))):
            spans.append((node[0], node[1]))
        elif len(node) == 1 and isinstance(node[0], str):
            spans.append((node[0], None))
        else:
            for item in node:
                spans.extend(extract_spans(item))
    return spans


def render_spans(spans):
    """Renderiza spans aplicando estilos inline: bold, italic y code."""
    out = []
    for text, flags in spans:
        # Limpiar citas internas tipo [cite: 1] o [cite: 1, 2]
        clean_text = re.sub(r"\s*\[cite:\s*[\d,\s]+\]", "", text)
        t = html.escape(clean_text)
        if flags:
            if len(flags) > 7 and flags[7] is True:
                t = f"<code>{t}</code>"
            if len(flags) > 0 and flags[0] is True:
                t = f"<strong>{t}</strong>"
            if len(flags) > 1 and flags[1] is True:
                t = f"<em>{t}</em>"
        out.append(t)
    return "".join(out)


def parse_blocks_to_html(blocks):
    """Parsea el AST de bloques de NotebookLM y genera HTML con fidelidad exacta."""
    html_parts = []
    current_list = None
    started_gemini = False

    for b in blocks:
        # 1. Tabla de datos
        if len(b) > 4 and b[4] is not None:
            if current_list:
                html_parts.append(f"</{current_list}>")
                current_list = None
            table_info = b[4]
            row_data = table_info[2]
            tbl = ['<div class="table-wrapper"><table class="table-source">']
            for r_idx, row in enumerate(row_data):
                tag = "th" if r_idx == 0 else "td"
                if r_idx == 0:
                    tbl.append("  <thead><tr>")
                elif r_idx == 1:
                    tbl.append("  <tbody><tr>")
                else:
                    tbl.append("  <tr>")
                cells = row[2] if len(row) > 2 and isinstance(row[2], list) else []
                for cell in cells:
                    cell_content = cell[2] if len(cell) > 2 else []
                    cell_spans = extract_spans(cell_content)
                    cell_html = render_spans(cell_spans)
                    tbl.append(f"    <{tag}>{cell_html}</{tag}>")
                tbl.append("  </tr>" + ("</thead>" if r_idx == 0 else ""))
            tbl.append("  </tbody></table></div>")
            html_parts.append("\n".join(tbl))
            continue

        # 2. Bloque de código multilínea (manifiestos, comandos de terminal)
        if len(b) > 6 and b[6] is not None:
            if current_list:
                html_parts.append(f"</{current_list}>")
                current_list = None
            code_str = b[6][0] if isinstance(b[6], list) else b[6]
            html_parts.append(f"<pre><code>{html.escape(code_str)}</code></pre>")
            continue

        # 3. Bloques de texto
        if len(b) > 2 and b[2] is not None:
            sub = b[2]
            spans = extract_spans(sub[0]) if len(sub) > 0 else []
            full_text = "".join(s[0] for s in spans).strip()

            # Omitir Timestamp y pregunta del usuario hasta encontrar 'Gemini:'
            if not started_gemini:
                if full_text.startswith("Timestamp:") or full_text.startswith("User:"):
                    continue
                if "Gemini:" in full_text or full_text.startswith("Gemini"):
                    started_gemini = True
                    # Eliminar el prefijo 'Gemini:' y sus dos puntos
                    while spans:
                        t = spans[0][0]
                        if t.strip() in ("Gemini", ":", "Gemini:"):
                            spans.pop(0)
                        elif "Gemini:" in t:
                            idx = t.find("Gemini:")
                            spans[0] = (t[idx + 7:].lstrip(), spans[0][1])
                            break
                        else:
                            spans[0] = (spans[0][0].lstrip(), spans[0][1])
                            break
                else:
                    continue

            # Separador horizontal
            if len(full_text) > 5 and all(c in "-=\n\r " for c in full_text):
                if current_list:
                    html_parts.append(f"</{current_list}>")
                    current_list = None
                html_parts.append("<hr />")
                continue

            extra = sub[1:] if len(sub) > 1 else []

            # Elementos de lista (ul / ol)
            list_info = None
            for ex in extra:
                if isinstance(ex, list) and len(ex) > 3 and isinstance(ex[3], dict) and "101" in ex[3]:
                    list_info = ex[3]
                    break

            if list_info:
                bullet_sym = list_info["101"]
                list_type = "ol" if bullet_sym.strip().endswith(".") else "ul"
                if current_list != list_type:
                    if current_list:
                        html_parts.append(f"</{current_list}>")
                    html_parts.append(f"<{list_type}>")
                    current_list = list_type
                html_parts.append(f"  <li>{render_spans(spans)}</li>")
                continue
            else:
                if current_list:
                    html_parts.append(f"</{current_list}>")
                    current_list = None

            # Encabezados de sección internos
            heading_level = None
            for ex in extra:
                if isinstance(ex, list) and len(ex) == 2 and ex[0] is None and isinstance(ex[1], int):
                    heading_level = ex[1]
                    break

            if heading_level:
                h_tag = "h4" if heading_level == 5 else ("h5" if heading_level == 6 else "h3")
                html_parts.append(f"<{h_tag}>{render_spans(spans)}</{h_tag}>")
            else:
                p_text = render_spans(spans).strip()
                if p_text:
                    html_parts.append(f"<p>{p_text}</p>")

    if current_list:
        html_parts.append(f"</{current_list}>")

    return "\n".join(html_parts)


def parse_and_group_sources(ast_sources):
    """Parsea el AST de cada fuente y las agrupa por módulo."""
    pattern = re.compile(r"^(MOD\d+)-(\d+)\s*-\s*(.+)$")
    modules = {}

    for s in ast_sources:
        title = s["title"].strip()
        m = pattern.match(title)
        if not m:
            print(f"Aviso: Título no reconocido: '{title}'")
            continue
        mod, num, card_title = m.groups()

        rendered_html = parse_blocks_to_html(s["blocks"])

        modules.setdefault(mod, []).append({
            "id": s["id"],
            "module": mod,
            "num": num,
            "card_title": card_title.strip(),
            "full_title": f"{num} - {card_title.strip()}",
            "anchor_id": f"card-{mod.lower()}-{num}",
            "html_content": rendered_html,
        })

    # Ordenar tarjetas dentro de cada módulo por su número
    for mod in modules:
        modules[mod].sort(key=lambda x: x["num"])

    return modules


def build_html_document(modules):
    """Construye el documento HTML completo con estilos, portada, resumen, TOC y módulos."""
    css_styles = r"""
    /* Fuentes locales TrueType para garantizar embebido CID TrueType en PDF
       y preservar espacios/indentación al copiar y pegar desde bloques de código */

    @page {
      size: A4 portrait;
      margin: 18mm 14mm 18mm 14mm;
      @bottom-right {
        content: "Página " counter(page);
        font-family: 'Inter', sans-serif;
        font-size: 8pt;
        color: #64748b;
      }
      @bottom-left {
        content: "Training Kubernetes Administrator - Compendio de Especialización";
        font-family: 'Inter', sans-serif;
        font-size: 8pt;
        color: #64748b;
      }
    }

    * {
      box-sizing: border-box;
    }

    body {
      font-family: 'Inter', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif;
      font-size: 9.5pt;
      line-height: 1.6;
      color: #1e293b;
      background-color: #ffffff;
      margin: 0;
      padding: 0;
    }

    /* Portada */
    .cover {
      page-break-after: always;
      display: flex;
      flex-direction: column;
      justify-content: center;
      min-height: 88vh;
      padding: 40px 20px;
    }

    .badge-k8s {
      display: inline-block;
      align-self: flex-start;
      background-color: #e0f2fe;
      color: #0369a1;
      font-weight: 700;
      font-size: 9pt;
      padding: 6px 14px;
      border-radius: 9999px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      margin-bottom: 24px;
    }

    .cover h1 {
      font-size: 26pt;
      font-weight: 800;
      line-height: 1.15;
      color: #0f172a;
      margin: 0 0 16px 0;
    }

    .cover h1 span {
      color: #326ce5; /* K8s Blue */
    }

    .cover .subtitle {
      font-size: 13pt;
      font-weight: 400;
      color: #475569;
      margin-bottom: 35px;
      line-height: 1.4;
    }

    .cover-meta {
      border-top: 2px solid #e2e8f0;
      padding-top: 24px;
      margin-top: 40px;
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 16px;
    }

    .meta-item {
      font-size: 9pt;
    }

    .meta-label {
      color: #64748b;
      font-weight: 500;
      text-transform: uppercase;
      font-size: 7.5pt;
      letter-spacing: 0.05em;
    }

    .meta-val {
      color: #0f172a;
      font-weight: 600;
      margin-top: 2px;
    }

    /* Introducción / Resumen */
    .intro-box {
      background-color: #f8fafc;
      border-left: 4px solid #326ce5;
      border-radius: 6px;
      padding: 16px 20px;
      margin-top: 25px;
      margin-bottom: 30px;
      page-break-after: avoid;
    }

    .intro-box h2 {
      color: #0f172a;
      font-size: 13pt;
      margin-top: 0;
      margin-bottom: 8px;
      border: none;
      padding: 0;
    }

    .intro-box p {
      font-size: 9.5pt;
      line-height: 1.55;
      color: #334155;
      margin: 0;
    }

    /* Títulos y Banners */
    .section-banner {
      background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
      color: #ffffff;
      padding: 18px 22px;
      border-radius: 8px;
      margin-top: 35px;
      margin-bottom: 25px;
      page-break-before: always;
      page-break-after: avoid;
    }

    .section-banner h2 {
      color: #ffffff;
      border: none;
      padding: 0;
      margin: 0;
      font-size: 15pt;
      font-weight: 700;
    }

    .section-banner p {
      color: #93c5fd;
      margin: 6px 0 0 0;
      font-size: 8.5pt;
    }

    /* Tarjetas de Contenido */
    .card-container {
      margin-bottom: 30px;
      padding-bottom: 20px;
      border-bottom: 1px solid #e2e8f0;
      page-break-inside: auto;
    }

    .card-title {
      font-size: 12pt;
      font-weight: 700;
      color: #1e3a8a;
      margin-top: 24px;
      margin-bottom: 14px;
      padding-bottom: 6px;
      border-bottom: 1.5px solid #cbd5e1;
      page-break-after: avoid;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .badge-module {
      display: inline-block;
      background-color: #e0f2fe;
      color: #0369a1;
      font-weight: 700;
      font-size: 7.5pt;
      padding: 3px 10px;
      border-radius: 9999px;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      white-space: nowrap;
      margin-left: 12px;
      flex-shrink: 0;
    }

    .card-body {
      font-size: 9.3pt;
      color: #1e293b;
      line-height: 1.6;
    }

    h4 {
      font-size: 10.5pt;
      font-weight: 700;
      color: #0f172a;
      margin-top: 18px;
      margin-bottom: 8px;
      page-break-after: avoid;
    }

    h5 {
      font-size: 9.5pt;
      font-weight: 600;
      color: #1e3a8a;
      margin-top: 14px;
      margin-bottom: 6px;
      page-break-after: avoid;
    }

    p {
      margin-top: 0;
      margin-bottom: 10px;
    }

    ul, ol {
      margin-top: 0;
      margin-bottom: 12px;
      padding-left: 22px;
    }

    li {
      margin-bottom: 4px;
      line-height: 1.55;
    }

    /* Bloques de Código */
    pre {
      background-color: #0f172a;
      color: #f8fafc;
      font-family: 'DejaVu Sans Mono', 'Liberation Mono', 'Ubuntu Mono', monospace;
      font-size: 7.8pt;
      line-height: 1.45;
      padding: 12px 14px;
      border-radius: 6px;
      border-left: 4px solid #38bdf8;
      margin: 12px 0 16px 0;
      page-break-inside: avoid;
      box-shadow: 0 1px 3px rgba(0,0,0,0.1);
      white-space: pre-wrap !important;
      word-wrap: break-word !important;
      overflow-wrap: break-word !important;
    }

    code {
      font-family: 'DejaVu Sans Mono', 'Liberation Mono', 'Ubuntu Mono', monospace;
      font-size: 8.2pt;
      background-color: #f1f5f9;
      color: #0f172a;
      padding: 2px 5px;
      border-radius: 4px;
      border: 1px solid #e2e8f0;
    }

    pre code {
      background-color: transparent;
      color: inherit;
      padding: 0;
      border: none;
      font-size: inherit;
      white-space: pre-wrap !important;
    }

    /* Tablas Fidedignas a NotebookLM */
    .table-wrapper {
      margin: 16px 0 20px 0;
      page-break-inside: avoid;
      overflow-x: auto;
    }

    table.table-source {
      width: 100%;
      border-collapse: collapse;
      font-size: 8.5pt;
      line-height: 1.45;
      border-top: 1px solid #cbd5e1;
      border-bottom: 1px solid #cbd5e1;
    }

    table.table-source th {
      background-color: #f8fafc;
      color: #0f172a;
      font-weight: 600;
      border: none;
      border-bottom: 1.5px solid #cbd5e1;
      padding: 8px 10px;
      text-align: left;
      vertical-align: bottom;
    }

    table.table-source td {
      border: none;
      border-bottom: 1px solid #f1f5f9;
      padding: 8px 10px;
      text-align: left;
      vertical-align: top;
      color: #334155;
    }

    table.table-source tr:nth-child(even) td {
      background-color: #fcfdfe;
    }

    hr {
      border: 0;
      border-top: 1px solid #e2e8f0;
      margin: 18px 0;
    }

    /* Tabla de Contenidos (TOC) */
    .toc {
      background-color: #f8fafc;
      border: 1px solid #e2e8f0;
      border-radius: 8px;
      padding: 18px 24px;
      margin-top: 20px;
      margin-bottom: 25px;
      page-break-after: always;
      font-size: 8.5pt;
    }

    .toc h2 {
      margin-top: 0;
      font-size: 14pt;
      margin-bottom: 12px;
      padding-bottom: 6px;
      border-bottom: 2px solid #cbd5e1;
      color: #0f172a;
    }

    .toc-list {
      list-style: none;
      padding-left: 0;
      margin: 0;
    }

    .toc-module-item {
      margin-bottom: 10px;
    }

    .toc-module-link {
      font-weight: 700;
      color: #1e3a8a;
      font-size: 9.5pt;
      display: inline-block;
      margin-bottom: 4px;
    }

    .toc-card-list {
      list-style: none;
      padding-left: 16px;
      margin: 0;
    }

    .toc-card-item {
      font-weight: 400;
      color: #475569;
      margin-bottom: 2px;
      line-height: 1.35;
    }

    .toc a {
      color: inherit;
      text-decoration: none;
    }

    .toc a:hover {
      color: #326ce5;
      text-decoration: underline;
    }
    """

    # 1. Portada
    cover_html = f"""
    <div class="cover">
      <div class="badge-k8s">Kubernetes Administration</div>
      <h1>Training <span>Kubernetes</span> Admin</h1>
      <div class="subtitle">Compendio Técnico Completo &mdash; 93 Tarjetas de Especialización Agrupadas por Módulos</div>
      
      <div class="cover-meta">
        <div class="meta-item">
          <div class="meta-label">Cuaderno NotebookLM</div>
          <div class="meta-val">Training-Kubernetes-Admin</div>
        </div>
        <div class="meta-item">
          <div class="meta-label">Contenido Estructurado</div>
          <div class="meta-val">93 Tarjetas &bull; 10 Módulos Temáticos</div>
        </div>
        <div class="meta-item">
          <div class="meta-label">Autor / Alumno</div>
          <div class="meta-val">Miguel Salinas Gancedo</div>
        </div>
        <div class="meta-item">
          <div class="meta-label">Fecha de Compilación</div>
          <div class="meta-val">30 de Noviembre de 2026</div>
        </div>
      </div>
    </div>
    """

    # 2. Resumen Ejecutivo (Máximo 5 líneas)
    intro_html = f"""
    <div class="intro-box">
      <h2>Resumen Ejecutivo</h2>
      <p>
        Este compendio técnico reúne las 93 tarjetas de conocimiento estructuradas en 10 módulos esenciales para la administración integral de clústeres Kubernetes en entornos productivos. Desde los fundamentos de la arquitectura interna y el plano de control hasta la configuración de redes, almacenamiento persistente, seguridad con RBAC y resolución sistemática de incidencias, esta guía ofrece una referencia exhaustiva, rigurosa y directamente aplicable para administradores e ingenieros de plataforma.
      </p>
    </div>
    """

    # 3. Índice General (TOC)
    toc_lines = ['<div class="toc" id="tabla-de-contenidos">', '<h2>Índice General de Módulos y Tarjetas</h2>', '<ul class="toc-list">']
    for mod_code in sorted(modules.keys()):
        mod_title = MODULE_TITLES.get(mod_code, f"{mod_code} - Módulo General")
        mod_anchor = f"sec-{mod_code.lower()}"
        toc_lines.append(f'<li class="toc-module-item">')
        toc_lines.append(f'  <a class="toc-module-link" href="#{mod_anchor}">{mod_title}</a>')
        toc_lines.append(f'  <ul class="toc-card-list">')
        for card in modules[mod_code]:
            toc_lines.append(f'    <li class="toc-card-item"><a href="#{card["anchor_id"]}">{card["full_title"]}</a></li>')
        toc_lines.append(f'  </ul>')
        toc_lines.append(f'</li>')
    toc_lines.extend(['</ul>', '</div>'])
    toc_html = "\n".join(toc_lines)

    # 4. Cuerpo con los Módulos y Tarjetas
    body_parts = []
    for mod_code in sorted(modules.keys()):
        mod_title = MODULE_TITLES.get(mod_code, f"{mod_code} - Módulo General")
        mod_anchor = f"sec-{mod_code.lower()}"
        cards = modules[mod_code]
        
        banner_html = f"""
        <div class="section-banner" id="{mod_anchor}">
          <h2>{mod_title}</h2>
          <p>Módulo de especialización técnica &bull; {len(cards)} tarjetas de conocimiento</p>
        </div>
        """
        body_parts.append(banner_html)

        for card in cards:
            card_block = f"""
            <div class="card-container" id="{card['anchor_id']}">
              <div class="card-title">
                <span>{card['full_title']}</span>
                <span class="badge-module">{card['module']}</span>
              </div>
              <div class="card-body">
                {card['html_content']}
              </div>
            </div>
            """
            body_parts.append(card_block)

    content_body = "\n".join(body_parts)

    full_html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <title>Training Kubernetes Administrator - Compendio Técnico</title>
  <style>
{css_styles}
  </style>
</head>
<body>
{cover_html}
{intro_html}
{toc_html}
{content_body}
</body>
</html>
"""
    return full_html


def _get_mono_space_glyphs_for_page(page):
    """Obtiene el ID de glifo correspondiente al espacio (U+0020) para cada fuente monoespaciada de la página."""
    space_glyphs = {}
    fonts = page.get("/Resources", {}).get("/Font", {})
    for fname, fref in fonts.items():
        fobj = fref.get_object()
        if "Mono" not in str(fobj.get("/BaseFont", "")):
            continue
        tounicode_ref = fobj.get("/ToUnicode")
        if not tounicode_ref:
            continue
        tounicode = tounicode_ref.get_object().get_data().decode("latin1", errors="replace")
        found = None
        for sec in re.findall(r"beginbfchar(.*?)endbfchar", tounicode, re.DOTALL):
            m = re.search(r"<([0-9A-Fa-f]{4})>\s*<0020>", sec)
            if m:
                found = m.group(1).upper()
                break
        if not found:
            for sec in re.findall(r"beginbfrange(.*?)endbfrange", tounicode, re.DOTALL):
                for rm in re.finditer(r"<([0-9A-Fa-f]{4})>\s*<([0-9A-Fa-f]{4})>\s*<([0-9A-Fa-f]{4})>", sec):
                    s, e, d = int(rm.group(1), 16), int(rm.group(2), 16), int(rm.group(3), 16)
                    if d <= 0x0020 <= d + (e - s):
                        found = f"{s + (0x0020 - d):04X}"
                        break
                if found:
                    break
        if found:
            space_glyphs[fname] = found
    return space_glyphs


def _count_space_glyphs(hex_str, space_glyph):
    """Cuenta cuántos glifos de espacio contiene un operando hexadecimal si todos son espacios."""
    if not hex_str or len(hex_str) % 4 != 0:
        return 0
    glyphs = [hex_str[k : k + 4].upper() for k in range(0, len(hex_str), 4)]
    if all(g == space_glyph for g in glyphs):
        return len(glyphs)
    return 0


def preserve_code_indentation_actualtext(writer):
    """Envuelve los espacios iniciales de las líneas de código en /Span << /ActualText >> para preservar la indentación al copiar."""
    tf_re = re.compile(r"^(/F\d+)\s+([\d.]+)\s+Tf$")
    tm_re = re.compile(r"^([\d.-]+\s+[\d.-]+\s+[\d.-]+\s+[\d.-]+)\s+([\d.-]+)\s+([\d.-]+)\s+Tm$")
    tj_re = re.compile(r"^(?:([\d.-]+)\s+([\d.-]+)\s+Td\s+)?<([0-9A-Fa-f]+)>\s+Tj$")

    wrapped_total = 0
    for page in writer.pages:
        space_glyphs = _get_mono_space_glyphs_for_page(page)
        if not space_glyphs:
            continue
        contents = page.get_contents()
        if not hasattr(contents, "get_data"):
            continue
        data = contents.get_data().decode("latin1")
        lines = data.splitlines()
        out = []
        i = 0
        page_changed = False

        while i < len(lines):
            if lines[i] == "BT":
                end1 = i + 1
                while end1 < len(lines) and lines[end1] != "ET":
                    end1 += 1
                body1 = lines[i + 1 : end1]

                if len(body1) >= 3:
                    m_tf1 = tf_re.match(body1[0])
                    m_tm1 = tm_re.match(body1[1])
                    sg = space_glyphs.get(m_tf1.group(1)) if m_tf1 else None
                    if m_tf1 and m_tm1 and sg:
                        ops1 = body1[2:]
                        parsed_ops = [tj_re.match(op) for op in ops1]
                        if all(parsed_ops):
                            # Caso 1: bloque BT..ET separado que solo contiene espacios iniciales antes de otro bloque BT..ET en la misma línea
                            if end1 + 1 < len(lines) and lines[end1 + 1] == "BT":
                                n_spaces_list = [_count_space_glyphs(m.group(3), sg) for m in parsed_ops]
                                if all(n > 0 for n in n_spaces_list):
                                    end2 = end1 + 2
                                    while end2 < len(lines) and lines[end2] != "ET":
                                        end2 += 1
                                    body2 = lines[end1 + 2 : end2]
                                    if len(body2) >= 3:
                                        m_tf2 = tf_re.match(body2[0])
                                        m_tm2 = tm_re.match(body2[1])
                                        if (
                                            m_tf2
                                            and m_tm2
                                            and m_tf2.group(0) == m_tf1.group(0)
                                            and m_tm2.group(1) == m_tm1.group(1)
                                            and m_tm2.group(3) == m_tm1.group(3)
                                            and float(m_tm2.group(2)) > float(m_tm1.group(2))
                                        ):
                                            total_spaces = sum(n_spaces_list)
                                            actual_hex = "FEFF" + ("0020" * total_spaces)
                                            out.append(f"/Span << /ActualText <{actual_hex}> >> BDC")
                                            out.extend(lines[i : end1 + 1])
                                            out.append("EMC")
                                            out.extend(lines[end1 + 1 : end2 + 1])
                                            i = end2 + 1
                                            wrapped_total += 1
                                            page_changed = True
                                            continue

                            # Caso 2: bloque BT..ET único que comienza con espacios iniciales seguidos de código
                            n_lead_ops = 0
                            total_spaces = 0
                            dx = 0.0
                            for m in parsed_ops:
                                n_sp = _count_space_glyphs(m.group(3), sg)
                                if n_sp > 0:
                                    n_lead_ops += 1
                                    total_spaces += n_sp
                                    if m.group(1) is not None:
                                        dx += float(m.group(1))
                                else:
                                    break

                            if 0 < n_lead_ops < len(parsed_ops):
                                first_non = parsed_ops[n_lead_ops]
                                if first_non.group(1) is not None:
                                    dx += float(first_non.group(1))
                                new_x = float(m_tm1.group(2)) + dx
                                actual_hex = "FEFF" + ("0020" * total_spaces)
                                out.append(f"/Span << /ActualText <{actual_hex}> >> BDC")
                                out.append("BT")
                                out.append(body1[0])
                                out.append(body1[1])
                                out.extend(ops1[:n_lead_ops])
                                out.append("ET")
                                out.append("EMC")
                                out.append("BT")
                                out.append(body1[0])
                                out.append(f"{m_tm1.group(1)} {new_x:g} {m_tm1.group(3)} Tm")
                                out.append(f"<{first_non.group(3)}> Tj")
                                out.extend(ops1[n_lead_ops + 1 :])
                                out.append("ET")
                                i = end1 + 1
                                wrapped_total += 1
                                page_changed = True
                                continue

                out.extend(lines[i : end1 + 1])
                i = end1 + 1
            else:
                out.append(lines[i])
                i += 1

        if page_changed:
            contents.set_data("\n".join(out).encode("latin1"))
            page.replace_contents(contents)

    print(f"Líneas de código con indentación protegida (/ActualText): {wrapped_total}")


def add_pdf_bookmarks(pdf_path, modules):
    """Protege la indentación de bloques de código e inyecta el árbol de marcadores (2 niveles) en el PDF con pypdf."""
    print("Post-procesando PDF (protección de indentación en código y marcadores)...")
    reader = pypdf.PdfReader(pdf_path)
    writer = pypdf.PdfWriter()
    writer.append(reader)

    preserve_code_indentation_actualtext(writer)

    named_dests = reader.named_destinations

    def find_page(target_id):
        for key in (target_id, "/" + target_id):
            if key in named_dests:
                return reader.get_destination_page_number(named_dests[key])
        return None

    # Recorrer módulos y tarjetas
    for mod_code in sorted(modules.keys()):
        mod_title = MODULE_TITLES.get(mod_code, f"{mod_code} - Módulo General")
        mod_anchor = f"sec-{mod_code.lower()}"
        mod_page = find_page(mod_anchor)
        
        if mod_page is None and modules[mod_code]:
            mod_page = find_page(modules[mod_code][0]["anchor_id"])
        
        if mod_page is not None:
            mod_outline = writer.add_outline_item(mod_title, mod_page)
            for card in modules[mod_code]:
                card_page = find_page(card["anchor_id"])
                if card_page is not None:
                    writer.add_outline_item(card["full_title"], card_page, parent=mod_outline)

    temp_path = pdf_path + ".tmp"
    with open(temp_path, "wb") as f:
        writer.write(f)
    os.replace(temp_path, pdf_path)
    print("Marcadores inyectados con éxito.")


def main():
    print("=== Pipeline de Generación de PDF: Training-Kubernetes-Admin (High-Fidelity) ===")
    
    # 1. Obtención de fuentes nativas (AST)
    ast_sources = fetch_all_sources_ast()
    print(f"Total de fuentes AST obtenidas: {len(ast_sources)}")

    # 2. Parseo y agrupación de bloques AST
    modules = parse_and_group_sources(ast_sources)
    total_cards = sum(len(c) for c in modules.values())
    print(f"Tarjetas agrupadas en {len(modules)} módulos: total {total_cards}")

    # 3. Construcción del documento HTML
    os.makedirs(DOCS_DIR, exist_ok=True)
    full_html = build_html_document(modules)
    with open(HTML_PATH, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"Documento HTML generado: {HTML_PATH}")

    # 4. Compilación de HTML a PDF con Google Chrome headless
    chrome_candidates = [
        "/usr/bin/google-chrome",
        "/usr/bin/google-chrome-stable",
        "/usr/bin/chromium",
        "/usr/bin/chromium-browser",
        "/opt/google/chrome/chrome",
    ]
    chrome_bin = None
    for cand in chrome_candidates:
        if os.path.exists(cand):
            chrome_bin = cand
            break
        found = shutil.which(cand)
        if found:
            chrome_bin = found
            break

    if not chrome_bin:
        print("Error: No se encontró un binario de Google Chrome o Chromium.")
        sys.exit(1)

    print(f"Compilando PDF con {chrome_bin} headless...")
    cmd = [
        chrome_bin,
        "--headless",
        "--no-sandbox",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--enable-local-file-accesses",
        "--user-data-dir=/tmp/chrome-user-data-k8s",
        "--no-pdf-header-footer",
        f"--print-to-pdf={PDF_PATH}",
        f"file://{HTML_PATH}",
    ]

    if os.path.exists(PDF_PATH):
        os.remove(PDF_PATH)

    res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if res.returncode != 0 or not os.path.exists(PDF_PATH):
        print("Error al compilar PDF:")
        print(res.stderr)
        sys.exit(1)

    size_kb = os.path.getsize(PDF_PATH) / 1024
    print(f"PDF base generado: {PDF_PATH} ({size_kb:.1f} KB)")

    # 5. Inyección de marcadores
    add_pdf_bookmarks(PDF_PATH, modules)

    final_size_kb = os.path.getsize(PDF_PATH) / 1024
    print(f"¡Proceso completado! Archivo final: {PDF_PATH} ({final_size_kb:.1f} KB)")


if __name__ == "__main__":
    main()
