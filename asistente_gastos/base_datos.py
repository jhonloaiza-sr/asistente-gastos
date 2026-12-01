#Importamos la libreria pymysql
import pymysql

#Importamos la libreria datetime
from datetime import datetime

#Importamos ConexionMySQL
from asistente_gastos.conexion_mysql import ConexionMySQL

#Creamos la clase GestorGastos
class GestorGastos:
    #Definimos el constructor
    def __init__(self, db: ConexionMySQL)-> None:
        #Definimos la ruta de la base de datos
        self.db: ConexionMySQL = db
        #Definimos el metodo para crear la tabla de la base de datos
        self._crear_tabla()

    # Método privado que crea la tabla 'gastos' y agrega las columnas nuevas si la tabla ya existía antes.
    def _crear_tabla(self) -> None:
        # Abrimos conexión segura con SQLite.
        self.db.ejecutar("CREATE TABLE IF NOT EXISTS gastos (id INT AUTO_INCREMENT PRIMARY KEY, fecha VARCHAR(30), categoria VARCHAR(50), descripcion VARCHAR(150), monto DOUBLE, tarjeta_id INT, pagado INT DEFAULT 1)")

# Método público para insertar un gasto; si 'tarjeta' trae texto, lo asocia a esa tarjeta como deuda pendiente.
    def registrar_gasto(self, categoria: str, descripcion: str, monto: float, tarjeta: str = "") -> str:
        # Validamos que el monto sea un número positivo antes de guardar nada.
        if monto <= 0:
            # Retornamos aviso de error si intentan guardar cero o un valor negativo.
            return "Error: el monto debe ser mayor a cero."

        # Limpiamos espacios sobrantes de la categoría, descripción y tarjeta.
        categoria_limpia: str = categoria.strip()
        # Limpiamos espacios de la descripción.
        descripcion_limpia: str = descripcion.strip()
        # Limpiamos espacios del nombre de la tarjeta (quedará "" si no mencionó tarjeta).
        tarjeta_limpia: str = tarjeta.strip()
        # Obtenemos la fecha y hora actual como texto.
        fecha_actual: str = datetime.now().strftime("%Y-%m-%d %H:%M")

        # Aqui se define la llave foranea de la tabla tarjetas, si el gasto fue con tarjeta de credito se le asigna el id de la tarjeta, si no fue con tarjeta se le asigna None.
        tarjeta_id: int | None = None
        # 1 significa que fue pagado de contado; si usa tarjeta de crédito lo cambiaremos a 0 .
        pagado: int = 1
        # Guardará el nombre completo de la tarjeta encontrada en la base de datos.
        nombre_tarjeta: str = ""

        # Abrimos conexión segura con SQLite.
        
        if tarjeta_limpia:
            # Protegemos la consulta por si la tabla 'tarjetas' todavía no ha sido creada.
            try:
                # Buscamos con LIKE '%texto%' ignorando mayúsculas para hallar 'Visa Bancolombia' aunque diga solo 'Bancolombia'.
                fila = self.db.consultar_uno("SELECT id, nombre FROM tarjetas WHERE LOWER(nombre) LIKE LOWER(%s) LIMIT 1", (f"%{tarjeta_limpia}%",))
            # Si la tabla 'tarjetas' no existe aún, dejamos 'fila' en None sin romper el programa.
            except pymysql.ProgrammingError:
                # Indicamos que no se encontró ninguna tarjeta.
                fila = None

            # Si no encontramos esa tarjeta, detenemos la función y avisamos al usuario/agente.
            if not fila:
                # Retornamos el mensaje claro sin guardar el gasto huérfano.
                return f"Error: no encontré ninguna tarjeta llamada '{tarjeta_limpia}'. Regístrala primero."

            # Si sí la encontramos, sacamos el 'id' y el 'nombre' real de la tupla y marcamos pagado = 0 (pendiente).
            tarjeta_id, nombre_tarjeta = fila
            # Al ser compra con tarjeta de crédito, queda pendiente de pago al banco (0).
            pagado = 0

        # Insertamos las 6 columnas en la tabla 'gastos' (tarjeta_id quedará NULL en SQLite si fue None).
        self.db.ejecutar("INSERT INTO gastos (fecha, categoria, descripcion, monto, tarjeta_id, pagado) VALUES (%s, %s, %s, %s, %s, %s)", (fecha_actual, categoria_limpia, descripcion_limpia, monto, tarjeta_id, pagado))

        # Si se asoció a una tarjeta, devolvemos el mensaje aclarando qué tarjeta y que queda saldo pendiente.
        if tarjeta_id is not None:
            # Confirmación específica para compra a crédito.
            return f"Gasto registrado: {descripcion_limpia} por ${monto:,.0f} COP ({categoria_limpia}) cargado a '{nombre_tarjeta}' [Saldo pendiente]."

        # Si no usó tarjeta de crédito, devolvemos la confirmación normal de contado.
        return f"Registro exitoso: {descripcion_limpia} por ${monto:,.0f} COP en categoría {categoria_limpia}."

        
    #Metodo para obtener el total de las categorias
    def obtener_total(self, categoria: str = "")-> str:
        #Se limpian espacios del texto recibido
        categoria_limpia : str = categoria.strip()
        #Se conecta a la base de datos
        # Si no pidieron categoría puntual, sumamos toda la tabla.
        if not categoria_limpia:
            #Devuelva una tupla de 1 elemento
            fila = self.db.consultar_uno("SELECT COALESCE(SUM(monto), 0) FROM gastos")
            #Se saca el número de la posición 0 de la tupla
            suma_total : float = float(fila[0]) if fila else 0.0
            return f"Total gastado: ${suma_total:,.0f} COP"
        # Si sí pidieron categoría, filtramos con LOWER(...) = LOWER(%s) pasando la tupla con coma.
        fila = self.db.consultar_uno("SELECT COALESCE(SUM(monto), 0) FROM gastos WHERE LOWER(categoria) = LOWER(%s)", (categoria_limpia,))
        # Extraemos el total de esa categoría.
        suma_cat: float = float(fila[0]) if fila else 0.0
        # Devolvemos el total filtrado por categoría.
        return f"Total en '{categoria_limpia}': ${suma_cat:,.0f} COP"


    #Metodo de listar ultimo
    def listar_ultimos(self, limite: int = 10)-> str:
        #Se asegura que el limite minimo sea al menos 1
        limite_seguro : int = max(1,limite)
        #Se establece la conexion con la base de datos
        filas = self.db.consultar_todos("SELECT id, fecha, categoria, descripcion, monto FROM gastos ORDER BY id DESC LIMIT %s", (limite_seguro,))
        #Si la lista esta vacia, se devulve un mensaje
        if not filas:
            return "No hay gastos registrados."
        #Se crea una lista vacia 
        lineas : list[str] = []
        #Se recorre cada tupla de la lista
        for f in filas: 
            lineas.append(f"#{f[0]} | {f[1]} | {f[2]} | {f[3]} | ${f[4]:,.0f}")
        return "\n".join(lineas)

    #Metodo de resumen por categoria
    def resumen_por_categoria(self) -> str:
        #Se abre la conexion con la base de datos
        filas =  self.db.consultar_todos("SELECT categoria, COUNT(*), SUM(monto) AS total FROM gastos GROUP BY categoria ORDER BY total DESC")
        #Si las filas estan vacias retorna un mensaje
        if not filas:
            return "No hay gastos registrados todavia"
        lineas: list[str] = []
        #Se recorre dato por dato
        for cat, cant, total in filas:
            lineas.append(f"{cat} : {cant} gastos ${total:,.0f} COP")
        return "\n".join(lineas)

    #Metodo para eliminar_gasto
    def eliminar_gasto(self, id_gasto: int) -> str:
        #Se abre la conexion con la base de datos
        afectadas : int = self.db.ejecutar("DELETE FROM gastos WHERE id = %s", (id_gasto,))
        #Se verifica si encontro gasto con el Id
        if afectadas == 0:
            #Devuelve un mensaje
            return f"No se encontro ningun gasto con ID: {id_gasto}"
        else:
            return f"Gasto {id_gasto} eliminado correctamente"



        
