#Se importa Any
from typing import Any
#Se importa langchain agents
from langchain.agents import create_agent
#Se importa langchain tools
from langchain.tools import tool
#Se importa langchain Ollama
from langchain_ollama import ChatOllama
#Se importa langgraph con memoria persistente
from langgraph.checkpoint.memory import InMemorySaver
#Se importa el objeto Configuracion
from asistente_gastos.configuracion import Configuracion
#Se importa el objeto de GestorGastos
from asistente_gastos.base_datos import GestorGastos
#Se importa GestorIngresos
from asistente_gastos.ingresos import GestorIngresos
#Se importa GestorTarjetas
from asistente_gastos.tarjetas import GestorTarjetas
#Se importa OjoRecibos
from asistente_gastos.vision import OjoRecibos
#Se importa GestorSuscripciones
from asistente_gastos.suscripciones import GestorSuscripciones
#Se importa PlanificadorFinanciero
from asistente_gastos.planificador import PlanificadorFinanciero

#Se crea la clase AgenteGastos
class AgenteGastos:
    #Se crea el constructor
    def __init__(self, config: Configuracion, gestor: GestorGastos, ingresos : GestorIngresos, tarjetas: GestorTarjetas, ojo: OjoRecibos, suscripciones : GestorSuscripciones, planificador : PlanificadorFinanciero)-> None:
        #Se guarda config
        self.config = config
        #Se guarda gestor
        self.gestor = gestor
        #Se guarda ingresos
        self.ingresos = ingresos
        #Se guarda tarjetas
        self.tarjetas = tarjetas
        #Se guarda ojo
        self.ojo = ojo
        #Se guarda suscripcion
        self.suscripciones = suscripciones
        #Se guarda planificador
        self.planificador = planificador
        #Se crea el modelo
        modelo = ChatOllama(model = self.config.modelo, reasoning = False, temperature = 0)
        #Se llama a un metodo interno _crear_herramientas()
        herramientas = self._crear_herramientas()
        #Se crea el agente
        self.agente = create_agent(model = modelo, tools = herramientas, system_prompt = self.config.instrucciones, checkpointer = InMemorySaver())

    # Método privado que fabrica las 3 herramientas '@tool' conectadas a 'self.gestor'.
    def _crear_herramientas(self) -> list[Any]:
        # Calculamos las categorías como texto para darle la pista exacta al modelo en el docstring.
        categorias_texto: str = ", ".join(self.config.categorias_validas)

        # Decorador '@tool': convierte esta función en una herramienta legible por LangChain.
        @tool
        # Agregamos 'tarjeta: str = ""' opcional al final para asociar compras a crédito cuando aplique.
        def registrar_gasto(categoria: str, descripcion: str, monto: float, tarjeta: str = "") -> str:
            """Registra un gasto en SQLite. Categorías: Comida, Transporte, Servicios, Tarjetas, Ocio, Otros. Si pagó con tarjeta de crédito (ej. 'Bancolombia'), pon su nombre en 'tarjeta'; si fue efectivo/débito, déjalo vacío."""
            # Pasamos los 4 argumentos (incluida 'tarjeta') hacia 'self.gestor.registrar_gasto'.
            return self.gestor.registrar_gasto(categoria, descripcion, monto, tarjeta)

        # Decorador '@tool' para la herramienta 2.
        @tool
        # Definimos la herramienta 2 con parámetro opcional 'categoria'.
        def obtener_total(categoria: str = "") -> str:
            """Consulta el total gastado en pesos. Si pasas una categoría (ej. 'Comida'), filtra solo esa; si la dejas vacía, suma todo."""
            # Delegamos la consulta SQL a 'self.gestor'.
            return self.gestor.obtener_total(categoria)

        #Se crea el tool de la funcion obtener_total
        @tool
        #Se define la funcion listar_ultimos
        def listar_ultimos(limite: int = 10)-> str:
            #Docstring
            """
            Muestra la lista de los últimos gastos registrados en la base de datos SQLite.
            """
            #Retorna
            return self.gestor.listar_ultimos(limite)

        #Se crea el metodo de resumen por categoria
        @tool
        #Se define la funcion resumen_por_categoria
        def resumen_por_categoria()-> str:
            #Docstring
            """
            Muestra el resumen de categoria, cantidad total por categoria, y monto total por categoria.
            """
            #Retorna
            return self.gestor.resumen_por_categoria()

        #Se define la tool
        @tool
        #Se define la tool de eliminar_gasto
        def eliminar_gasto(id_gasto : int)-> str:
            #Docstring
            """
            Elimina el dato especificando el id de interes.
            """
            #Retorna
            return self.gestor.eliminar_gasto(id_gasto)

        #Se define la tool 
        @tool
        #Se define la funcion resgistrar_ingresos
        def registrar_ingreso(fuente : str, monto : float)-> str:
            #Docstring
            """
            Registras la cantidad de ingresos en pesos colombias proveniente de sus fuentes ejemplo salario.
            """
            #retorna
            return self.ingresos.registrar_ingreso(fuente, monto)

        #Se define la tool
        @tool
        #Se define la funcion de obtener_balance
        def obtener_balance()-> str:
            #Docstring
            """
            Extrae los ingresos totales y los gastos totales, y retorna el saldo a favor que tiene el usuario.
            """
            #Retorna
            return self.ingresos.obtener_balance()

        #Se define la tool 
        @tool
        #Se define la funcion de registrar_tarjeta
        def registrar_tarjeta(nombre : str, dia_corte : int, dia_pago : int)-> str:
            #Docstring
            """
            Registras en la base de datos las tarjetas ya se de credito o debito donde debes llenar el nombre ejemplo Bancolombia, dia de corte y dia de pago.
            """
            #Retorno
            return self.tarjetas.registrar_tarjeta(nombre, dia_corte, dia_pago)

        #Se define la tool
        @tool
        #Se define la funcion de consultar tarjetas
        def consultar_tarjetas()-> str: 
            #Docstring
            """
            Extraes la informacion correspondiente de la tarjeta de interes, nombre, fecha de corte y fecha de pago.
            """
            #Retorno
            return self.tarjetas.consultar_tarjetas()

        
        # Decorador '@tool' para la herramienta 10: marcar como pagados los gastos de una tarjeta.
        @tool
        # Recibimos el nombre de la tarjeta cuyo saldo pendiente se va a saldar.
        def pagar_tarjeta(nombre_tarjeta: str) -> str:
            """Marca como pagados los gastos pendientes de una tarjeta de crédito usando su nombre (ej. 'Bancolombia')."""
            # Delegamos la actualización UPDATE al gestor de tarjetas.
            return self.tarjetas.pagar_tarjeta(nombre_tarjeta)

        #Decorador '@tool' para la herramienta 11: extraer informacion de recibos o facturas.
        @tool
        # Recibimos la ruta de la imagen
        def leer_recibo(ruta_imagen :str)-> str:
            """Toma una imagen o un pantallazo de un recibo desde la ruta local y extrae comercio, categoria y total.
            """
            #Retorno
            return self.ojo.leer_recibo(ruta_imagen)

        #Decorador '@tool' para la herramienta 12: extraer informacion de recibos o facturas.
        @tool
        # Registramos la suscripcion
        def registrar_suscripcion(nombre : str, monto : float, dia_cobro : int)-> str:
            """Registra en la base de datos el nombre de la suscripcion como Spotify, Plan de Internet, monto o valor, y el día de cobro.
            """
            #Retorno
            return self.suscripciones.registrar_suscripcion(nombre, monto, dia_cobro)

        #Decorador '@tool' para la herramienta 13: extraer informacion de recibos o facturas.
        @tool
        # Listamos las suscripciones
        def listar_suscripciones()-> str:
            """Extrae las suscripciones de la base de datos de suscripciones.
            """   
            #Retorno 
            return self.suscripciones.listar_suscripciones()

        #Decorador '@tool' para la herramienta 14: extraer informacion de recibos o facturas.
        @tool
        # Evaluar gastos
        def evaluar_gasto(monto_deseado: float)-> str:
            """Evaluar si se puede gastar un monto deseado, tomando en consideracion los ingresos totales, gastos de contado y gastos con tarjetas.
            """       
            #Retorno
            return self.planificador.evaluar_gasto(monto_deseado)    

        #Decorador '@tool' para la herramienta 15: extraer informacion de recibos o facturas.
        @tool
        #Simulador de tasa de interes
        def simular_cuotas(monto: float, cuotas: int, tasa_mensual: float = 2.1)-> str:
            """
            Simula el valor aproximado de cada cuota mensual y el total a pagar según el monto, número de cuotas y tasa mensual opcional.
            """
            #Retorno
            return self.planificador.simular_cuotas(monto, cuotas, tasa_mensual)
        

        # Devolvemos la lista completa con las 15 herramientas disponibles para LangChain.
        return [registrar_gasto, obtener_total, listar_ultimos, resumen_por_categoria, eliminar_gasto, registrar_ingreso, obtener_balance, registrar_tarjeta, consultar_tarjetas, pagar_tarjeta, leer_recibo, registrar_suscripcion, listar_suscripciones, evaluar_gasto, simular_cuotas]
    
        


    # Método público principal que envía la pregunta del usuario a LangChain y devuelve la respuesta final.
    def responder(self, pregunta: str) -> str:
        # Protegemos la llamada con try/except por si Ollama está cerrado.
        try:
            # Ejecutamos el agente pasando el mensaje del usuario y un 'thread_id' fijo para mantener la memoria.
            resultado = self.agente.invoke(
                # Diccionario con el mensaje nuevo del usuario.
                {"messages": [{"role": "user", "content": pregunta}]},
                # Configuración del hilo de conversación en InMemorySaver.
                {"configurable": {"thread_id": "sesion-1"}},
            # Cerramos la llamada a '.invoke()'.
            )
            # 'resultado["messages"][-1]' es el último mensaje de la conversación (la respuesta final de la IA).
            return str(resultado["messages"][-1].content)
        # Capturamos cualquier fallo de conexión o ejecución.
        except Exception as error:
            # Devolvemos un aviso legible sin romper la aplicación.
            return f"Error al comunicarse con el agente LangChain: {error}"