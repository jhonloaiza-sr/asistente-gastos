#Importamos SQLite
import sqlite3
#Importamos Path de pathlib
from pathlib import Path

#Creamos la clase PlanificadorFinanciero
class PlanificadorFinanciero:
    #Definimos el constructor
    def __init__(self, ruta_db : Path)-> None:
        #Guardamos la ruta
        self.ruta_db: Path = ruta_db
        #Invocamos el metodo privado
        
    #Metodo privado para consultar cada tabla
    def _sumar_seguro(self, conexion: sqlite3.Connection, sql : str)-> float:
        # Intentamos ejecutar la consulta y devolver el primer valor como float.
        try:
            # Devolvemos la suma obtenida en la posición 0.
            return float(conexion.execute(sql).fetchone()[0])
        # Si esa tabla todavía no existe en la DB, devolvemos 0.0 sin fallar.
        except sqlite3.OperationalError:
            # Retorno seguro en cero.
            return 0.0

    #Metodo evaluar_gasto
    def evaluar_gasto(self, monto_deseado: float)-> str:
        #Validamos el monto_deseado
        if monto_deseado <= 0:
            #Retornamos un aviso
            return "Error: el monto debe ser mayor a cero."
        #Se conecta a la base de datos
        with sqlite3.connect(self.ruta_db) as conexion:
            #Se llama 4 veces _sumar_seguro
            ingresos : float = self._sumar_seguro(conexion,"SELECT COALESCE(SUM(monto),0) FROM ingresos")
            gastos_pagados : float =self._sumar_seguro(conexion,"SELECT COALESCE(SUM(monto),0) FROM gastos WHERE pagado = 1")
            deuda_tarjetas : float = self._sumar_seguro(conexion,"SELECT COALESCE(SUM(monto),0) FROM gastos WHERE pagado = 0")
            suscripciones : float = self._sumar_seguro(conexion,"SELECT COALESCE(SUM(monto),0) FROM suscripciones")
            #Se calcula el dinero libre
            dinero_libre : float = ingresos - gastos_pagados - deuda_tarjetas- suscripciones
            #Se calcula el monto restante
            restante : float = dinero_libre - monto_deseado
            #Se verifica si tiene dinero pa gastar
            if restante >= 0:
                #Retornamos mensaje positivo
                return f"SÍ puedes gastarlo: tu dinero libre real es ${dinero_libre:,.0f} COP y te quedarían ${restante:,.0f} COP."
            else:
                #Retorna mensaje negativo
                return f"NO te alcanza sin descuadrarte: tu dinero libre real es ${dinero_libre:,.0f} COP (te faltarían ${abs(restante):,.0f} COP)."

    #Metodo simular_cuotas
    def simular_cuotas(self, monto: float, cuotas: int, tasa_mensual: float = 2.1)-> str:
        #Se valida que monto sea mayor a cero
        if monto <= 0:
            #Retornamos un aviso
            return "Error: el moto debe ser mayor a cero."
        #Se valida que cuotas sean mayor a 1
        if cuotas < 1:
            #Retornamos aviso
            return "Error: las cuotas deben ser mayor a 1"
        #Se calcula cuota sin interes
        cuota_sin_interes : float = monto / cuotas
        #Se calcula un estimado con tarjeta de credito
        total_con_interes : float = monto*(1 + (tasa_mensual / 100)* cuotas)
        #Se calcula cuota con interes 
        cuota_con_interes : float = total_con_interes / cuotas
        #Retornamos la cuota sin interes y la cuota estimada con tarjeta
        return f"Simulación a {cuotas} cuota(s): sin interés sería ${cuota_sin_interes:,.0f} COP/mes | Estimado con tarjeta ({tasa_mensual}% mensual): ~${cuota_con_interes:,.0f} COP/mes (total ~${total_con_interes:,.0f} COP)."
