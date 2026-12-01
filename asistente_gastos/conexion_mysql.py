# Importamos 'os' para leer las credenciales secretas cargadas desde el archivo '.env'.
import os

# Importamos 'Any' de 'typing' para anotar tuplas de parámetros y filas de resultados variados.
from typing import Any

# Importamos 'load_dotenv' para cargar automáticamente las variables del archivo '.env'.
from dotenv import load_dotenv

# Importamos 'pymysql' para conectarnos al servidor local MySQL 8.4.
import pymysql


# Definimos la clase 'ConexionMySQL', que centraliza toda conexión, commit y cierre seguro de MySQL.
class ConexionMySQL:
    # El constructor lee '.env' y opcionalmente permite cambiar el nombre de la DB (útil para pytest).
    def __init__(self, nombre_db: str | None = None) -> None:
        # Cargamos las variables del archivo '.env' sin guardar contraseñas en el código.
        load_dotenv(override=True)
        # Guardamos la dirección del servidor MySQL ('localhost').
        self.host: str = os.getenv("MYSQL_HOST", "localhost")
        # Convertimos el puerto a entero (3306 por defecto).
        self.port: int = int(os.getenv("MYSQL_PORT", "3306"))
        # Usuario de MySQL ('root' en desarrollo local).
        self.user: str = os.getenv("MYSQL_USER", "root")
        # Contraseña leída desde '.env'.
        self.password: str = os.getenv("MYSQL_PASSWORD", "")
        # Si nos pasan 'nombre_db' (ej. en pruebas), usamos ese; si no, el del '.env'.
        self.database: str = nombre_db or os.getenv("MYSQL_DB", "asistente_gastos_db")
        # Creamos la base de datos automáticamente si todavía no existe en el servidor.
        self._asegurar_base_datos()

    # Método privado que garantiza que exista la base de datos en MySQL antes de crear tablas.
    def _asegurar_base_datos(self) -> None:
        # Abrimos una conexión al servidor sin elegir base de datos todavía.
        conexion = pymysql.connect(host=self.host, port=self.port, user=self.user, password=self.password)
        # El bloque try / finally garantiza cerrar la conexión aunque ocurra un error.
        try:
            # Abrimos un cursor para ejecutar la orden en MySQL.
            with conexion.cursor() as cursor:
                # Creamos la base de datos usando utf8mb4 para soportar tildes, eñes y emojis sin errores.
                cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{self.database}` CHARACTER SET utf8mb4")
            # Confirmamos la operación en el servidor.
            conexion.commit()
        # Cerramos siempre la conexión al salir del bloque.
        finally:
            # Liberamos la conexión.
            conexion.close()

    # Método privado que abre y devuelve una conexión nueva apuntando directo a 'self.database'.
    def _conectar(self) -> pymysql.Connection:
        # Retornamos una conexión activa lista para ejecutar consultas.
        return pymysql.connect(host=self.host, port=self.port, user=self.user, password=self.password, database=self.database, charset="utf8mb4")

    # Método público para órdenes que modifican datos (CREATE, INSERT, UPDATE, DELETE); devuelve filas afectadas.
    def ejecutar(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        # Abrimos conexión limpia a nuestra base de datos.
        conexion = self._conectar()
        # Protegemos con try / finally para cerrar siempre la conexión.
        try:
            # Abrimos un cursor con 'with' para que el cursor se cierre solo al salir.
            with conexion.cursor() as cursor:
                # Ejecutamos la consulta pasando los parámetros seguros (%s).
                cursor.execute(sql, params)
                # Guardamos cuántas filas fueron afectadas (equivale a rowcount).
                afectadas: int = cursor.rowcount
            # Guardamos los cambios en MySQL de forma definitiva.
            conexion.commit()
            # Devolvemos la cantidad de filas afectadas.
            return afectadas
        # Pase lo que pase, cerramos la conexión al terminar.
        finally:
            # Cerramos la conexión en el servidor.
            conexion.close()

    # Método público para consultas SELECT que devuelven UNA sola fila (o None si no hay resultados).
    def consultar_uno(self, sql: str, params: tuple[Any, ...] = ()) -> tuple[Any, ...] | None:
        # Abrimos conexión limpia a nuestra base de datos.
        conexion = self._conectar()
        # Protegemos el cierre con try / finally.
        try:
            # Abrimos un cursor temporal.
            with conexion.cursor() as cursor:
                # Ejecutamos la consulta SELECT segura.
                cursor.execute(sql, params)
                # Devolvemos una única tupla (o None si no encontró nada).
                return cursor.fetchone()
        # Cerramos la conexión siempre.
        finally:
            # Liberamos el recurso.
            conexion.close()

    # Método público para consultas SELECT que devuelven TODAS las filas en una lista de tuplas.
    def consultar_todos(self, sql: str, params: tuple[Any, ...] = ()) -> list[tuple[Any, ...]]:
        # Abrimos conexión limpia a nuestra base de datos.
        conexion = self._conectar()
        # Protegemos el cierre con try / finally.
        try:
            # Abrimos un cursor temporal.
            with conexion.cursor() as cursor:
                # Ejecutamos la consulta SELECT segura.
                cursor.execute(sql, params)
                # Convertimos a lista de Python y devolvemos todas las filas encontradas.
                return list(cursor.fetchall())
        # Cerramos la conexión siempre.
        finally:
            # Liberamos el recurso.
            conexion.close()