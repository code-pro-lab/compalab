import { useState } from 'react'
import { Link } from 'react-router'
import { registrar } from '../../services/auth'
import styles from '../Login/Login.module.css'
import Aviso from '../../components/Aviso/Aviso'

export default function Registro() {
  const [username, setUsername] = useState('')
  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [mensaje, setMensaje] = useState('')
  const [error, setError] = useState('')

  return (
    <div className={styles.login}>
      <h1>CompaLab</h1>
      <h2>Crear cuenta</h2>

      <form
        className={styles.form}
        onSubmit={async (e) => {
          e.preventDefault()
          setMensaje('')
          setError('')

          try {
            await registrar(username, email, password)
            setMensaje('Cuenta creada. Ya podés iniciar sesión.')
            setUsername('')
            setEmail('')
            setPassword('')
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

        <label htmlFor="email">Email</label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
        />

        <label htmlFor="password">Contraseña</label>
        <input
          id="password"
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
        />

        <button type="submit">Registrarme</button>
      </form>

      <Aviso tipo="exito" texto={mensaje} />
      <Aviso tipo="error" texto={error} />
      <p>
        ¿Ya tenés cuenta? <Link to="/login">Iniciá sesión</Link>
      </p>
    </div>
  )
}