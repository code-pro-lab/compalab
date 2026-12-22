import type { ReactNode } from 'react'
import { Navigate } from 'react-router'
import { obtenerSesion } from '../../services/auth'

type Props = {
  children: ReactNode
  soloAdmin?: boolean
}

export default function RutaProtegida({ children, soloAdmin = false }: Props) {
  const sesion = obtenerSesion()

  if (sesion === null) {
    return <Navigate to="/login" />
  }

  if (soloAdmin && sesion.rol !== 'admin') {
    return <Navigate to="/inicio" />
  }

  return children
}