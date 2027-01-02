export interface Conversation {
  id: number;
  titulo: string;
  usuario_id: number;
  companero_id: number;
  fecha_creacion: string;
}

export type MessageRole = 'usuario' | 'companero';

export interface Message {
  id: number;
  conversacion_id: number;
  rol: MessageRole;
  contenido: string;
  fecha: string;
}