import { useEffect, useState } from 'react';
import ChatHeader from '../../components/ChatHeader/ChatHeader';
import ConversationList from '../../components/ConversationList/ConversationList';
import MessageList from '../../components/MessageList/MessageList';
import {
  createConversation,
  getConversationsByCompanion,
  getMessagesByConversation,
} from '../../services/conversations';
import type { Companion } from '../../types/companion';
import type { Conversation, Message } from '../../types/conversation';
import styles from './Chat.module.css';

interface ChatProps {
  companion: Companion;
  onBack: () => void;
}

export default function Chat({ companion, onBack }: ChatProps) {
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState<number | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isCreating, setIsCreating] = useState(false);
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoadingMessages, setIsLoadingMessages] = useState(false);

  useEffect(() => {
    getConversationsByCompanion(companion.id)
      .then(setConversations)
      .finally(() => setIsLoading(false));
  }, [companion.id]);

  useEffect(() => {
    if (selectedConversationId === null) {
      return;
    }

    let isCurrentConversation = true;
    setIsLoadingMessages(true);

    getMessagesByConversation(selectedConversationId)
      .then((loadedMessages) => {
        if (isCurrentConversation) {
          setMessages(loadedMessages);
        }
      })
      .finally(() => {
        if (isCurrentConversation) {
          setIsLoadingMessages(false);
        }
      });

    return () => {
      isCurrentConversation = false;
    };
  }, [selectedConversationId]);

  async function handleCreateConversation() {
    setIsCreating(true);

    try {
      const newConversation = await createConversation(companion.id);
      setConversations((currentConversations) => [newConversation, ...currentConversations]);
      setSelectedConversationId(newConversation.id);
    } finally {
      setIsCreating(false);
    }
  }

  const selectedConversation = conversations.find(
    (conversation) => conversation.id === selectedConversationId,
  );

  return (
    <div className={styles.page}>
      <ChatHeader companion={companion} onBack={onBack} />

      <div className={styles.body}>
        <ConversationList
          conversations={conversations}
          selectedConversationId={selectedConversationId}
          isLoading={isLoading}
          isCreating={isCreating}
          onSelect={setSelectedConversationId}
          onCreate={handleCreateConversation}
        />

        <main className={styles.content}>
          {selectedConversation ? (
            <MessageList
              messages={messages}
              companion={companion}
              isLoading={isLoadingMessages}
            />
          ) : (
            <p className={styles.placeholder}>Elegí una conversación o empezá una nueva.</p>
          )}
        </main>
      </div>
    </div>
  );
}