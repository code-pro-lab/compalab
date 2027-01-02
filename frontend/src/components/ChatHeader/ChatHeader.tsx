import Avatar from '../Avatar/Avatar';
import type { Companion } from '../../types/companion';
import styles from './ChatHeader.module.css';

interface ChatHeaderProps {
  companion: Companion;
  onBack: () => void;
}

export default function ChatHeader({ companion, onBack }: ChatHeaderProps) {
  return (
    <header className={styles.header}>
      <button
        type="button"
        className={styles.backButton}
        onClick={onBack}
        aria-label="Volver a la lista de compañeros"
      >
        ←
      </button>

      <Avatar name={companion.nombre} imageUrl={companion.avatar} size="medium" />

      <div className={styles.info}>
        <h1 className={styles.name}>{companion.nombre}</h1>
        <p className={styles.role}>{companion.cargo}</p>
      </div>
    </header>
  );
}