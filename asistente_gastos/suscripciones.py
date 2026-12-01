#Importamos ConexionMySQL 
from asistente_gastos.conexion_mysql import ConexionMySQL

#Creamos la clase suscripciones
class GestorSuscripciones:
    #Definimos el constructor
    def __init__ (self, db : ConexionMySQL)-> None:
        #Guardamos la ruta_db
        self.db : ConexionMySQL = db
        #Llamamos el metodo de _crear_tabla()
        self._crear_tabla()

    #Creamos el metodo de _crear_tabla
    def _crear_tabla(self)-> None:
        #Se conecta a la base de datos
        self.db.ejecutar("CREATE TABLE IF NOT EXISTS suscripciones (id INT AUTO_INCREMENT PRIMARY KEY, nombre VARCHAR(100), monto DOUBLE, dia_cobro INT)")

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
        self.db.ejecutar("INSERT INTO suscripciones (nombre, monto, dia_cobro) VALUES (%s, %s, %s)", (nombre_limpio, monto, dia_cobro))
      
        #Retornamos mensaje de confirmacion
        return f"Suscripcion {nombre_limpio} resgistrada: ${monto:,.0f} COP el día {dia_cobro} de cada mes."

    #Metodo de listar_suscripciones
    def listar_suscripciones(self)-> str:
        #Se conecta a la base de datos
        filas = self.db.consultar_todos("SELECT id, nombre, monto, dia_cobro FROM suscripciones ORDER BY dia_cobro")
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
        fila = self.db.consultar_uno("SELECT COALESCE(SUM(monto),0) FROM suscripciones")
        #Retornamos el número
        return float(fila[0]) if fila else 0.0



