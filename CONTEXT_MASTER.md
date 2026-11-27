# CONTEXT_MASTER — Marketing Connect

> **Propósito:** Fuente única de verdad para cualquier desarrollador o agente IA que trabaje en `marketing-connect`.  
> **Última actualización:** 27 de noviembre de 2026  
> **Cuenta Cloud Titular:** `nestybarranco@gmail.com`  
> **Repositorio GitHub (Privado):** `git@github.com:nextorsalinas/marketing-connect.git`  
> **Ruta Local de Trabajo:** `C:\Users\nsalinas\Documents\Proyectos\marketing-connect`

---

## 1. Principio de Aislamiento Total

- **Proyecto 100% independiente:** NO reutilizar ni vincular servidores, cuentas OCI/GCP, bases de datos, API keys, dominios ni contenedores de ningún otro entorno previo.
- Todas las cuentas nuevas (OCI Always Free, GCP Free Tier, proveedor de correo, proveedor SMS, Meta Developer) se crean limpias bajo **`nestybarranco@gmail.com`**.

---

## 2. Objetivo del Producto

Construir un **Marketing & Community Management Agent Harness** propio (alternativa moderna y con IA gobernada a plataformas CCM tipo DANAconnect) capaz de:
1. **Gestionar documentos PDF desde el Harness:** subir, versionar, asignar fechas de vigencia y generar **embeddings** en `PostgreSQL + pgvector` para que el agente responda **exclusivamente** con información vigente y citada.
2. **Operar un Bot Omnicanal gobernado:** atender consultas y comunidad (WhatsApp, Web y redes) usando triaje rápido (System 1) + RAG citado (System 2) + guardrails deterministas de marca/cumplimiento.
3. **Ejecutar envíos gobernados de Correo Electrónico, SMS y WhatsApp:** con plantillas aprobadas, bitácora auditable (*Archiving*), manejo automático de rebotes y bajas (*opt-out*), límites anti-spam y aprobación **Human-in-the-Loop** para envíos masivos o casos sensibles.
4. **Garantizar confiabilidad medible:** telemetría estructurada y suite de **Evals Continuos** (con compuerta real sobre tráfico de producción para evitar falsa confianza).

---

## 3. Decisión Arquitectónica sobre la Interfaz (MVP vs. Escala)

- **Fases 1 a 4 (MVP rápido y ligero):** Panel propio ligero del Harness (FastAPI + UI limpia) enfocado en: (a) gestión de PDFs/vigencia, (b) disparador y auditoría de Email/SMS/WhatsApp, (c) simulador del Bot RAG + Guardrails, y (d) telemetría/evals.
- **Fase 5 (Escala para equipos de Community Managers):** Integración plug-and-play de **Chatwoot** (open-source self-hosted en la misma VM OCI) como bandeja omnicanal colaborativa multi-agente con *hand-off* humano en 1 clic.

---

## 4. Estado Actual por Fase

| Fase | Nombre | Estado |
| :--- | :--- | :---: |
| **Fase 0** | Alta de cuentas aisladas (`nestybarranco@gmail.com`: OCI, GCP, Dominio, Email, SMS) | Pendiente |
| **Fase 1** | Aprovisionamiento VM OCI Always Free + Red + Nginx SSL + Docker | Pendiente |
| **Fase 2** | Forks Open Source + Stack Docker Compose Base (`pgvector`, `Listmonk`, `n8n`, `Evolution API`) | Pendiente |
| **Fase 3** | Harness Módulo RAG: Ingesta de PDFs, Embeddings, Vigencia y Citas | Pendiente |
| **Fase 4** | Gateway Unificado de Comunicaciones (Email + SMS + WhatsApp + Archiving + HITL) | Pendiente |
| **Fase 5** | Bot Omnicanal Híbrido + Guardrails Deterministas + Chatwoot (Opcional Escala) | Pendiente |
| **Fase 6** | Telemetría, Evals Continuos Anti-Falsa-Confianza, Backups OCI y Go-Live | Pendiente |

Detalle operativo completo en [`docs/PLAN_IMPLEMENTACION_DESDE_CERO.md`](docs/PLAN_IMPLEMENTACION_DESDE_CERO.md).
