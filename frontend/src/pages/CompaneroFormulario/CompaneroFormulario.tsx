import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import BarraSesion from '../../components/BarraSesion/BarraSesion'
import { listarModelos } from '../../services/modelos'
import { obtenerSesion } from '../../services/auth'

type DatosFormulario = {
  nombre: string
  cargo: string
  edad: number
  avatar: string
  caracter: string
  tono: string
  reglas: string
  instrucciones_extra: string
  modelo: string
  temperatura: number
  max_tokens: number
}

// Se usan solo si no se puede consultar a Ollama
const MODELOS_RESPALDO = ['qwen3:1.7b', 'qwen3.5:2b']

export default function CompaneroFormulario() {
  const [form, setForm] = useState<DatosFormulario>({
    nombre: '',
    cargo: '',
    edad: 25,
    avatar: '',
    caracter: '',
    tono: '',
    reglas: '',
    instrucciones_extra: '',
    modelo: '',
    temperatura: 0.7,
    max_tokens: 4096,
  })

const [modelos, setModelos] = useState<string[]>([])
const [avisoModelos, setAvisoModelos] = useState('')
const sesion = obtenerSesion()

useEffect(() => {
  async function cargarModelos() {
    try {
      const lista = await listarModelos()
      if (lista.length === 0) {
        setModelos(MODELOS_RESPALDO)
        setAvisoModelos('No llegaron modelos (Ollama sin modelos o modo de respuestas falsas): se muestra una lista de respaldo.')
      } else {
        setModelos(lista)
      }
    } catch {
      setModelos(MODELOS_RESPALDO)
      setAvisoModelos('No se pudo consultar a Ollama: se muestra una lista de respaldo.')
    }
  }
  cargarModelos()
}, [])

  return (
    <main>
      <BarraSesion />
      <Link to="/panel">← Volver al panel</Link>
      <h1>Nuevo compañero</h1>

      <form>
        <fieldset>
          <legend>Identidad</legend>

          <label htmlFor="nombre">Nombre</label>
          <input
            id="nombre"
            type="text"
            value={form.nombre}
            onChange={(e) => setForm({ ...form, nombre: e.target.value })}
          />

          <label htmlFor="cargo">Cargo</label>
          <input
            id="cargo"
            type="text"
            value={form.cargo}
            onChange={(e) => setForm({ ...form, cargo: e.target.value })}
          />

          <label htmlFor="edad">Edad</label>
          <input
            id="edad"
            type="number"
            min={18}
            value={form.edad}
            onChange={(e) => setForm({ ...form, edad: Number(e.target.value) })}
          />

          <label htmlFor="avatar">Avatar (URL de una imagen)</label>
          <input
            id="avatar"
            type="text"
            value={form.avatar}
            onChange={(e) => setForm({ ...form, avatar: e.target.value })}
          />
        </fieldset>

        <fieldset>
          <legend>Personalidad</legend>

          <label htmlFor="caracter">Carácter</label>
          <input
            id="caracter"
            type="text"
            placeholder="amable y paciente"
            value={form.caracter}
            onChange={(e) => setForm({ ...form, caracter: e.target.value })}
          />

          <label htmlFor="tono">Tono</label>
          <input
            id="tono"
            type="text"
            placeholder="cercano e informal"
            value={form.tono}
            onChange={(e) => setForm({ ...form, tono: e.target.value })}
          />

          <label htmlFor="reglas">Reglas (una por línea)</label>
          <textarea
            id="reglas"
            rows={4}
            value={form.reglas}
            onChange={(e) => setForm({ ...form, reglas: e.target.value })}
          />

          <label htmlFor="instrucciones_extra">Instrucciones extra</label>
          <textarea
            id="instrucciones_extra"
            rows={3}
            value={form.instrucciones_extra}
            onChange={(e) => setForm({ ...form, instrucciones_extra: e.target.value })}
          />
        </fieldset>
        <fieldset>
          <legend>IA</legend>

          <label htmlFor="modelo">Modelo</label>
          <select
            id="modelo"
            value={form.modelo}
            onChange={(e) => setForm({ ...form, modelo: e.target.value })}
          >
            <option value="">Elegí un modelo</option>
            {modelos.map((m) => (
              <option key={m} value={m}>
                {m}
              </option>
            ))}
          </select>
          <p>{avisoModelos}</p>

          <label htmlFor="temperatura">Temperatura: {form.temperatura}</label>
          <input
            id="temperatura"
            type="range"
            min={0}
            max={2}
            step={0.1}
            value={form.temperatura}
            onChange={(e) => setForm({ ...form, temperatura: Number(e.target.value) })}
          />
          <p>Más baja: respuestas más precisas y parecidas entre sí. Más alta: más creativas y variadas.</p>

          <label htmlFor="max_tokens">Máximo de tokens</label>
          <input
            id="max_tokens"
            type="number"
            min={1}
            value={form.max_tokens}
            onChange={(e) => setForm({ ...form, max_tokens: Number(e.target.value) })}
          />
        </fieldset>
      <fieldset>
        <legend>Responsable</legend>
        <p>{sesion?.usuario}</p>
        <p>El responsable es el admin que crea el compañero.</p>
      </fieldset>
      </form>
    </main>
  )
}
