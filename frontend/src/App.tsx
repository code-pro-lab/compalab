import { useState } from 'react';
import Chat from './pages/Chat/Chat';
import Companions from './pages/Companions/Companions';
import type { Companion } from './types/companion';

export default function App() {
  const [selectedCompanion, setSelectedCompanion] = useState<Companion | null>(null);

  if (selectedCompanion) {
    return <Chat companion={selectedCompanion} onBack={() => setSelectedCompanion(null)} />;
  }

  return <Companions onSelectCompanion={setSelectedCompanion} />;
}