#Importamos SQLite
import sqlite3
#Importamos Path de pathlib
from pathlib import Path

#Creamos la clase suscripciones
class GestorSuscripciones:
    #Definimos el constructor
    def __init__ (self, ruta_db : Path)-> None:
        #Guardamos la ruta_db
        self.ruta_db : Path = ruta_db
        #Llamamos el metodo de _crear_tabla()
        self._crear_tabla()

    #Creamos el metodo de _crear_tabla
    def _crear_tabla(self)-> None:
        #Se conecta a la base de datos
        with sqlite3.connect(self.ruta_db) as conexion:
            #Se crea la tabla de suscripciones
            conexion.execute("CREATE TABLE IF NOT EXISTS suscripciones (id INTEGER PRIMARY KEY AUTOINCREMENT, nombre TEXT, monto REAL, dia_cobro INTEGER)")

    #Metodo de registrar suscripciones
    def registrar_suscripcion(self, nombre: str, monto : float, dia_cobro : int)-> str:
        #Validamos que el monto sea superior a 0
        if monto <= 0:
            #Retornamos un aviso
            return "Error: el monto debe ser mayor a 0."
        #Validamos que el día de cobro este entre 1 y 31
        if not (1 <= dia_cobro <= 31):
            #Retornamos un aviso
            return "Error: el día de cobro debe estar entre 1 y 31."
        #Se limpia nombre
        nombre_limpio : str = nombre.strip()
        #Se conecta a la base de datos
        with sqlite3.connect(self.ruta_db) as conexion:
            #Insertamos las suscripciones
            conexion.execute("INSERT INTO suscripciones (nombre, monto, dia_cobro) VALUES (?, ?, ?)",(nombre_limpio, monto, dia_cobro))
            #Retornamos mensaje de confirmacion
            return f"Suscripcion {nombre_limpio} resgistrada: ${monto} COP el día {dia_cobro} de cada mes."

    #Metodo de listar_suscripciones
    def listar_suscripciones(self)-> str:
        #Se conecta a la base de datos
        with sqlite3.connect(self.ruta_db) as conexion:
            #Consultamos los datos
            filas = conexion.execute("SELECT id, nombre, monto, dia_cobro FROM suscripciones ORDER BY dia_cobro").fetchall()
            #Se verifica que filas este llena
            if not filas:
                return "No tiene suscripciones registradas."
            #Se crea una lista vacia para almacenar los datos extraidos de la base de datos
            lineas : list[str] = []
            #Se crea el total de todas las suscripciones
            total : float = 0.0
            for id_s, nombre, monto, dia in filas:
                #Se agrupa la informacion en la lista
                lineas.append(f"#{id_s} | {nombre} | Día {dia} | ${monto:,.0f} COP")
                #Se suma el monto
                total += monto
            #Se retorna cada linea y el total 
            return "\n".join(lineas)+ f"\n Total mensual comprometido: ${total:,.0f} COP"

    #Metodo total_mensual
    def total_mensual(self)-> float:
        #Se conecta la base de datos
        with sqlite3.connect(self.ruta_db) as conexion:
            #Se realiza la consulta
            total: float = conexion.execute("SELECT COALESCE(SUM(monto),0) FROM suscripciones").fetchone()[0]
        #Retornamos el número
        return total



