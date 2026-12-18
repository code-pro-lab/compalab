import { useEffect, useState } from 'react';
import CompanionCard from '../../components/CompanionCard/CompanionCard';
import { getActiveCompanions } from '../../services/companions';
import type { Companion } from '../../types/companion';
import styles from './Companions.module.css';

interface CompanionsProps {
  onSelectCompanion: (companion: Companion) => void;
}

export default function Companions({ onSelectCompanion }: CompanionsProps) {
  const [companions, setCompanions] = useState<Companion[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [hasError, setHasError] = useState(false);

  useEffect(() => {
    getActiveCompanions()
      .then(setCompanions)
      .catch(() => setHasError(true))
      .finally(() => setIsLoading(false));
  }, []);

  if (isLoading) {
    return <p className={styles.message}>Cargando compañeros…</p>;
  }

  if (hasError) {
    return <p className={styles.message}>No se pudieron cargar los compañeros.</p>;
  }

  return (
    <main className={styles.page}>
      <h1 className={styles.title}>¿Con quién querés hablar?</h1>

      {companions.length === 0 ? (
        <p className={styles.message}>No hay compañeros disponibles.</p>
      ) : (
        <ul className={styles.list}>
          {companions.map((companion) => (
            <li key={companion.id}>
              <CompanionCard companion={companion} onSelect={onSelectCompanion} />
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}