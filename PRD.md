# PRD – AI Sports Betting Predictor (MVP)

> **Versión:** 1.0.0 (MVP)
> **Estado:** Fase de Desarrollo Acelerado (10h)
> **Arquitectura:** Monolito Modular Asíncrono

## 1. Visión del Producto

Sistema privado de soporte a la decisión en apuestas deportivas. Combina datos estadísticos históricos, modelos de Machine Learning (ML) pre-entrenados y análisis de Grandes Modelos de Lenguaje (LLM/Groq) para detectar oportunidades de valor ("Value Bets") en ligas europeas de fútbol.

**Objetivo Crítico:** Minimizar el tiempo de análisis del usuario entregando probabilidades calculadas y explicaciones narrativas en menos de 5 segundos por partido.

## 2. Restricciones Técnicas (Non-Negotiables)

Para cumplir con el ciclo de desarrollo de 10 horas, se establecen las siguientes "Reglas de Hierro":

1. **No Frontend SPA:** Prohibido React/Vue/Angular. Se usa **Server-Side Rendering (SSR)** con **Jinja2** y **HTMX** para interactividad.
2. **No Base de Datos Compleja:** Prohibido Docker/Postgres. Se usa **SQLite** local.
3. **No Auth Complex:** Prohibido Auth0/Firebase. Se usa **FastAPI Security** (OAuth2PasswordBearer) con Cookies simples.
4. **Reutilización de Código:** La lógica de predicción y obtención de datos debe importarse de los repositorios existentes (`soccerdata` y `EuropeanFootballLeaguePredictor`) mediante adaptadores, nunca reescribirse.

## 3. Arquitectura del Sistema

### 3.1 Stack Tecnológico

* **Core:** Python 3.10+
* **Web Framework:** FastAPI (Asíncrono).
* **Templating:** Jinja2 (HTML) + TailwindCSS (CDN).
* **Interactividad:** HTMX (para carga lazy del análisis de IA).
* **Base de Datos:** SQLite + SQLModel (ORM).
* **IA/LLM:** Groq API (SDK Python).

### 3.2 Diagrama de Flujo de Datos

1. **Ingesta (Cron/Background):** `SoccerData` descarga fixtures  Adaptador normaliza datos.
2. **Procesamiento:** `Predictor` calcula probabilidades (Home/Draw/Away)  Motor detecta Valor.
3. **Persistencia:** Resultados se guardan en `MatchCache` (SQLite).
4. **Consumo (Usuario):** Dashboard lee de SQLite (rápido)  HTML renderizado.
5. **Análisis (On-Demand):** Usuario click "Analizar"  Backend llama a Groq  Respuesta inyectada en HTML.

## 4. Modelado de Datos Esencial

### Tabla: `User`

* `id`: Integer (PK)
* `username`: String (Unique)
* `hashed_password`: String

### Tabla: `MatchCache`

*Objetivo: Evitar llamadas a `soccerdata` en tiempo real.*

* `id`: String (PK) [Formato: YYYY-MM-DD-HOME-AWAY]
* `date`: DateTime
* `league`: String
* `home_team`: String
* `away_team`: String
* `odds_home`: Float (Casa de apuestas)
* `odds_draw`: Float
* `odds_away`: Float
* `prob_home`: Float (Modelo ML)
* `prob_draw`: Float
* `prob_away`: Float
* `value_bet`: Boolean (True si `(prob_modelo > 1/odds_casa) + umbral`)
* `ai_analysis`: Text (Nullable, se llena tras petición a Groq)

## 5. Especificaciones Funcionales (Endpoints)

### 5.1 Autenticación

* `GET /login`: Formulario HTML.
* `POST /auth/token`: Valida credenciales, setea Cookie `access_token`.
* `GET /logout`: Elimina Cookie.

### 5.2 Dashboard (`/dashboard`)

* **Vista:** Tabla de partidos de la semana actual.
* **Lógica:** Query a `MatchCache`. Si la tabla está vacía o datos > 24h, dispara `Background Task` de actualización.
* **Indicadores:** Resaltar en verde filas donde `value_bet == True`.

### 5.3 Análisis IA (`/api/analyze/{match_id}`)

* **Trigger:** Botón en Dashboard (HTMX `hx-post`).
* **Input Prompt:** JSON con equipos, probabilidades del modelo y odds.
* **Output:** HTML parcial con:
* Recomendación (1 línea).
* Confianza (1-10).
* Justificación breve.



## 6. Integraciones Externas (Repositorios Base)

El sistema actúa como un **Wrapper** sobre:

1. **SoccerData:** Fuente de verdad para fixtures y resultados.
2. **EuropeanFootballLeaguePredictor:** Fuente de verdad para lógica de Poisson/Regresión.

## 7. Plan de Implementación (10 Horas)

1. **Setup (2h):** Git, FastAPI scaffold, SQLite, Auth básico.
2. **Data Adapter (3h):** Script para orquestar `soccerdata` + `Predictor` y llenar DB.
3. **UI (2h):** Templates Jinja2 + Tailwind.
4. **IA Integration (2h):** Cliente Groq + Endpoint HTMX.
5. **Refactor & Test (1h):** Manejo de errores y limpieza.