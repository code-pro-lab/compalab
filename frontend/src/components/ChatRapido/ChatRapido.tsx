import { useState } from 'react'

import { crearConversacion, enviarMensaje } from '../../services/chat'
import type { Companero } from '../../services/companeros'
import Aviso from '../Aviso/Aviso'

type Props = {
  companero: Companero
  alCerrar: () => void
}

type Mensaje = {
  rol: 'usuario' | 'companero'
  texto: string
}

export default function ChatRapido({ companero, alCerrar }: Props) {
  const [conversacionId, setConversacionId] = useState<number | null>(null)
  const [mensajes, setMensajes] = useState<Mensaje[]>([])
  const [texto, setTexto] = useState('')
  const [enviando, setEnviando] = useState(false)
  const [error, setError] = useState('')

  async function enviar() {
    if (texto.trim() === '') {
      return
    }
    const pregunta = texto
    setTexto('')
    setError('')
    setEnviando(true)
    setMensajes((anteriores) => [
      ...anteriores,
      { rol: 'usuario', texto: pregunta },
      { rol: 'companero', texto: '' },
    ])

    try {
      let id = conversacionId
      if (id === null) {
        const conversacion = await crearConversacion(companero.id)
        id = conversacion.id
        setConversacionId(id)
      }

      await enviarMensaje(id, pregunta, (fragmento) => {
        setMensajes((anteriores) => {
          const copia = [...anteriores]
          const ultimo = copia[copia.length - 1]
          copia[copia.length - 1] = { ...ultimo, texto: ultimo.texto + fragmento }
          return copia
        })
      })
    } catch (error) {
      if (error instanceof Error) {
        setError(error.message)
      }
    }
    setEnviando(false)
  }

  return (
    <section>
      <h2>Probar a {companero.nombre}</h2>
      <button onClick={alCerrar}>Cerrar</button>

      {mensajes.map((m, i) => (
        <p key={i}>
          <strong>{m.rol === 'usuario' ? 'Vos' : companero.nombre}:</strong> {m.texto}
        </p>
      ))}

      <Aviso tipo="error" texto={error} />

      <form
        onSubmit={(e) => {
          e.preventDefault()
          enviar()
        }}
      >
        <input
          type="text"
          placeholder="Escribí un mensaje"
          value={texto}
          onChange={(e) => setTexto(e.target.value)}
          disabled={enviando}
        />
        <button type="submit" disabled={enviando}>
          Enviar
        </button>
      </form>
    </section>
  )
}