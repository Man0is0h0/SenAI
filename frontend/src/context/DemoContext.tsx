'use client';

import React, { createContext, useContext, useState } from 'react';
import { WebSocketEvent } from '../types';
import { useWebSocket } from '../hooks/useWebSocket';

interface DemoContextType {
  isConnected: boolean;
  isDemoMode: boolean;
  setIsDemoMode: (val: boolean) => void;
  lastWsEvent: WebSocketEvent | null;
}

const DemoContext = createContext<DemoContextType | undefined>(undefined);

export function DemoProvider({ children }: { children: React.ReactNode }) {
  const [isDemoMode, setIsDemoMode] = useState(true);
  const [lastWsEvent, setLastWsEvent] = useState<WebSocketEvent | null>(null);

  const { isConnected } = useWebSocket((event) => {
    setLastWsEvent(event);
  });

  return (
    <DemoContext.Provider value={{ isConnected, isDemoMode, setIsDemoMode, lastWsEvent }}>
      {children}
    </DemoContext.Provider>
  );
}

export function useDemo() {
  const context = useContext(DemoContext);
  if (!context) {
    throw new Error('useDemo must be used within a DemoProvider');
  }
  return context;
}
