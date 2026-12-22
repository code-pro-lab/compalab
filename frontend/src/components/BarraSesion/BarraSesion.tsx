import { useNavigate } from 'react-router'
import { cerrarSesion, obtenerSesion } from '../../services/auth'

export default function BarraSesion() {
  const navigate = useNavigate()
  const sesion = obtenerSesion()

  return (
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
  )
}