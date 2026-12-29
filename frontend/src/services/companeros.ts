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

export type DatosCompanero = {
  nombre: string
  cargo: string
  edad: number
  avatar: string
  caracter: string
  tono: string
  reglas: string[]
  instrucciones_extra: string
  modelo: string
  temperatura: number
  max_tokens: number
}

export async function listarCompaneros(): Promise<Companero[]> {
  return pedirApi('/companeros/?solo_activos=false')
}

export async function obtenerCompanero(id: number): Promise<Companero> {
  return pedirApi(`/companeros/${id}`)
}

export async function cambiarEstado(id: number, activar: boolean): Promise<Companero> {
  const accion = activar ? 'activar' : 'desactivar'
  return pedirApi(`/companeros/${id}/${accion}`, { method: 'PATCH' })
}

function armarParametros(datos: DatosCompanero): URLSearchParams {
  const parametros = new URLSearchParams()
  parametros.append('nombre', datos.nombre)
  parametros.append('cargo', datos.cargo)
  parametros.append('edad', String(datos.edad))
  parametros.append('caracter', datos.caracter)
  parametros.append('tono', datos.tono)
  parametros.append('modelo', datos.modelo)
  parametros.append('temperatura', String(datos.temperatura))
  parametros.append('max_tokens', String(datos.max_tokens))
  if (datos.avatar !== '') {
    parametros.append('avatar', datos.avatar)
  }
  if (datos.instrucciones_extra !== '') {
    parametros.append('instrucciones_extra', datos.instrucciones_extra)
  }
  for (const regla of datos.reglas) {
    parametros.append('reglas', regla)
  }
  return parametros
}

export async function crearCompanero(datos: DatosCompanero): Promise<Companero> {
  return pedirApi('/companeros/?' + armarParametros(datos), { method: 'POST' })
}

export async function editarCompanero(id: number, datos: DatosCompanero): Promise<Companero> {
  return pedirApi(`/companeros/${id}?` + armarParametros(datos), { method: 'PUT' })
}

// Copia del prompt_builder.py del backend: si cambia allá, hay que cambiarlo acá
export function armarSystemPrompt(d: DatosCompanero): string {
  let presentacion = `Sos ${d.nombre}`
  if (d.cargo !== '') {
    presentacion += `, ${d.cargo.toLowerCase()}`
  }
  presentacion += ` de ${d.edad} años`

  const lineas = [presentacion + '.']
  if (d.caracter !== '') {
    lineas.push(`Tu carácter es ${d.caracter}.`)
  }
  if (d.tono !== '') {
    lineas.push(`Tu tono es ${d.tono}.`)
  }
  if (d.reglas.length > 0) {
    lineas.push('Reglas:\n' + d.reglas.map((r) => `- ${r}`).join('\n'))
  }
  if (d.instrucciones_extra !== '') {
    lineas.push(d.instrucciones_extra)
  }
  return lineas.join('\n')
}