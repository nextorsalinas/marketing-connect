# Marketing Connect — Agent Harness de Marketing, Community Management y Comunicaciones Omnicanal

> **Estado:** Fase 0 (Arquitectura y Plan Maestro de Implementación desde Cero)  
> **Cuenta Cloud Titular:** `nestybarranco@gmail.com` *(100% aislado de cualquier otro proyecto)*  
> **Repositorio:** `https://github.com/nextorsalinas/marketing-connect` *(Privado)*

**Marketing Connect** es una plataforma propia de comunicaciones omnicanal (**Email, SMS y WhatsApp**) y gestión de comunidades impulsada por un **Agent Harness** determinista: permite subir y versionar documentos **PDF** (catálogos, guías de marca, promociones, políticas), generar **embeddings** en una base vectorial gobernada (`pgvector`), responder clientes de forma precisa con citas verificadas, disparar correos/SMS/WhatsApp bajo guardrails de marca y auditar cada envío con trazabilidad completa.

---

## Arquitectura de Referencia (Aislada en Capas Gratuitas OCI + GCP)

- **Infraestructura Principal:** Oracle Cloud Infrastructure (OCI Always Free — `VM.Standard.A1.Flex`, hasta 4 OCPUs ARM / 24 GB RAM / 200 GB almacenamiento).
- **Servicios Satélite:** Google Cloud Platform (GCP Free Tier — Storage/Drive para biblioteca de PDFs, Gemini API / TTS opcional).
- **Stack Open Source (Self-Hosted / Forks):**
  - **PostgreSQL 16 + `pgvector`**: base transaccional, bitácora auditable (*Email/SMS/WA Archiving*) y almacén vectorial de PDFs.
  - **Listmonk**: motor ultraligero de listas, plantillas HTML, campañas de correo, rebotes y bajas (*opt-out*).
  - **n8n (Self-Hosted)**: orquestador visual de flujos (*journeys* multicanal sin costo de licencia).
  - **Evolution API** + conector **Meta WhatsApp Cloud API**: canal conversacional WhatsApp.
  - **Chatwoot** *(Fase 5 — Escala)*: bandeja colaborativa omnicanal para equipos de Community Managers con escalamiento humano en 1 clic.
- **Capa Propia Diferenciadora (`harness/`):**
  - Ingesta y versionado de PDFs con vigencia (*zero-hallucination RAG*).
  - Gateway unificado de envíos (`Amazon SES / Resend` para Email, `Twilio / Telnyx` para SMS, `Evolution / Meta` para WhatsApp) con *rate-limits* y compuerta **Human-in-the-Loop**.
  - Clasificador rápido System 1 + LLM System 2 + **Guardrails Deterministas** de marca y cumplimiento.
  - Telemetría y **Suite de Evals Continuos** anti-falsa-confianza.

---

## Mapa Inicial del Repositorio

| Ruta | Descripción |
| :--- | :--- |
| [`CONTEXT_MASTER.md`](CONTEXT_MASTER.md) | Contexto maestro vivo del proyecto (para retomar en cualquier sesión de desarrollo o agente IA). |
| [`docs/PLAN_IMPLEMENTACION_DESDE_CERO.md`](docs/PLAN_IMPLEMENTACION_DESDE_CERO.md) | **Plan completo de implementación en 7 fases** (cuentas OCI/GCP desde cero, forks open source, despliegue de instancias, RAG de PDFs, Email/SMS/WhatsApp, Guardrails y Evals). |
| [`infra/.env.example`](infra/.env.example) | Plantilla limpia de variables de entorno (sin secretos reales). |
| [`scripts/secret_scan.py`](scripts/secret_scan.py) | Escáner determinista anti-secretos conectado al hook `pre-commit` de Git. |

---

## Regla de Aislamiento Estricto

Este proyecto es **100% independiente**:
- Opera bajo su propia cuenta titular `nestybarranco@gmail.com` en OCI, GCP y proveedores de correo/SMS.
- No comparte bases de datos, servidores, dominios, contenedores ni credenciales con ningún otro proyecto.
