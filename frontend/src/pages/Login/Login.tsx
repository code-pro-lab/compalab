import { useState } from 'react'
import { Link, useNavigate } from 'react-router'
import { login, guardarSesion } from '../../services/auth'
import styles from './Login.module.css'
import Aviso from '../../components/Aviso/Aviso'

function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [mensaje, setMensaje] = useState('')
  const [error, setError] = useState('')
  const navigate = useNavigate()

  return (
    <div className={styles.login}>
      <h1>CompaLab</h1>
      <h2>Iniciar sesión</h2>

      <form
        className={styles.form}
        onSubmit={async (e) => {
          e.preventDefault()
          setMensaje('')
          setError('')

          try {
            const respuesta = await login(username, password)
            guardarSesion(respuesta)
            if (respuesta.rol === 'admin') {
              navigate('/panel')
            } else {
              navigate('/inicio')
            }
          } catch (error) {
            if (error instanceof Error) {
              setError(error.message)
            }
          }
        }}
      >
        <label htmlFor="username">Usuario</label>
        <input
          id="username"
          type="text"
          value={username}
          onChange={(e) => setUsername(e.target.value)}
        />

        <label htmlFor="password">Contraseña</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button type="submit">Entrar</button>
      </form>

      <Aviso tipo="exito" texto={mensaje} />
      <Aviso tipo="error" texto={error} />
      <p>
      ¿No tenés cuenta? <Link to="/registro">Registrate</Link>
      </p>
    </div>
  )
}

export default Login