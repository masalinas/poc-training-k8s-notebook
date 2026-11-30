# Compendio Técnico de Administración de Kubernetes
## Cuaderno Digital y Pipeline Automatizado de Compilación PDF desde NotebookLM

<div align="center">

![Kubernetes](https://img.shields.io/badge/Kubernetes-v1.31-326CE5?logo=kubernetes&logoColor=white)
![NotebookLM](https://img.shields.io/badge/NotebookLM-93_Tarjetas-4285F4?logo=google&logoColor=white)
![Módulos](https://img.shields.io/badge/Módulos-10_Bloques-orange)
![Deliverable](https://img.shields.io/badge/PDF-k8s--admin--notebook.pdf_(232_págs)-red?logo=adobeacrobatreader)
![HTML](https://img.shields.io/badge/HTML-k8s--admin--notebook.html-E34F26?logo=html5&logoColor=white)
![Certificación](https://img.shields.io/badge/Certificación-CKA_%7C_CKS-blue?logo=linuxfoundation&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)

**Material de Referencia Integral y Motor de Generación:** Compendio técnico de especialización con 93 tarjetas de conocimiento extraídas del cuaderno oficial de NotebookLM (`Training-Kubernetes-Admin`), estructuradas en 10 módulos temáticos, maquetadas en HTML semántico y compiladas a un documento PDF de alta fidelidad (232 páginas) con tabla de contenidos interactiva y árbol jerárquico de marcadores en el panel lateral (Document Outlines).

</div>

---

Este repositorio contiene el material técnico completo y el motor de compilación automatizado para procesar, maquetar y exportar a PDF todo el conocimiento contenido en el cuaderno de NotebookLM **Training-Kubernetes-Admin**, orientado a la administración de clústeres en producción y preparación para las certificaciones oficiales **CKA** (Certified Kubernetes Administrator) y **CKS** (Certified Kubernetes Security Specialist).

---

### Entregables del Proyecto

1. **[k8s-admin-notebook.pdf](file:///home/miguel/git/poc-training-k8s-notebook/k8s-admin-notebook.pdf)**: Documento PDF de 232 páginas en tamaño A4 con maquetación profesional basada en el diseño de `k8s-cluster-kubeadm.pdf`. Incorpora portada técnica, resumen ejecutivo, tabla de contenidos con enlaces interactivos de anclaje y árbol jerárquico de 2 niveles inyectado en el panel lateral (Document Outlines) para navegación instantánea.
2. **[docs/k8s-admin-notebook.html](file:///home/miguel/git/poc-training-k8s-notebook/docs/k8s-admin-notebook.html)**: Documento HTML semántico con tipografías vectoriales (`Inter` y `JetBrains Mono`), 78 tablas restauradas con fidelidad nativa, 200 bloques de código multilínea con formato oscuro y banners de sección temáticos.
3. **[scripts/build_k8s_admin_pdf.py](file:///home/miguel/git/poc-training-k8s-notebook/scripts/build_k8s_admin_pdf.py)**: Pipeline en Python que interactúa con la API de NotebookLM, parsea el AST enriquecido de cada fuente (bloques de texto, tablas, código, listas y encabezados), renderiza el HTML y orquesta la compilación headless vía Google Chrome y `pypdf`.

---

### Estructura de Módulos (93 Tarjetas de Conocimiento)

- **MOD01 - Arquitectura y Componentes del Clúster (10 tarjetas)**: Visión global del Control Plane vs Data Plane, etcd y algoritmo Raft, componentes del Worker Node, flujo de peticiones, modelos de red CNI (Calico vs Flannel), instalación y pre-requisitos con Kubeadm en VirtualBox, inicialización (`kubeadm init`/`join`) y gestión de contextos con Kubeconfig.
- **MOD02 - Cargas de Trabajo y Controladores (Workloads) (10 tarjetas)**: Anatomía y fases del Pod, Deployments y ReplicaSets declarativos, estrategias RollingUpdate vs Recreate, historial de revisiones y rollbacks, StatefulSets con Headless Services, DaemonSets, Jobs y CronJobs batch, y ciclo limpio de terminación (Graceful Shutdown).
- **MOD03 - Redes y Servicios en Kubernetes (11 tarjetas)**: Abstracción de IPs efímeras mediante Services, modos de operación de Kube-Proxy (iptables vs IPVS), topología y flujo externo-interno, tipos de servicio (ClusterIP, NodePort, LoadBalancer), ingress controllers, reglas L7, TLS termination y resolución DNS interna con CoreDNS.
- **MOD04 - Almacenamiento Persistente y Volúmenes (9 tarjetas)**: Almacenamiento efímero vs persistente, arquitectura CSI (Container Storage Interface), ciclo de vida de PersistentVolumes (PV) y PersistentVolumeClaims (PVC), aprovisionamiento dinámico con StorageClasses, políticas de retención y modos de acceso (RWO, ROX, RWX).
- **MOD05 - Gestión y Gobernanza de Recursos de Cómputo (9 tarjetas)**: Mitigación del vecino ruidoso (Noisy Neighbor), configuración precisa de Requests y Limits de CPU/Memoria, clases de Calidad de Servicio (Guaranteed, Burstable, BestEffort), gobernanza multitenant con ResourceQuotas y LimitRanges, y control de prioridad de scheduling con PriorityClasses.
- **MOD06 - Seguridad, Control de Acceso (RBAC) y Políticas (12 tarjetas)**: Modelo de autenticación y autorización en la API REST, RBAC exhaustivo (Roles, ClusterRoles, RoleBindings, ClusterRoleBindings), gestión y rotación de ServiceAccounts, microsegmentación y aislamiento Zero-Trust con NetworkPolicies, y gestión segura de secretos (etcd encryption, SOPS, Sealed Secrets).
- **MOD07 - Monitorización, Logging y Troubleshooting (12 tarjetas)**: Métricas con Metrics Server, arquitectura de monitorización con Prometheus y Grafana, agentes de logging centralizado (Fluentd/Fluentbit), metodología de diagnóstico sistemático y resolución de escenarios críticos: Pods en Pending, CrashLoopBackOff, desalojos por memoria (OOMKilled - Exit Code 137) y fallos de resolución DNS.
- **MOD08 - Gestión de Paquetes y Despliegues con Helm (8 tarjetas)**: Problemática de manifiestos YAML estáticos, anatomía de un Helm Chart, motor de plantillas de Go (variables, pipelines y funciones), parametrización multientorno (`values-dev` vs `values-prod`), ciclo de vida de releases y repositorios, actualizaciones atómicas y rollbacks seguros, hooks de despliegue y validación con `helm lint`.
- **MOD09 - Escalabilidad, Mantenimiento y Operaciones Avanzadas (9 tarjetas)**: Los tres niveles de autoscaling en Kubernetes, escalado horizontal con HPA (CPU/RAM y métricas custom), dimensionamiento con VPA, mantenimiento seguro de nodos (`kubectl cordon` y `drain`), protección de disponibilidad con PodDisruptionBudgets (PDB), actualizaciones de versión del clúster paso a paso, copias de seguridad de etcd con `etcdctl snapshot`, procedimientos de restauración y checklist de hardening.
- **MOD10 - Resumen de Competencias, Certificaciones y Recursos (3 tarjetas)**: Consolidación de competencias operativas y arquitectónicas, hoja de ruta técnica para certificaciones oficiales CKA y CKS, y recopilación de herramientas esenciales del ecosistema (k9s, kubectx/kubens, popeye, kyverno).

---

### Pipeline de Compilación

```
+-----------------------------+
|    NotebookLM (API/CLI)     |
|   93 Fuentes Estructuradas  |
+-----------------------------+
               |
               v [nlm source list / RPC_GET_SOURCE]
+-----------------------------+
|    Parser AST en Python     |
| .cache/sources_ast.json     | ---> [78 Tablas, 200 Bloques de Código, Listas, Headings]
+-----------------------------+
               |
               v
+-----------------------------+
|   docs/k8s-admin-notebook   | ---> HTML semántico con diseño Inter + JetBrains Mono,
|           (.html)           |      portada técnica, resumen y TOC interactivo
+-----------------------------+
               |
               v [google-chrome --headless --print-to-pdf]
+-----------------------------+
|   PDF Base (Sin Marcadores) |
+-----------------------------+
               |
               v [pypdf.PdfWriter / add_outline_item]
+-----------------------------+
|   k8s-admin-notebook.pdf    | ---> Documento final con navegación jerárquica
|      (232 Páginas)          |      completa en el Panel Lateral (Outlines)
+-----------------------------+
```

---

### Prerrequisitos y Uso

#### 1. Prerrequisitos del Sistema

- **Python 3.11+**: Con librerías `pypdf` y `markdown`.
- **Google Chrome / Chromium**: Instalado en el sistema para renderizado headless.
- **NotebookLM CLI**: Herramienta `notebooklm-mcp-cli` (`nlm`) instalada y autenticada con la cuenta de Google propietaria del cuaderno:
  ```bash
  nlm login
  ```

#### 2. Compilación del Documento

Para regenerar el documento HTML y el archivo PDF compilado:

```bash
# Ejecutar el pipeline de extracción y compilación
python3 scripts/build_k8s_admin_pdf.py
```

*Nota: La primera ejecución descargará y almacenará en caché local (`.cache/sources_ast.json`) el árbol sintáctico completo de las 93 fuentes. Las ejecuciones posteriores reutilizarán la caché para compilar en segundos.*
