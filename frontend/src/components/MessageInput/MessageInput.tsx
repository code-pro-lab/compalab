import { useState } from 'react';
import type { FormEvent, KeyboardEvent } from 'react';
import styles from './MessageInput.module.css';

interface MessageInputProps {
  companionName: string;
  isDisabled: boolean;
  onSend: (content: string) => void;
}

export default function MessageInput({ companionName, isDisabled, onSend }: MessageInputProps) {
  const [content, setContent] = useState('');

  const trimmedContent = content.trim();
  const canSend = trimmedContent !== '' && !isDisabled;

  function sendMessage() {
    if (!canSend) {
      return;
    }

    onSend(trimmedContent);
    setContent('');
  }

  function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    sendMessage();
  }

  function handleKeyDown(event: KeyboardEvent<HTMLTextAreaElement>) {
    const isEnterWithoutShift = event.key === 'Enter' && !event.shiftKey;

    if (isEnterWithoutShift && !event.nativeEvent.isComposing) {
      event.preventDefault();
      sendMessage();
    }
  }

  return (
    <form className={styles.form} onSubmit={handleSubmit}>
      <textarea
        className={styles.textarea}
        value={content}
        onChange={(event) => setContent(event.target.value)}
        onKeyDown={handleKeyDown}
        placeholder={`Escribile a ${companionName}…`}
        aria-label={`Mensaje para ${companionName}`}
        rows={1}
      />

      <button type="submit" className={styles.sendButton} disabled={!canSend}>
        Enviar
      </button>
    </form>
  );
}