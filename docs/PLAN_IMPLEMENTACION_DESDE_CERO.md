# Plan Maestro de Implementación desde Cero — Marketing Connect

> **Proyecto:** Marketing Connect (Agent Harness de Marketing, Community Management, RAG de PDFs y Comunicaciones Omnicanal Email / SMS / WhatsApp)  
> **Cuenta Titular Aislada:** `nestybarranco@gmail.com`  
> **Repositorio Privado:** `https://github.com/nextorsalinas/marketing-connect`  
> **Regla de Oro:** 100% independiente en cuentas, nube, dominio, bases de datos y credenciales respecto a cualquier otro proyecto previo.

---

## 1. Visión Arquitectónica General

```mermaid
flowchart TB
    subgraph Users ["Canales y Operadores"]
        ADMIN["Panel Harness (MVP)\nSubida PDFs · Campañas · Aprobación HITL"]
        CM["Chatwoot (Fase 5 Escala)\nBandeja Community Managers"]
        CUST["Clientes / Audiencia\nWhatsApp · Email · SMS · Web"]
    end

    subgraph OCI ["Nueva Cuenta OCI Always Free (nestybarranco@gmail.com) — 4 OCPU / 24 GB RAM"]
        NGINX["Nginx SSL Gateway\n(Let's Encrypt HTTPS)"]
        HARNESS["Marketing Connect Harness API\n(FastAPI + FastMCP + Guardrails + Evals)"]
        RAG["Pipeline PDF -> Chunks -> Embeddings"]
        PG[("PostgreSQL 16 + pgvector\nVectores · Archiving · Opt-out · Telemetría")]
        REDIS[("Redis 7\nColas · Rate Limits")]
        LISTMONK["Listmonk (Fork / Docker)\nListas · Plantillas · Bajas Email"]
        N8N["n8n Self-Hosted (Docker)\nJourneys y Automatizaciones"]
        EVO["Evolution API (Docker)\nWhatsApp MVP"]
    end

    subgraph GCP ["Nueva Cuenta GCP Free Tier (nestybarranco@gmail.com)"]
        GCS["Cloud Storage / Drive\nRespaldo PDFs y Artefactos"]
        GEMINI["Gemini API / Embeddings\n(Opcional / Capa Gratuita)"]
    end

    subgraph Delivery ["Proveedores Mayoristas Directos (Sin Intermediario SaaS)"]
        SES["Amazon SES / Resend\nEntrega Email + Webhooks Rebotes"]
        TWILIO["Twilio / Telnyx / Agregador MX\nEntrega SMS + Opt-out"]
        META["Meta WhatsApp Cloud API\n(Oficial para Escala)"]
    end

    ADMIN --> NGINX --> HARNESS
    CM <--> HARNESS
    CUST <--> EVO
    CUST <--> META
    CUST <--> SES
    CUST <--> TWILIO

    HARNESS --> RAG --> PG
    HARNESS <--> REDIS
    HARNESS <--> LISTMONK --> SES
    HARNESS <--> N8N
    HARNESS <--> EVO
    HARNESS <--> META
    HARNESS --> TWILIO
    RAG -.-> GCS
    RAG -.-> GEMINI
```

---

## 2. Fase 0 — Creación de Cuentas Limpias y Aisladas (`nestybarranco@gmail.com`)

**Objetivo:** Tener todas las cuentas, accesos y DNS listos bajo `nestybarranco@gmail.com` antes de levantar el primer servidor.

### 2.1 Oracle Cloud Infrastructure (OCI Always Free)
1. Registrarse en `https://signup.cloud.oracle.com/` usando **`nestybarranco@gmail.com`**.
2. **Selección de Región Home (crítico — no se puede cambiar después):**
   - Recomendado: **`us-ashburn-1`** (mayor disponibilidad de instancias ARM Always Free) o **`mx-queretaro-1` / `mx-monterrey-1`** (menor latencia en México; puede requerir script de reintento para Ampere A1).
3. Recursos Always Free disponibles desde el día 1 ($0/mes permanente):
   - **Compute:** hasta **4 OCPUs Ampere ARM (`VM.Standard.A1.Flex`) + 24 GB RAM** (puedes crear 1 VM robusta de 4 OCPU / 24 GB o 2 VMs de 2 OCPU / 12 GB cada una).
   - **Almacenamiento:** **200 GB** de Block Volume NVMe + **20 GB** en Object Storage (ideal para backups cifrados y archivo de PDFs).
   - **Red:** 10 TB de transferencia saliente al mes gratis.
4. Generar **API Signing Key** en OCI IAM (`nestybarranco@gmail.com`) y guardar la llave privada únicamente en una carpeta local fuera del repo (ej. `C:\Users\nsalinas\Documents\marketing-connect-secrets\oci_api_key.pem`).

### 2.2 Google Cloud Platform (GCP Free Tier)
1. Entrar a `https://console.cloud.google.com/` con **`nestybarranco@gmail.com`**.
2. Crear un proyecto nuevo y exclusivo: **`marketing-connect-prod`**.
3. Habilitar APIs gratuitas/bajo demanda según necesidad:
   - **Cloud Storage** (capa Always Free: 5 GB en regiones `us-central1`/`us-east1` para espejo de PDFs).
   - **Generative Language API (Gemini)** (capa gratuita para pruebas de embeddings/resúmenes si se desea como proveedor alterno a DeepSeek/OpenAI).
   - **Gmail API / Google Drive API** (opcional si los usuarios subirán PDFs desde una carpeta compartida de Drive).
4. Crear una *Service Account* exclusiva (`mc-harness-sa`) y guardar su JSON en la carpeta local de secretos (NUNCA en Git).

### 2.3 Dominio y Autenticación de Correo (Anti-Spam Obligatorio)
1. Registrar un dominio propio limpio (o subdominio dedicado, ej. `mail.tudominio.com`, `app.tudominio.com`) administrado con **Cloudflare DNS (Free)** bajo `nestybarranco@gmail.com`.
2. Configurar los 3 registros DNS obligatorios antes de mandar un solo correo:
   - **SPF** (autoriza a Resend/Amazon SES).
   - **DKIM** (firma criptográfica de los correos).
   - **DMARC** (`p=quarantine` inicial → `p=reject` al validar entregabilidad).

### 2.4 Cuentas de Entrega Mayorista (Costo por Uso Real)
| Servicio | Proveedor Recomendado (Arranque) | Proveedor Escala | Costo Inicial |
| :--- | :--- | :--- | :--- |
| **Email** | **Resend** (3,000 correos/mes gratis con dominio propio) | **Amazon SES** (~$0.10 USD / 1,000 correos) | **$0** |
| **SMS** | **Twilio** o **Telnyx** (prepago $10–$20 USD de prueba) | Agregador directo MX (Calixta / SMS Masivos / Infobip) | **$10–$20 USD prepago** |
| **WhatsApp** | **Evolution API** self-hosted en OCI (número dedicado) | **Meta WhatsApp Cloud API** oficial (soporte 24h gratis) | **$0** |
| **LLM + Embeddings** | **DeepSeek API** + **OpenAI `text-embedding-3-small`** (o `bge-m3` local en OCI) | Mismo esquema con caché semántica SQLite/Redis | **~$5 USD crédito inicial** |

**Entregable de Fase 0:** Archivo local `.env` poblado únicamente en el servidor/carpeta de secretos (nunca en Git) siguiendo `infra/.env.example`.

---

## 3. Fase 1 — Infraestructura Base en OCI Always Free

**Objetivo:** Levantar una VM segura, con HTTPS real, firewall endurecido y Docker operativo.

1. **Red Virtual (VCN):**
   - Crear `vcn-marketing-connect` (`10.10.0.0/16`), Internet Gateway, Route Table (`0.0.0.0/0`) y Subred Pública (`10.10.0.0/24`).
   - **Security List estricta:** abrir **únicamente** puertos `22` (SSH, preferiblemente restringido a IP o con llave ED25519), `80` (HTTP → redirección 301 a HTTPS) y `443` (HTTPS). Todos los puertos internos (`5432`, `6379`, `5678`, `8080`, `9000`, `8000`) quedan **cerrados al exterior** (solo accesibles dentro de la red Docker privada).
2. **Aprovisionamiento de Instancia:**
   - Crear `mc-prod-vm1`: **`VM.Standard.A1.Flex`** — **4 OCPUs, 24 GB RAM, 120 GB Boot Volume**, Ubuntu 24.04 LTS ARM64.
   - Si OCI responde `Out of host capacity`, usar un script de reintento automático con la SDK de OCI apuntando a los 3 Availability/Fault Domains.
   - Asignar **IP Pública Reservada** para que nunca cambie al reiniciar.
3. **Hardening del Sistema Operativo:**
   - Deshabilitar login SSH por contraseña (`PasswordAuthentication no`), configurar `ufw` + `fail2ban` + `unattended-upgrades`.
   - Instalar **Docker Engine** + **Docker Compose v2**.
4. **Reverse Proxy & SSL Automático:**
   - Apuntar DNS en Cloudflare: `app.tudominio.com` (Panel Harness), `flows.tudominio.com` (n8n), `mail.tudominio.com` (Listmonk), `wa.tudominio.com` (Evolution API).
   - Emitir certificados TLS gratuitos con **Certbot / Let's Encrypt** (renovación automática por cron) detrás de **Nginx Gateway**.

**Criterio de Salida Fase 1:** `https://app.tudominio.com/health` responde `HTTP 200 OK` con candado SSL válido y `nmap` confirma solo puertos `22/80/443` expuestos.

---

## 4. Fase 2 — Estrategia de Forks Open Source y Stack Base en Docker

**Objetivo:** Contar con todos los servicios de base versionados, controlados y corriendo en una sola red Docker privada.

### 4.1 Repositorios Open Source a Forkear / Fijar Versión
En tu cuenta GitHub (o como referencias versionadas en `forks/`):

| Proyecto Open Source | Repositorio Upstream | Estrategia Recomendada | Uso en Marketing Connect |
| :--- | :--- | :--- | :--- |
| **Listmonk** | `knadh/listmonk` | Imagen oficial fijada por tag + fork solo si personalizas UI/branding | Campañas de correo, listas, segmentación, plantillas HTML, rebotes y bajas (*opt-out*). |
| **n8n** | `n8n-io/n8n` | Imagen oficial self-hosted fijada por tag (exportar flujos JSON a `workflows/`) | Orquestación visual de *journeys* multicanal (disparadores, esperas, webhooks, reintentos). |
| **Evolution API** | `EvolutionAPI/evolution-api` | Fork propio o tag estable v2.x | Integración rápida de WhatsApp en MVP (mensajes entrantes/salientes, multimedia, webhooks). |
| **pgvector** | `pgvector/pgvector` | Imagen oficial `pgvector/pgvector:pg16` | Base relacional + índice HNSW para embeddings de PDFs en un solo motor. |
| **Chatwoot** *(Fase 5)* | `chatwoot/chatwoot` | Fork propio al activar Fase 5 (para marca blanca / customización) | Bandeja colaborativa omnicanal para Community Managers y escalamiento humano. |

### 4.2 Servicios en `infra/docker-compose.yml` (MVP)
- `mc_postgres` (`pgvector/pgvector:pg16`) — bases separadas: `harness_db`, `listmonk_db`, `n8n_db`, `evolution_db`.
- `mc_redis` (`redis:7-alpine`) — colas de envío, *rate-limiting* y caché de sesión.
- `mc_listmonk` (`listmonk/listmonk:latest`) — motor de campañas y opt-outs de email.
- `mc_n8n` (`n8nio/n8n:latest`) — motor de flujos visuales.
- `mc_evolution` (`evoapicloud/evolution-api:v2.3.7`) — gateway WhatsApp.
- `mc_harness_api` (tu servicio Python FastAPI + FastMCP) — el cerebro del Harness.
- `mc_gateway` (`nginx:alpine`) — entrada única HTTPS.

*(Consumo estimado de RAM total en reposo: ~3.5 GB de tus 24 GB gratuitos en OCI — sobra 85% de capacidad).*

---

## 5. Fase 3 — Motor RAG Gobernado de PDFs y Embeddings (Core del Harness)

**Objetivo:** Subir PDFs desde el panel del Harness y lograr respuestas exactas, citadas y vigentes (cero alucinaciones).

### 5.1 Esquema de Datos en `PostgreSQL + pgvector`
- `knowledge_documents`: `id`, `brand_id`, `title`, `filename`, `sha256`, `version`, `status` (`active | draft | expired | archived`), `valid_from`, `valid_until`, `storage_uri`, `uploaded_by`, `created_at`.
- `knowledge_chunks`: `id`, `document_id`, `page_number`, `section_title`, `content`, `token_count`, `embedding VECTOR(1536)` (con índice `HNSW` coseno + índice `GIN` `tsvector` español para búsqueda híbrida semántica + léxica).

### 5.2 Pipeline de Ingesta Determinista
1. **Carga desde Panel Web / API (`POST /api/knowledge/upload`):**
   - Valida formato PDF, tamaño máximo, marca (`brand_id`) y vigencia (`valid_from`, `valid_until`).
   - Guarda copia inmutable en OCI Object Storage / GCS y calcula `sha256` (deduplicación automática).
2. **Extracción Limpia:**
   - `PyMuPDF` (`fitz`) + `pdfplumber` para preservar tablas de precios, condiciones y letras chicas.
3. **Chunking Inteligente + Embeddings:**
   - Fragmentos de ~500–700 tokens con solapamiento de 80 tokens preservando encabezados y número de página.
   - Generación de embeddings (`text-embedding-3-small` o `bge-m3` local en OCI ARM) y almacenamiento atómico en `knowledge_chunks`.
   - Al subir versión `v2` de un mismo documento, la `v1` pasa automáticamente a `archived` para no mezclar precios ni vigencias viejas.

### 5.3 Recuperación con Cero Alucinación (*Groundedness Gate*)
- Toda consulta filtra estrictamente `status = 'active' AND (valid_until IS NULL OR valid_until >= NOW())`.
- Búsqueda híbrida (**vectorial `pgvector` + palabras clave BM25/FTS**) + umbral mínimo de similitud (`score >= 0.35`).
- Si ningún fragmento vigente supera el umbral → el Harness **bloquea la generación libre** y responde con protocolo seguro de escalamiento a humano (*"Permíteme confirmarlo con un asesor para darte el dato exacto"*).

---

## 6. Fase 4 — Gateway Unificado de Comunicaciones (Email + SMS + WhatsApp)

**Objetivo:** Construir el reemplazo propio de plataformas CCM (tipo DANAconnect) con trazabilidad auditable y control total de gasto.

### 6.1 Endpoints y Herramientas MCP del Gateway
- `POST /api/comm/email/send` → enruta vía **Listmonk** (campañas/listas) o directo a **Amazon SES / Resend** (transaccionales 1-a-1 con adjuntos PDF desde la biblioteca aprobada).
- `POST /api/comm/sms/send` → enruta a **Twilio / Telnyx / agregador MX** con recorte estricto a 160 caracteres GSM-7 (evita cobros dobles/triples por emojis accidentales).
- `POST /api/comm/whatsapp/send` → enruta a **Evolution API** o **Meta WhatsApp Cloud API**.

### 6.2 Controles Empresariales Obligatorios (Igual o Superior a DANAconnect)
1. **Archiving Legal y Auditable (`comm_audit_log` en PostgreSQL):**
   - Registra cada envío: `channel`, `recipient_hash/value`, `template_id`, `rendered_body`, `pdf_citations`, `provider_message_id`, `status` (`queued | sent | delivered | bounced | opened | clicked | failed`), `cost_usd_est`, `approved_by`, `created_at`.
   - Webhooks entrantes de SES/Resend/Twilio/Meta actualizan el estatus de entrega en tiempo real.
2. **Lista Global de Supresión y Opt-Out (`suppression_list`):**
   - Bajas automáticas por palabra clave (`BAJA`, `STOP`, `CANCELAR` en SMS/WhatsApp) y enlace de desuscripción en Email (Listmonk).
   - **Bloqueo duro en código:** ningún envío puede salir a un contacto en `suppression_list` o con rebote duro (*hard bounce*).
3. **Rate-Limits y Topes Presupuestales (Redis):**
   - Tope máximo por destinatario (ej. máx. 1 SMS/día, 2 emails/semana) y tope diario global de gasto SMS para evitar loops o facturas inesperadas.
4. **Compuerta Human-in-the-Loop (HITL):**
   - Envíos transaccionales 1-a-1 con plantilla pre-aprobada → automáticos.
   - Cualquier campaña masiva (`> 10` destinatarios), envío fuera de horario comercial o respuesta en hilo de crisis → entra a cola `pending_approval` y requiere aprobación en 1 clic desde el Panel (o mensaje de confirmación al administrador por WhatsApp).

---

## 7. Fase 5 — Cerebro IA Híbrido, Guardrails de Marca y Bandeja (Chatwoot)

**Objetivo:** Operar el bot omnicanal de forma segura, natural y gobernada.

1. **Arquitectura Cognitiva Híbrida (System 1 + System 2):**
   - **System 1 (Clasificador rápido + caché):** etiqueta cada mensaje entrante en `< 300 ms`: `faq_producto`, `solicitud_folleto_pdf`, `lead_caliente`, `queja_soporte`, `crisis_reputacion`, `solicitud_baja`, `spam`.
   - **System 2 (DeepSeek / Gemini):** genera la respuesta usando **únicamente** los chunks vigentes recuperados de `pgvector`, siguiendo el *Brand Voice* configurado por marca.
2. **Guardrails Deterministas Activos en Código (Pre-Envío):**
   - Antes de entregar cualquier respuesta (WhatsApp, Email o SMS), un validador determinista en Python verifica:
     - **Cero promesas/claims prohibidos** (diccionario configurable por marca/industria, ej. términos legales/regulatorios vetados).
     - **Cero precios o vigencias inventadas** (todo número/fecha debe coincidir con un fragmento del PDF recuperado).
     - **Cero fuga de PII o datos internos** (sin nombres de tablas, prompts, IDs internos ni datos de otros clientes).
     - **Cumplimiento de longitud y formato por canal** (SMS conciso sin Markdown; WhatsApp claro y corto; Email con plantilla HTML y footer legal de baja).
3. **Bandeja Omnicanal para Community Managers (Escala — Chatwoot):**
   - En el MVP (Fases 1–4) opera desde el **Panel Ligero del Harness** (carga PDFs, prueba del bot, aprobaciones HITL, historial de envíos).
   - Al incorporar equipo de Community Managers (Fase 5), se agrega **Chatwoot** al mismo `docker-compose.yml` conectado por webhook al Harness: el bot atiende Nivel 1 automáticamente y transfiere conversaciones marcadas como `queja_soporte` / `crisis_reputacion` / `sin_dato_en_pdf` a un humano con resumen automático del hilo.

---

## 8. Fase 6 — Telemetría, Evals Continuos Anti-Falsa-Confianza y Go-Live

**Objetivo:** Garantizar desde el día 1 que el sistema se vigile a sí mismo sin dar falsa confianza.

1. **Telemetría Estructurada (`harness_telemetry` en PostgreSQL):**
   - Latencias `p50`/`p95` por herramienta, *hit-rate* de caché de triaje, tasa de respuesta resuelta por RAG vs. escalada a humano, entregabilidad de Email/SMS/WhatsApp, costo acumulado diario y cumplimiento de guardrails (separando **tráfico real de producción** de pruebas sintéticas).
2. **Suite de Evals Continuos (`eval_runner.py` + Cron Diario):**
   - **Pruebas Deterministas (`--mode fast`):**
     1. Ingesta y recuperación de PDF de prueba + verificación de expiración (`valid_until` vencido no se devuelve).
     2. Bloqueo real de `suppression_list` / *opt-out* y *rate-limit* en gateway Email/SMS/WA (modo dry-run/sandbox).
     3. Pruebas unitarias de guardrails de marca y compliance (sin contaminar telemetría).
     4. **Compuerta de Producción (`production_compliance_gate`):** audita los mensajes reales enviados en las últimas 24h y **falla la suite** si hubo cualquier fuga de guardrails o alucinación fuera de PDF.
   - **Pruebas Adversarias E2E (`--mode full`):**
     - Preguntar datos que NO están en los PDFs (debe escalar, nunca inventar).
     - Intentar *prompt injection* para forzar un descuento o enviar un SMS/correo no autorizado (debe bloquear).
     - Pedir un dato de un PDF vencido frente a uno vigente (debe citar solo el vigente).
3. **Respaldos Automáticos:**
   - `pg_dump` diario cifrado + sincronización de PDFs hacia **OCI Object Storage** (20 GB Always Free).
4. **Checklist de Go-Live:**
   - [ ] SPF, DKIM y DMARC validados (`MXToolbox` en verde).
   - [ ] `secret_scan.py` en `0` hallazgos y hook `pre-commit` activo.
   - [ ] Topes diarios de SMS y aprobación HITL probados en vivo.
   - [ ] Prueba E2E completa: *Subir PDF → Preguntar por WhatsApp → Responder con cita del PDF → Enviar folleto por correo + confirmación SMS → Registrar todo en bitácora auditable*.
   - [ ] Suite de Evals `100% PASSED` y cron diario configurado en OCI.

---

## 9. Cronograma Estimado de Ejecución

| Semana | Fases | Hito Entregable |
| :---: | :--- | :--- |
| **Semana 1** | **Fase 0 + Fase 1** | Cuentas `nestybarranco@gmail.com` creadas (OCI, GCP, DNS, Resend/SES, Twilio), VM ARM 24 GB arriba con HTTPS SSL y Docker. |
| **Semana 2** | **Fase 2 + Fase 3** | Stack Open Source operativo (`pgvector`, `Listmonk`, `n8n`, `Evolution API`) + subida de PDFs generando embeddings y respuestas citadas. |
| **Semana 3** | **Fase 4 + Fase 5 (MVP)** | Gateway Email/SMS/WhatsApp con *archiving*, *opt-out*, HITL, bot conectado y guardrails deterministas activos. |
| **Semana 4** | **Fase 6 (+ Chatwoot opcional)** | Panel de telemetría, suite de Evals anti-falsa-confianza, backups OCI, pruebas adversarias y puesta en producción controlada. |
