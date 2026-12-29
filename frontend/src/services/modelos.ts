import { pedirApi } from './api'

export async function listarModelos(): Promise<string[]> {
  const respuesta = await pedirApi('/modelos')
  return respuesta.modelos
}