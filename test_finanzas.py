#Importamos Path de pathlib
from pathlib import Path
#Importamos GestorGastos
from asistente_gastos.base_datos import GestorGastos
#Importamos GestorIngresos
from asistente_gastos.ingresos import GestorIngresos
#Importamos GestorSuscripciones
from asistente_gastos.suscripciones import GestorSuscripciones
#Importamos PlanificadorFinanciero
from asistente_gastos.planificador import PlanificadorFinanciero

#Prueba 1
def test_balance_ingresos_y_gastos(tmp_path : Path)-> None:
    #Se crea una db temporal
    db = tmp_path / "prueba1.db"
    #Instaciamos gestor de ingresos 
    gi = GestorIngresos(db)
    #Instanciamos gestor de gastos
    gg = GestorGastos(db)
    #Registramos ingresos
    gi.registrar_ingreso("salario", 1000000)
    #Registramos gastos
    gg.registrar_gasto("comida", "almuerzo", 250000,)
    #Escribimos la afirmacion 
    assert "$750,000 COP" in gi.obtener_balance()

#Prueba 2
def test_evaluar_liquidez(tmp_path : Path)-> None:
    #Se crea una db temporal
    db = tmp_path / "prueba2.db"
    #Instaciamos gestor de ingresos 
    gi = GestorIngresos(db)
    #Instanciamos gestor de gastos
    gg = GestorGastos(db)
    #Instaciamos las suscripciones
    sg = GestorSuscripciones(db)
    #Instanciamos planificadorfinanciero
    plan = PlanificadorFinanciero(db)
    #Registramos ingresos
    gi.registrar_ingreso("salario", 1000000)
    #Registramos gastos
    gg.registrar_gasto("comida", "almuerzo", 200000,)
    #Registramos suscripcion
    sg.registrar_suscripcion("Spotify", 100000, 10)
    #Aplicamos condicion de validacion
    assert "SÍ puedes" in plan.evaluar_gasto(500000)
    #Aplicamos condicion de validacion
    assert "NO te alcanza" in plan.evaluar_gasto(800000)

