# Asistente Financiero Multimodal Local (LangChain + SQLite + Voz + Visión)

Asistente financiero personal 100% offline construido en Python con **Programación Orientada a Objetos (POO)**, **`uv`**, **SQLite relacional**, **LangChain v1**, **Ollama (`qwen3.5:9b`)** y **`faster-whisper`**.

## Arquitectura Modular

```text
asistente-gastos/
├── main.py                      # Chat en consola (texto, tecla 'v' para voz, y rutas de recibos)
└── asistente_gastos/
    ├── configuracion.py         # Clase Configuracion (modelo, ruta SQLite, categorías y prompt)
    ├── base_datos.py            # Clase GestorGastos (tabla 'gastos' con ALTER TABLE, LIKE, GROUP BY y DELETE)
    ├── ingresos.py              # Clase GestorIngresos (tabla 'ingresos' y balance entre 2 tablas)
    ├── tarjetas.py              # Clase GestorTarjetas (tabla 'tarjetas', fechas de pago, deuda pendiente y pagos)
    ├── suscripciones.py         # Clase GestorSuscripciones (tabla 'suscripciones' y total fijo mensual)
    ├── planificador.py          # Clase PlanificadorFinanciero (evaluador de liquidez real y simulador de cuotas)
    ├── audio.py                 # Clase OidoWhisper (faster-whisper en CPU con grabación libre hasta Enter)
    ├── vision.py                # Clase OjoRecibos (lectura multimodal de recibos con qwen3.5:9b)
    └── agente.py                # Clase AgenteGastos (LangChain: ChatOllama, 15 @tool, create_agent e InMemorySaver)
```

## Capacidades (15 herramientas `@tool`)

* **Gastos y Tarjetas Relacionales:** Registra gastos de contado o cargados a tarjeta (`LIKE`), calcula días restantes y deuda real por tarjeta, agrupa por categoría (`GROUP BY`) y salda tarjetas (`pagar_tarjeta`).
* **Ingresos y Balance:** Registra ingresos por fuente y calcula `Saldo = Ingresos - Gastos`.
* **Suscripciones y Planificación:** Controla gastos fijos mensuales, evalúa liquidez real (`¿Me puedo gastar X?`) y simula compras a cuotas.
* **Multimodal Offline:** Entrada de voz ilimitada hasta `Enter` (`faster-whisper` `medium` en CPU) y lectura de fotos de facturas (`qwen3.5:9b`).

## Cómo ejecutarlo

```powershell
uv sync
uv run main.py
```

*(Requiere [Ollama](https://ollama.com/) activo con `qwen3.5:9b`. Bases de datos `*.db`, notebooks e imágenes quedan excluidos por `.gitignore`).*
