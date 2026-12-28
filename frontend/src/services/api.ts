import { cerrarSesion, obtenerSesion } from './auth'

export async function pedirApi(ruta: string, opciones: RequestInit = {}) {
  const sesion = obtenerSesion()

  const headers: Record<string, string> = {
    'Content-Type': 'application/json',
  }
  if (sesion !== null) {
    headers['Authorization'] = `Bearer ${sesion.access_token}`
  }

  const respuesta = await fetch('/api' + ruta, { ...opciones, headers: headers })

  if (respuesta.status === 401) {
    cerrarSesion()
    window.location.href = '/login'
    throw new Error('Tu sesión expiró. Volvé a iniciar sesión.')
  }

  if (!respuesta.ok) {
    const datos = await respuesta.json()
    throw new Error(datos.detail ?? 'Ocurrió un error inesperado')
  }

  return respuesta.json()
}