import React, { useRef, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { useChat } from './ChatProvider';
import ConversationList from './ConversationList';
import MessageDisplay from './MessageDisplay';


const ChatPage: React.FC = () => {
  const { conversationId } = useParams();
  const { conversations, selectedConversationId, messages, loading, isStreaming, streamingContent, selectConversation, sendMessage } = useChat();

  const chatHistoryRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (conversationId) {
      selectConversation(conversationId);
    } else {
      selectConversation(null);
      if (conversations.length > 0) {
        selectConversation(conversations[0].id);
      }
    }

  }, [conversationId, selectConversation, conversations]);

  useEffect(() => {
    if (chatHistoryRef.current) {
      chatHistoryRef.current.scrollTop = chatHistoryRef.current.scrollHeight;
    }
  }, [messages, streamingContent]);

  const handleSendMessage = async (e: React.FormEvent) => {
    e.preventDefault();
    const form = e.currentTarget as HTMLFormElement;
    const userInputElement = form.elements.namedItem('user_input') as HTMLTextAreaElement;
    const userInput = userInputElement.value.trim();
    userInputElement.value = '';

    if (!userInput || !selectedConversationId) {
      return;
    }
    await sendMessage(selectedConversationId, userInput);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      e.currentTarget.form?.requestSubmit();
    }
  };

  const sortedMessages = messages.slice().sort((a, b) => new Date(a.created_at).getTime() - new Date(b.created_at).getTime());

  if (loading && !isStreaming && messages.length === 0 && conversations.length === 0) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100 text-gray-800">
        <p className="text-lg">loading...</p>
      </div>
    );
  }

  return (
    <div className="flex h-screen bg-gray-100">
      <ConversationList
        conversations={conversations}
        selectedConversationId={selectedConversationId}
        onSelectConversation={selectConversation}
      />
      <div className="flex flex-1 flex-col p-4 bg-gray-50">
        <div ref={chatHistoryRef} className="flex-1 overflow-y-auto p-4 border rounded-lg bg-white shadow-inner">
          {selectedConversationId ? (
            <>
              {sortedMessages.map((msg) => (
                <MessageDisplay key={msg.id} message={msg} />
              ))}
              {isStreaming && streamingContent && (
                <div className="flex justify-start mb-2 animate-pulse">
                  <div className="bg-purple-200 text-purple-800 p-3 rounded-lg max-w-[70%] shadow-md">
                    <p className="text-sm">AI: {streamingContent}</p>
                    <p className="text-xs mt-1 opacity-75">Responding...</p>
                  </div>
                </div>
              )}
            </>
          ) : (
            <div className="flex items-center justify-center h-full text-gray-400">
              <p>Please select or create a conversation to start.</p>
            </div>
          )}
        </div>

        <form onSubmit={handleSendMessage} className="flex gap-2 mt-4">
          <textarea
            name="user_input"
            className="flex-1 p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none shadow-sm"
            placeholder="Type your message here..."
            rows={3}
            disabled={!selectedConversationId || isStreaming || loading}
            onKeyDown={handleKeyDown}
          ></textarea>
          <button
            type="submit"
            className="bg-blue-600 text-white py-3 px-6 rounded-lg hover:bg-blue-700 transition-colors shadow-md disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={!selectedConversationId || isStreaming || loading}
          >
            Send
          </button>
        </form>
      </div>
    </div>
  );
};

export default ChatPage;
