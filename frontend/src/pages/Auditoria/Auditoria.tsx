import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import BarraSesion from '../../components/BarraSesion/BarraSesion'
import { listarAuditoria } from '../../services/auditoria'
import type { FiltrosAuditoria, RegistroAuditoria } from '../../services/auditoria'
import { listarCompaneros } from '../../services/companeros'
import type { Companero } from '../../services/companeros'
import Aviso from '../../components/Aviso/Aviso'

const SIN_FILTROS: FiltrosAuditoria = { usuarioId: '', companeroId: '', desde: '', hasta: '' }

export default function Auditoria() {
  const [registros, setRegistros] = useState<RegistroAuditoria[]>([])
  const [filtros, setFiltros] = useState<FiltrosAuditoria>(SIN_FILTROS)
  const [companeros, setCompaneros] = useState<Companero[]>([])
  const [usuariosIds, setUsuariosIds] = useState<number[]>([])
  const [error, setError] = useState('')

  // Al entrar: compañeros y usuarios para las listas de los filtros
  useEffect(() => {
    async function cargarOpciones() {
      try {
        const lista = await listarCompaneros()
        setCompaneros(lista)

        const todos = await listarAuditoria(SIN_FILTROS)
        const ids = new Set<number>()
        for (const r of todos) {
          if (r.usuario_id !== null) {
            ids.add(r.usuario_id)
          }
        }
        setUsuariosIds([...ids].sort((a, b) => a - b))
      } catch (error) {
        if (error instanceof Error) {
          setError(error.message)
        }
      }
    }
    cargarOpciones()
  }, [])

  // Cada vez que cambia un filtro: pedir los registros de nuevo
  useEffect(() => {
    async function cargarRegistros() {
      setError('')
      try {
        const lista = await listarAuditoria(filtros)
        setRegistros(lista)
      } catch (error) {
        if (error instanceof Error) {
          setError(error.message)
        }
      }
    }
    cargarRegistros()
  }, [filtros])

  function nombreCompanero(id: number | null): string {
    if (id === null) {
      return '—'
    }
    const c = companeros.find((x) => x.id === id)
    return c ? c.nombre : `Compañero #${id}`
  }

  return (
    <main>
      <BarraSesion />
      <Link to="/panel">← Volver al panel</Link>
      <h1>Auditoría</h1>

      <fieldset>
        <legend>Filtros</legend>

        <label htmlFor="usuario">Usuario</label>
        <select
          id="usuario"
          value={filtros.usuarioId}
          onChange={(e) => setFiltros({ ...filtros, usuarioId: e.target.value })}
        >
          <option value="">Todos</option>
          {usuariosIds.map((id) => (
            <option key={id} value={String(id)}>
              Usuario #{id}
            </option>
          ))}
        </select>

        <label htmlFor="companero">Compañero</label>
        <select
          id="companero"
          value={filtros.companeroId}
          onChange={(e) => setFiltros({ ...filtros, companeroId: e.target.value })}
        >
          <option value="">Todos</option>
          {companeros.map((c) => (
            <option key={c.id} value={String(c.id)}>
              {c.nombre}
            </option>
          ))}
        </select>

        <label htmlFor="desde">Desde</label>
        <input
          id="desde"
          type="date"
          value={filtros.desde}
          onChange={(e) => setFiltros({ ...filtros, desde: e.target.value })}
        />

        <label htmlFor="hasta">Hasta</label>
        <input
          id="hasta"
          type="date"
          value={filtros.hasta}
          onChange={(e) => setFiltros({ ...filtros, hasta: e.target.value })}
        />

        <button onClick={() => setFiltros(SIN_FILTROS)}>Limpiar filtros</button>
      </fieldset>

      <Aviso tipo="error" texto={error} />
      <p>{registros.length} registros</p>

      <table>
        <thead>
          <tr>
            <th>Fecha (UTC)</th>
            <th>Acción</th>
            <th>Usuario</th>
            <th>Compañero</th>
            <th>Detalle</th>
          </tr>
        </thead>
        <tbody>
          {registros.map((r) => (
            <tr key={r.id}>
              <td>{r.fecha.slice(0, 16).replace('T', ' ')}</td>
              <td>{r.accion}</td>
              <td>{r.usuario_id === null ? '—' : `Usuario #${r.usuario_id}`}</td>
              <td>{nombreCompanero(r.companero_id)}</td>
              <td>{r.detalle}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  )
}