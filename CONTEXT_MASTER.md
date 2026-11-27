# CONTEXT_MASTER — Marketing Connect

> **Propósito:** Fuente única de verdad para cualquier desarrollador o agente IA que trabaje en `marketing-connect`.  
> **Última actualización:** 27 de noviembre de 2026 (Arquitectura v2: Workspace estilo Antigravity + 2 VMs OCI Always Free)  
> **Cuenta Cloud Titular:** `nestybarranco@gmail.com`  
> **Repositorio GitHub (Privado):** `git@github.com:nextorsalinas/marketing-connect.git`  
> **Ruta Local de Trabajo:** `C:\Users\nsalinas\Documents\Proyectos\marketing-connect`

---

## 1. Principio de Aislamiento Total

- **Proyecto 100% independiente:** NO reutilizar ni vincular servidores, cuentas OCI/GCP, bases de datos, API keys, dominios ni contenedores de ningún otro proyecto.
- Todas las cuentas (OCI Always Free, GCP Free Tier, dominio DNS, Resend/Amazon SES, Twilio/Telnyx, Meta Developer) se crean limpias bajo **`nestybarranco@gmail.com`**.

---

## 2. Decisiones Arquitectónicas Fijadas

1. **Interfaz estilo Antigravity / Agent Harness (SIN LibreChat ni MongoDB):**
   - Frontend propio de **3 paneles** en **Next.js (App Router) + Tailwind CSS + shadcn/ui + `assistant-ui` (SSE / AG-UI)**:
     - Izquierda: Explorador del Harness (Marcas, PDFs con vigencia, Campañas, Bandeja, Guardrails & Evals).
     - Centro: Hilo del Agente con traza colapsable de herramientas en vivo + tarjetas de aprobación **Human-in-the-Loop** (`[Aprobar y Enviar]`, `[Editar]`, `[Rechazar]`).
     - Derecha: Workbench / Preview dinámico con **7 Marketing Artifacts nativos** (`BrandedQRArtifact` con logo/UTM/WhatsApp/vCard, `CouponVoucherArtifact` con `CODE128`/QR/PNG ligero, `PDFToSocialCarouselArtifact` PDF→JPG redes, `AudienceCleanerArtifact` Excel/CSV/JSON, `OmnichannelPreviewArtifact` Email/SMS/WA, `EscalationTicketArtifact` y `CampaignAnalyticsArtifact` Marimo/Superset).
   - Un solo motor de base de datos relacional + vectorial: **`PostgreSQL 16 + pgvector`**.
2. **Topología de 2 VMs en OCI Always Free (4 OCPUs / 24 GB RAM = $0/mes):**
   - **VM 1 (`mc-comm-vm`, 2 OCPUs / 12 GB RAM — Fases 1–4 MVP):** Workspace Next.js, Marketing Harness API (`FastAPI + FastMCP`), `PostgreSQL 16 + pgvector`, `Redis 7`, `Listmonk`, `n8n Self-Hosted`, `Evolution API` (+ `Chatwoot` opcional en Fase 5B para equipos de Community Managers).
   - **VM 2 (`mc-analytics-vm`, 2 OCPUs / 12 GB RAM — Fase 5A Analítica & BI):** Instancias nuevas e independientes de **Apache Superset** (BI de Marketing), **NESCODE Sandbox** (V8 Isolates + Docker Python ML: XGBoost propensión de canal, K-Means segmentación, Prophet pronóstico, Isolation Forest anomalías) y **Marimo** (gráficas interactivas verificadas por WebSocket embebidas en el Workbench derecho).
3. **Sustitución de plataformas CCM (tipo DANAconnect) con entrega mayorista directa:**
   - Software, orquestación, RAG de PDFs, *archiving* legal, *opt-out* y guardrails: **100% propios ($0 licencia)**.
   - Entrega física conectada directo por API mayorista: **Resend / Amazon SES** (Email), **Twilio / Telnyx / agregador MX** (SMS) y **Evolution API / Meta WhatsApp Cloud API** (WhatsApp).

---

## 3. Estado Actual por Fase

| Fase | Nombre | Estado |
| :--- | :--- | :---: |
| **Fase 0** | Alta de cuentas aisladas (`nestybarranco@gmail.com`: OCI, GCP, Dominio, Email, SMS) | Pendiente |
| **Fase 1** | Aprovisionamiento VCN + 2 VMs OCI Always Free (`mc-comm-vm` y `mc-analytics-vm`) + SSL | Pendiente |
| **Fase 2** | Forks Open Source + Stack Docker Base (`pgvector`, `Listmonk`, `n8n`, `Evolution API`) | Pendiente |
| **Fase 3** | Harness Backend RAG de PDFs (`pgvector`) + Workspace Frontend estilo Antigravity (`Next.js`) | Pendiente |
| **Fase 4** | Gateway Unificado Email/SMS/WhatsApp + Archiving Auditable + Opt-out + HITL | Pendiente |
| **Fase 5** | VM 2 Analítica (**Superset + NESCODE Sandbox + Marimo** propios) + Bot Híbrido + Guardrails + **Chatwoot** opcional | Pendiente |
| **Fase 6** | Telemetría, Suite de Evals Continuos Anti-Falsa-Confianza, Backups OCI y Go-Live | Pendiente |

Detalle operativo completo en [`docs/PLAN_IMPLEMENTACION_DESDE_CERO.md`](docs/PLAN_IMPLEMENTACION_DESDE_CERO.md).
