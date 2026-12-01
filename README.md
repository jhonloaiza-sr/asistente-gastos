# Asistente Financiero Multimodal Local (LangChain + MySQL 8.4 + Voz + Visión)

Asistente financiero personal 100% local construido en Python con **Programación Orientada a Objetos (POO)**, **`uv`**, **MySQL 8.4**, **LangChain v1**, **Ollama (`qwen3.5:9b`)**, **`faster-whisper`** y pruebas automatizadas en **`pytest`**.

## Arquitectura Modular (4 Tablas Relacionales en MySQL)

```text
asistente-gastos/
├── main.py                      # Chat en consola (texto, tecla 'v' para voz, y rutas de recibos)
├── .env.example                 # Plantilla de variables de entorno (sin secretos reales)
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
    ├── audio.py                 # Clase OidoWhisper (faster-whisper en CPU con grabación libre hasta Enter)
    ├── vision.py                # Clase OjoRecibos (lectura multimodal de recibos con qwen3.5:9b)
    └── agente.py                # Clase AgenteGastos (LangChain: ChatOllama, 15 @tool, create_agent e InMemorySaver)
```

## Cómo ejecutarlo

```powershell
# 1. Instalar dependencias con uv
uv sync

# 2. Copiar .env.example a .env y colocar tu contraseña local de MySQL 8.4

# 3. Correr pruebas automatizadas contra MySQL
uv run python -m pytest -v

# 4. Iniciar el asistente en consola
uv run main.py
```
