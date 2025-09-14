import React from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { Light as SyntaxHighlighter } from "react-syntax-highlighter";
import atomOneDark from "react-syntax-highlighter/dist/esm/styles/hljs/atom-one-dark";

import js from "react-syntax-highlighter/dist/esm/languages/hljs/javascript";
import ts from "react-syntax-highlighter/dist/esm/languages/hljs/typescript";
import tsx from "react-syntax-highlighter/dist/esm/languages/hljs/typescript";
import py from "react-syntax-highlighter/dist/esm/languages/hljs/python";
import bash from "react-syntax-highlighter/dist/esm/languages/hljs/bash";
import json from "react-syntax-highlighter/dist/esm/languages/hljs/json";
import yaml from "react-syntax-highlighter/dist/esm/languages/hljs/yaml";
import sql from "react-syntax-highlighter/dist/esm/languages/hljs/sql";
import md from "react-syntax-highlighter/dist/esm/languages/hljs/markdown";
import html from "react-syntax-highlighter/dist/esm/languages/hljs/xml"; 

SyntaxHighlighter.registerLanguage("javascript", js);
SyntaxHighlighter.registerLanguage("js", js);
SyntaxHighlighter.registerLanguage("typescript", ts);
SyntaxHighlighter.registerLanguage("ts", ts);
SyntaxHighlighter.registerLanguage("tsx", tsx);
SyntaxHighlighter.registerLanguage("python", py);
SyntaxHighlighter.registerLanguage("py", py);
SyntaxHighlighter.registerLanguage("bash", bash);
SyntaxHighlighter.registerLanguage("sh", bash);
SyntaxHighlighter.registerLanguage("json", json);
SyntaxHighlighter.registerLanguage("yaml", yaml);
SyntaxHighlighter.registerLanguage("yml", yaml);
SyntaxHighlighter.registerLanguage("sql", sql);
SyntaxHighlighter.registerLanguage("markdown", md);
SyntaxHighlighter.registerLanguage("md", md);
SyntaxHighlighter.registerLanguage("html", html);
SyntaxHighlighter.registerLanguage("xml", html);

type Props = {
  text: string;
  className?: string;
  align?: "left" | "right";
};

const SUPPORTED_LANGS = new Set([
  "javascript","js","typescript","ts","tsx","python","py","bash","sh",
  "json","yaml","yml","sql","markdown","md","html","xml"
]);

const MarkdownMessage: React.FC<Props> = ({ text, className, align = "left" }) => {
  return (
    <div className={className}>
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          code({ inline, className, children, ...props }) {
            const match = /language-(\w+)/.exec(className || "");
            const lang = match?.[1]?.toLowerCase();

            const codeText = String(children ?? "").replace(/\n$/, "");

            if (inline) {
              return (
                <code
                  className={className}
                  {...props}
                  style={{
                    background: "rgba(0,0,0,0.06)",
                    padding: "0.15rem 0.35rem",
                    borderRadius: "0.25rem",
                    wordBreak: "break-word",
                  }}
                >
                  {children}
                </code>
              );
            }

            if (lang && SUPPORTED_LANGS.has(lang)) {
              return (
                <SyntaxHighlighter
                  style={atomOneDark}
                  language={lang}
                  PreTag="div"
                  customStyle={{
                    margin: 0,
                    borderRadius: "0.5rem",
                    overflowX: "auto",
                    maxWidth: "100%",
                  }}
                  {...props}
                >
                  {codeText}
                </SyntaxHighlighter>
              );
            }

            return (
              <pre
                className="rounded-lg overflow-x-auto"
                style={{
                  padding: "0.75rem",
                  background: "rgba(0,0,0,0.05)",
                  maxWidth: "100%",
                  whiteSpace: "pre",
                }}
                {...props}
              >
                <code className={className}>{codeText}</code>
              </pre>
            );
          },

          ul({ children, ...props }) {
            return (
              <ul className="list-disc pl-5 space-y-1 break-words" {...props}>
                {children}
              </ul>
            );
          },
          ol({ children, ...props }) {
            return (
              <ol className="list-decimal pl-5 space-y-1 break-words" {...props}>
                {children}
              </ol>
            );
          },

          blockquote({ children, ...props }) {
            return (
              <blockquote
                className="border-l-4 border-gray-300 pl-3 italic text-gray-700"
                {...props}
              >
                {children}
              </blockquote>
            );
          },

          p({ children, ...props }) {
            return (
              <p
                className={align === "right" ? "text-right" : "text-left"}
                style={{ whiteSpace: "pre-wrap", wordBreak: "break-word" }}
                {...props}
              >
                {children}
              </p>
            );
          },

          h1({ children, ...props }) { return <h1 className="font-semibold text-lg break-words" {...props}>{children}</h1>; },
          h2({ children, ...props }) { return <h2 className="font-semibold text-base break-words" {...props}>{children}</h2>; },
          h3({ children, ...props }) { return <h3 className="font-semibold break-words" {...props}>{children}</h3>; },
        }}
      >
        {text || ""}
      </ReactMarkdown>
    </div>
  );
};

export default MarkdownMessage;
