export interface Companion {
  id: number;
  nombre: string;
  cargo: string;
  edad: number;
  avatar: string | null;
  caracter: string;
  tono: string;
  reglas: string;
  instrucciones_extra: string | null;
  modelo: string;
  temperatura: number;
  max_tokens: number;
  activo: boolean;
  responsable_id: number;
  fecha_creacion: string;
}