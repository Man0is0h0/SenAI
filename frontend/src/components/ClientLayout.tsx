'use client';

import React from 'react';
import { usePathname } from 'next/navigation';
import Navbar from './Navbar';
import Providers from './Providers';
import { DemoProvider, useDemo } from '../context/DemoContext';

function ClientLayoutContent({ children }: { children: React.ReactNode }) {
  const { isConnected, isDemoMode, setIsDemoMode } = useDemo();
  const pathname = usePathname();
  const isInboxPage = pathname === '/';

  return (
    <div className={`bg-slate-50 min-h-screen text-slate-900 flex flex-col selection:bg-indigo-500/30 selection:text-slate-900 ${
      isInboxPage ? 'lg:h-screen lg:overflow-hidden' : ''
    }`}>
      <Navbar
        isConnected={isConnected}
        isDemoMode={isDemoMode}
        setIsDemoMode={setIsDemoMode}
      />
      <main className={`flex-1 flex flex-col max-w-7xl w-full mx-auto p-4 sm:p-6 lg:p-8 gap-6 min-h-0 ${
        isInboxPage ? 'lg:overflow-hidden' : ''
      }`}>
        {children}
      </main>
    </div>
  );
}

export default function ClientLayout({ children }: { children: React.ReactNode }) {
  return (
    <Providers>
      <DemoProvider>
        <ClientLayoutContent>{children}</ClientLayoutContent>
      </DemoProvider>
    </Providers>
  );
}
