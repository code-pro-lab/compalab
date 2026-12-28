

export async function login(username: string, password: string): Promise<Sesion> {
  const parametros = new URLSearchParams({ username: username, password: password })
  const respuesta = await fetch('/api/auth/login?' + parametros, { method: 'POST' })

  if (!respuesta.ok) {
    throw new Error('Usuario o contraseña incorrectos')
  }

  return respuesta.json()
}

export async function registrar(username: string, email: string, password: string) {
  if (username === '' || email === '' || password === '') {
    throw new Error('Completá todos los campos')
  }

  const parametros = new URLSearchParams({ username: username, email: email, password: password })
  const respuesta = await fetch('/api/auth/registro?' + parametros, { method: 'POST' })

  if (!respuesta.ok) {
    const datos = await respuesta.json()
    throw new Error(datos.detail ?? 'No se pudo crear la cuenta')
  }

  return respuesta.json()
}

const CLAVE_SESION = 'compalab_sesion'

export type Sesion = {
  access_token: string
  token_type: string
  usuario: string
  rol: string
}

export function guardarSesion(sesion: Sesion) {
  localStorage.setItem(CLAVE_SESION, JSON.stringify(sesion))
}

export function obtenerSesion(): Sesion | null {
  const guardada = localStorage.getItem(CLAVE_SESION)
  if (guardada === null) {
    return null
  }
  return JSON.parse(guardada)
}

export function cerrarSesion() {
  localStorage.removeItem(CLAVE_SESION)
}