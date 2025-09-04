import React from "react";

import { useChat } from "./ChatProvider";

function highlight(text: string, query: string) {
    const q = query.trim();
    if (!text || !q) return text;
    const i = text.toLowerCase().indexOf(q.toLowerCase());
    if (i < 0) return text;
    return (
        <>
            {text.slice(0, i)}
            <mark className="bg-yellow-200">{text.slice(i, i + q.length)}</mark>
            {text.slice(i + q.length)}
        </>
    );
}

const SearchResults: React.FC = () => {
    const { searchResults, searchQuery, selectConversation } = useChat();
    if (!searchResults || !searchQuery.trim()) return null;

    const { conversations, messages } = searchResults;
    const hasNoHits = (!conversations || conversations.length === 0) && (!messages || messages.length === 0);

    return (
        <div className="mb-4 space-y-3">
            {conversations?.length > 0 && (
                <div>
                    <h5 className="text-xs uppercase tracking-wide text-gray-500 mb-1">Conversations</h5>
                    <ul className="space-y-1">
                        {conversations.map(({ conversation }) => (
                            <li key={conversation.id}>
                                <button
                                    onClick={() => selectConversation(conversation.id)}
                                    className="w-full text-left p-2 rounded-md bg-white hover:bg-gray-100 border border-gray-200 shadow-sm"
                                >
                                    <div className="text-sm font-medium text-gray-800 truncate">
                                        {highlight(conversation.title ?? 'Untitled', searchQuery)}
                                    </div>
                                    <div className="text-[11px] text-gray-500">
                                        Updated {new Date(conversation.updated_at).toLocaleString()}
                                    </div>
                                </button>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {messages?.length > 0 && (
                <div>
                    <h5 className="text-xs uppercase tracking-wide text-gray-500 mt-2 mb-1">Messages</h5>
                    <ul className="space-y-1">
                        {messages.map(({ message }) => (
                            <li key={message.id}>
                                <button
                                    onClick={() => selectConversation(message.conversation_id)}
                                    className="w-full text-left p-2 rounded-md bg-white hover:bg-gray-100 border border-gray-200 shadow-sm"
                                >
                                    <div className="text-[11px] text-gray-500 mb-0.5">
                                        {message.sender_type === 'user' ? 'You' : 'AI'} · {new Date(message.created_at).toLocaleString()}
                                    </div>
                                    <div className="text-sm text-gray-800 line-clamp-2">
                                        {highlight(message.content_text ?? '', searchQuery)}
                                    </div>
                                </button>
                            </li>
                        ))}
                    </ul>
                </div>
            )}

            {hasNoHits && <p className="text-xs text-gray-500">No matches found.</p>}
        </div>
    );
};

export default SearchResults;
