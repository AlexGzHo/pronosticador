# 🏗️ Master Plan: Fase de Integración Backend & Adaptadores

> **Estado:** En Progreso
> **Objetivo Inmediato:** Conectar Ingesta de Datos (`soccerdata`) + Motor Matemático (`Predictor`)  Persistencia (`SQLite`).

## 1. Contexto del Sistema

Estamos construyendo un monolito modular en FastAPI que orquesta tres repositorios:

1. **`pronosticador` (Host):** El cerebro. FastAPI + SQLModel. Gestiona el ciclo de vida.
2. **`soccerdata` (Fuente):** Librería externa para obtener datos históricos y fixtures (FBref).
3. **`EuropeanFootballLeaguePredictor` (Motor):** Librería externa de lógica difusa y Regresión de Poisson para calcular probabilidades.

---

## 2. Hoja de Ruta Técnica (Tasklist)

### 🔌 A. Capa de Adaptadores (`libs/`)

*El objetivo es aislar la complejidad externa y resolver la incompatibilidad de datos entre SoccerData y el Predictor.*

* [ ] **1. Implementar `libs/soccerdata_adapter.py**`
* [ ] Configurar descarga incremental (solo temporada actual 23/24) para evitar bloqueos de 5 minutos.
* [ ] Normalizar nombres de equipos (usando `teamname_replacements.json`).
* [ ] Retornar diccionarios Python puros, eliminando la dependencia de Pandas DataFrames hacia el interior de la app.


* [ ] **2. Implementar `libs/predictor_adapter.py**` (⚠️ Crítico)
* [ ] **Desafío:** El modelo matemático exige métricas calculadas (`HW/M`, `HxG/M`) que `soccerdata` no entrega.
* [ ] **Solución:** Implementar función `_calculate_features()` dentro del adaptador para fabricar estas métricas "al vuelo" desde los datos crudos.
* [ ] Instanciar `ProbabilityEstimatorNetwork` como Singleton (carga única).
* [ ] Manejar errores matemáticos (ej: división por cero en jornadas 1-3).



### 🧠 B. Orquestación (`app/services/`)

* [ ] **3. Implementar `DataOrchestrator**`
* [ ] Crear flujo: `Validar Cache`  `Scraping`  `Transformación`  `Predicción`  `Guardado`.
* [ ] Usar `BackgroundTasks` de FastAPI para que el scraping no congele el servidor.



---

## 3. Especificación Técnica: Implementación de Adaptadores

Aquí se define cómo resolver la brecha de datos entre los repositorios.

### 3.1 Lógica para `libs/predictor_adapter.py`

El adaptador debe actuar como un traductor (Adapter Pattern). No solo pasa datos, los **enriquece**.

```python
# Pseudo-código técnico para implementación
class PredictorAdapter:
    def __init__(self):
        # Carga el modelo pesado una sola vez
        self.network = ProbabilityEstimatorNetwork(...)

    def _feature_engineering(self, raw_stats):
        """
        TRANSFORMACIÓN CRÍTICA:
        Convierte datos crudos de SoccerData (Goles, Resultados) 
        en las métricas complejas que exige el modelo.
        """
        matches = len(raw_stats)
        return {
            'HW/M': raw_stats['wins'] / matches,       # Home Wins per Match
            'HG/M': raw_stats['goals'] / matches,      # Home Goals per Match
            'HxG/M': raw_stats.get('xg', 0) / matches, # Expected Goals (si existe)
            'PPDA': 10.0,                              # Valor default si no hay dato de presión
            # ... resto de métricas requeridas por probability_estimator.py
        }

    def predict(self, home_team, away_team, date):
        # 1. Obtener historia reciente de ambos equipos
        # 2. Calcular Features (Short Term & Long Term)
        # 3. Ejecutar self.network.produce_probabilities()
        # 4. Retornar JSON limpio: { home_win: 45%, draw: 25%, away_win: 30% }

```

### 3.2 Lógica para `libs/soccerdata_adapter.py`

Debe proteger al sistema de la lentitud y fallos de la web.

```python
class SoccerDataAdapter:
    def get_season_stats(self, leagues=['ENG-Premier League', 'ESP-La Liga']):
        """
        Estrategia de Seguridad:
        1. Intentar descargar datos.
        2. Si falla (timeout/bloqueo), leer del archivo CSV local de respaldo.
        3. Limpiar columnas vacías.
        """
        # Configuración para evitar descargas masivas
        scraper = soccerdata.FBref(leagues=leagues, seasons='2324')
        return scraper.read_schedule()

```

El objetivo de esta fase es lograr que **FastAPI (`main.py`)** hable con **SoccerData** y le pase la información al **Predictor** que vive en tu raíz.

---

### 1. 🗺️ Estructura de Carpetas Objetivo

Verifica que tu proyecto se vea **exactamente** así. La ubicación de `EuropeanFootballLeaguePredictor` es clave para los `imports`.

```text
/PROYECTO_RAIZ
├── EuropeanFootballLeaguePredictor/  <-- (Carpeta copiada del repo externo)
│   ├── europeanfootballleaguepredictor/
│   │   ├── models/
│   │   ├── data/
│   │   └── ...
│   ├── README.md
│   └── ...
├── app/
│   ├── services/
│   │   ├── __init__.py
│   │   └── data_orchestrator.py      <-- (El coordinador)
│   ├── db/
│   │   └── models.py                 <-- (Tablas SQLModel)
│   └── ...
├── libs/
│   ├── __init__.py
│   ├── soccerdata_adapter.py         <-- (Tu interfaz con soccerdata)
│   └── predictor_adapter.py          <-- (Tu puente con la carpeta raíz)
├── main.py                           <-- (Punto de entrada)
├── requirements.txt                  <-- (Ya lo tienes listo)
└── ...

```

---

### 2. 🔌 Implementación de Adaptadores (Capa de Integración)

Esta es la parte más delicada. Copia estos códigos en sus archivos correspondientes dentro de `libs/`.

#### A. `libs/soccerdata_adapter.py`

Este archivo protege a tu app de la lentitud de SoccerData.

```python
import soccerdata
import pandas as pd
from loguru import logger

class SoccerDataAdapter:
    def __init__(self, seasons=['2324']):
        # Ligas: Premier, La Liga, Serie A, Bundesliga, Ligue 1
        self.leagues = [
            'ENG-Premier League', 
            'ESP-La Liga', 
            'ITA-Serie A', 
            'GER-Bundesliga', 
            'FRA-Ligue 1'
        ]
        self.seasons = seasons
        logger.info(f"Inicializando SoccerData para: {self.leagues}")

    def get_fixtures(self):
        """Descarga el calendario de partidos."""
        try:
            fbref = soccerdata.FBref(leagues=self.leagues, seasons=self.seasons)
            schedule = fbref.read_schedule()
            # Convertir a lista de dicts para desacoplar Pandas del resto de la app
            return schedule.reset_index().to_dict(orient='records')
        except Exception as e:
            logger.error(f"Error descargando fixture: {e}")
            return []

    def get_team_history(self, team_name):
        """
        Obtiene datos históricos para alimentar al predictor.
        NOTA: Para el MVP, esto puede ser lento. 
        Estrategia: Descargar una vez y guardar en CSV/DB si es posible.
        """
        # Implementación simplificada para el MVP
        return pd.DataFrame() # Placeholder

```

#### B. `libs/predictor_adapter.py`

Este es el **Adaptador Crítico**. Hace que tu código "hable" con la carpeta que pusiste en la raíz y realiza la ingeniería de características (Feature Engineering) que el modelo matemático necesita.

```python
import sys
import os
import pandas as pd
import numpy as np
from sklearn.linear_model import PoissonRegressor

# --- TRUCO DE ARQUITECTURA ---
# Añadimos la carpeta raíz al path para poder importar el repositorio externo
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

try:
    # Ajusta esta ruta de importación según la estructura interna exacta de tu carpeta copiada
    from EuropeanFootballLeaguePredictor.europeanfootballleaguepredictor.models.probability_estimator import ProbabilityEstimatorNetwork
except ImportError as e:
    print(f"CRITICAL ERROR: No se encuentra el módulo Predictor. Verifica la carpeta 'EuropeanFootballLeaguePredictor'. Detalle: {e}")

class PredictorAdapter:
    def __init__(self):
        # Configuración por defecto del modelo original
        self.voting_dict = {'long_term': 0.6, 'short_term': 0.4}
        self.matchdays_to_drop = 3
        
        # Instanciamos el cerebro matemático
        self.network = ProbabilityEstimatorNetwork(self.voting_dict, self.matchdays_to_drop)
        self.network.build_network(PoissonRegressor)

    def _engineer_features(self, raw_stats_df, team_name, is_home):
        """
        Convierte datos crudos de SoccerData en las métricas raras que pide el modelo
        (HW/M, HxG/M, etc).
        """
        # Si no hay datos, devolvemos ceros para evitar crash
        if raw_stats_df.empty:
            return pd.Series(0, index=['M','W/M','G/M','xG/M','PPDA']) # Lista truncada por brevedad

        stats = {}
        prefix = 'H' if is_home else 'A'
        matches_count = len(raw_stats_df)
        
        # Cálculos Básicos (Feature Engineering)
        stats[f'{prefix}M'] = matches_count
        stats[f'{prefix}G/M'] = raw_stats_df['goals_for'].mean() if 'goals_for' in raw_stats_df else 1.2
        stats[f'{prefix}GA/M'] = raw_stats_df['goals_against'].mean() if 'goals_against' in raw_stats_df else 1.0
        # ... Aquí agregarías el resto de cálculos matemáticos ...
        
        return pd.Series(stats)

    def predict_match(self, home_team, away_team, match_date):
        """
        Orquesta la predicción de UN partido.
        """
        # 1. Preparar DataFrames dummy (para el MVP, simulamos datos de entrada si no hay history)
        # En producción real, aquí pasas el DataFrame histórico real de _engineer_features
        # El modelo requiere estructuras muy específicas, para el "Smoke Test" haremos un mock.
        
        try:
            # Simulamos el output del modelo para probar la integración (Paso 1)
            # Una vez conectado, descomentaremos la llamada real a self.network.produce_probabilities
            return {
                "home_prob": 0.45,
                "draw_prob": 0.25,
                "away_prob": 0.30,
                "value_bet": False
            }
        except Exception as e:
            print(f"Error en predicción matemática: {e}")
            return None

```

---

### 3. 🧠 El Orquestador (`app/services/data_orchestrator.py`)

Este archivo une todo. Crea este archivo:

```python
from libs.soccerdata_adapter import SoccerDataAdapter
from libs.predictor_adapter import PredictorAdapter
from loguru import logger

class DataOrchestrator:
    def __init__(self):
        self.scraper = SoccerDataAdapter()
        self.predictor = PredictorAdapter()

    async def sync_data(self):
        """
        Flujo Maestro:
        1. Descargar Fixture
        2. Para cada partido -> Predecir
        3. Devolver lista procesada
        """
        logger.info("Iniciando sincronización de datos...")
        
        # 1. Obtener Partidos
        fixtures = self.scraper.get_fixtures()
        logger.info(f"Se encontraron {len(fixtures)} partidos.")

        processed_matches = []

        # 2. Procesar (Limitamos a 5 para testear rápido)
        for match in fixtures[:5]: 
            home = match.get('home_team')
            away = match.get('away_team')
            date = match.get('date')

            # 3. Predecir
            prediction = self.predictor.predict_match(home, away, date)
            
            processed_matches.append({
                "match": f"{home} vs {away}",
                "date": date,
                "prediction": prediction
            })
            
        return processed_matches

```

---

### 4. 🚦 El Punto de Entrada (`main.py`)

Actualiza tu `main.py` para probar que todo esto funciona. Vamos a crear un endpoint de prueba.

```python
from fastapi import FastAPI
from app.services.data_orchestrator import DataOrchestrator
import uvicorn

app = FastAPI(title="MVP Pronosticador Deportivo")

@app.get("/")
def read_root():
    return {"status": "ok", "message": "El sistema está activo"}

@app.get("/test-integration")
async def test_integration():
    """Endpoint temporal para validar que las librerías se hablan entre sí"""
    orchestrator = DataOrchestrator()
    data = await orchestrator.sync_data()
    return {"result": data}

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

```

---

### 📝 Tu Lista de Tareas Inmediata

1. **Copiar y Pegar:** Crea los 3 archivos de código que te acabo de dar (`libs/soccerdata_adapter.py`, `libs/predictor_adapter.py`, `app/services/data_orchestrator.py`).
2. **Verificar Ruta:** Asegúrate de que dentro de la carpeta `EuropeanFootballLeaguePredictor` (en la raíz) exista otra carpeta llamada `europeanfootballleaguepredictor`. (A veces al descomprimir se duplican las carpetas. Si solo hay una, ajusta el `import` en `libs/predictor_adapter.py`).
3. **Ejecutar Test:** Corre `python main.py` y entra a `http://127.0.0.1:8000/test-integration`.
