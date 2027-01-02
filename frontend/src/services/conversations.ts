import data from '../mocks/data.json';
import type { Conversation, Message, MessageRole } from '../types/conversation';

const MOCK_DELAY_MS = 300;
const CURRENT_USER_ID = 2;
const NEW_CONVERSATION_TITLE = 'Nueva conversación';

const conversations = data.conversaciones as Conversation[];
const messages = data.mensajes as Message[];

let nextConversationId = Math.max(...conversations.map((conversation) => conversation.id)) + 1;
let nextMessageId = Math.max(...messages.map((message) => message.id)) + 1;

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

export async function createConversation(companionId: number): Promise<Conversation> {
  await wait(MOCK_DELAY_MS);

  const newConversation: Conversation = {
    id: nextConversationId,
    titulo: NEW_CONVERSATION_TITLE,
    usuario_id: CURRENT_USER_ID,
    companero_id: companionId,
    fecha_creacion: new Date().toISOString(),
  };

  nextConversationId += 1;
  conversations.push(newConversation);

  return newConversation;
}

export async function addMessage(
  conversationId: number,
  role: MessageRole,
  content: string,
): Promise<Message> {
  const newMessage: Message = {
    id: nextMessageId,
    conversacion_id: conversationId,
    rol: role,
    contenido: content,
    fecha: new Date().toISOString(),
  };

  nextMessageId += 1;
  messages.push(newMessage);

  return newMessage;
}