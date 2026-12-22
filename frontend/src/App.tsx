import { BrowserRouter, Routes, Route, Navigate } from 'react-router'
import Login from './pages/Login/Login'
import Panel from './pages/Panel/Panel'

export default function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Login />} />
        <Route path="/panel" element={<Panel />} />
        <Route path="*" element={<Navigate to="/login" />} />
      </Routes>
    </BrowserRouter>
  )
}