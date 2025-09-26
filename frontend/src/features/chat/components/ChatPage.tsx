import React, { useRef, useEffect, useState } from 'react';


import { useChat } from './ChatProvider';
import ConversationList from './ConversationList';
import MessageDisplay from './MessageDisplay';
import MarkdownMessage from './MarkdownMessage';
import AttachmentPanel from './AttachmentPanel';


const ChatPage: React.FC = () => {
  const {
    conversations,
    selectedConversationId,
    messages,
    loading,
    isStreaming,
    streamingContent,
    selectConversation,
    sendMessage,

    attachments,
    uploadConversationFiles,
    removeAttachment,
    refreshAttachments,
  } = useChat();

  const chatHistoryRef = useRef<HTMLDivElement>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [showFiles, setShowFiles] = useState(false);

  // useEffect(() => {
  //   if (selectedConversationId) {
  //     selectConversation(selectedConversationId);
  //   } else {
  //     selectConversation(null);
  //     if (conversations.length > 0) {
  //       selectConversation(conversations[0].id);
  //     }
  //   }

  // }, [selectedConversationId, selectConversation, conversations]);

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

  const handleAttachClick = () => {
    if (!selectedConversationId || loading || isStreaming) return;
    fileInputRef.current?.click();
  };

  const handleFilesChosen: React.ChangeEventHandler<HTMLInputElement> = async (e) => {
    const inputElement = e.currentTarget;
    const selectedFiles = Array.from(inputElement.files || []);
    if (!selectedConversationId || selectedFiles.length === 0) return;

    inputElement.value = "";
    
    await uploadConversationFiles(selectedConversationId, selectedFiles);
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
              {attachments.length > 0 && (
                <div className="mb-3 flex flex-wrap gap-2">
                  {attachments.map(att => (
                    <span key={att.id} className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-gray-200 text-gray-800 text-xs">
                      <span title={att.filename} className="truncate max-w-[180px]">{att.filename}</span>
                      <button
                        className="text-red-600 hover:text-red-800"
                        disabled={loading || isStreaming}
                        onClick={() => removeAttachment(selectedConversationId, att.id)}
                        title="Remove"
                      >
                        ✕
                      </button>
                    </span>
                  ))}
                </div>
              )}
              {sortedMessages.map((msg) => (
                <MessageDisplay key={msg.id} message={msg} />
              ))}
              {isStreaming && streamingContent && (
                <div className="flex justify-start mb-2 animate-pulse">
                  <div className="bg-purple-200 text-purple-800 p-3 rounded-lg max-w-[70%] shadow-md">
                    <MarkdownMessage 
                      text={streamingContent}
                      className='prose prose-sm max-w-none prose-pre:!bg-transparent'
                    />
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
          <input
            ref={fileInputRef}
            type="file"
            className="hidden"
            multiple
            onChange={handleFilesChosen}
          />

          <button
            type="button"
            onClick={handleAttachClick}
            className="bg-gray-200 text-gray-800 py-3 px-4 rounded-lg hover:bg-gray-300 transition-colors shadow disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={!selectedConversationId || isStreaming || loading}
            title="Attach files"
          >
            📎 Attach
          </button>

          <button
            type="button"
            onClick={() => setShowFiles(true)}
            className="bg-white border border-gray-300 text-gray-800 py-3 px-4 rounded-lg hover:bg-gray-100 transition-colors shadow disabled:opacity-50 disabled:cursor-not-allowed"
            disabled={!selectedConversationId}
            title="View files"
          >
            View files {attachments.length > 0 ? `(${attachments.length})` : ""}
          </button>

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
      <AttachmentPanel
        isOpen={showFiles}
        onClose={() => setShowFiles(false)}
        conversationId={selectedConversationId}
        attachments={attachments}
        refreshAttachments={refreshAttachments}
        removeAttachment={removeAttachment}
      />
    </div>
  );
};

export default ChatPage;
