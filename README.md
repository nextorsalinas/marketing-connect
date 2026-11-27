# Marketing Connect — Agent Harness de Marketing, Community Management y Comunicaciones Omnicanal

> **Estado:** Fase 0 (Arquitectura y Plan Maestro v2 — Workspace estilo Antigravity + 2 VMs OCI Always Free)  
> **Cuenta Cloud Titular:** `nestybarranco@gmail.com` *(100% aislado de cualquier otro proyecto)*  
> **Repositorio:** `https://github.com/nextorsalinas/marketing-connect` *(Privado)*

**Marketing Connect** es una plataforma propia de comunicaciones omnicanal (**Email, SMS y WhatsApp**), gestión de comunidades y BI/ML de marketing impulsada por un **Agent Harness** determinista con interfaz de **3 paneles estilo Antigravity / Agent Workspace** (sin LibreChat ni MongoDB).

---

## Arquitectura de Referencia (Aislada en Capas Gratuitas OCI + GCP)

- **Frontend Nativo estilo Antigravity (`web/`):** **Next.js (App Router) + Tailwind CSS + shadcn/ui + `assistant-ui` (SSE / AG-UI)** en 3 paneles:
  1. *Explorador Harness* (marcas, biblioteca de PDFs con vigencia, campañas, bandeja, evals).
  2. *Agente + Traza en Vivo* (pasos colapsables de herramientas, citas verificadas a páginas PDF y tarjetas de aprobación **Human-in-the-Loop**).
  3. *Workbench / Marketing Artifacts Studio* (7 Artifacts interactivos generados por el agente: QRs de marca/WhatsApp/vCard, cupones con código de barras `CODE128`, PDF→JPG para redes, limpiador Excel/CSV/JSON de audiencias, preview Email/SMS/WhatsApp, tickets de escalamiento y gráficas Marimo/Superset).
- **OCI Always Free — 2 VMs Aisladas (`nestybarranco@gmail.com`, 4 OCPUs / 24 GB RAM = $0/mes):**
  - **VM 1 (`mc-comm-vm`, 2 OCPU / 12 GB RAM — Fases 1–4 MVP):** Workspace UI, Marketing Harness API (`FastAPI + FastMCP`), `PostgreSQL 16 + pgvector`, `Redis 7`, `Listmonk`, `n8n Self-Hosted`, `Evolution API` (+ `Chatwoot` opcional en Fase 5).
  - **VM 2 (`mc-analytics-vm`, 2 OCPU / 12 GB RAM — Fase 5 Analítica & BI):** Instancias propias y limpias de **Apache Superset** (BI de Marketing), **NESCODE Sandbox** (V8 Isolates + Docker Python ML) y **Marimo** (gráficas interactivas verificadas por WebSocket).
- **GCP Free Tier (`nestybarranco@gmail.com`):** Cloud Storage / Drive para espejo de PDFs y Gemini API opcional.

---

## Mapa Inicial del Repositorio

| Ruta | Descripción |
| :--- | :--- |
| [`CONTEXT_MASTER.md`](CONTEXT_MASTER.md) | Contexto maestro vivo del proyecto (para retomar en cualquier sesión de desarrollo o agente IA). |
| [`docs/PLAN_IMPLEMENTACION_DESDE_CERO.md`](docs/PLAN_IMPLEMENTACION_DESDE_CERO.md) | **Plan completo de implementación en 7 fases** (cuentas OCI/GCP desde cero, 2 VMs Always Free, Workspace estilo Antigravity, forks open source, RAG de PDFs, Email/SMS/WhatsApp, Superset + NESCODE propios, Guardrails y Evals). |
| [`infra/.env.example`](infra/.env.example) | Plantilla limpia de variables de entorno para VM 1 y VM 2 (sin secretos reales). |
| [`scripts/secret_scan.py`](scripts/secret_scan.py) | Escáner determinista anti-secretos conectado al hook `pre-commit` de Git. |

---

## Regla de Aislamiento Estricto

Este proyecto es **100% independiente**:
- Opera bajo su propia cuenta titular `nestybarranco@gmail.com` en OCI, GCP y proveedores de entrega.
- No comparte instancias, bases de datos, dominios, contenedores ni credenciales con ningún otro proyecto.
