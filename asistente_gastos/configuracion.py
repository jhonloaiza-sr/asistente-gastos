#importamos Path de pathlib
from pathlib import Path


#Definimos la clase Configuracion
class Configuracion:
    #Se constuye el constructor
    def __init__(self)-> None:
        #Se guarda el modelo de Ollama a utilizar
        self.modelo : str = "qwen3.5:9b"
        #Se establece laruta donde va a estar SQLite
        self.ruta_db : Path = Path("gastos.db")
        #Se crea una lista de las categorias de gastos disponibles
        self.categorias_validas : list[str] = ["Comida", "Transporte", "Servicios", "Tarjetas", "Ocio", "Otros"]
        #Se define el system prompt
        self.instrucciones : str = (
            # Regla principal: rol financiero en español y uso obligatorio de herramientas para datos reales.
            "Eres un asistente financiero personal en español (Colombia). "
            # Indicamos que nunca invente montos ni cálculos sin consultar la base de datos.
            "Usa siempre tus herramientas para registrar y consultar datos reales en pesos colombianos (COP) sin inventar cifras."
        # Cerramos el texto de instrucciones.
        )


    #Funcion de validacion y mostrar resumen
    def mostrar_resumen(self)-> str:
        #Retornamos el modelo, la ruta de la db y las categorias validas
        return f"Modelo: {self.modelo} | Base de datos: MySQL 8.4 | Categorías: {', '.join(self.categorias_validas)}"


