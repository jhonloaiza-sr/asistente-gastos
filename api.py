# Importamos 'shutil' (nativo de Python) para copiar los bytes de la imagen subida al archivo temporal.
import shutil
# Importamos 'tempfile' (nativo de Python) para crear un archivo temporal seguro en Windows.
import tempfile
# Importamos 'Path' para revisar la extensión del archivo (.png, .jpg) y borrar el temporal al final.
from pathlib import Path
# Importamos 'CORSMiddleware' para permitir que apps móviles o navegadores externos consulten esta API.
from fastapi.middleware.cors import CORSMiddleware
# Importamos nuestro oído Whisper para transcribir notas de voz enviadas por HTTP.
from asistente_gastos.audio import OidoWhisper
# Agregamos 'File' y 'UploadFile' para recibir imágenes y archivos por HTTP.
from fastapi import FastAPI, File, HTTPException, UploadFile
#Importamos el objeto de la clase BaseModel de Pydantic
from pydantic import BaseModel
# Importamos la clase 'Configuracion' desde 'configuracion.py'.
from asistente_gastos.configuracion import Configuracion
# Importamos nuestra conexión central a MySQL 8.4.
from asistente_gastos.conexion_mysql import ConexionMySQL
# Importamos 'GestorGastos' desde 'base_datos.py'.
from asistente_gastos.base_datos import GestorGastos
# Importamos 'GestorIngresos' desde 'ingresos.py'.
from asistente_gastos.ingresos import GestorIngresos
# Importamos 'GestorTarjetas' desde 'tarjetas.py'.
from asistente_gastos.tarjetas import GestorTarjetas
# Importamos 'AgenteGastos' desde 'agente.py'.
from asistente_gastos.agente import AgenteGastos
#Importamos 'OidoWhisper' desde 'audio.py'
#from asistente_gastos.audio import OidoWhisper
# Importamos el lector visual de recibos desde 'vision.py'.
from asistente_gastos.vision import OjoRecibos
# Importamos el gestor de suscripciones desde 'suscripciones.py'.
from asistente_gastos.suscripciones import GestorSuscripciones
# Importamos el planificador financiero desde 'planificador.py'.
from asistente_gastos.planificador import PlanificadorFinanciero

#Creamos el servidor FastAPI
app = FastAPI()
# Configuramos CORS para aceptar peticiones desde apps web o Flutter en red local.
app.add_middleware(
    # Middleware oficial de FastAPI para permisos entre orígenes.
    CORSMiddleware,
    # Permitimos cualquier origen durante desarrollo local (luego en producción se restringe a tu dominio).
    allow_origins=["*"],
    # Permitimos todos los métodos HTTP (GET, POST, etc.).
    allow_methods=["*"],
    # Permitimos todas las cabeceras HTTP.
    allow_headers=["*"],
# Cerramos la configuración de CORS.
)
#Instanciamos la configuración para usarla en los endpoints
config = Configuracion()
#Instanciamos la conexión a la base de datos MySQL
db = ConexionMySQL()
#Instanciamos el gestor de gastos
gestor = GestorGastos(db)
#Instanciamos el gestor de ingresos
ingresos = GestorIngresos(db)
#Instanciamos el gestor de tarjetas
tarjetas = GestorTarjetas(db)
#Instanciamos el lector de recibos por visión usando el modelo local configurado.
ojo = OjoRecibos(modelo=config.modelo)
#Instanciamos el gestor de suscripciones
suscripciones = GestorSuscripciones(db)
#Instanciamos el planificador financiero
planificador = PlanificadorFinanciero(db)
#Instanciamos el oido Whisper una sola vez al arrancar para no recargarlo en cada pregunta
oido = OidoWhisper(tamano_modelo= "medium")
#Instanciamos el agente de gastos con todos los gestores
agente = AgenteGastos(config, gestor, ingresos, tarjetas, ojo, suscripciones, planificador)

#Creamos el molde de datos para la entrada de datos
class PeticionPregunta(BaseModel):
    #Atributo de la clase que representa la pregunta
    pregunta: str


@app.get("/estado")
#Creamos un endpoint para obtener el estado del servidor
def estado()-> dict[str,str]:
    #Retornamos un diccionario con el estado del servidor
    return{"estado": "ok", "mensaje": "API activa"}

@app.get("/tarjetas")
#Creamos un endpoint para obtener el estado de las tarjetas
def obtener_tarjetas()-> dict[str,str]:
    #Llamamos al método 'consultar_tarjetas' del gestor de tarjetas para obtener el estado de las tarjetas
    resultado: str = tarjetas.consultar_tarjetas()
    #Retornamos un diccionario con el estado de las tarjetas
    return{"tarjetas": resultado}

@app.post("/preguntar")
#Creamos un endpoint para recibir una pregunta y devolverla
def preguntar(datos: PeticionPregunta)-> dict[str,str]:
    #Validamos que la pregunta no esté vacía
    if not datos.pregunta.strip():
        #Si la pregunta está vacía, lanzamos una excepción HTTP 400
        raise HTTPException(status_code=400, detail="La pregunta no puede estar vacía")
    #Si la pregunta es válida, llamamos al método 'responder' del agente para obtener la respuesta
    respuesta : str = agente.responder(datos.pregunta)

    #Retornamos un diccionario con la pregunta recibida
    return {"respuesta": respuesta}

# Ruta POST para subir una imagen de recibo por internet, leerla con Visión y guardarla en MySQL.
@app.post("/recibo")
# 'archivo: UploadFile = File(...)' indica a FastAPI que recibirá un archivo binario real (no JSON).
def subir_recibo(archivo: UploadFile = File(...)) -> dict[str, str]:
    # Extraemos la extensión del nombre original del archivo en minúsculas (ej. '.png' o '.jpg').
    extension: str = Path(archivo.filename or "").suffix.lower()
    # Validamos que solo aceptemos formatos de imagen reales.
    if extension not in (".png", ".jpg", ".jpeg", ".webp"):
        # Si envían algo que no es imagen, devolvemos error HTTP 400.
        raise HTTPException(status_code=400, detail="Formato inválido. Sube una imagen (.png, .jpg, .jpeg o .webp).")

    # Creamos un archivo temporal en Windows ('delete=False' permite que se cierre y luego Ollama lo pueda leer).
    with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as temporal:
        # Leemos los bytes de la foto subida y los escribimos en el archivo temporal.
        temporal.write(archivo.file.read())
        # Guardamos la ruta exacta donde quedó esa copia temporal.
        ruta_temp: Path = Path(temporal.name)

    # El bloque try / finally garantiza borrar la imagen temporal aunque falle la IA.
    try:
        # Le pedimos al agente LangChain que lea el recibo temporal y registre el gasto en MySQL.
        respuesta: str = agente.responder(f"Lee el recibo {ruta_temp} y registra ese gasto en mi base de datos.")
        # Devolvemos la respuesta final de la IA en JSON.
        return {"respuesta": respuesta}
    # Pase lo que pase, limpiamos el archivo temporal al terminar.
    finally:
        # Borramos la copia temporal del disco.
        ruta_temp.unlink(missing_ok=True)

# Ruta POST para subir un archivo de audio (nota de voz), transcribirlo con Whisper y pasarlo al agente.
@app.post("/audio")
# Recibimos el archivo de audio mediante 'UploadFile'.
def subir_audio(archivo: UploadFile = File(...)) -> dict[str, str]:
    # Extraemos la extensión del audio subido en minúsculas.
    extension: str = Path(archivo.filename or "").suffix.lower()
    # Validamos que sea un formato de audio soportado por Whisper/PyAV.
    if extension not in (".wav", ".mp3", ".m4a", ".ogg", ".webm"):
        # Si envían otro formato, devolvemos error HTTP 400.
        raise HTTPException(status_code=400, detail="Formato inválido. Sube un audio (.wav, .mp3, .m4a, .ogg o .webm).")

    # Guardamos los bytes del audio en un archivo temporal en Windows.
    with tempfile.NamedTemporaryFile(delete=False, suffix=extension) as temporal:
        # Escribimos todo el contenido del audio recibido.
        temporal.write(archivo.file.read())
        # Guardamos la ruta exacta del archivo temporal.
        ruta_temp: Path = Path(temporal.name)

    # Protegemos con try / finally para borrar siempre el audio temporal al terminar.
    try:
        # Transcribimos el audio usando nuestro nuevo método de 'OidoWhisper'.
        texto_voz: str = oido.transcribir_archivo(ruta_temp)
        # Si el audio estaba en silencio o vacío, avisamos con error HTTP 400.
        if not texto_voz:
            # Detenemos sin gastar llamada al LLM.
            raise HTTPException(status_code=400, detail="No se detectó voz en el audio.")
        # Pasamos el texto transcrito al agente LangChain conectado a MySQL.
        respuesta: str = agente.responder(texto_voz)
        # Devolvemos tanto lo que escuchó Whisper como la respuesta final del agente.
        return {"transcripcion": texto_voz, "respuesta": respuesta}
    # Siempre borramos el archivo temporal al salir.
    finally:
        # Eliminamos el audio temporal del disco duro.
        ruta_temp.unlink(missing_ok=True)
    


