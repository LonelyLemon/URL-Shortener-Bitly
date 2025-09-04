import { useEffect, useState, useRef } from "react";
import React from "react";

import { useChat } from "./ChatProvider";

const SearchBar: React.FC = () => {
    const { searchQuery, runSearch, clearSearch, searchLoading } = useChat();
    const [value, setValue] = useState(searchQuery);
    const tRef = useRef<number | null>(null);

    useEffect(() => setValue(searchQuery), [searchQuery]);

    useEffect(() => {
        if (tRef.current) window.clearTimeout(tRef.current);
        tRef.current = window.setTimeout(() => {
            const q = value.trim();
            if (!q) clearSearch();
            else runSearch(q);
        }, 300);
        return () => { if (tRef.current) window.clearTimeout(tRef.current); };
    }, [value, runSearch, clearSearch]);

    return (
        <div className="mb-3">
            <div className="flex items-center gap-2">
                <input
                    value={value}
                    onChange={(e) => setValue(e.target.value)}
                    placeholder="Search chats & messages…"
                    className="w-full p-2 border border-gray-300 rounded-md shadow-sm focus:ring-blue-500 focus:border-blue-500"
                />
                {value && (
                <button
                    onClick={() => { setValue(''); clearSearch(); }}
                    className="text-gray-500 hover:text-gray-700"
                    title="Clear"
                >
                    ✖
                </button>
                )}
            </div>
            {searchLoading && <p className="text-xs text-gray-500 mt-1">Searching…</p>}
        </div>
    );
};

export default SearchBar;
