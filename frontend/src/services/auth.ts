import datos from '../mocks/datos-prueba.json'

// Solo mientras no exista la API: todos los usuarios de prueba usan esta contraseña
const PASSWORD_PRUEBA = '1234'

export async function login(username: string, password: string) {
  const usuario = datos.usuarios.find((u) => u.username === username)

  if (!usuario || password !== PASSWORD_PRUEBA) {
    throw new Error('Usuario o contraseña incorrectos')
  }

  return {
    access_token: 'token-falso-' + usuario.id,
    token_type: 'bearer',
    usuario: usuario.username,
    rol: usuario.rol,
  }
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