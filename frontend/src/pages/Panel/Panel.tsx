import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router'
import BarraSesion from '../../components/BarraSesion/BarraSesion'
import { cambiarEstado, listarCompaneros } from '../../services/companeros'
import ChatRapido from '../../components/ChatRapido/ChatRapido'
import type { Companero } from '../../services/companeros'
import Aviso from '../../components/Aviso/Aviso'

export default function Panel() {
  const location = useLocation()
  const [companeros, setCompaneros] = useState<Companero[]>([])
  const [error, setError] = useState('')
  const [mensaje, setMensaje] = useState(location.state?.mensaje ?? '')
  const [probando, setProbando] = useState<Companero | null>(null)

  useEffect(() => {
    async function cargar() {
      try {
        const lista = await listarCompaneros()
        setCompaneros(lista)
      } catch (error) {
        if (error instanceof Error) {
          setError(error.message)
        }
      }
    }
    cargar()
  }, [])

  async function alternarEstado(c: Companero) {
    setMensaje('')
    setError('')
    try {
      const actualizado = await cambiarEstado(c.id, !c.activo)
      setCompaneros(companeros.map((x) => (x.id === actualizado.id ? actualizado : x)))
      setMensaje(`${actualizado.nombre} quedó ${actualizado.activo ? 'activo' : 'inactivo'}`)
    } catch (error) {
      if (error instanceof Error) {
        setError(error.message)
      }
    }
  }

  return (
    <main>
      <BarraSesion />
      <h1>Panel de RRHH de IA</h1>
      <Link to="/panel/companeros/nuevo">+ Nuevo compañero</Link>
      {' '}
      <Link to="/panel/auditoria">Ver auditoría</Link>
      
      <Aviso tipo="exito" texto={mensaje} />
      <Aviso tipo="error" texto={error} />

      <table>
        <thead>
          <tr>
            <th>Nombre</th>
            <th>Cargo</th>
            <th>Responsable</th>
            <th>Estado</th>
            <th>Acciones</th>
          </tr>
        </thead>
        <tbody>
          {companeros.map((c) => (
            <tr key={c.id}>
              <td>{c.nombre}</td>
              <td>{c.cargo}</td>
              <td>Usuario #{c.responsable_id}</td>
              <td>{c.activo ? 'Activo' : 'Inactivo'}</td>
              <td>
                <Link to={`/panel/companeros/${c.id}/editar`}>Editar</Link>{' '}
                <button onClick={() => alternarEstado(c)}>
                  {c.activo ? 'Desactivar' : 'Activar'}
                </button>
                {' '}
                <button onClick={() => setProbando(c)}>Probar</button>
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      {probando !== null && (
      <ChatRapido key={probando.id} companero={probando} alCerrar={() => setProbando(null)} />
    )}
    </main>
  )
}