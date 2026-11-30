# Design: Pipeline de Generación PDF para Training-Kubernetes-Admin

## Context

El proyecto requiere compilar 93 fuentes técnicas del cuaderno de NotebookLM `Training-Kubernetes-Admin` (ID: `16de0f29-ae20-4c87-868b-6a23c5ec1caf`) en un único documento PDF interactivo y navegable. La referencia técnica y visual establecida es la guía `/home/miguel/git/poc-training-k8s-cluster-kubeadm/k8s-cluster-kubeadm.pdf`, la cual utiliza un pipeline basado en Python, HTML/CSS (@page, Inter, JetBrains Mono, Flexbox/Grid), renderizado mediante Chrome headless y post-procesamiento con `pypdf` para inyectar marcadores jerárquicos (Document Outlines).

## Goals / Non-Goals

**Goals:**
- Implementar un script en Python (`scripts/build_k8s_admin_pdf.py`) que:
  1. Extraiga las 93 fuentes usando `nlm source list` y `nlm source content` en formato JSON con cacheo local para optimizar reejecuciones.
  2. Parse cada fuente extrayendo exactamente la respuesta de Gemini (tras el delimitador `Gemini\n\n:\n\n`), sin alterar su contenido, tablas ni bloques de código.
  3. Agrupe las fuentes por módulo (MOD01 al MOD10) con sus títulos descriptivos acordados.
  4. Genere un HTML profesional (`docs/k8s-admin-notebook.html`) con portada, resumen de 5 líneas, índice general interactivo y banners temáticos.
  5. Compile el HTML a PDF (`k8s-admin-notebook.pdf`) mediante Google Chrome headless.
  6. Inyecte los marcadores jerárquicos en el PDF con `pypdf` para poblar el panel lateral de navegación en 2 niveles (Módulos -> Tarjetas).

**Non-Goals:**
- Reescribir o resumir las respuestas de las fuentes (el contenido debe ser 100% fidedigno al original).
- Modificar el cuaderno original en NotebookLM (operación de solo lectura).
- Desarrollar un visor web interactivo dinámico (el objetivo es un PDF autónomo e imprimible).

## Decisions

### Decisión 1: Pipeline HTML intermedio + Chrome Headless vs Motor Nativo (WeasyPrint / ReportLab)
- **Elección**: Generación de HTML/CSS y compilación con `google-chrome --headless --print-to-pdf`.
- **Rationale**: Mantiene el 100% de paridad visual con la guía de referencia `k8s-cluster-kubeadm.pdf`. Chrome soporta nativamente tipografías modernas de Google Fonts (`Inter`, `JetBrains Mono`), sintaxis moderna de CSS Grid/Flexbox y renderizado fiel de tablas y bloques de código complejos sin inconsistencias tipográficas.
- **Alternativas consideradas**: WeasyPrint (requiere dependencias C como Pango/Cairo y presenta problemas ocasionales de maquetación en tablas largas) y ReportLab (exige codificar manualmente la diagramación y el layout en Python).

### Decisión 2: Inyección de Marcadores PDF con `pypdf`
- **Elección**: Post-procesar el PDF generado por Chrome usando `pypdf.PdfWriter` y `add_outline_item`.
- **Rationale**: Aunque Chrome headless genera PDFs con enlaces internos (`href="#id"`), no siempre incluye los metadatos de "Document Outlines" (marcadores del panel lateral) automáticamente a partir de encabezados HTML. La inyección programática mediante `pypdf` garantiza que el panel lateral de Acrobat, Evince, Edge o Chrome contenga el árbol jerárquico navegable con los 10 módulos y las 93 tarjetas.
- **Alternativas consideradas**: Depender exclusivamente de las etiquetas de encabezado de Chrome (no siempre genera bookmarks jerárquicos fiables en modo headless).

### Decisión 3: Cacheo Local de Fuentes Extraídas de NotebookLM
- **Elección**: Almacenar las 93 fuentes en un directorio temporal/cache (`.cache/sources_data.json`).
- **Rationale**: Consultar 93 fuentes individualmente vía CLI `nlm` requiere 93 peticiones remotas que toman entre 30 y 60 segundos. El cacheo permite iterar rápidamente sobre la maquetación HTML/CSS y la compilación PDF sin saturar la cuota ni depender constantemente de la red.

### Decisión 4: Formateo y Parsing de Tarjetas
- **Elección**: Extracción por expresión regular de los bloques `User\n\n:\n\n <prompt>` y `Gemini\n\n:\n\n <respuesta>`. Convertir el markdown de la respuesta a HTML mediante `markdown` de Python con extensiones habilitadas (`tables`, `fenced_code`, `codehilite`).
- **Rationale**: Garantiza que las tablas formateadas en texto plano o markdown y los bloques de comandos de Kubernetes se rendericen como elementos HTML semánticos (`<table>`, `<pre><code>`) con el estilo visual oscuro y tipografía monoespaciada requerida.

## Risks / Trade-offs

- **[Riesgo] Gran volumen de páginas del PDF (93 fuentes técnicas)** → *Mitigación*: Optimizar saltos de página con reglas CSS (`page-break-inside: avoid` en tarjetas pequeñas y `page-break-after: avoid` en encabezados) para evitar cortes huérfanos sin generar exceso de espacios en blanco.
- **[Riesgo] Tiempo de extracción inicial de 93 fuentes** → *Mitigación*: Implementar barra de progreso / log informativo durante la descarga y almacenar el resultado en cache JSON reutilizable.
- **[Riesgo] Inconsistencias en formato de código o tablas de algunas respuestas** → *Mitigación*: Utilizar extensiones estándar de Markdown (`tables`, `fenced_code`) y estilos CSS robustos con `overflow-wrap: break-word` y ajuste horizontal automático.
