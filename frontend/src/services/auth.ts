

const SIN_CONEXION = 'No se pudo conectar con el servidor. Probá de nuevo en un rato.'

// Lee el "detail" de un error del backend; si no hay, usa el mensaje por defecto
async function leerDetalle(respuesta: Response, porDefecto: string): Promise<string> {
  try {
    const datos = await respuesta.json()
    if (typeof datos.detail === 'string') {
      return datos.detail
    }
  } catch {
    // Sin JSON, por ejemplo si el backend está apagado
  }
  return porDefecto
}

export async function login(username: string, password: string): Promise<Sesion> {
  const parametros = new URLSearchParams({ username: username, password: password })
  const respuesta = await fetch('/api/auth/login?' + parametros, { method: 'POST' })

  if (respuesta.status === 401) {
    throw new Error('Usuario o contraseña incorrectos')
  }
  if (!respuesta.ok) {
    throw new Error(SIN_CONEXION)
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
    throw new Error(await leerDetalle(respuesta, SIN_CONEXION))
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