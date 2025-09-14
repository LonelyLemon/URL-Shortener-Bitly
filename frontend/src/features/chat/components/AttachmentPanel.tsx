import React, { useEffect } from "react";
import type { Attachment } from "../types/chatTypes";

type Props = {
  isOpen: boolean;
  onClose: () => void;
  conversationId: string | null;
  attachments: Attachment[];
  refreshAttachments: (conversationId: string) => Promise<void>;
  removeAttachment: (conversationId: string, attachmentId: string) => Promise<void>;
};

const formatBytes = (bytes?: number | null) => {
  if (!bytes && bytes !== 0) return "—";
  const sizes = ["B","KB","MB","GB","TB"];
  const i = Math.floor(Math.log(bytes) / Math.log(1024));
  return `${(bytes / Math.pow(1024, i)).toFixed(1)} ${sizes[i]}`;
};

const AttachmentPanel: React.FC<Props> = ({
  isOpen,
  onClose,
  conversationId,
  attachments,
  refreshAttachments,
  removeAttachment,
}) => {
  // Refresh when opening (ensures you see latest)
  useEffect(() => {
    if (isOpen && conversationId) {
      void refreshAttachments(conversationId);
    }
  }, [isOpen, conversationId, refreshAttachments]);

  // Close on ESC
  useEffect(() => {
    const onKey = (e: KeyboardEvent) => { if (e.key === "Escape") onClose(); };
    if (isOpen) document.addEventListener("keydown", onKey);
    return () => document.removeEventListener("keydown", onKey);
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-40">
      {/* backdrop */}
      <div
        className="absolute inset-0 bg-black/40"
        onClick={onClose}
        aria-hidden="true"
      />
      {/* panel */}
      <div
        className="absolute right-0 top-0 h-full w-full max-w-lg bg-white shadow-xl flex flex-col"
        role="dialog"
        aria-modal="true"
        aria-label="Conversation files"
      >
        <div className="px-4 py-3 border-b flex items-center justify-between">
          <h2 className="text-lg font-semibold">Attached files</h2>
          <button
            onClick={onClose}
            className="rounded px-2 py-1 text-gray-600 hover:bg-gray-100"
            aria-label="Close panel"
            title="Close"
          >
            ✕
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-4">
          {attachments.length === 0 ? (
            <p className="text-sm text-gray-500">No files attached yet.</p>
          ) : (
            <ul className="space-y-3">
              {attachments.map((att) => (
                <li key={att.id} className="border rounded-lg p-3 flex items-start gap-3">
                  <div className="flex-1 min-w-0">
                    <div className="font-medium truncate" title={att.filename}>
                      {att.filename}
                    </div>
                    <div className="text-xs text-gray-500 mt-1 space-x-2">
                      <span>{att.mime_type || "unknown type"}</span>
                      <span>•</span>
                      <span>{formatBytes(att.size_bytes)}</span>
                      <span>•</span>
                      <span>{new Date(att.created_at).toLocaleString()}</span>
                    </div>
                    {/* later file preview/download URL, place it here */}
                  </div>

                  <div className="flex flex-col gap-2">
                    {/* Placeholder “View” action — wire up when having a preview/download URL */}
                    <button
                      type="button"
                      className="text-blue-600 hover:text-blue-800 text-sm underline disabled:opacity-50"
                      disabled
                      title="Preview/Download not available yet"
                    >
                      View
                    </button>

                    <button
                      type="button"
                      className="text-red-600 hover:text-red-800 text-sm underline"
                      onClick={() => conversationId && removeAttachment(conversationId, att.id)}
                      title="Remove file"
                    >
                      Remove
                    </button>
                  </div>
                </li>
              ))}
            </ul>
          )}
        </div>

        <div className="px-4 py-3 border-t flex justify-end gap-2">
          <button
            className="px-3 py-2 rounded bg-gray-100 hover:bg-gray-200 text-gray-800"
            onClick={onClose}
          >
            Close
          </button>
        </div>
      </div>
    </div>
  );
};

export default AttachmentPanel;
