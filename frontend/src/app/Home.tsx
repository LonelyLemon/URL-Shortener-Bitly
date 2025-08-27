import React from 'react';
import { Link } from 'react-router-dom';
import { useAuth } from '../features/auth/hooks/useAuth';

const Home: React.FC = () => {
  const { user, accessToken } = useAuth();
  const isAuthenticated = !!user && !!accessToken;

  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-64px)] bg-gray-100 text-gray-800 p-4">
      <h1 className="text-4xl font-bold mb-6">Welcome to AI Tutor Chat</h1>
      <p className="text-lg text-center mb-8 max-w-2xl">
        Start chatting with your personal AI tutor.
      </p>
      <Link
        to={isAuthenticated ? "/chat" : "/login"}
        className="bg-blue-600 text-white text-xl py-3 px-8 rounded-lg hover:bg-blue-700 transition-colors shadow-lg"
      >
        Start Conversation
      </Link>
      {!isAuthenticated && (
        <p className="mt-4 text-red-500">
          You're not signed in yet. Please log in to start chatting.
        </p>
      )}
    </div>
  );
};

export default Home;
