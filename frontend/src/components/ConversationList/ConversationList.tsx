import type { Conversation } from '../../types/conversation';
import styles from './ConversationList.module.css';

interface ConversationListProps {
  conversations: Conversation[];
  selectedConversationId: number | null;
  isLoading: boolean;
  isCreating: boolean;
  onSelect: (conversationId: number) => void;
  onCreate: () => void;
}

export default function ConversationList({
  conversations,
  selectedConversationId,
  isLoading,
  isCreating,
  onSelect,
  onCreate,
}: ConversationListProps) {
  function renderContent() {
    if (isLoading) {
      return <p className={styles.message}>Cargando conversaciones…</p>;
    }

    if (conversations.length === 0) {
      return <p className={styles.message}>Todavía no hay conversaciones.</p>;
    }

    return (
      <ul className={styles.list}>
        {conversations.map((conversation) => {
          const isSelected = conversation.id === selectedConversationId;
          const itemClassName = isSelected ? `${styles.item} ${styles.selected}` : styles.item;

          return (
            <li key={conversation.id}>
              <button
                type="button"
                className={itemClassName}
                onClick={() => onSelect(conversation.id)}
                aria-current={isSelected ? 'true' : undefined}
              >
                {conversation.titulo}
              </button>
            </li>
          );
        })}
      </ul>
    );
  }

  return (
    <aside className={styles.sidebar}>
      <button type="button" className={styles.newButton} onClick={onCreate} disabled={isCreating}>
        {isCreating ? 'Creando…' : '+ Nueva'}
      </button>

      {renderContent()}
    </aside>
  );
}