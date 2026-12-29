import { pedirApi } from './api'

export type RegistroAuditoria = {
  id: number
  accion: string
  detalle: string
  usuario_id: number | null
  companero_id: number | null
  fecha: string
}

export type FiltrosAuditoria = {
  usuarioId: string
  companeroId: string
  desde: string
  hasta: string
}

export async function listarAuditoria(f: FiltrosAuditoria): Promise<RegistroAuditoria[]> {
  const parametros = new URLSearchParams()
  if (f.usuarioId !== '') {
    parametros.append('usuario_id', f.usuarioId)
  }
  if (f.companeroId !== '') {
    parametros.append('companero_id', f.companeroId)
  }
  if (f.desde !== '') {
    parametros.append('fecha_desde', f.desde + 'T00:00:00')
  }
  if (f.hasta !== '') {
    parametros.append('fecha_hasta', f.hasta + 'T23:59:59')
  }
  return pedirApi('/auditoria/?' + parametros)
}