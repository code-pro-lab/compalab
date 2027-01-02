import { useEffect, useRef } from 'react';
import ChatMessage from '../ChatMessage/ChatMessage';
import type { Companion } from '../../types/companion';
import type { Message } from '../../types/conversation';
import styles from './MessageList.module.css';

interface MessageListProps {
  messages: Message[];
  companion: Companion;
  isLoading: boolean;
}

export default function MessageList({ messages, companion, isLoading }: MessageListProps) {
  const listEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    listEndRef.current?.scrollIntoView({ block: 'end' });
  }, [messages]);

  if (isLoading) {
    return <p className={styles.message}>Cargando mensajes…</p>;
  }

  if (messages.length === 0) {
    return <p className={styles.message}>Escribile a {companion.nombre} para empezar.</p>;
  }

  return (
    <div className={styles.container}>
      <ul className={styles.list}>
        {messages.map((message) => (
          <ChatMessage key={message.id} message={message} companion={companion} />
        ))}
      </ul>
      <div ref={listEndRef} />
    </div>
  );
}