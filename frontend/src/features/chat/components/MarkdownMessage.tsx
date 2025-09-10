import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Light as SyntaxHighlighter } from "react-syntax-highlighter";
import atomOneDark from "react-syntax-highlighter/dist/esm/styles/hljs/atom-one-dark";

// Register a few languages you expect to see
import js from "react-syntax-highlighter/dist/esm/languages/hljs/javascript";
import ts from "react-syntax-highlighter/dist/esm/languages/hljs/typescript";
import py from "react-syntax-highlighter/dist/esm/languages/hljs/python";
import bash from "react-syntax-highlighter/dist/esm/languages/hljs/bash";
import json from "react-syntax-highlighter/dist/esm/languages/hljs/json";

SyntaxHighlighter.registerLanguage("javascript", js);
SyntaxHighlighter.registerLanguage("typescript", ts);
SyntaxHighlighter.registerLanguage("python", py);
SyntaxHighlighter.registerLanguage("bash", bash);
SyntaxHighlighter.registerLanguage("json", json);

type Props = {
  text: string;
  className?: string; // let bubbles pass their own styles
  align?: "left" | "right";
};

const MarkdownMessage: React.FC<Props> = ({ text, className, align = "left" }) => {
  return (
    <div className={className}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          // eslint-disable-next-line @typescript-eslint/no-unused-vars
          code({ node, inline, className, children, ...props }) {
            const match = /language-(\w+)/.exec(className || "");
            const lang = match?.[1];

            if (!inline && lang) {
              return (
                <SyntaxHighlighter
                  style={atomOneDark}
                  language={lang}
                  PreTag="div"
                  customStyle={{ margin: 0, borderRadius: "0.5rem" }}
                  {...props}
                >
                  {String(children).replace(/\n$/, "")}
                </SyntaxHighlighter>
              );
            }

            return (
              <code
                className={className}
                {...props}
                style={{
                  background: inline ? "rgba(0,0,0,0.06)" : undefined,
                  padding: inline ? "0.15rem 0.35rem" : undefined,
                  borderRadius: inline ? "0.25rem" : undefined,
                }}
              >
                {children}
              </code>
            );
          },
          ul({ children }) {
            return <ul className="list-disc pl-5 space-y-1">{children}</ul>;
          },
          ol({ children }) {
            return <ol className="list-decimal pl-5 space-y-1">{children}</ol>;
          },
          blockquote({ children }) {
            return (
              <blockquote className="border-l-4 border-gray-300 pl-3 italic text-gray-700">
                {children}
              </blockquote>
            );
          },
          p({ children }) {
            // maintain left/right alignment like your current bubbles
            return <p className={align === "right" ? "text-right" : "text-left"}>{children}</p>;
          },
        }}
      >
        {text || ""}
      </ReactMarkdown>
    </div>
  );
};

export default MarkdownMessage;
