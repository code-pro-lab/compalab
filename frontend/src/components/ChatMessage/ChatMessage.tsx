import Avatar from '../Avatar/Avatar';
import MessageContent from '../MessageContent/MessageContent';
import type { Companion } from '../../types/companion';
import type { Message } from '../../types/conversation';
import styles from './ChatMessage.module.css';

interface ChatMessageProps {
  message: Message;
  companion: Companion;
}

export default function ChatMessage({ message, companion }: ChatMessageProps) {
  const isUserMessage = message.rol === 'usuario';
  const authorName = isUserMessage ? 'Vos' : companion.nombre;
  const messageClassName = isUserMessage
    ? `${styles.message} ${styles.user}`
    : `${styles.message} ${styles.companion}`;

  return (
    <li className={messageClassName}>
      {!isUserMessage && (
        <Avatar name={companion.nombre} imageUrl={companion.avatar} size="small" />
      )}

      <div className={styles.bubble}>
        <span className={styles.author}>{authorName}:</span>
        <MessageContent content={message.contenido} />
      </div>
    </li>
  );
}