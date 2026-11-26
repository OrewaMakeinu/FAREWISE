import React, { useState } from 'react';
import { User, Bot, Copy, Check } from 'lucide-react';

export default function MessageBubble({ message }) {
  const [copied, setCopied] = useState(false);
  const isUser = message.sender === 'user';

  const handleCopy = () => {
    navigator.clipboard.writeText(message.text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  // Basic Markdown-like format renderer for line breaks, bold, and bullet points
  const renderFormattedText = (text) => {
    return text.split('\n').map((line, idx) => {
      // Heading
      if (line.startsWith('### ')) {
        return <h3 key={idx} className="text-base font-bold text-emerald-400 mt-2 mb-1">{line.replace('### ', '')}</h3>;
      }
      if (line.startsWith('#### ')) {
        return <h4 key={idx} className="text-sm font-semibold text-slate-200 mt-2 mb-0.5">{line.replace('#### ', '')}</h4>;
      }
      // Blockquote / alert
      if (line.startsWith('> ')) {
        return (
          <div key={idx} className="my-1.5 p-2 bg-slate-900/90 border-l-4 border-amber-400 rounded-r-lg text-xs text-amber-200">
            {line.replace('> ', '')}
          </div>
        );
      }
      // Bullet points
      if (line.trim().startsWith('- ')) {
        const content = line.trim().substring(2);
        return (
          <li key={idx} className="ml-3 my-0.5 list-disc text-slate-200 text-xs leading-relaxed"
              dangerouslySetInnerHTML={{
                __html: content.replace(/\*\*(.*?)\*\*/g, '<strong class="text-white font-bold">$1</strong>')
              }}
          />
        );
      }
      // Empty line
      if (!line.trim()) {
        return <div key={idx} className="h-1.5" />;
      }
      // Normal paragraph with bold replacement
      return (
        <p key={idx} className="text-xs leading-relaxed my-0.5"
           dangerouslySetInnerHTML={{
             __html: line.replace(/\*\*(.*?)\*\*/g, '<strong class="text-white font-bold">$1</strong>')
           }}
        />
      );
    });
  };

  return (
    <div className={`flex gap-3 my-3 ${isUser ? 'flex-row-reverse' : 'flex-row'}`}>
      {/* Avatar */}
      <div
        className={`w-8 h-8 rounded-xl flex items-center justify-center shrink-0 shadow-md ${
          isUser
            ? 'bg-slate-700 text-slate-200'
            : 'bg-gradient-to-tr from-emerald-500 to-teal-400 text-slate-950 font-bold'
        }`}
      >
        {isUser ? <User className="w-4 h-4" /> : <Bot className="w-4 h-4" />}
      </div>

      {/* Bubble Container */}
      <div
        className={`max-w-[85%] rounded-2xl p-3.5 text-xs relative group transition-all ${
          isUser
            ? 'bg-emerald-600 text-slate-50 rounded-tr-none shadow-md'
            : 'bg-slate-900/90 text-slate-200 border border-slate-800 rounded-tl-none shadow-xl backdrop-blur-sm'
        }`}
      >
        {renderFormattedText(message.text)}

        {/* Copy button on bot bubble */}
        {!isUser && (
          <button
            onClick={handleCopy}
            className="absolute top-2 right-2 opacity-0 group-hover:opacity-100 p-1 text-slate-400 hover:text-slate-200 bg-slate-800/80 rounded transition-all"
            title="Copy response"
          >
            {copied ? <Check className="w-3 h-3 text-emerald-400" /> : <Copy className="w-3 h-3" />}
          </button>
        )}

        {/* Timestamp */}
        <div
          className={`text-[9px] mt-2 font-medium ${
            isUser ? 'text-emerald-200 text-right' : 'text-slate-500 text-right'
          }`}
        >
          {message.time || 'Just now'}
        </div>
      </div>
    </div>
  );
}
