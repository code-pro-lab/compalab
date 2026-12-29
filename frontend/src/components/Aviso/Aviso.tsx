import styles from './Aviso.module.css'

type Props = {
  tipo: 'exito' | 'error' | 'info'
  texto: string
}

export default function Aviso({ tipo, texto }: Props) {
  if (texto === '') {
    return null
  }

  return (
    <p className={styles[tipo]} role={tipo === 'error' ? 'alert' : 'status'}>
      {texto}
    </p>
  )
}