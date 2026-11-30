# Spec Delta: notebook-pdf-generation

## Purpose

Define los requisitos de extracción, estructuración modular y compilación a documento PDF del cuaderno Training-Kubernetes-Admin de NotebookLM con marcadores jerárquicos en el panel lateral.

## ADDED Requirements

### Requirement: Extracción Automatizada y Fidedigna de Fuentes
The system SHALL extraer las 93 fuentes del cuaderno Training-Kubernetes-Admin sin alterar su texto original, separando la pregunta del usuario y conservando exclusivamente la respuesta íntegra del modelo Gemini.

#### Scenario: Extracción de tarjetas sin alteración
- **WHEN** se ejecuta el proceso de extracción sobre el cuaderno de NotebookLM
- **THEN** se obtienen las 93 fuentes técnicas y se extrae el contenido de la respuesta de Gemini preservando el formato original, tablas y bloques de código.

### Requirement: Agrupación Estructurada por Módulos
The system SHALL agrupar las 93 tarjetas en 10 módulos temáticos identificados por su código MOD01 a MOD10, asignando a cada sección un título descriptivo y formateando cada tarjeta como `<NUMERO_MODULO> - <TITULO_TARJETA>`.

#### Scenario: Clasificación modular correcta
- **WHEN** se procesan los títulos de las fuentes con formato `<MODULO>-<NUMERO> - <TITULO>`
- **THEN** cada tarjeta se asigna a su módulo correspondiente del MOD01 al MOD10 y se le asigna un anclaje unívoco para navegación interna.

### Requirement: Portada, Resumen Ejecutivo e Índice Interactivo
The system SHALL incluir una portada con metadatos técnicos, una introducción resumen de máximo 5 líneas y un índice general (TOC) interactivo con enlaces de salto directo a cada módulo y tarjeta.

#### Scenario: Navegación desde el índice general
- **WHEN** el usuario hace clic sobre un módulo o tarjeta en el índice del documento
- **THEN** el lector o visor salta inmediatamente a la sección correspondiente mediante su enlace interno.

### Requirement: Compilación PDF con Marcadores en Panel Lateral
The system SHALL compilar el documento en formato PDF tamaño A4 con el estilo visual de referencia e inyectar un árbol de marcadores jerárquico de 2 niveles visible en el panel lateral de visores PDF.

#### Scenario: Visualización del panel lateral de marcadores en el visor PDF
- **WHEN** el lector abre el documento PDF compilado y despliega el panel lateral de navegación
- **THEN** se visualiza el árbol jerárquico con los 10 módulos en el primer nivel y todas sus respectivas tarjetas en el segundo nivel, permitiendo el salto directo a su página de inicio.
