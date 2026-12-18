import { useState } from 'react';
import Companions from './pages/Companions/Companions';
import type { Companion } from './types/companion';

export default function App() {
  const [selectedCompanion, setSelectedCompanion] = useState<Companion | null>(null);

  if (selectedCompanion) {
    return (
      <main>
        <p>Chat con {selectedCompanion.nombre} (próximamente)</p>
        <button type="button" onClick={() => setSelectedCompanion(null)}>
          Volver
        </button>
      </main>
    );
  }

  return <Companions onSelectCompanion={setSelectedCompanion} />;
}