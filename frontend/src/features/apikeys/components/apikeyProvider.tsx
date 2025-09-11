import React, {
    createContext,
    useContext,
    useEffect,
    useState,
    useCallback,
} from "react";
import type { ReactNode } from "react";

import { useAuth } from '../../auth/hooks/useAuth';

import type {
    APIKeyCreateResponse,
    APIKeyListResponse,
} from '../types/apikeyTypes';

import {
    createAPIKey as apiCreateAPIKey,
    listAPIKeys as apiListAPIKeys,
    deleteAPIKey as apiDeleteAPIKey,
    chatWithAPIKeyCompletion,
    chatWithAPIKeyStream
} from '../api/apikeyAPI';

interface APIKeyContextType {
    // API Keys
    apiKeys: APIKeyListResponse[];
    loading: boolean;
    error: string | null;

    // Chat testing
    isTestingChat: boolean;
    testChatResponse: string;
    testChatError: string | null;

    // Actions
    createAPIKey: () => Promise<APIKeyCreateResponse | undefined>;
    deleteAPIKey: (apiKeyId: string) => Promise<void>;
    fetchAPIKeys: () => Promise<void>;

    // Testing chat with API key
    testChatCompletion: (apiKey: string, prompt: string) => Promise<void>;
    testChatStream: (
        apiKey: string,
        prompt: string,
        onChunk: (chunk: string) => void,
        onComplete: () => void
    ) => Promise<void>;

    clearError: () => void;
}

const APIKeyContext = createContext<APIKeyContextType | undefined>(undefined);

export const useAPIKey = () => {
    const context = useContext(APIKeyContext);
    if (context === undefined) {
        throw new Error('useAPIKey must be used within an APIKeyProvider');
    }
    return context;
};

export const APIKeyProvider: React.FC<{ children: ReactNode }> = ({ children }) => {
    const { user, accessToken, logout } = useAuth();
    const isAuthenticated = !!user && !!accessToken;

    // State
    const [apiKeys, setAPIKeys] = useState<APIKeyListResponse[]>([]);
    const [loading, setLoading] = useState<boolean>(false);
    const [error, setError] = useState<string | null>(null);

    const [isTestingChat, setIsTestingChat] = useState<boolean>(false);
    const [testChatResponse, setTestChatResponse] = useState<string>('');
    const [testChatError, setTestChatError] = useState<string | null>(null);

    // Error handler
    const handleApiError = useCallback((err: any) => {
        console.error("API Error in APIKeyProvider:", err);
        let errorMessage = err.message || 'An unknown error occurred.';
        
        if (errorMessage.includes('Authentication') || errorMessage.includes('401') || errorMessage.includes('403')) {
            errorMessage = 'Session expired. Please log in again.';
            logout();
        }

        setError(errorMessage);
    }, [logout]);

    // Actions
    const clearError = useCallback(() => {
        setError(null);
        setTestChatError(null);
    }, []);

    const fetchAPIKeys = useCallback(async () => {
        if (!isAuthenticated) return;

        setLoading(true);
        setError(null);

        try {
            const keys = await apiListAPIKeys();
            setAPIKeys(keys);
        } catch (err) {
            handleApiError(err);
        } finally {
            setLoading(false);
        }
    }, [isAuthenticated, handleApiError]);

    const createAPIKey = useCallback(async (): Promise<APIKeyCreateResponse | undefined> => {
        if (!isAuthenticated) return;

        setLoading(true);
        setError(null);

        try {
            const newKey = await apiCreateAPIKey();
            await fetchAPIKeys(); // Refresh the list
            return newKey;
        } catch (err) {
            handleApiError(err);
        } finally {
            setLoading(false);
        }
    }, [isAuthenticated, handleApiError, fetchAPIKeys]);

    const deleteAPIKey = useCallback(async (apiKeyId: string): Promise<void> => {
        if (!isAuthenticated) return;

        setLoading(true);
        setError(null);

        try {
            await apiDeleteAPIKey(apiKeyId);
            setAPIKeys(prev => prev.filter(key => key.id !== apiKeyId));
        } catch (err) {
            handleApiError(err);
        } finally {
            setLoading(false);
        }
    }, [isAuthenticated, handleApiError]); // Fixed dependency

    const testChatCompletion = useCallback(async (apiKey: string, prompt: string) => {
        setIsTestingChat(true);
        setTestChatError(null);
        setTestChatResponse('');

        try {
            const response = await chatWithAPIKeyCompletion({ prompt }, apiKey);
            setTestChatResponse(response.response);
        } catch (err) {
            const errorMsg = err instanceof Error ? err.message : 'Failed to test chat completion';
            setTestChatError(errorMsg);
        } finally {
            setIsTestingChat(false);
        }
    }, []);

    const testChatStream = useCallback(async (
        apiKey: string,
        prompt: string,
        onChunk: (chunk: string) => void,
        onComplete: () => void
    ) => {
        setIsTestingChat(true);
        setTestChatError(null);
        setTestChatResponse('');

        try {
            await chatWithAPIKeyStream(
                { prompt },
                apiKey,
                onChunk,
                (error) => {
                    const errorMsg = error.message || 'Failed to test chat stream';
                    setTestChatError(errorMsg);
                    setIsTestingChat(false);
                },
                () => {
                    setIsTestingChat(false);
                    onComplete();
                }
            );
        } catch (err) {
            const errorMsg = err instanceof Error ? err.message : 'Failed to test chat stream';
            setTestChatError(errorMsg);
            setIsTestingChat(false);
        }
    }, []);

    // Effects
    useEffect(() => {
        if (isAuthenticated) {
            fetchAPIKeys();
        }
    }, [isAuthenticated, fetchAPIKeys]);

    const contextValue: APIKeyContextType = {
        apiKeys,
        loading,
        error,
        isTestingChat,
        testChatResponse,
        testChatError,

        createAPIKey,
        deleteAPIKey,
        fetchAPIKeys,
        testChatCompletion,
        testChatStream,
        clearError,
    };
    
    if (!isAuthenticated && user === undefined) {
        return (
            <div className="flex items-center justify-center min-h-screen bg-gray-100 text-gray-800">
                <p className="text-lg">Checking Authentication...</p>
            </div>
        );
    }

    return (
        <APIKeyContext.Provider value={contextValue}>
            {children}
        </APIKeyContext.Provider>
    );
};