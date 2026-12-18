import data from '../mocks/data.json';
import type { Companion } from '../types/companion';

const MOCK_DELAY_MS = 500;

export function getActiveCompanions(): Promise<Companion[]> {
  const companions = data.companeros as Companion[];
  const activeCompanions = companions.filter((companion) => companion.activo);

  return new Promise((resolve) => {
    setTimeout(() => resolve(activeCompanions), MOCK_DELAY_MS);
  });
}