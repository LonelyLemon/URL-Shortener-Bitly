import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../features/auth/hooks/useAuth';
import { useChat } from '../features/chat/components/ChatProvider';

const Home: React.FC = () => {
  const { user, accessToken } = useAuth();
  const { conversations, createAndComplete } = useChat();
  const isAuthenticated = !!user && !!accessToken;
  const navigate = useNavigate();
  const [userInput, setUserInput] = useState<string>('');

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    const message = userInput.trim();
    if (message && isAuthenticated) {
      try {
        await createAndComplete(
          message,
        );
        setUserInput('');
        navigate('/chat');
      } catch (error) {
        console.error('Failed to start conversation:', error);
      }
    }
  };

  const handleTextareaKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      e.currentTarget.form?.requestSubmit();
    }
  };

  const handleSelectConversation = (conversationId: string) => {
    navigate(`/chat/${conversationId}`);
  };

  if (!isAuthenticated) {
    // ...existing not authenticated code...
  }

  return (
    <div className="flex flex-col items-center justify-center min-h-[calc(100vh-64px)] bg-gray-100 text-gray-800 p-4">
      <h1 className="text-4xl font-bold mb-6">Welcome to Chatbot AI</h1>
      <div className="w-full max-w-4xl flex gap-8">
        {/* Left side: New chat form */}
        <div className="flex-1">
          <h2 className="text-2xl font-semibold mb-4">Start New Chat</h2>
          <form onSubmit={handleSendMessage} className="flex flex-col">
            <textarea
              value={userInput}
              onChange={(e) => setUserInput(e.target.value)}
              onKeyDown={handleTextareaKeyDown}
              className="w-full p-4 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none shadow-sm mb-4"
              placeholder="Enter your first message here..."
              rows={5}
            ></textarea>
            <button
              type="submit"
              className="bg-blue-600 text-white text-xl py-3 px-8 rounded-lg hover:bg-blue-700 transition-colors shadow-lg disabled:opacity-50 disabled:cursor-not-allowed"
              disabled={!userInput.trim()}
            >
              Start New Chat
            </button>
          </form>
        </div>

        {/* Right side: Recent conversations */}
        <div className="flex-1">
          <h2 className="text-2xl font-semibold mb-4">Recent Chats</h2>
          <div className="space-y-2">
            {conversations.length > 0 ? (
              conversations.map((conv) => (
                <button
                  key={conv.id}
                  onClick={() => handleSelectConversation(conv.id)}
                  className="w-full p-4 text-left border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <p className="font-medium">{conv.title || 'Untitled Conversation'}</p>
                  <p className="text-sm text-gray-500">
                    {new Date(conv.created_at).toLocaleDateString()}
                  </p>
                </button>
              ))
            ) : (
              <p className="text-gray-500">No recent conversations</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;