import React, {
  createContext,
  useState,
  useEffect,
  useContext,
  useCallback,
  useRef,
} from 'react';
import type { ReactNode } from 'react';

import { useLocation } from 'react-router-dom';


import type {
  Conversation,
  Message,
  ConversationCreatePayload,
  CompletionRequestPayload,
  SearchResponse,
  Attachment
} from '../types/chatTypes';

import {
  getConversations,
  createConversation as apiCreateConversation,
  renameConversation as apiRenameConversation,
  deleteConversation as apiDeleteConversation,
  getMessagesByConversationId,
  streamChatCompletion,
  searchChats as apiSearchChats,

  uploadConversationFile,
  listConversationFiles,
  deleteConversationFile,
  createAndCompleteConversation
} from '../api/chatAPI';

import { useAuth } from '../../auth/hooks/useAuth';

interface ChatContextType {
  conversations: Conversation[];
  selectedConversationId: string | null;
  messages: Message[];
  loading: boolean;
  error: string | null;
  isChatReady: boolean;
  isStreaming: boolean;
  streamingContent: string;

  searchQuery: string;
  searchLoading: boolean;
  searchResults: SearchResponse | null;


  attachments: Attachment[];
  refreshAttachments: (conversationId: string) => Promise<void>;
  uploadConversationFiles: (conversationId: string, files: FileList | File[]) => Promise<void>;
  removeAttachment: (conversationId: string, attachmentId: string) => Promise<void>;


  createAndComplete: (userInput: string) => Promise<void>;

  selectConversation: (id: string | null) => void;
  createConversation: (payload: ConversationCreatePayload) => Promise<Conversation | undefined>;
  renameConversation: (conversationId: string, newTitle: string) => Promise<Conversation | undefined>;
  deleteConversation: (conversationId: string) => Promise<void>;
  sendMessage: (conversationId: string, userInput: string) => Promise<void>;

  runSearch: (query: string) => Promise<void>;
  clearSearch: () => void;
}

const ChatContext = createContext<ChatContextType | undefined>(undefined);

// eslint-disable-next-line react-refresh/only-export-components
export const useChat = () => {
  const context = useContext(ChatContext);
  if (context === undefined) {
    throw new Error('useChat must be used within a ChatProvider');
  }
  return context;
};

export const ChatProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
  const { user, accessToken, logout } = useAuth();
  const isAuthenticated = !!user && !!accessToken;

  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [selectedConversationId, setSelectedConversationId] = useState<string | null>(null);
  const [messages, setMessages] = useState<Message[]>([]);
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [isStreaming, setIsStreaming] = useState<boolean>(false);
  const [streamingContent, setStreamingContent] = useState<string>('');

  const [searchQuery, setSearchQuery] = useState<string>('');
  const [searchLoading, setSearchLoading] = useState<boolean>(false);
  const [searchResults, setSearchResults] = useState<SearchResponse | null>(null);

  const [attachments, setAttachments] = useState<Attachment[]>([]);

  const isInitialLoadRef = useRef(true);

  // eslint-disable-next-line @typescript-eslint/no-explicit-any
  const handleApiError = useCallback((err: any) => {
    console.error("API Error in ChatProvider:", err);
    let errorMessage = err.message || 'An unknown error occurred.';
    if (errorMessage.includes('Authentication token not found') || errorMessage.includes('401') || errorMessage.includes('403')) {
      errorMessage = 'Session expired. Please log in again.';
      logout();
    }
    setError(errorMessage);
  }, [logout]);

  const runSearch = useCallback(async (query: string) => {
    setSearchQuery(query);
    const q = query.trim();
    if (!q) {
      setSearchResults(null);
      return;
    }
    setSearchLoading(true);
    try {
      const results = await apiSearchChats(q, 20, 0);
      setSearchResults(results);
    } catch (err) {
      handleApiError(err);
      setSearchResults(null);
    } finally {
      setSearchLoading(false);
    }
  }, [handleApiError]);

  const clearSearch = useCallback(() => {
    setSearchQuery('');
    setSearchResults(null);
    setSearchLoading(false);
  }, []);

  const selectConversation = useCallback((id: string | null) => {
    setSelectedConversationId(id);
    setError(null);
    clearSearch();
  }, [clearSearch]);

  const fetchConversations = useCallback(async () => {
    if (!isAuthenticated) return;
    try {
      const convs = await getConversations();
      setConversations(convs);
      if (isInitialLoadRef.current) {
        isInitialLoadRef.current = false;
        if (!selectedConversationId && convs.length > 0) {
          setSelectedConversationId(convs[0].id);
        }
      }
      return convs;
    } catch (err) {
      handleApiError(err);
    }
  }, [isAuthenticated, handleApiError, selectedConversationId]);

  const fetchMessages = useCallback(async () => {
    if (!selectedConversationId) {
      setMessages([]);
      return;
    }
    setLoading(true);
    try {
      const fetchedMessages = await getMessagesByConversationId(selectedConversationId);
      setMessages(fetchedMessages);
    } catch (err) {
      handleApiError(err);
    } finally {
      setLoading(false);
    }
  }, [selectedConversationId, handleApiError]);

  useEffect(() => {
    fetchConversations();
  }, [fetchConversations]);

  const location = useLocation();

  useEffect(() => {
    const state = location.state as { initialMessage?: string };
    if (state?.initialMessage) {
      fetchConversations(); // Refresh conversations after initial message
    }
  }, [location, fetchConversations]);

  useEffect(() => {
    fetchMessages();
  }, [fetchMessages]);

  const refreshAttachments = useCallback(async (conversationId: string) => {
    if (!conversationId) { setAttachments([]); return; }
    try {
      const rows = await listConversationFiles(conversationId);
      setAttachments(rows);
    } catch (err) {
      handleApiError(err);
      setAttachments([]);
    }
  }, [handleApiError]);

  useEffect(() => {
    if (selectedConversationId) {
      refreshAttachments(selectedConversationId);
    } else {
      setAttachments([]);
    }
  }, [selectedConversationId, refreshAttachments]);

  const uploadConversationFiles = useCallback(async (conversationId: string, files: FileList | File[]) => {
    if (!conversationId) return;
    setLoading(true);
    try {
      const arr = Array.from(files);
      for (const f of arr) {
        await uploadConversationFile(conversationId, f);
      }
      await refreshAttachments(conversationId);
    } catch (err) {
      handleApiError(err);
    } finally {
      setLoading(false);
    }
  }, [handleApiError, refreshAttachments]);

  const removeAttachment = useCallback(async (conversationId: string, attachmentId: string) => {
    if (!conversationId) return;
    setLoading(true);
    try {
      await deleteConversationFile(conversationId, attachmentId);
      await refreshAttachments(conversationId);
    } catch (err) {
      handleApiError(err);
    } finally {
      setLoading(false);
    }
  }, [handleApiError, refreshAttachments]);

  const createConversation = useCallback(async (payload: ConversationCreatePayload) => {
    try {
      const newConv = await apiCreateConversation(payload);
      setConversations(prev => [newConv, ...prev]);
      selectConversation(newConv.id);
      return newConv;
    } catch (err) {
      handleApiError(err);
    }
  }, [handleApiError, selectConversation]);

  const renameConversation = useCallback(async (conversationId: string, newTitle: string) => {
    try {
      const renamedConv = await apiRenameConversation(conversationId, newTitle);
      setConversations(prev => prev.map(conv => conv.id === conversationId ? { ...conv, title: renamedConv.title } : conv));
      return renamedConv;
    } catch (err) {
      handleApiError(err);
    }
  }, [handleApiError]);

  const deleteConversation = useCallback(async (conversationId: string) => {
    try {
      await apiDeleteConversation(conversationId);
      setConversations(prev => prev.filter(conv => conv.id !== conversationId));
      if (selectedConversationId === conversationId) {
        setSelectedConversationId(null);
        setMessages([]);
      }
    } catch (err) {
      handleApiError(err);
    }
  }, [selectedConversationId, handleApiError]);

  const sendMessage = useCallback(async (conversationId: string, userInput: string) => {
    if (isStreaming) return;
    setLoading(true);
    setError(null);
    setIsStreaming(true);

    const newUserMessage = {
      id: `temp-${Date.now()}-user`,
      conversation_id: conversationId,
      content_text: userInput,
      // eslint-disable-next-line @typescript-eslint/prefer-as-const
      sender_type: 'user' as 'user',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    const newStreamingMessage = {
      id: `temp-${Date.now()}-ai`,
      conversation_id: conversationId,
      content_text: '',
      // eslint-disable-next-line @typescript-eslint/prefer-as-const
      sender_type: 'ai' as 'ai',
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };

    // Add temporary user and AI messages to state for immediate display
    setMessages(prev => [...prev, newUserMessage, newStreamingMessage]);

    const payload: CompletionRequestPayload = {
      user_input: userInput,
    };

    try {
      await streamChatCompletion(
        conversationId,
        payload,
        (chunk: string) => {
          // Update streaming content
          setStreamingContent((prev: string) => prev + chunk);
        },
        (error: Error) => {
          handleApiError(error);
          setIsStreaming(false);
          setStreamingContent('');
          setMessages((prev: Message[]) => prev.filter((msg: Message) => msg.id !== newUserMessage.id && msg.id !== newStreamingMessage.id));
        },
        async (): Promise<void> => {
          // After streaming is complete, fetch the official data from the backend
          await Promise.all([
        fetchConversations(),
        fetchMessages(),
          ]);
          setIsStreaming(false);
          setStreamingContent('');
        }
      );
    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    } catch (err: any) {
      handleApiError(err);
      // Remove temporary messages on error
      setMessages(prev => prev.filter(msg => msg.id !== newUserMessage.id && msg.id !== newStreamingMessage.id));
      setIsStreaming(false);
      setStreamingContent('');
    } finally {
      setLoading(false);
    }
  // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [selectedConversationId, isStreaming, handleApiError, fetchConversations, fetchMessages]);

  const createAndComplete = useCallback(async (userInput: string) => {
  if (isStreaming) return;
  setLoading(true);
  setError(null);
  setIsStreaming(true);

  try {
    await createAndCompleteConversation(
      userInput,
      (chunk: string) => {
        setStreamingContent((prev: string) => prev + chunk);
      },
      (error: Error) => {
        handleApiError(error);
        setIsStreaming(false);
        setStreamingContent('');
      },
      async () => {
        const convs = await fetchConversations();
        if (convs && convs.length > 0) {
          setSelectedConversationId(convs[0].id);
        }
        setIsStreaming(false);
        setStreamingContent('');
      }
    );
  } catch (err) {
    handleApiError(err);
    setIsStreaming(false);
    setStreamingContent('');
  } finally {
    setLoading(false);
  }
}, [isStreaming, handleApiError, fetchConversations]);

  const contextValue: ChatContextType = {
    conversations,
    selectedConversationId,
    messages,
    loading,
    error,
    isChatReady: isAuthenticated && !loading,
    isStreaming,
    streamingContent,

    searchQuery,
    searchLoading,
    searchResults,

    selectConversation,
    createConversation,
    renameConversation,
    deleteConversation,
    sendMessage,

    runSearch,
    clearSearch,

    attachments,
    refreshAttachments,
    uploadConversationFiles,
    removeAttachment,

    createAndComplete,
  };

  if (!isAuthenticated && user === undefined) {
    return (
      <div className="flex items-center justify-center min-h-screen bg-gray-100 text-gray-800">
        <p className="text-lg">Checking authentication...</p>
      </div>
    );
  }

  return (
    <ChatContext.Provider value={contextValue}>
      {children}
    </ChatContext.Provider>
  );
};
