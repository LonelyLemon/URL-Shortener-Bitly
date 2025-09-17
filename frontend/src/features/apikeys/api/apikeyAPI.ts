import type {
    APIKeyCreateResponse,
    APIKeyListResponse,
    APIKeyDeleteResponse,
    ChatRequestPayload,
    ChatCompletionResponse,
} from '../types/apikeyTypes';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || "/api";
const APIKEY_PATH = "/apikeys";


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

// --- API Keys API ---

export const createAPIKey = async (): Promise<APIKeyCreateResponse> => {
  const response = await fetch(`${API_BASE_URL}${APIKEY_PATH}/`, {
    method: 'POST',
    headers: getHeaders(),
  });
  
  if (!response.ok) {
    throw new Error(`Failed to create API key: ${response.statusText}`);
  }
  
  return response.json();
};

export const listAPIKeys = async (): Promise<APIKeyListResponse[]> => {
  const response = await fetch(`${API_BASE_URL}${APIKEY_PATH}/`, {
    headers: getHeaders(),
  });
  
  if (!response.ok) {
    throw new Error(`Failed to fetch API keys: ${response.statusText}`);
  }
  
  return response.json();
};

export const deleteAPIKey = async (apiKeyId: string): Promise<APIKeyDeleteResponse> => {
  const response = await fetch(`${API_BASE_URL}${APIKEY_PATH}/${apiKeyId}`, {
    method: 'DELETE',
    headers: getHeaders(),
  });
  
  if (!response.ok) {
    throw new Error(`Failed to delete API key: ${response.statusText}`);
  }
  
  return response.json();
};

// --- Chat API using API Key ---

export const chatWithAPIKeyCompletion = async (
  payload: ChatRequestPayload,
  apiKey: string
): Promise<ChatCompletionResponse> => {
  const formData = new FormData();
  formData.append('prompt', payload.prompt);

  const response = await fetch(`${API_BASE_URL}${APIKEY_PATH}/chat/completion`, {
    method: 'POST',
    headers: {
      'X-API-Key': apiKey,
    },
    body: formData,
  });
  
  if (!response.ok) {
    throw new Error(`Failed to chat with API key: ${response.statusText}`);
  }
  
  return response.json();
};

export const chatWithAPIKeyStream = async (
  payload: ChatRequestPayload,
  apiKey: string,
  onChunk: (chunk: string) => void,
  onError: (error: Error) => void,
  onComplete: () => void
): Promise<void> => {
  try {
    const formData = new FormData();
    formData.append('prompt', payload.prompt);

    const response = await fetch(`${API_BASE_URL}${APIKEY_PATH}/chat/stream`, {
      method: 'POST',
      headers: {
        'X-API-Key': apiKey,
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
      onChunk(chunk);
    }
    
    onComplete();
  } catch (error: any) {
    console.error("Error streaming with API key:", error);
    onError(error);
  }
};
