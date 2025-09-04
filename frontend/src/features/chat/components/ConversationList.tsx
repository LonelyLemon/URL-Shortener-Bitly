import React, { useState } from 'react';

import type { Conversation } from '../types/chatTypes'; 
import SearchBar from './SearchBar';
import SearchResults from './SearchResult';
// Update the import path if ChatProvider is in a different location or has a different filename
import { useChat } from './ChatProvider'; 


interface ConversationListProps {
  conversations: Conversation[];
  selectedConversationId: string | null;
  onSelectConversation: (id: string) => void;
}

const ConversationList: React.FC<ConversationListProps> = ({
  conversations,
  selectedConversationId,
  onSelectConversation,
}) => {
  const { createConversation, renameConversation, deleteConversation, loading, isStreaming } = useChat();
  const [newChatTitle, setNewChatTitle] = useState<string>('');
  const [editingConvId, setEditingConvId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState<string>('');

  const handleCreateNewConversation = async () => {
    if (loading || isStreaming) return;
    const title = newChatTitle.trim() || `New conversation ${new Date().toLocaleDateString()}`;
    await createConversation({ title });
    setNewChatTitle('');
  };

  const handleRenameClick = (conv: Conversation) => {
    setEditingConvId(conv.id);
    setEditTitle(conv.title ?? '');
  };

  const handleSaveRename = async (conversationId: string) => {
    if (!editTitle.trim() || loading || isStreaming) return;
    await renameConversation(conversationId, editTitle.trim());
    setEditingConvId(null);
    setEditTitle('');
  };

  const handleDeleteConversation = async (conversationId: string) => {
    if (loading || isStreaming) return;
    // Replace window.confirm with a custom modal in a production app
    if (window.confirm("Are you sure you want to delete this conversation?")) {
      await deleteConversation(conversationId);
    }
  };

  return (
    <div className="w-full md:w-1/4 bg-gray-100 p-4 border-r border-gray-200 flex flex-col rounded-l-lg shadow-md">
      <h4 className="text-lg font-semibold mb-4 text-gray-800">Conversation</h4>
      
      <SearchBar />
      <SearchResults />
      
      {/* New Chat Input */}
      <div className="mb-4 flex gap-2">
        <input
          type="text"
          value={newChatTitle}
          onChange={(e) => setNewChatTitle(e.target.value)}
          placeholder="New conversation title..."
          className="flex-1 p-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500"
          disabled={loading || isStreaming}
        />
        <button
          onClick={handleCreateNewConversation}
          className="bg-green-500 text-white py-2 px-4 rounded-md hover:bg-green-600 transition-colors shadow disabled:opacity-50"
          disabled={loading || isStreaming}
        >
          + New
        </button>
      </div>

      <div className="flex-grow overflow-y-auto custom-scrollbar">
        {conversations.length === 0 ? (
          <p className="text-gray-600 text-sm">No conversations yet.</p>
        ) : (
          <ul>
            {conversations.map((conv) => (
              <li key={conv.id} className="mb-2">
                {editingConvId === conv.id ? (
                  <div className="flex gap-2 items-center">
                    <input
                      type="text"
                      value={editTitle}
                      onChange={(e) => setEditTitle(e.target.value)}
                      className="flex-1 p-2 border border-blue-400 rounded-md shadow-sm"
                      disabled={loading || isStreaming}
                    />
                    <button
                      onClick={() => handleSaveRename(conv.id)}
                      className="bg-blue-500 text-white p-2 rounded-md hover:bg-blue-600 transition-colors shadow disabled:opacity-50"
                      disabled={loading || isStreaming || !editTitle.trim()}
                    >
                      Save
                    </button>
                    <button
                      onClick={() => setEditingConvId(null)}
                      className="bg-gray-400 text-white p-2 rounded-md hover:bg-gray-500 transition-colors shadow disabled:opacity-50"
                      disabled={loading || isStreaming}
                    >
                      Cancel
                    </button>
                  </div>
                ) : (
                  <div className="flex justify-between items-center bg-white p-3 rounded-md shadow hover:bg-gray-200 transition-colors">
                    <button
                      onClick={() => onSelectConversation(conv.id)}
                      className={`flex-1 text-left pr-2 truncate ${
                        conv.id === selectedConversationId
                          ? 'font-bold text-blue-700'
                          : 'text-gray-700'
                      }`}
                      disabled={loading || isStreaming}
                    >
                      {conv.title || `Conversation ${new Date(conv.created_at).toLocaleDateString()}`}
                    </button>
                    <div className="flex space-x-2">
                      <button
                        onClick={() => handleRenameClick(conv)}
                        className="text-gray-500 hover:text-blue-600 disabled:opacity-50"
                        disabled={loading || isStreaming}
                        title="Rename"
                      >
                        ✏️
                      </button>
                      <button
                        onClick={() => handleDeleteConversation(conv.id)}
                        className="text-gray-500 hover:text-red-600 disabled:opacity-50"
                        disabled={loading || isStreaming}
                        title="Delete"
                      >
                        🗑️
                      </button>
                    </div>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
};

export default ConversationList;
