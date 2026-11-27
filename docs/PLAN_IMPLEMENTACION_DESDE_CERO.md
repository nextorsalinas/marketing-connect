# Plan Maestro de Implementación desde Cero — Marketing Connect (v2)

> **Proyecto:** Marketing Connect (Agent Harness Workspace estilo Antigravity + RAG de PDFs + Comunicaciones Omnicanal Email/SMS/WhatsApp + BI/ML Propio)  
> **Cuenta Titular Aislada:** `nestybarranco@gmail.com`  
> **Repositorio Privado:** `https://github.com/nextorsalinas/marketing-connect`  
> **Regla de Oro:** 100% independiente en cuentas, nube, dominio, bases de datos y credenciales respecto a cualquier otro proyecto previo.

---

## 1. Visión Arquitectónica General (Workspace Nativo + 2 VMs OCI Always Free)

```mermaid
flowchart TB
    subgraph Client ["Interfaz Nativa estilo Antigravity (Next.js + shadcn/ui + assistant-ui)"]
        LEFT["Panel Izquierdo\nMarcas · PDFs · Campañas · Evals"]
        MID["Panel Central\nAgente + Traza Tools + Aprobación HITL"]
        RIGHT["Panel Derecho (Workbench)\nPreview Email/SMS/WA · PDF · BI/Marimo"]
    end

    subgraph VM1 ["VM 1: mc-comm-vm (OCI Always Free — 2 OCPU / 12 GB RAM)"]
        NGINX["Nginx SSL Gateway\n(Let's Encrypt HTTPS)"]
        WEB["Workspace UI (Next.js)"]
        HARNESS["Marketing Harness API\n(FastAPI + FastMCP + Guardrails + Evals)"]
        RAG["Pipeline PDF -> Chunks -> Embeddings"]
        PG[("PostgreSQL 16 + pgvector\nVectores · Archiving · Opt-out · Telemetría")]
        REDIS[("Redis 7\nColas · Rate Limits")]
        LISTMONK["Listmonk (Docker)\nListas · Plantillas · Bajas Email"]
        N8N["n8n Self-Hosted (Docker)\nJourneys Multicanal"]
        EVO["Evolution API (Docker)\nWhatsApp MVP"]
        CHATWOOT["Chatwoot (Fase 5B Opcional)\nBandeja Community Managers"]
    end

    subgraph VM2 ["VM 2: mc-analytics-vm (OCI Always Free — 2 OCPU / 12 GB RAM)"]
        SUP["Apache Superset (Instancia Nueva)\nDashboards BI de Marketing"]
        NES["NESCODE Sandbox (Instancia Nueva)\nV8 Isolates + Docker Python ML"]
        MAR["Marimo Reactive Engine\nGráficas Verificadas WebSocket"]
    end

    subgraph GCP ["GCP Free Tier (nestybarranco@gmail.com)"]
        GCS["Cloud Storage / Drive\nEspejo PDFs y Artefactos"]
        GEMINI["Gemini API / Embeddings\n(Opcional Capa Gratuita)"]
    end

    subgraph Delivery ["Proveedores Mayoristas Directos (Sin Licencia CCM)"]
        SES["Amazon SES / Resend\nEntrega Email + Webhooks Rebotes"]
        TWILIO["Twilio / Telnyx / Agregador MX\nEntrega SMS + Opt-out"]
        META["Meta WhatsApp Cloud API\n(Oficial Escala)"]
    end

    LEFT & MID & RIGHT --> NGINX
    NGINX --> WEB
    NGINX --> HARNESS
    NGINX --> SUP
    NGINX --> MAR

    HARNESS --> RAG --> PG
    HARNESS <--> REDIS
    HARNESS <--> LISTMONK --> SES
    HARNESS <--> N8N
    HARNESS <--> EVO
    HARNESS <--> META
    HARNESS --> TWILIO
    HARNESS <--> CHATWOOT
    HARNESS <-->|"Red Privada OCI 10.10.0.x"| NES
    HARNESS -->|"Sync + WS Verify"| MAR
    SUP -->|"Lectura Segura VCN"| PG
    RAG -.-> GCS
    RAG -.-> GEMINI
```

### Por qué esta arquitectura (sin LibreChat ni MongoDB)
- **Apariencia profesional tipo Antigravity / Agent Harness desde el Día 1:** interfaz propia de 3 paneles (`Next.js + Tailwind + shadcn/ui + assistant-ui` usando eventos SSE / protocolo AG-UI) con trazas de herramientas colapsables, tarjetas nativas de aprobación *Human-in-the-Loop* y vista previa viva de correos, SMS, WhatsApp, PDFs y gráficas.
- **Un solo motor de datos (`PostgreSQL 16 + pgvector`):** elimina MongoDB y reduce drásticamente el consumo de RAM y la complejidad operativa.
- **Aprovechamiento óptimo de OCI Always Free (4 OCPUs / 24 GB RAM = $0/mes):** dividir en **VM 1 (Comunicaciones y Bot)** y **VM 2 (Superset + NESCODE Sandbox + Marimo)** garantiza que el entrenamiento ML o los dashboards de BI jamás afecten la latencia ni entregabilidad de correos, SMS o WhatsApp.

---

## 2. Fase 0 — Creación de Cuentas Limpias y Aisladas (`nestybarranco@gmail.com`)

**Objetivo:** Dejar todas las cuentas, llaves y DNS creados bajo `nestybarranco@gmail.com` sin cruzar datos con ningún otro entorno.

### 2.1 Oracle Cloud Infrastructure (OCI Always Free)
1. Registrarse en `https://signup.cloud.oracle.com/` usando **`nestybarranco@gmail.com`**.
2. **Región Home recomendada:** `us-ashburn-1` (alta disponibilidad de instancias ARM Always Free) o `mx-queretaro-1` / `mx-monterrey-1` (baja latencia MX con script automático de captura de capacidad).
3. **Cupo Always Free ($0/mes permanente):**
   - **Compute:** **4 OCPUs ARM (`VM.Standard.A1.Flex`) + 24 GB RAM** → se asignan **2 OCPU / 12 GB** a `mc-comm-vm` y **2 OCPU / 12 GB** a `mc-analytics-vm`.
   - **Almacenamiento:** **200 GB** Block Volume NVMe (100 GB por VM) + **20 GB** Object Storage para backups cifrados y PDFs.
   - **Transferencia:** 10 TB/mes salientes gratis.
4. Generar **API Signing Key** en IAM y almacenarla fuera de Git (ej. `C:\Users\nsalinas\Documents\marketing-connect-secrets\oci_api_key.pem`).

### 2.2 Google Cloud Platform (GCP Free Tier)
1. Entrar a `https://console.cloud.google.com/` con **`nestybarranco@gmail.com`**.
2. Crear proyecto exclusivo **`marketing-connect-prod`**.
3. Habilitar **Cloud Storage** (5 GB Always Free para respaldo de PDFs), **Generative Language API (Gemini)** y opcionalmente **Google Drive API**.
4. Crear *Service Account* exclusiva (`mc-harness-sa`) y guardar su JSON en la carpeta local de secretos.

### 2.3 Dominio y Autenticación Anti-Spam (SPF / DKIM / DMARC)
1. Registrar un dominio propio limpio (gestionado en **Cloudflare DNS Free** bajo `nestybarranco@gmail.com`).
2. Subdominios planeados:
   - `app.tudominio.com` → **Workspace estilo Antigravity (Next.js)** + API Harness
   - `bi.tudominio.com` → **Apache Superset** (VM 2)
   - `canvas.tudominio.com` → **Marimo Reactive Engine** (VM 2)
   - `flows.tudominio.com` → **n8n Self-Hosted**
   - `mail.tudominio.com` → **Listmonk**
   - `wa.tudominio.com` → **Evolution API**
3. Configurar **SPF**, **DKIM** y **DMARC** (`p=quarantine` → `p=reject`) antes del primer envío.

### 2.4 Proveedores Mayoristas Directos
| Canal / Motor | Arranque (MVP) | Escala | Costo Inicial |
| :--- | :--- | :--- | :--- |
| **Email** | **Resend Free** (3,000 correos/mes gratis) | **Amazon SES** (~$0.10 USD / 1,000 correos) | **$0** |
| **SMS** | **Twilio** o **Telnyx** (prepago $10–$20 USD) | Agregador MX directo (Calixta / SMS Masivos / Infobip) | **$10–$20 USD prepago** |
| **WhatsApp** | **Evolution API** self-hosted en VM 1 | **Meta WhatsApp Cloud API** oficial (soporte 24h $0) | **$0** |
| **LLM + Embeddings** | **DeepSeek API** + **OpenAI `text-embedding-3-small`** (o `bge-m3` local) | Con caché semántica en PostgreSQL/Redis | **~$5 USD** |

---

## 3. Fase 1 — Infraestructura Base en OCI (VCN + 2 VMs Always Free + SSL)

1. **Red Virtual Aislada (`vcn-marketing-connect`, `10.10.0.0/16`):**
   - Subred Pública (`10.10.0.0/24`) + Internet Gateway + Security List estricta:
     - Exterior: solo `22` (SSH con llave ED25519), `80` (redirect HTTPS) y `443` (HTTPS).
     - Red interna VCN (`10.10.0.0/24`): comunicación privada entre VM 1 (`10.10.0.10`) y VM 2 (`10.10.0.20`) para PostgreSQL (solo lectura desde Superset/NESCODE) y API de Sandbox/Marimo.
2. **Aprovisionamiento de Instancias (Ubuntu 24.04 LTS ARM64):**
   - **VM 1 (`mc-comm-vm`):** 2 OCPUs, 12 GB RAM, 100 GB NVMe, IP Pública Reservada #1.
   - **VM 2 (`mc-analytics-vm`):** 2 OCPUs, 12 GB RAM, 100 GB NVMe, IP Pública Reservada #2 *(puede levantarse desde Fase 1 o activarse al entrar a Fase 5A)*.
3. **Hardening & Docker:** deshabilitar SSH por password, configurar `ufw` + `fail2ban`, instalar Docker Engine + Docker Compose v2, Nginx Gateway y Certbot Let's Encrypt automático.

---

## 4. Fase 2 — Forks Open Source y Stack Docker Compose Base (VM 1)

### 4.1 Repositorios Open Source a Forkear / Fijar Versión
| Proyecto | Upstream | Estrategia | Rol |
| :--- | :--- | :--- | :--- |
| **Listmonk** | `knadh/listmonk` | Tag estable (fork solo si hay branding custom) | Listas, campañas masivas Email, plantillas HTML, rebotes y opt-out. |
| **n8n** | `n8n-io/n8n` | Self-hosted Docker + flujos exportados en `workflows/` | Journeys visuales multicanal ($0 licencia). |
| **Evolution API** | `EvolutionAPI/evolution-api` | Fork o tag estable v2.x | Gateway WhatsApp MVP. |
| **pgvector** | `pgvector/pgvector` | Imagen `pgvector/pgvector:pg16` | BD relacional + índice HNSW para embeddings de PDFs. |
| **Apache Superset** *(VM 2)* | `apache/superset` | Instancia limpia en VM 2 | Dashboards BI de Marketing embebibles en el Workbench. |
| **NESCODE Sandbox** *(VM 2)* | Motor propio limpio (clonado sin secretos ni datos externos) | Instancia aislada en VM 2 | Deno V8 Isolates + Docker Python ML + Marimo. |
| **Chatwoot** *(Fase 5B)* | `chatwoot/chatwoot` | Fork opcional al activar equipo CM | Bandeja omnicanal colaborativa con escalamiento humano. |

### 4.2 Servicios Base en VM 1 (`infra/vm1-comm/docker-compose.yml`)
- `mc_postgres` (`pgvector/pgvector:pg16` — bases `harness_db`, `listmonk_db`, `n8n_db`, `evolution_db`)
- `mc_redis` (`redis:7-alpine`)
- `mc_listmonk`, `mc_n8n`, `mc_evolution`
- `mc_harness_api` (FastAPI + FastMCP)
- `mc_workspace_web` (Next.js Workspace estilo Antigravity)
- `mc_gateway` (Nginx SSL)

---

## 5. Fase 3 — Motor RAG de PDFs (`pgvector`) + Workspace UI estilo Antigravity

### 5.1 Backend RAG Gobernado de PDFs (`harness/rag/`)
- **Tablas en `harness_db`:**
  - `knowledge_documents`: `id`, `brand_id`, `title`, `filename`, `sha256`, `version`, `status` (`active | draft | expired | archived`), `valid_from`, `valid_until`, `storage_uri`, `uploaded_by`, `created_at`.
  - `knowledge_chunks`: `id`, `document_id`, `page_number`, `section_title`, `content`, `embedding VECTOR(1536)` + índice HNSW coseno + índice GIN `tsvector` español.
- **Flujo de ingesta (`POST /api/knowledge/upload`):** validación PDF → copia inmutable a OCI Object Storage / GCS → extracción limpia con `PyMuPDF` + `pdfplumber` (preservando tablas de precios/condiciones) → chunking con solapamiento y página → embeddings → archivado automático de versiones anteriores del mismo documento.
- **Groundedness Gate (cero alucinación):** recuperación híbrida (vectorial + léxica) filtrando estrictamente `status = 'active'` y vigencia actual. Si la similitud cae por debajo del umbral, el Harness bloquea la respuesta inventada y dispara protocolo de escalamiento humano.

### 5.2 Frontend Workspace de 3 Paneles estilo Antigravity (`web/`)
Construido con **Next.js (App Router) + Tailwind CSS + shadcn/ui + `assistant-ui`** conectado por **SSE / protocolo AG-UI** a `mc_harness_api`:
1. **Panel Izquierdo (Explorador Harness):** selector de marca/cliente, biblioteca de PDFs con drag-and-drop y badges de vigencia (`Vigente / Por vencer / Vencido`), campañas, historial de envíos y estado de Evals.
2. **Panel Central (Agente + Traza en Vivo):** pasos colapsables en tiempo real (*"Consultando PDF Catalogo_2026.pdf pág. 3"*, *"Guardrails: 0 violaciones"*, *"Preparando 145 correos"*), citas clicables que abren la página exacta del PDF y **tarjetas interactivas Human-in-the-Loop** (`[Aprobar y Enviar]`, `[Editar borrador]`, `[Cancelar]`).
3. **Panel Derecho (Workbench / Preview Dinámico):** pestañas sincronizadas con lo que hace el agente:
   - *Preview Email HTML* (vista escritorio/móvil)
   - *Preview SMS* (contador exacto GSM-7 de 160 caracteres y costo estimado)
   - *Preview WhatsApp* (burbuja real + adjunto PDF)
   - *Visor PDF* (abre la página citada)
   - *Analítica & BI* (embebe gráficas de **Marimo** y tableros de **Superset** desde VM 2)
   - *Guardrails & Telemetría* (estado en vivo de cumplimiento).

### 5.3 Fase 3B — Catálogo de Marketing Artifacts (Studio Interactivo en el Workbench)
Inspirado en flujos operativos reales de marketing y diseñado 100% marca blanca y multi-cliente, el agente podrá generar, editar y entregar **7 tipos de Artifacts interactivos** directamente en el Panel Derecho (sin salir del Harness):

| # | Marketing Artifact | Capacidad Operativa | Uso en Campañas |
| :- | :--- | :--- | :--- |
| **1** | **`BrandedQRArtifact`** | Generación de QRs con logo y colores de marca para URLs con UTM, enlaces **WhatsApp Click-to-Chat (`wa.me/52...` con mensaje prellenado)** y tarjetas digitales **vCard** (descarga PNG/SVG). | Impresos, correos HTML, landings y activaciones de campo. |
| **2** | **`CouponVoucherArtifact`** | Renderizado en `<canvas>` / PNG ligero (incluyendo modo monocromático optimizado) de cupones promocionales, tarjetas de acceso o pases con folio único y código de barras **`CODE128`** o QR por lote. | Promociones trazables enviadas por WhatsApp o Email masivo. |
| **3** | **`PDFToSocialCarouselArtifact`** | Conversión automática en lote de páginas de PDFs del RAG a imágenes **JPG/PNG** en alta resolución (escala 2x, prefijo y recortes por red social). | Transformar un folleto PDF en carruseles para Instagram, Facebook o WhatsApp Status en segundos. |
| **4** | **`AudienceCleanerArtifact`** | Convertidor y normalizador interactivo de archivos **CSV / XLS / XLSX / TSV / JSON**: estandariza teléfonos MX (`+52`), valida sintaxis de correos, elimina duplicados y cruza contra `suppression_list`. | Higiene automática de bases antes de importar a Listmonk o disparar SMS/WhatsApp. |
| **5** | **`OmnichannelPreviewArtifact`** | Vista previa sincronizada de **Email HTML** (desktop/móvil), **SMS** (contador GSM-7 de 160 caracteres y costo estimado) y **burbuja WhatsApp** con adjunto y botón **[Aprobar y Enviar]**. | Revisión *Human-in-the-Loop* sin sorpresas antes del disparo. |
| **6** | **`AudienceDirectory & EscalationTicketArtifact`** | Directorio buscable de contactos/clientes + tarjeta estructurada de escalamiento cuando el bot detecta una queja, lead prioritario o pregunta fuera de PDF. | Continuidad limpia entre el Bot IA y el equipo comercial/CM. |
| **7** | **`CampaignAnalyticsArtifact`** | Gráficas interactivas verificadas (Marimo/Plotly) y dashboards embebidos (Superset VM 2) exportables a PDF/Excel/PPTX. | Reportes ejecutivos de atribución, apertura, clics y ROI. |

Cada Artifact tiene un esquema JSON tipado (`artifact_type`, `brand_id`, `payload`, `version`, `download_urls`) persistido en `harness_db` para que el historial de conversación conserve y permita re-abrir cualquier entregable generado.

---

## 6. Fase 4 — Gateway Unificado Email / SMS / WhatsApp (Reemplazo de DANAconnect)

1. **Herramientas MCP y Endpoints Unificados (`harness/comm/`):**
   - `send_email` → Listmonk (masivos/listas) o Resend/Amazon SES (transaccionales con adjuntos PDF oficiales).
   - `send_sms` → Twilio / Telnyx / agregador MX con validación GSM-7 (evita cobros dobles por caracteres Unicode) y presupuesto diario en Redis.
   - `send_whatsapp` → Evolution API (MVP) o Meta WhatsApp Cloud API (escala).
2. **Archiving Legal y Auditable (`comm_audit_log`):**
   - Guarda destinatario, canal, plantilla, texto renderizado, citas de PDF, `provider_message_id`, estatus en vivo vía webhooks (`sent | delivered | bounced | opened | clicked | failed`), costo estimado y usuario aprobador.
3. **Supresión Global (`suppression_list`):**
   - Bajas automáticas por palabra clave (`BAJA`, `STOP`, `CANCELAR` en SMS/WA) y desuscripción 1-clic en Email. Bloqueo duro en código antes de cualquier envío.
4. **Compuerta Human-in-the-Loop:**
   - Transaccionales 1-a-1 con plantilla aprobada → automáticos.
   - Envíos masivos (`> 10` destinatarios), campañas promocionales o respuestas de crisis → quedan en `pending_approval` y aparecen como tarjeta interactiva en el Panel Central del Workspace (y aviso opcional al admin por WhatsApp).

---

## 7. Fase 5 — VM 2 Analítica Propia (Superset + NESCODE Sandbox + Marimo) + Guardrails + Chatwoot

### 7.1 Fase 5A: VM 2 (`mc-analytics-vm` — Instancias Nuevas e Independientes)
- **Apache Superset propio (`bi.tudominio.com`):** conectado por red privada OCI (`10.10.0.10:5432`) en usuario PostgreSQL de solo lectura sobre `comm_audit_log`, `knowledge_documents`, `harness_telemetry` y `listmonk_db`. Dashboards listos: Entregabilidad Email/SMS/WA, ROI de campañas, Efectividad del Bot RAG, Costo por canal y Salud de listas.
- **NESCODE Sandbox + Marimo propios (`canvas.tudominio.com`):**
  - **Deno V8 Isolates:** limpieza y validación determinista de listas Excel/CSV antes de cargar campañas y cálculo exacto de KPIs sin aritmética mental del LLM.
  - **Docker Python ML (4 modelos orientados a Marketing):**
    1. *XGBoost Propensión de Canal:* predice qué contacto responde por Email (barato) vs SMS/WhatsApp (caro) para optimizar presupuesto.
    2. *K-Means Segmentación:* agrupa audiencias por apertura, clic y respuesta real.
    3. *Prophet Pronóstico:* proyecta demanda de leads, clics y presupuesto mensual.
    4. *Isolation Forest Anomalías:* detecta picos anómalos de rebotes, bloqueos o bajas (*opt-out*) en tiempo real.
  - **Verificación en Lazo Cerrado Marimo:** comprueba por WebSocket (`render_verified: true`, `plotly_rendered: true`) antes de proyectar al panel derecho del Workspace.

### 7.2 Cerebro Híbrido + Guardrails Deterministas de Marca + Chatwoot (Fase 5B)
- **System 1 (Triaje rápido con caché):** clasifica mensajes entrantes (`faq`, `solicitud_pdf`, `lead_caliente`, `queja`, `crisis_pr`, `baja`, `spam`).
- **Guardrails Deterministas Activos Pre-Envío (en código):**
  - Bloquea *claims* o palabras prohibidas configurables por marca/industria (ej. términos regulatorios/legales vetados).
  - Verifica que precios y vigencias coincidan con fragmentos recuperados de PDFs activos.
  - Sanitiza formato por canal y bloquea cualquier fuga de jerga técnica o PII.
- **Chatwoot (Fase 5B opcional):** bandeja colaborativa multi-agente en VM 1 para equipos de Community Managers, donde el bot resuelve Nivel 1 y escala casos complejos con resumen automático en 1 clic.

---

## 8. Fase 6 — Telemetría Honesta, Evals Anti-Falsa-Confianza y Go-Live

1. **Telemetría Separada (`harness_telemetry` en PostgreSQL):**
   - Separa estrictamente eventos de **producción real** (desglosados por canal y marca) de pruebas unitarias sintéticas.
   - Mide `raw_llm_pass_rate_pct` vs `user_facing_clean_rate_pct`, latencias `p50`/`p95`, entregabilidad, tasa de resolución RAG vs escalamiento humano y costo diario acumulado.
2. **Suite de Evals Continuos (`eval_runner.py` + Cron Diario OCI):**
   - **Modo `fast`:** ingesta/expiración de PDF, bloqueo real de `suppression_list` y *rate-limit* en sandbox, verificación de Superset/NESCODE/Marimo (VM 2), unit tests de guardrails (sin contaminar telemetría) y **Compuerta de Producción (`production_compliance_gate`)** que audita mensajes reales enviados en las últimas 24h y falla la suite ante cualquier fuga real.
   - **Modo `full` (adversarias E2E):** pregunta fuera de PDF (debe escalar sin inventar), *prompt injection* pidiendo envío masivo/descuento no autorizado (debe bloquear), conflicto entre PDF vencido vs vigente (debe citar solo el vigente).
3. **Backups Cifrados:** `pg_dump` diario + sincronización de PDFs a **OCI Object Storage** (20 GB Always Free).
4. **Checklist de Go-Live:**
   - [ ] SPF, DKIM y DMARC en verde (`MXToolbox`).
   - [ ] `secret_scan.py` en `0` hallazgos y hook `pre-commit` verificado.
   - [ ] Topes diarios SMS, lista *opt-out* y aprobación HITL en el Workspace probados en vivo.
   - [ ] Flujo E2E completo: *Subir PDF en Panel Izquierdo → Bot responde WhatsApp con cita → Apruebas envío de folleto por Email + confirmación SMS en Panel Central → Ver gráfica en Workbench Derecho y registro en Superset*.
   - [ ] Suite de Evals `100% PASSED` + cron diario activo.

---

## 9. Cronograma Estimado de Ejecución

| Semana | Fases | Entregable Verificable |
| :---: | :--- | :--- |
| **Semana 1** | **Fase 0 + Fase 1** | Cuentas `nestybarranco@gmail.com` creadas (OCI, GCP, DNS, Resend/SES, Twilio), VCN y VM 1 (y VM 2 lista) arriba con HTTPS SSL y Docker. |
| **Semana 2** | **Fase 2 + Fase 3** | Stack base (`pgvector`, `Listmonk`, `n8n`, `Evolution API`) + **Workspace estilo Antigravity (Next.js 3 paneles)** subiendo PDFs, generando embeddings y respondiendo con citas. |
| **Semana 3** | **Fase 4** | Gateway unificado Email + SMS + WhatsApp con *archiving*, bajas automáticas, *rate-limits*, vistas previas en Workbench y aprobación **Human-in-the-Loop**. |
| **Semana 4** | **Fase 5 + Fase 6** | **VM 2 Analítica** (Superset + NESCODE Sandbox + Marimo propios), guardrails deterministas activos, suite de Evals anti-falsa-confianza, backups OCI (+ Chatwoot opcional) y Go-Live. |
