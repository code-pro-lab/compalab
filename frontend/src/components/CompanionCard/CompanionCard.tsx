import Avatar from '../Avatar/Avatar';
import type { Companion } from '../../types/companion';
import styles from './CompanionCard.module.css';

interface CompanionCardProps {
  companion: Companion;
  onSelect: (companion: Companion) => void;
}

export default function CompanionCard({ companion, onSelect }: CompanionCardProps) {
  return (
    <button type="button" className={styles.card} onClick={() => onSelect(companion)}>
      <Avatar name={companion.nombre} imageUrl={companion.avatar} size="large" />
      <h2 className={styles.name}>{companion.nombre}</h2>
      <p className={styles.role}>{companion.cargo}</p>
    </button>
  );
}