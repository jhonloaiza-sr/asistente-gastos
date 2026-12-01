# Asistente Financiero Multimodal Local (FastAPI + LangChain + MySQL 8.4 + Voz + Visión)

Backend y asistente financiero personal 100% local construido en Python con **Programación Orientada a Objetos (POO)**, **`uv`**, **FastAPI**, **MySQL 8.4**, **LangChain v1**, **Ollama (`qwen3.5:9b`)**, **`faster-whisper`** y pruebas automatizadas en **`pytest`**.

## Arquitectura Modular

```text
asistente-gastos/
├── api.py                       # Servidor HTTP FastAPI + CORS (texto, subida de recibos y audios)
├── main.py                      # Cliente interactivo en consola (texto y tecla 'v' para voz)
├── .env.example                 # Plantilla de variables de entorno (sin credenciales reales)
├── tests/
│   └── test_finanzas.py         # Pruebas automatizadas en pytest contra bases temporales MySQL
└── asistente_gastos/
    ├── configuracion.py         # Clase Configuracion (modelo, categorías y system prompt)
    ├── conexion_mysql.py        # Clase ConexionMySQL (conexión centralizada con .env y try/finally)
    ├── base_datos.py            # Clase GestorGastos (tabla 'gastos' con llave foránea, LIKE, GROUP BY y DELETE)
    ├── ingresos.py              # Clase GestorIngresos (tabla 'ingresos' y balance entre tablas)
    ├── tarjetas.py              # Clase GestorTarjetas (tabla 'tarjetas', fechas de pago, deuda y pagos)
    ├── suscripciones.py         # Clase GestorSuscripciones (tabla 'suscripciones' y total mensual)
    ├── planificador.py          # Clase PlanificadorFinanciero (evaluador de liquidez real y simulador de cuotas)
    ├── audio.py                 # Clase OidoWhisper (faster-whisper en CPU: micrófono libre y archivos)
    ├── vision.py                # Clase OjoRecibos (lectura multimodal de recibos con qwen3.5:9b)
    └── agente.py                # Clase AgenteGastos (LangChain: ChatOllama, 15 @tool, create_agent e InMemorySaver)
```

## Endpoints de la API (`FastAPI`)

* `GET /estado`: Verifica que el servidor y la API estén activos.
* `GET /tarjetas`: Consulta directa a MySQL con fechas de corte, pago, alertas y deuda pendiente.
* `POST /preguntar`: Envía consultas o instrucciones en lenguaje natural al agente LangChain.
* `POST /recibo`: Recibe una foto de factura/recibo (`UploadFile`), la lee con `qwen3.5:9b` Visión y registra el gasto.
* `POST /audio`: Recibe una nota de voz (`UploadFile`), la transcribe con `faster-whisper` y la procesa con el agente.

## Decisiones Técnicas y Hallazgos

* **Aislamiento GPU/CPU:** `faster-whisper` (`medium`, `int8`) corre en CPU para dejar los 8 GB de VRAM de la RTX 4060 dedicados a `qwen3.5:9b` (LLM + Visión) y evitar conflictos de DLLs CUDA en Windows.
* **Compatibilidad `faster-whisper` + `PyAV`:** Se fijó `av<19` en `pyproject.toml` debido a que PyAV 19 eliminó el argumento `metadata_errors` usado por `faster-whisper 1.2.1`.

## Cómo ejecutarlo

```powershell
# 1. Instalar dependencias con uv
uv sync

# 2. Configurar .env basado en .env.example con tu contraseña de MySQL 8.4

# 3. Correr pruebas automatizadas en MySQL
uv run python -m pytest -v

# 4. Encender la API web (accesible en red local Wi-Fi y en /docs)
uv run fastapi dev api.py --host 0.0.0.0

# 5. (Opcional) Usar el cliente en consola
uv run main.py
```
