// components/apikeyPage.tsx

import React, { useState } from "react";
import { useAPIKey } from "./apikeyProvider";
import type { APIKeyListResponse } from "../types/apikeyTypes";

const APIKeyCard: React.FC<{
    apiKey: APIKeyListResponse;
    onDelete: (id: string) => void;
    onTestChat: (key: APIKeyListResponse) => void;
    loading: boolean;
}> = ({ apiKey, onDelete, onTestChat, loading }) => {
    const [showFullKey, setShowFullKey] = useState(false);
    const [copySuccess, setCopySuccess] = useState(false);

    const handleCopy = async (text: string) => {
        try {
            await navigator.clipboard.writeText(text);
            setCopySuccess(true);
            setTimeout(() => setCopySuccess(false), 2000);
        } catch (err) {
            console.error('Failed to copy text: ', err);
        }
    };

    const formatDate = (dateString: string) => {
        return new Date(dateString).toLocaleString();
    };

    const displayKey = showFullKey ? apiKey.id : `${apiKey.id.substring(0, 8)}...${apiKey.id.substring(apiKey.id.length - 8)}`;

    return (
        <div className="bg-white border border-gray-200 rounded-lg p-6 shadow-sm hover:shadow-md transition-shadow">
            <div className="flex justify-between items-start mb-4">
                <div className="flex-1">
                    <div className="flex items-center gap-2 mb-2">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                            apiKey.is_active
                                ? 'bg-green-100 text-green-800'
                                : 'bg-red-100 text-red-800'
                        }`}>
                            {apiKey.is_active ? 'Active' : 'Inactive'}
                        </span>
                        <span className="text-sm text-gray-500">
                            ID: {apiKey.id.substring(0, 8)}...
                        </span>
                    </div>

                    <div className="font-mono text-sm bg-gray-50 p-2 rounded border flex justify-between items-center">
                        <span className="break-all">{displayKey}</span>
                        <div className="flex gap-2 ml-2">
                            <button 
                                onClick={() => setShowFullKey(!showFullKey)}
                                className="text-blue-600 hover:text-blue-800 text-xs"
                                disabled={loading}
                            >
                                {showFullKey ? 'Hide' : 'Show'}
                            </button>
                            <button 
                                onClick={() => handleCopy(apiKey.id)}
                                className="text-blue-600 hover:text-blue-800 text-xs"
                                disabled={loading}
                            >
                                {copySuccess ? "Copied!" : 'Copy'}
                            </button>
                        </div>
                    </div>
                </div>
            </div>

            <div className="grid grid-cols-2 gap-4 mb-4">
                <div>
                    <span className="text-sm text-gray-500">Usage Count</span>
                    <p className="font-medium">{apiKey.usage_count.toLocaleString()}</p>
                </div>
                <div>
                    <span className="text-sm text-gray-500">Monthly Limit</span>
                    <p className="font-medium">
                        {apiKey.monthly_limit_usd ? `$${apiKey.monthly_limit_usd}` : 'Unlimited'}
                    </p>
                </div>
                <div>
                    <span className="text-sm text-gray-500">Created</span>
                    <p className="font-medium text-sm">{formatDate(apiKey.created_at)}</p>
                </div>
                <div>
                    <span className="text-sm text-gray-500">Last Updated</span>
                    <p className="font-medium text-sm">
                        {apiKey.updated_at ? formatDate(apiKey.updated_at) : 'Never'}
                    </p>
                </div>
            </div>

            <div className="flex gap-2 pt-4 border-t">
                <button
                    onClick={() => onTestChat(apiKey)}
                    className="bg-green-600 text-white px-4 py-2 rounded-md hover:bg-green-700 transition-colors text-sm disabled:opacity-50"
                    disabled={loading}
                >
                    Test Chat
                </button>
                <button
                    onClick={() => onDelete(apiKey.id)}
                    className="bg-red-600 text-white px-4 py-2 rounded-md hover:bg-red-700 transition-colors text-sm disabled:opacity-50"
                    disabled={loading}
                >
                    Delete
                </button>
            </div>
        </div>
    );
};

const ChatTestModal: React.FC<{
    apiKey: APIKeyListResponse | null;
    isOpen: boolean;
    onClose: () => void;
}> = ({ apiKey, isOpen, onClose }) => {
    const { testChatCompletion, testChatStream, isTestingChat, testChatResponse, testChatError, clearError } = useAPIKey();
    const [prompt, setPrompt] = useState('');
    const [streamingResponse, setStreamingResponse] = useState('');
    const [useStreaming, setUseStreaming] = useState(false);
    const [rawApiKey, setRawApiKey] = useState(''); // NEW: For raw API key input

    if (!isOpen || !apiKey) return null;

    const handleTestChat = async () => {
        if (!prompt.trim() || !rawApiKey.trim()) return;
        
        clearError();
        
        if (useStreaming) {
            setStreamingResponse('');
            await testChatStream(
                rawApiKey, // Use raw key instead of apiKey.id
                prompt,
                (chunk) => setStreamingResponse(prev => prev + chunk),
                () => console.log('Stream completed')
            );
        } else {
            await testChatCompletion(rawApiKey, prompt); // Use raw key instead of apiKey.id
        }
    };

    const handleClose = () => {
        setPrompt('');
        setStreamingResponse('');
        setRawApiKey(''); // Clear raw key
        clearError();
        onClose();
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 w-full max-w-2xl max-h-[80vh] overflow-y-auto">
                <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-semibold">Test API Key Chat</h3>
                    <button
                        onClick={handleClose}
                        className="text-gray-500 hover:text-gray-700 text-2xl"
                    >
                        ×
                    </button>
                </div>

                <div className="mb-4">
                    <p className="text-sm text-gray-600 mb-2">
                        Testing API Key: <span className="font-mono">{apiKey.id.substring(0, 12)}...</span>
                    </p>
                    
                    {/* Raw API Key Input */}
                    <div className="mb-4">
                        <label className="block text-sm font-medium text-gray-700 mb-2">
                            Enter Raw API Key *
                        </label>
                        <input
                            type="password"
                            value={rawApiKey}
                            onChange={(e) => setRawApiKey(e.target.value)}
                            placeholder=" "
                            className="w-full p-3 border border-gray-300 rounded-md focus:ring-2 focus:ring-blue-500 focus:border-transparent font-mono"
                            disabled={isTestingChat}
                        />
                        <p className="text-xs text-gray-500 mt-1">
                            Enter the full API key (not the ID) that you copied when creating it.
                        </p>
                    </div>
                    
                    <div className="flex items-center gap-4 mb-4">
                        <label className="flex items-center gap-2">
                            <input
                                type="radio"
                                checked={!useStreaming}
                                onChange={() => setUseStreaming(false)}
                                disabled={isTestingChat}
                            />
                            <span>Completion</span>
                        </label>
                        <label className="flex items-center gap-2">
                            <input
                                type="radio"
                                checked={useStreaming}
                                onChange={() => setUseStreaming(true)}
                                disabled={isTestingChat}
                            />
                            <span>Streaming</span>
                        </label>
                    </div>

                    <textarea
                        value={prompt}
                        onChange={(e) => setPrompt(e.target.value)}
                        placeholder="Enter your test prompt..."
                        className="w-full p-3 border border-gray-300 rounded-md resize-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
                        rows={4}
                        disabled={isTestingChat}
                    />
                </div>

                <button
                    onClick={handleTestChat}
                    disabled={!prompt.trim() || !rawApiKey.trim() || isTestingChat}
                    className="w-full bg-green-600 text-white py-2 px-4 rounded-md hover:bg-green-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed mb-4"
                >
                    {isTestingChat ? 'Testing...' : 'Test Chat'}
                </button>

                {/* Response Display */}
                <div className="max-h-[300px] overflow-y-auto">
                    {testChatError && (
                        <div className="bg-red-50 border border-red-200 text-red-700 px-3 py-2 rounded-md mb-4">
                            <strong>Error:</strong> {testChatError}
                        </div>
                    )}

                    {(testChatResponse || streamingResponse) && (
                        <div className="bg-gray-50 border border-gray-200 p-3 rounded-md">
                            <h4 className="font-medium text-sm text-gray-700 mb-2">Response:</h4>
                            <div className="text-sm whitespace-pre-wrap">
                                {useStreaming ? streamingResponse : testChatResponse}
                                {isTestingChat && useStreaming && (
                                    <span className="inline-block w-2 h-4 bg-blue-600 animate-pulse ml-1"></span>
                                )}
                            </div>
                        </div>
                    )}
                </div>

                <div className="flex justify-end gap-2 mt-4">
                    <button
                        onClick={handleClose}
                        className="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 transition-colors"
                    >
                        Close
                    </button>
                </div>
            </div>
        </div>
    );
};

const NewAPIKeyModal: React.FC<{
    isOpen: boolean;
    onClose: () => void;
    newApiKey: string | null;
}> = ({ isOpen, onClose, newApiKey }) => {
    const [copySuccess, setCopySuccess] = useState(false);

    if (!isOpen) return null;

    const handleCopy = async () => {
        if (!newApiKey) return;
        try {
            await navigator.clipboard.writeText(newApiKey);
            setCopySuccess(true);
            setTimeout(() => setCopySuccess(false), 2000);
        } catch (err) {
            console.error('Failed to copy API key:', err);
        }
    };

    return (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
            <div className="bg-white rounded-lg p-6 w-full max-w-md">
                <div className="flex justify-between items-center mb-4">
                    <h3 className="text-lg font-semibold">New API Key Created</h3>
                    <button
                        onClick={onClose}
                        className="text-gray-500 hover:text-gray-700 text-2xl"
                    >
                        ×
                    </button>
                </div>

                <div className="mb-4">
                    <p className="text-sm text-red-600 mb-3 font-medium">
                        ⚠️ Important: Copy this API key now. You won't be able to see it again!
                    </p>
                    
                    <div className="font-mono text-sm bg-gray-50 p-3 rounded border break-all">
                        {newApiKey}
                    </div>
                </div>

                <div className="flex gap-2">
                    <button
                        onClick={handleCopy}
                        className="bg-blue-600 text-white px-4 py-2 rounded-md hover:bg-blue-700 transition-colors flex-1"
                    >
                        {copySuccess ? 'Copied!' : 'Copy API Key'}
                    </button>
                    <button
                        onClick={onClose}
                        className="bg-gray-600 text-white px-4 py-2 rounded-md hover:bg-gray-700 transition-colors"
                    >
                        Close
                    </button>
                </div>
            </div>
        </div>
    );
};

const APIKeyPage: React.FC = () => {
    const { apiKeys, loading, error, createAPIKey, deleteAPIKey, clearError } = useAPIKey();
    const [testingApiKey, setTestingApiKey] = useState<APIKeyListResponse | null>(null);
    const [showNewKeyModal, setShowNewKeyModal] = useState(false);
    const [newApiKeyValue, setNewApiKeyValue] = useState<string | null>(null);

    const handleCreateAPIKey = async () => {
        const result = await createAPIKey();
        if (result) {
            setNewApiKeyValue(result.api_key);
            setShowNewKeyModal(true);
        }
    };

    const handleDeleteAPIKey = async (apiKeyId: string) => {
        if (window.confirm('Are you sure you want to delete this API key? This action cannot be undone.')) {
            await deleteAPIKey(apiKeyId);
        }
    };

    const handleTestChat = (apiKey: APIKeyListResponse) => {
        setTestingApiKey(apiKey);
    };

    const handleCloseNewKeyModal = () => {
        setShowNewKeyModal(false);
        setNewApiKeyValue(null);
    };

    return (
        <div className="min-h-screen bg-gray-50 py-8">
            <div className="container mx-auto px-4 max-w-6xl">
                <div className="mb-8">
                    <h1 className="text-3xl font-bold text-gray-900 mb-2">API Key Management</h1>
                    <p className="text-gray-600">Create and manage your API keys for accessing our services.</p>
                </div>

                {error && (
                    <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-md mb-6">
                        <div className="flex justify-between items-center">
                            <span>{error}</span>
                            <button
                                onClick={clearError}
                                className="text-red-700 hover:text-red-900 font-medium"
                            >
                                ×
                            </button>
                        </div>
                    </div>
                )}

                <div className="mb-6">
                    <button
                        onClick={handleCreateAPIKey}
                        disabled={loading}
                        className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 transition-colors disabled:opacity-50 disabled:cursor-not-allowed font-medium"
                    >
                        {loading ? 'Creating...' : '+ Create New API Key'}
                    </button>
                </div>

                {loading && apiKeys.length === 0 ? (
                    <div className="flex items-center justify-center py-12">
                        <div className="text-gray-500">Loading API keys...</div>
                    </div>
                ) : apiKeys.length === 0 ? (
                    <div className="text-center py-12">
                        <div className="text-gray-500 mb-4">No API keys found.</div>
                        <p className="text-sm text-gray-400">Create your first API key to get started.</p>
                    </div>
                ) : (
                    <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
                        {apiKeys.map((apiKey) => (
                            <APIKeyCard
                                key={apiKey.id}
                                apiKey={apiKey}
                                onDelete={handleDeleteAPIKey}
                                onTestChat={handleTestChat}
                                loading={loading}
                            />
                        ))}
                    </div>
                )}

                {/* Modals */}
                <ChatTestModal
                    apiKey={testingApiKey}
                    isOpen={!!testingApiKey}
                    onClose={() => setTestingApiKey(null)}
                />

                <NewAPIKeyModal
                    isOpen={showNewKeyModal}
                    onClose={handleCloseNewKeyModal}
                    newApiKey={newApiKeyValue}
                />
            </div>
        </div>
    );
};

export default APIKeyPage;