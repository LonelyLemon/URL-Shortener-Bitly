import type {
  Conversation,
  Message,
  ConversationCreatePayload,
  CompletionRequestPayload,
  SearchResponse,
  Attachment
} from '../types/chatTypes'; 
import { api } from '../../auth/api/authApi';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
const CHAT_API_PATH = "/chats"; 

const getAuthToken = (): string | null => {
  return localStorage.getItem('access_token');
};

const getHeaders = (contentType: string = 'application/json') => {
  const token = getAuthToken();
  const headers: HeadersInit = {
    'Content-Type': contentType,
  };
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

// --- Conversations API ---

export const getConversations = async (): Promise<Conversation[]> => {
  const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/`, { 
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch conversations: ${response.statusText}`);
  }
  return response.json();
};


export const createConversation = async (payload: ConversationCreatePayload): Promise<Conversation> => {
  const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/createConversation`, { 
    method: 'POST',
    headers: getHeaders(),
    body: JSON.stringify(payload),
  });
  if (!response.ok) {
    throw new Error(`Failed to create conversation: ${response.statusText}`);
  }
  return response.json();
};

export const renameConversation = async (
  conversationId: string,
  newTitle: string
): Promise<Conversation> => {
  const formData = new URLSearchParams();
  formData.append('new_title', newTitle); 

  const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/${conversationId}/rename`, { 
    method: 'PUT',
    headers: getHeaders('application/x-www-form-urlencoded'), 
    body: formData.toString(), 
  });
  if (!response.ok) {
    throw new Error(`Failed to rename conversation ${conversationId}: ${response.statusText}`);
  }
  return response.json();
};


export const deleteConversation = async (conversationId: string): Promise<void> => {
  const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/${conversationId}`, { 
    method: 'DELETE',
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error(`Failed to delete conversation ${conversationId}: ${response.statusText}`);
  }
};

// --- Messages API ---

export const getMessagesByConversationId = async (conversationId: string): Promise<Message[]> => {
  const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/${conversationId}/messages`, { 
    headers: getHeaders(),
  });
  if (!response.ok) {
    throw new Error(`Failed to fetch messages for conversation ${conversationId}: ${response.statusText}`);
  }
  return response.json();
};

// Export the streaming completion function
export const streamChatCompletion = async (
  conversationId: string,
  payload: CompletionRequestPayload,
  onNewChunk: (chunk: string) => void,
  onError: (error: Error) => void,
  onComplete: () => void
) => {
  try {
    const formData = new FormData();
    formData.append('user_input', payload.user_input); 
    

    const token = getAuthToken();
    if (!token) {
        throw new Error("Authentication token is missing.");
    }

    const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/${conversationId}/completion`, { 
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
      },
      body: formData, 
    });

    if (!response.ok || !response.body) {
      const errorBody = await response.text();
      throw new Error(`HTTP error! status: ${response.status}. Details: ${errorBody}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let done = false;

    while (!done) {
      const { value, done: readerDone } = await reader.read();
      done = readerDone;
      const chunk = decoder.decode(value, { stream: !done });
      onNewChunk(chunk);
    }
    onComplete();
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  } catch (error: any) {
    console.error("Error streaming chat completion:", error);
    onError(error);
  }
};

export const searchChats = async (query: string, limit = 20, offset = 0): Promise<SearchResponse> => {
  const response = await api.get(`${CHAT_API_PATH}/search`, {
    params: { query, limit, offset },
    withCredentials: true,
  });
  return response.data as SearchResponse;
};

export const uploadConversationFile = async (conversationId: string, file: File): Promise<Attachment> => {
  const form = new FormData();
  form.append('file', file);

  const response = await api.post(`${CHAT_API_PATH}/${conversationId}/files`, form, {
    withCredentials: true,
  });
  return response.data;
};

export const listConversationFiles = async (conversationId: string) => {
  const response = await api.get(`${CHAT_API_PATH}/${conversationId}/files`, {
    withCredentials: true,
  });
  if (response.status < 200 || response.status >= 300) throw new Error(`List files failed: ${response.statusText}`);
  return response.data;
};

export const deleteConversationFile = async (conversationId: string, attachmentId: string) => {
  const response = await api.delete(`${CHAT_API_PATH}/${conversationId}/files/${attachmentId}`, {
    withCredentials: true,
  });
  if (response.status < 200 || response.status >= 300) throw new Error(`Delete file failed: ${response.statusText}`);
};


export const createAndCompleteConversation = async (
  userInput: string,
  onNewChunk: (chunk: string) => void,
  onError: (error: Error) => void,
  onComplete: () => void
) => {
  try {
    const formData = new FormData();
    formData.append('user_input', userInput);

    const token = getAuthToken();
    if (!token) {
      throw new Error("Authentication token is missing.");
    }

    const response = await fetch(`${API_BASE_URL}${CHAT_API_PATH}/createAndComplete`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
      },
      body: formData,
    });

    if (!response.ok || !response.body) {
      const errorBody = await response.text();
      throw new Error(`HTTP error! status: ${response.status}. Details: ${errorBody}`);
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder('utf-8');
    let done = false;

    while (!done) {
      const { value, done: readerDone } = await reader.read();
      done = readerDone;
      const chunk = decoder.decode(value, { stream: !done });
      onNewChunk(chunk);
    }
    onComplete();
  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  } catch (error: any) {
    console.error("Error in createAndComplete:", error);
    onError(error);
  }
};