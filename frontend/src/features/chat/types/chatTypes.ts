export type ChatCompletionMessageBase = {
  role: 'user' | 'assistant' | 'system'; 
  content: string;
};

export type ChatCompletionPayload = {
  messages: ChatCompletionMessageBase[];
};


export type ConversationBase = {
  title?: string;
  status?: string; 
};


export type ConversationCreatePayload = ConversationBase;


export type Conversation = ConversationBase & {
  id: string; 
  user_id: string; 
  created_at: string; 
  updated_at: string; 
};


export type MessageBase = {
  content_text: string | null; 
  sender_type: 'user' | 'ai'; 
  // file_url?: string | null; 
  // file_type?: string | null; 
};


export type MessageCreatePayload = MessageBase;


export type Message = MessageBase & {
  id: string;
  conversation_id: string; 
  created_at: string; 
  updated_at: string; 
};

// --- Specific Request Payloads for Frontend ---


export type CompletionRequestPayload = {
  user_input: string;
};


export type RenameConversationPayload = {
  new_title: string;
};


/** Search result shapes returned by /chats/search */
export interface SearchConversationHit {
  conversation: Conversation;
  rank: number;
}

export interface SearchMessageHit {
  message: Message;
  rank: number;
}

export interface SearchResponse {
  conversations: SearchConversationHit[];
  messages: SearchMessageHit[];
}

export interface Attachment {
  id: string;
  conversation_id: string;
  openai_file_id: string;
  filename: string;
  mime_type?: string | null;
  size_bytes?: number | null;
  created_at: string;
  updated_at: string;
}
