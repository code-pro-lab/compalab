import { pedirApi } from './api'

export type Companero = {
  id: number
  nombre: string
  cargo: string
  edad: number
  avatar: string | null
  caracter: string
  tono: string
  reglas: string[]
  instrucciones_extra: string | null
  modelo: string
  temperatura: number
  max_tokens: number
  activo: boolean
  responsable_id: number
  fecha_creacion: string
}

export async function listarCompaneros(): Promise<Companero[]> {
  return pedirApi('/companeros/?solo_activos=false')
}

export async function cambiarEstado(id: number, activar: boolean): Promise<Companero> {
  const accion = activar ? 'activar' : 'desactivar'
  return pedirApi(`/companeros/${id}/${accion}`, { method: 'PATCH' })
}