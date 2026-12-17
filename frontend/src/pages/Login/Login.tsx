import { useState } from 'react'

function Login() {
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [mensaje, setMensaje] = useState('')

  return (
    <div className="login">
      <h1>CompaLab</h1>
      <h2>Iniciar sesión</h2>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          setMensaje(`Entrando como ${username}`)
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

      <p>{mensaje}</p>
      <p>¿No tenés cuenta? Registrate</p>
    </div>
  )
}

export default Login