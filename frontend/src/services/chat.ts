const CHARACTER_DELAY_MS = 25;

const MOCK_REPLIES = [
  '¡Buena pregunta! Te lo explico paso a paso.\n\nPrimero, pensá en el problema como algo pequeño.\nDespués, andá sumando detalles de a poco.',
  'Entiendo lo que preguntás.\n\nLa idea **principal** es esta: dividir el problema en partes más chicas y resolver una por vez.',
  'Claro, con gusto te ayudo.\n\nSi algo no queda claro, preguntame de nuevo y lo vemos con otro ejemplo.',
];

function wait(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}

function getRandomReply(): string {
  const randomIndex = Math.floor(Math.random() * MOCK_REPLIES.length);
  return MOCK_REPLIES[randomIndex];
}

export async function streamMockReply(
  userMessage: string,
  onChunk: (chunk: string) => void,
  signal: AbortSignal,
): Promise<void> {
  const reply = `Recibí tu mensaje: "${userMessage}".\n\n${getRandomReply()}`;

  for (const character of reply) {
    if (signal.aborted) {
      return;
    }

    await wait(CHARACTER_DELAY_MS);
    onChunk(character);
  }
}