import styles from './TypingIndicator.module.css';

interface TypingIndicatorProps {
  companionName: string;
  onStop: () => void;
}

export default function TypingIndicator({ companionName, onStop }: TypingIndicatorProps) {
  return (
    <div className={styles.indicator}>
      <span className={styles.text} role="status">
        {companionName} está escribiendo…
      </span>

      <button type="button" className={styles.stopButton} onClick={onStop}>
        Detener
      </button>
    </div>
  );
}