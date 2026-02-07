/ (Raíz del Proyecto)
├── .env                       # Variables de entorno (API Keys de Groq, Secret Key)
├── .gitignore                 # El que creamos con Antigravity
├── PRD.md                     # Tu documento maestro
├── requirements.txt           # Dependencias (fastapi, uvicorn, sqlmodel, groq, jinja2...)
├── main.py                    # Punto de entrada para ejecutar (uvicorn)
│
├── app/                       # Lógica de tu Aplicación
│   ├── __init__.py
│   ├── core/                  # Configuraciones base
│   │   ├── __init__.py
│   │   ├── config.py          # Carga de variables .env
│   │   └── security.py        # Hashing de contraseñas y Cookies
│   │
│   ├── db/                    # Persistencia de Datos
│   │   ├── __init__.py
│   │   ├── session.py         # Conexión SQLite
│   │   └── models.py          # Tablas (User, MatchCache)
│   │
│   ├── services/              # Lógica de Negocio (El cerebro)
│   │   ├── __init__.py
│   │   ├── auth_service.py    # Login/Logout
│   │   ├── data_orchestrator.py # Coordina SoccerData + Predictor
│   │   └── ai_service.py      # Cliente de Groq
│   │
│   ├── routers/               # Endpoints HTTP (Controladores)
│   │   ├── __init__.py
│   │   ├── auth.py            # Rutas de login
│   │   ├── dashboard.py       # Rutas de vistas HTML
│   │   └── api.py             # Rutas HTMX/AJAX (Análisis IA)
│   │
│   ├── templates/             # Frontend (HTML + Jinja2)
│   │   ├── base.html          # Layout común (Navbar, Footer)
│   │   ├── login.html
│   │   ├── dashboard.html
│   │   └── components/        # Fragmentos reutilizables
│   │       └── match_row.html
│   │
│   └── static/                # Archivos estáticos
│       └── css/
│           └── styles.css     # (Opcional, si usas Tailwind CDN esto queda casi vacío)
│
└── libs/                      # CÓDIGO EXTERNO (Tus repositorios subidos)
    ├── __init__.py
    ├── predictor_adapter.py   # Wrapper para 'EuropeanFootballLeaguePredictor'
    └── soccerdata_adapter.py  # Wrapper para 'soccerdata'