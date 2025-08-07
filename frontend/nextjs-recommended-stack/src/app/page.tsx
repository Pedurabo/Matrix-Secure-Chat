'use client';

import React from 'react';
import ChatInterface from '../components/ChatInterface';

export default function Home() {
  return (
    <main className="h-screen">
      <ChatInterface apiUrl={process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'} />
    </main>
  );
} 