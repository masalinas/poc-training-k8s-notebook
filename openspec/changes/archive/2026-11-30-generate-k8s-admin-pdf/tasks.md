# Tasks: Generación de Documento PDF para Training-Kubernetes-Admin

## 1. Extracción y Preparación de Datos de NotebookLM

- [x] 1.1 Implementar módulo de extracción y cacheo en `scripts/build_k8s_admin_pdf.py` para consultar las 93 fuentes del cuaderno `16de0f29-ae20-4c87-868b-6a23c5ec1caf` vía CLI `nlm` y verificar que genera `.cache/sources_data.json` con 93 registros.
- [x] 1.2 Implementar función de extracción de contenido para separar la pregunta del usuario y aislar la respuesta de Gemini, verificando que se conserva el 100% del texto y formato original de la respuesta sin incluir el prompt.
- [x] 1.3 Implementar agrupación por módulos (`MOD01` a `MOD10`) aplicando los títulos descriptivos acordados y verificar que cada tarjeta se asigna con su título `<NUMERO_MODULO> - <TITULO_TARJETA>` y anclaje HTML único.

## 2. Maquetación y Renderizado HTML

- [x] 2.1 Configurar estilos CSS en la plantilla HTML (`Inter`, `JetBrains Mono`, `@page A4`, banners de sección, cajas oscuras de código y pie de página con numeración dinámica) siguiendo el diseño de `poc-training-k8s-cluster-kubeadm`.
- [x] 2.2 Diseñar la portada técnica con título, subtítulo, badge K8s, metadatos y el resumen ejecutivo de 5 líneas, verificando su maquetación A4.
- [x] 2.3 Generar el índice general (TOC) con enlaces interactivos (`href="#card-..."`) hacia todos los módulos y tarjetas.
- [x] 2.4 Renderizar el documento HTML completo en `docs/k8s-admin-notebook.html` convirtiendo el markdown de las respuestas a HTML semántico y verificar tablas y bloques de comandos.

## 3. Compilación a PDF y Marcadores de Panel Lateral

- [x] 3.1 Compilar el archivo HTML resultante a PDF (`k8s-admin-notebook.pdf`) mediante Google Chrome headless y verificar la correcta generación del archivo físico.
- [x] 3.2 Inyectar el árbol jerárquico de marcadores (Document Outlines) en 2 niveles (Módulos y Tarjetas) usando `pypdf` y verificar que el visor PDF muestra el árbol completo en el panel lateral.
- [x] 3.3 Realizar comprobación final de calidad del PDF generado, verificando navegación interna, numeración de páginas y visualización de código sin desbordamientos.
