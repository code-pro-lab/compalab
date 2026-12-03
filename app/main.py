"""Punto de entrada de la API Compalab."""

from app.aplicacion import crear_aplicacion
from app.config import obtener_configuracion
from app.historial import HistorialConversaciones
from app.llm import ClienteOllama
from app.repositorio import RepositorioTickets
from app.servicio import ServicioTurnos

configuracion = obtener_configuracion()
repositorio = RepositorioTickets(configuracion.ruta_base_datos)
servicio = ServicioTurnos(
    ClienteOllama(configuracion),
    HistorialConversaciones(configuracion.max_mensajes_historial),
    repositorio,
)

app = crear_aplicacion(servicio, repositorio)
