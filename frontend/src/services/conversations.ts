import data from '../mocks/data.json';
import type { Conversation, Message } from '../types/conversation';

const MOCK_DELAY_MS = 300;
const CURRENT_USER_ID = 2;

const conversations = data.conversaciones as Conversation[];
const messages = data.mensajes as Message[];

function wait(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

export async function getConversationsByCompanion(companionId: number): Promise<Conversation[]> {
  await wait(MOCK_DELAY_MS);

  return conversations
    .filter((conversation) => conversation.usuario_id === CURRENT_USER_ID)
    .filter((conversation) => conversation.companero_id === companionId)
    .sort((a, b) => b.fecha_creacion.localeCompare(a.fecha_creacion));
}

export async function getMessagesByConversation(conversationId: number): Promise<Message[]> {
  await wait(MOCK_DELAY_MS);

  return messages.filter((message) => message.conversacion_id === conversationId);
}