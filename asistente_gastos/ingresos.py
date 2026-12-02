#Importamos datetime
from datetime import datetime
#Importamos pymysql para capturar errores
import pymysql
#Importamos conexion_mysql
from asistente_gastos.conexion_mysql import ConexionMySQL

#Creamos la clase GestorIngresos
class GestorIngresos:
    #Creamos el constructor
    def __init__(self, db : ConexionMySQL) -> None:
        #Definimos la ruta de la base de datos
        self.db : ConexionMySQL = db
        #Definimos el metodo de crear la tabla de la base de datos
        self._crear_tabla()

    #Creamos el metodo para crear la tabla de la DB
    def _crear_tabla(self)-> None:
        #Se inicia la conexion con la DB
        self.db.ejecutar("CREATE TABLE IF NOT EXISTS ingresos (id INT AUTO_INCREMENT PRIMARY KEY, fecha VARCHAR(30), fuente VARCHAR(100), monto DOUBLE)")

    #Se define el metodo de registrar los ingresos
    def registrar_ingreso(self, fuente: str, monto: float)-> str:
        #Validación de monto
        if monto <= 0 :
            #Error si es 0 menos
            return "El monto ingresado debe ser mayor a 0."
        #Se limpia los datos de fuente
        fuente_limpia : str = fuente.strip()
        #Se organiza la fecha
        fecha_limpia : str = datetime.now().strftime("%Y-%m-%d %H:%M")
        #Se abre la conexion con la DB
        self.db.ejecutar("INSERT INTO ingresos (fecha, fuente, monto) VALUES (%s,%s,%s)", (fecha_limpia, fuente_limpia, monto))
        #Retorna mensaje de exito
        return f"Se registro exitosamente la fecha {fecha_limpia}, la fuente {fuente_limpia} y el monto ${monto:,.0f} COP"

    #Se define el metodo para consultar 2 tablas en el mismo archivo.db
    def obtener_balance(self)-> str:
        #Se abre la conexion con la DB
        fila_ing = self.db.consultar_uno("SELECT COALESCE(SUM(monto), 0) FROM ingresos")
        total_ingresos : float = float(fila_ing[0]) if fila_ing else 0.0
        #Se extrae los gastos totales de la base de datos tabla gastos
        try:

            fila_gastos = self.db.consultar_uno("SELECT COALESCE(SUM(monto),0) FROM gastos")
            total_gastos : float = float(fila_gastos[0]) if fila_gastos else 0.0
        #Atrapa errores
        except pymysql.ProgrammingError:
            total_gastos = 0.0
        #Se calcula el saldo a favor
        saldo : float = total_ingresos - total_gastos
        #Retorna Ingresos, Gastos y Saldo
        return f"Los ingresos totales son ${total_ingresos:,.0f} COP, los gastos totales son ${total_gastos:,.0f} COP, quedando de esta forma un saldo a favor de ${saldo:,.0f} COP"

    #Metodo para listas los ingresos registrados
    def listar_ingresos(self, limite: int = 10)-> str:
        #Se abre la conexion con la DB
        filas = self.db.consultar_todos("SELECT id, fecha, fuente, monto FROM ingresos ORDER BY id DESC LIMIT %s", (max(1,limite),))
        #Se verifica si hay filas
        if not filas:
            return "No hay ingresos registrados."
        #Se crea una lista para almacenar los datos
        lineas : list[str] = []
        #Se recorre las filas
        for id_i, fecha, fuente, monto in filas:
            #Se agrega a la lista
            lineas.append(f"#: {id_i} | {fecha} | {fuente} | ${monto:,.0f} COP")
        #Se retorna la lista de ingresos
        return "\n".join(lineas)

    #Metodo para eliminar un ingreso por su ID
    def eliminar_ingreso(self, id_ingreso: int)-> str:
        #Se abre la conexion con la DB
        afectadas = self.db.ejecutar("DELETE FROM ingresos WHERE id = %s", (id_ingreso,))
        #Se verifica si se elimino algun registro
        if afectadas == 0:
            return f"No se encontró ningún ingreso con ID {id_ingreso}."
        #Retorna mensaje de exito
        return f"Se elimino el ingreso con ID {id_ingreso}."

    #Metodo para modificar un ingreso por su ID
    def modificar_ingreso(self, id_ingreso: int, fuente: str, monto: float)-> str:
        #Validación de monto
        if monto <= 0 :
            return "El monto ingresado debe ser mayor a 0."
        #Se limpia los datos de fuente
        fuente_limpia : str = fuente.strip()
        #Se abre la conexion con la DB
        afectadas = self.db.ejecutar("UPDATE ingresos SET fuente = %s, monto = %s WHERE id = %s", (fuente_limpia, monto, id_ingreso))
        #Se verifica si se modifico algun registro
        if afectadas == 0:
            return f"No se encontró ningún ingreso con ID {id_ingreso}."
        #Retorna mensaje de exito
        return f"Se modifico el ingreso con ID {id_ingreso} a fuente: {fuente_limpia} y monto: ${monto:,.0f} COP."

        