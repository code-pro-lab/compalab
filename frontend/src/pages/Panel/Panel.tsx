import { useNavigate } from 'react-router'
import { cerrarSesion, obtenerSesion } from '../../services/auth'

export default function Panel() {
  const navigate = useNavigate()
  const sesion = obtenerSesion()

  return (
    <main>
      <header>
        <p>Sesión iniciada como {sesion?.usuario}</p>
        <button
          onClick={() => {
            cerrarSesion()
            navigate('/login')
          }}
        >
          Cerrar sesión
        </button>
      </header>

      <h1>Panel de RRHH de IA</h1>
      <p>Acá va a ir la lista de compañeros.</p>
    </main>
  )
}