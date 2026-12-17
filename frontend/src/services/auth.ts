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