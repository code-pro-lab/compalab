import ChatHeader from '../../components/ChatHeader/ChatHeader';
import type { Companion } from '../../types/companion';
import styles from './Chat.module.css';

interface ChatProps {
  companion: Companion;
  onBack: () => void;
}

export default function Chat({ companion, onBack }: ChatProps) {
  return (
    <div className={styles.page}>
      <ChatHeader companion={companion} onBack={onBack} />

      <main className={styles.content}>
        <p className={styles.placeholder}>Elegí una conversación o empezá una nueva.</p>
      </main>
    </div>
  );
}