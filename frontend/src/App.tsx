import { BrowserRouter, Routes, Route, Navigate } from 'react-router'

import Login from './pages/Login/Login'
import Registro from './pages/Registro/Registro'
import Panel from './pages/Panel/Panel'
import Inicio from './pages/Inicio/Inicio'
import RutaProtegida from './components/RutaProtegida/RutaProtegida'
import CompaneroFormulario from './pages/CompaneroFormulario/CompaneroFormulario'
import Auditoria from './pages/Auditoria/Auditoria'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/registro" element={<Registro />} />
        <Route
          path="/inicio"
          element={
            <RutaProtegida>
              <Inicio />
            </RutaProtegida>
          }
        />
        <Route
          path="/panel"
          element={
            <RutaProtegida soloAdmin>
              <Panel />
            </RutaProtegida>
          }
        />
        <Route
          path="/panel/companeros/nuevo"
          element={
            <RutaProtegida soloAdmin>
              <CompaneroFormulario />
            </RutaProtegida>
          }
        />
        <Route
          path="/panel/companeros/:id/editar"
          element={
            <RutaProtegida soloAdmin>
              <CompaneroFormulario />
            </RutaProtegida>
          }
        />
        <Route
          path="/panel/auditoria"
          element={
            <RutaProtegida soloAdmin>
              <Auditoria />
            </RutaProtegida>
          }
        />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    </BrowserRouter>
  )
}