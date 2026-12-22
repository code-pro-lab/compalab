import type { ReactNode } from 'react'
import { Navigate } from 'react-router'
import { obtenerSesion } from '../../services/auth'

type Props = {
  children: ReactNode
}

export default function RutaProtegida({ children }: Props) {
  const sesion = obtenerSesion()

  if (sesion === null) {
    return <Navigate to="/login" />
  }

  return children
}