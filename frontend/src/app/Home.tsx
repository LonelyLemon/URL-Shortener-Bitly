// frontend/src/app/Home.tsx
import React from 'react';
import { Link } from 'react-router-dom';
import { useChat } from '../features/chat/components/ChatProvider'; // Import useChat to check chat readiness

const Home: React.FC = () => {
  const { isChatReady } = useChat(); // Use isChatReady from ChatProvider

  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-64px)] bg-gray-100 text-gray-800 p-4">
      <h1 className="text-4xl font-bold mb-6">Welcome to AI Tutor Chat</h1>
      <p className="text-lg text-center mb-8 max-w-2xl">
        Start chatting with your personal AI tutor .
      </p>
      <Link
        to={isChatReady ? "/chat" : "#"}
        className={`bg-blue-600 text-white text-xl py-3 px-8 rounded-lg hover:bg-blue-700 transition-colors shadow-lg ${!isChatReady ? 'opacity-50 cursor-not-allowed' : ''}`}
        onClick={e => {
          if (!isChatReady) {
            e.preventDefault();
          }
        }}
      >
        Bắt đầu Chat
      </Link>
      {!isChatReady && (
        <p className="mt-4 text-red-500">Loading chat or waiting for authentication. Please wait...</p>
      )}
    </div>
  );
};

export default Home;
