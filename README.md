# ⚽ Pronosticador Deportivo con IA (MVP)

Sistema inteligente de predicción de resultados de fútbol basado en modelos estadísticos y datos en tiempo real.

## 🚀 Estado Actual del Proyecto (MVP)

El proyecto se encuentra en fase de MVP funcional, con la **Capa de Datos** y el **Motor de Predicción** implementados.

### Funcionalidades Implementadas
- **Scraping de Datos**: Integración con `soccerdata` (FBref) para obtener calendarios y resultados de las Top 5 ligas europeas (Premier League, La Liga, Serie A, Bundesliga, Ligue 1).
- **Motor de Predicción**: Implementación nativa del **Modelo de Poisson** para calcular probabilidades de victoria (Local, Empate, Visitante) basándose en la fuerza ofensiva y defensiva de los equipos.
- **Orquestación de Datos**: Servicio `DataOrchestrator` que sincroniza automáticamente la descarga de partidos, el cálculo de predicciones y el almacenamiento en base de datos.
- **Base de Datos**: Esquema SQLModel (`MatchCache`) optimizado para evitar re-scraping innecesario y almacenar análisis de valor (Value Bets).

## 🛠️ Stack Tecnológico

- **Backend**: Python 3.10+, FastAPI
- **Base de Datos**: SQLModel (SQLite para desarrollo)
- **Ciencia de Datos**:
  - `pandas`: Manipulación de dataframes.
  - `numpy` & `scipy`: Cálculos matemáticos y estadísticos.
  - `soccerdata`: Extracción de datos deportivos.
- **Servidor**: Uvicorn

## 📂 Estructura del Proyecto

```
pronosticador/
├── app/
│   ├── db/
│   │   └── models.py          # Modelos de base de datos (MatchCache, User)
│   ├── services/
│   │   └── data_orchestrator.py # Servicio principal de coordinación de datos
│   └── core/                  # Configuraciones generales
├── libs/
│   ├── soccerdata_adapter.py  # Adaptador para scraping de FBref
│   └── predictor_adapter.py   # Implementación matemática (Poisson)
├── indicaciones-personalizadas/ # Documentación y PRD del proyecto
├── main.py                    # Punto de entrada de la aplicación
└── requirements.txt           # Dependencias del proyecto
```

## ⚡ Instalación y Ejecución

1.  **Clonar el repositorio**:
    ```bash
    git clone https://github.com/AlexGzHo/pronosticador.git
    cd pronosticador
    ```

2.  **Crear entorno virtual**:
    ```bash
    # Windows
    python -m venv venv
    venv\Scripts\activate

    # Linux/Mac
    python3 -m venv venv
    source venv/bin/activate
    ```

3.  **Instalar dependencias**:
    ```bash
    pip install -r requirements.txt
    ```
    > **Nota**: `soccerdata` puede tardar unos minutos en instalarse debido a la compilación de `lxml` y `pandas`.

4.  **Ejecutar el servidor**:
    ```bash
    python main.py
    ```
    El servidor iniciará en `http://localhost:8000`.

## 🔜 Próximos Pasos

- Implementar endpoints de la API (`/api/v1/matches`, `/api/v1/predict`).
- Desarrollar el servicio de autenticación (`AuthService`).
- Crear el frontend para visualizar las predicciones.
