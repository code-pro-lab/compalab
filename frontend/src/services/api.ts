import { cerrarSesion, obtenerSesion } from './auth'

export function armarHeaders(): Record<string, string> {
  const sesion = obtenerSesion()
  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  if (sesion !== null) {
    headers['Authorization'] = `Bearer ${sesion.access_token}`
  }
  return headers
}

export async function pedirApi(ruta: string, opciones: RequestInit = {}) {
  const respuesta = await fetch('/api' + ruta, { ...opciones, headers: armarHeaders() })

  if (respuesta.status === 401) {
    cerrarSesion()
    window.location.href = '/login'
    throw new Error('Tu sesión expiró. Volvé a iniciar sesión.')
  }

  if (!respuesta.ok) {
    let mensaje = 'No se pudo conectar con el servidor. Probá de nuevo en un rato.'
    try {
      const datos = await respuesta.json()
      if (typeof datos.detail === 'string') {
        mensaje = datos.detail
      }
    } catch {
      // La respuesta no trae JSON, por ejemplo si el backend está apagado
    }
    throw new Error(mensaje)
  }

  return respuesta.json()
}