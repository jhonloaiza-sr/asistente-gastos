# Importamos 'ConexionMySQL' para ejecutar las pruebas automáticas contra bases temporales en MySQL.
from asistente_gastos.conexion_mysql import ConexionMySQL

# Importamos las clases financieras ya migradas a MySQL.
from asistente_gastos.base_datos import GestorGastos

# Importamos el gestor de ingresos.
from asistente_gastos.ingresos import GestorIngresos

# Importamos el gestor de suscripciones.
from asistente_gastos.suscripciones import GestorSuscripciones

# Importamos el planificador financiero.
from asistente_gastos.planificador import PlanificadorFinanciero


# Prueba 1: Verifica que ingresos menos gastos calcule el balance exacto en MySQL.
def test_balance_ingresos_y_gastos() -> None:
    # Creamos una base temporal exclusiva para esta prueba en MySQL.
    db = ConexionMySQL(nombre_db="test_pytest_1_db")
    # El bloque try / finally garantiza borrar la base temporal aunque falle el assert.
    try:
        # Instanciamos ingresos y gastos apuntando a la base temporal en MySQL.
        gi = GestorIngresos(db)
        # Instanciamos gastos.
        gg = GestorGastos(db)
        # Registramos 1,000,000 de ingreso y 250,000 de gasto.
        gi.registrar_ingreso("Salario", 1000000)
        # Registramos gasto de contado.
        gg.registrar_gasto("Comida", "Almuerzo", 250000)
        # Afirmamos que el balance muestre exactamente '$750,000 COP'.
        assert "$750,000 COP" in gi.obtener_balance()
    # Limpiamos siempre la base temporal al terminar la prueba.
    finally:
        # Eliminamos la base temporal de MySQL.
        db.ejecutar("DROP DATABASE IF EXISTS test_pytest_1_db")


# Prueba 2: Verifica liquidez real descontando gastos y suscripciones en MySQL.
def test_evaluar_liquidez() -> None:
    # Creamos una segunda base temporal aislada en MySQL.
    db = ConexionMySQL(nombre_db="test_pytest_2_db")
    # Protegemos la limpieza con try / finally.
    try:
        # Instanciamos los 4 gestores apuntando a la base temporal.
        gi = GestorIngresos(db)
        # Instanciamos gastos.
        gg = GestorGastos(db)
        # Instanciamos suscripciones.
        gs = GestorSuscripciones(db)
        # Instanciamos planificador.
        plan = PlanificadorFinanciero(db)
        # Escenario: 1,000,000 - 200,000 - 100,000 = 700,000 libres reales.
        gi.registrar_ingreso("Salario", 1000000)
        # Registramos gasto.
        gg.registrar_gasto("Comida", "Almuerzo", 200000)
        # Registramos suscripción.
        gs.registrar_suscripcion("Spotify", 100000, 10)
        # Afirmamos ambos resultados de liquidez.
        assert "SÍ puedes" in plan.evaluar_gasto(500000)
        # Verificamos el escenario negativo.
        assert "NO te alcanza" in plan.evaluar_gasto(800000)
    # Limpiamos siempre la base temporal al terminar.
    finally:
        # Eliminamos la segunda base temporal de MySQL.
        db.ejecutar("DROP DATABASE IF EXISTS test_pytest_2_db")