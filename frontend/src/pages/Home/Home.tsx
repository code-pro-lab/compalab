import { useEffect, useState } from 'react'
import { getHealth } from '../../services/health'
import styles from './Home.module.css'

export default function Home() {
  const [status, setStatus] = useState('consultando...')

  useEffect(() => {
    getHealth()
      .then(setStatus)
      .catch(() => setStatus('sin conexión'))
  }, [])

  return (
    <main className={styles.home}>
      <h1>Hola mundo, soy Compalab</h1>
      <p>Estado del backend: {status}</p>
    </main>
  )
}
