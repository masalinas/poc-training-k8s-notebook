# Proposal: Generación de Documento PDF desde Cuaderno Training-Kubernetes-Admin

## Why

El cuaderno de NotebookLM **Training-Kubernetes-Admin** contiene 93 fuentes técnicas estructuradas que cubren desde la arquitectura interna del clúster hasta troubleshooting y operaciones avanzadas. Actualmente este material solo es accesible de manera fragmentada dentro de la interfaz web de NotebookLM. Es necesario consolidar y compilar todas las fuentes en un documento PDF imprimible, estructurado y profesional, con una tabla de contenidos interactiva y un árbol de marcadores en el panel lateral (PDF outlines), manteniendo una maquetación y estilo visual homogéneo al de la guía técnica de referencia `k8s-cluster-kubeadm.pdf`.

## What Changes

- **Extracción automatizada de fuentes**: Extracción de las 93 tarjetas desde el cuaderno de NotebookLM usando la CLI `nlm` sin alteración de texto.
- **Estructuración jerárquica por módulos**: Agrupación sistemática de las 93 tarjetas en 10 módulos (`MOD01` a `MOD10`), encabezados con títulos descriptivos.
- **Formateo fidedigno de tarjetas**: Cada tarjeta incluirá su título `<NUMERO_MODULO> - <TITULO_TARJETA>` y el contenido íntegro de la respuesta del modelo Gemini sin modificaciones ni adiciones.
- **Portada y resumen ejecutivo**: Portada profesional con metadatos de autoría y origen, seguida de una introducción/resumen no mayor a 5 líneas.
- **Índice interactivo (TOC)**: Tabla de contenidos completa con enlaces internos de anclaje para salto directo a cada módulo y tarjeta.
- **Marcadores de navegación en panel lateral (PDF Outlines)**: Inyección de árbol jerárquico de 2 niveles (Módulos -> Tarjetas) en el PDF para navegación instantánea desde el panel lateral del visor PDF.
- **Estilos y maquetación visual profesional**: Adopción de la paleta y tipografía (`Inter`, `JetBrains Mono`, banners con gradientes, cajas de código oscuras y paginación) de la guía de referencia `k8s-cluster-kubeadm.pdf`.

## Capabilities

### New Capabilities
- `notebook-pdf-generation`: Capacidad para extraer fuentes estructuradas de NotebookLM, procesar el markdown, renderizar el documento HTML y compilar el archivo PDF final con marcadores jerárquicos en el panel lateral.

### Modified Capabilities
Ninguna (el proyecto base no tiene especificaciones previas).

## Impact

- **Nuevos scripts y herramientas**: Script en Python para automatizar la extracción vía `nlm`, generación del HTML y compilación a PDF con `google-chrome` headless y `pypdf`.
- **Artefactos generados**: Documento PDF final en la raíz del proyecto (`k8s-admin-notebook.pdf`) y documento HTML intermedio en `docs/`.
- **Dependencias**: Requiere la CLI `nlm` autenticada, `google-chrome` y librerías Python (`pypdf`, `markdown`).
