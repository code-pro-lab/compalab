import { useEffect, useState } from 'react'
import BarraSesion from '../../components/BarraSesion/BarraSesion'
import { listarCompaneros } from '../../services/companeros'
import type { Companero } from '../../services/companeros'

export default function Panel() {
  const [companeros, setCompaneros] = useState<Companero[]>([])
  const [error, setError] = useState('')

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

  return (
    <main>
      <BarraSesion />
      <h1>Panel de RRHH de IA</h1>

      <p>{error}</p>

      <table>
        <thead>
          <tr>
            <th>Nombre</th>
            <th>Cargo</th>
            <th>Responsable</th>
            <th>Estado</th>
          </tr>
        </thead>
        <tbody>
          {companeros.map((c) => (
            <tr key={c.id}>
              <td>{c.nombre}</td>
              <td>{c.cargo}</td>
              <td>Usuario #{c.responsable_id}</td>
              <td>{c.activo ? 'Activo' : 'Inactivo'}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </main>
  )
}