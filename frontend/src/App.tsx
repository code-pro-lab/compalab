import { BrowserRouter, Routes, Route, Navigate } from 'react-router'
import Login from './pages/Login/Login'
import Panel from './pages/Panel/Panel'
import RutaProtegida from './components/RutaProtegida/RutaProtegida'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route
          path="/panel"
          element={
            <RutaProtegida>
              <Panel />
            </RutaProtegida>
          }
        />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    </BrowserRouter>
  )
}