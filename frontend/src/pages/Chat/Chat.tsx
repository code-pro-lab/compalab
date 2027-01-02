import { useEffect, useRef, useState } from 'react';
import ChatHeader from '../../components/ChatHeader/ChatHeader';
import ConversationList from '../../components/ConversationList/ConversationList';
import MessageInput from '../../components/MessageInput/MessageInput';
import MessageList from '../../components/MessageList/MessageList';
import TypingIndicator from '../../components/TypingIndicator/TypingIndicator';
import { streamMockReply } from '../../services/chat';
import {
  addMessage,
  createConversation,
  getConversationsByCompanion,
  getMessagesByConversation,
} from '../../services/conversations';
import type { Companion } from '../../types/companion';
import type { Conversation, Message } from '../../types/conversation';
import styles from './Chat.module.css';

const STREAMING_MESSAGE_ID = -1;
const CONVERSATION_CHANGED = 'conversation-changed';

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
  const [streamingContent, setStreamingContent] = useState<string | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const isStreaming = streamingContent !== null;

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
      abortControllerRef.current?.abort(CONVERSATION_CHANGED);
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

  async function handleSendMessage(content: string) {
    if (selectedConversationId === null || isStreaming) {
      return;
    }

    const conversationId = selectedConversationId;
    const userMessage = await addMessage(conversationId, 'usuario', content);
    setMessages((currentMessages) => [...currentMessages, userMessage]);

    const controller = new AbortController();
    abortControllerRef.current = controller;
    setStreamingContent('');

    let replyContent = '';

    try {
      await streamMockReply(
        content,
        (chunk) => {
          if (controller.signal.aborted) {
            return;
          }

          replyContent += chunk;
          setStreamingContent(replyContent);
        },
        controller.signal,
      );
    } finally {
      abortControllerRef.current = null;
      setStreamingContent(null);
    }

    if (replyContent === '') {
      return;
    }

    const companionMessage = await addMessage(conversationId, 'companero', replyContent);

    if (controller.signal.reason !== CONVERSATION_CHANGED) {
      setMessages((currentMessages) => [...currentMessages, companionMessage]);
    }
  }

  function handleStopReply() {
    abortControllerRef.current?.abort();
  }

  const selectedConversation = conversations.find(
    (conversation) => conversation.id === selectedConversationId,
  );

  const visibleMessages: Message[] = streamingContent
    ? [
        ...messages,
        {
          id: STREAMING_MESSAGE_ID,
          conversacion_id: selectedConversationId ?? STREAMING_MESSAGE_ID,
          rol: 'companero',
          contenido: streamingContent,
          fecha: '',
        },
      ]
    : messages;

  const bodyClassName = selectedConversation
    ? `${styles.body} ${styles.hasConversation}`
    : styles.body;

  return (
    <div className={styles.page}>
      <ChatHeader companion={companion} onBack={onBack} />

      <div className={bodyClassName}>
        <div className={styles.sidebarArea}>
          <ConversationList
            conversations={conversations}
            selectedConversationId={selectedConversationId}
            isLoading={isLoading}
            isCreating={isCreating}
            onSelect={setSelectedConversationId}
            onCreate={handleCreateConversation}
          />
        </div>

        <main className={styles.content}>
          {selectedConversation ? (
            <>
              <button
                type="button"
                className={styles.mobileBackButton}
                onClick={() => setSelectedConversationId(null)}
              >
                ← Conversaciones
              </button>

              <div className={styles.messages}>
                <MessageList
                  messages={visibleMessages}
                  companion={companion}
                  isLoading={isLoadingMessages}
                />
              </div>

              {isStreaming && (
                <TypingIndicator companionName={companion.nombre} onStop={handleStopReply} />
              )}

              <MessageInput
                companionName={companion.nombre}
                isDisabled={isLoadingMessages || isStreaming}
                onSend={handleSendMessage}
              />
            </>
          ) : (
            <p className={styles.placeholder}>Elegí una conversación o empezá una nueva.</p>
          )}
        </main>
      </div>
    </div>
  );
}