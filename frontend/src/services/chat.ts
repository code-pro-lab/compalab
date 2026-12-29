import { armarHeaders, pedirApi } from './api'

export async function crearConversacion(companeroId: number): Promise<{ id: number; titulo: string }> {
  const parametros = new URLSearchParams({
    companero_id: String(companeroId),
    titulo: 'Prueba desde el panel',
  })
  return pedirApi('/conversaciones/?' + parametros, { method: 'POST' })
}

export async function enviarMensaje(
  conversacionId: number,
  mensaje: string,
  alRecibir: (fragmento: string) => void,
) {
  const respuesta = await fetch('/api/chat', {
    method: 'POST',
    headers: armarHeaders(),
    body: JSON.stringify({ conversation_id: conversacionId, message: mensaje }),
  })

  if (!respuesta.ok || respuesta.body === null) {
    let detalle = 'No se pudo enviar el mensaje.'
    try {
      const datos = await respuesta.json()
      if (typeof datos.detail === 'string') {
        detalle = datos.detail
      }
    } catch {
      // Sin JSON: queda el mensaje por defecto
    }
    throw new Error(detalle)
  }

  const lector = respuesta.body.getReader()
  const decodificador = new TextDecoder()
  let pendiente = ''

  while (true) {
    const { done, value } = await lector.read()
    if (done) {
      break
    }
    pendiente += decodificador.decode(value, { stream: true })

    // Cada evento SSE termina con una línea en blanco
    const eventos = pendiente.split('\n\n')
    pendiente = eventos.pop() ?? ''

    for (const evento of eventos) {
      const lineas = evento.split('\n')
      const tipo = lineas.find((l) => l.startsWith('event: '))?.slice(7)
      const datosTexto = lineas.find((l) => l.startsWith('data: '))?.slice(6)
      if (datosTexto === undefined) {
        continue
      }
      const datos = JSON.parse(datosTexto)
      if (tipo === 'token') {
        alRecibir(datos.content)
      }
      if (tipo === 'error') {
        throw new Error(datos.detail)
      }
    }
  }
}