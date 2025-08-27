import React from 'react';
import type { Message } from '../types/chatTypes';

interface MessageDisplayProps {
  message: Message;
}

const MessageDisplay: React.FC<MessageDisplayProps> = ({ message }) => {
  const isUser = message.sender_type === 'user';
  const messageClass = isUser ? 'bg-blue-500 text-white self-end' : 'bg-gray-200 text-gray-800 self-start';
  const textAlignment = isUser ? 'text-right' : 'text-left';

  return (
    <div className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-2`}>
      <div className={`p-3 rounded-lg max-w-[70%] shadow-md ${messageClass}`}>
        <p className={`text-sm ${textAlignment}`} style={{ whiteSpace: 'pre-wrap' }}>
          {message.content_text}
        </p>
        <p className="text-xs mt-1 opacity-75">
          {new Date(message.created_at).toLocaleTimeString()}
        </p>
      </div>
    </div>
  );
};

export default MessageDisplay;
