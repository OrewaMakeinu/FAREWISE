import React, { useState, useRef, useEffect } from 'react';
import { Send, Sparkles, Loader2, ArrowRight } from 'lucide-react';
import MessageBubble from './MessageBubble';

export default function ChatInterface({ messages, onSendMessage, isLoading }) {
  const [input, setInput] = useState('');
  const messagesEndRef = useRef(null);

  const samplePrompts = [
    "Cheapest way from Delhi to Mumbai right now?",
    "Should I book an auto now at 9 PM or wait an hour?",
    "Compare Rapido vs Uber vs Ola from Indiranagar to Airport in rain",
    "Cyber Hub to Connaught Place cab options"
  ];

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, isLoading]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (!input.trim() || isLoading) return;
    onSendMessage(input.trim());
    setInput('');
  };

  const handleChipClick = (prompt) => {
    onSendMessage(prompt);
  };

  return (
    <div className="flex flex-col h-[580px] lg:h-[700px] bg-slate-900/90 border border-slate-800 rounded-3xl overflow-hidden shadow-2xl backdrop-blur-md relative">
      {/* Chat Header */}
      <div className="px-5 py-3.5 border-b border-slate-800 bg-slate-950/70 flex items-center justify-between shrink-0">
        <div className="flex items-center gap-2.5">
          <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 animate-pulse shrink-0"></div>
          <div>
            <h2 className="text-sm font-bold text-slate-100 flex items-center gap-1.5">
              FareWise AI Assistant
              <Sparkles className="w-3.5 h-3.5 text-emerald-400 shrink-0" />
            </h2>
            <p className="text-[11px] text-slate-400">Natural language commute & surge advisor</p>
          </div>
        </div>
        <span className="text-[10px] text-emerald-400 font-mono bg-emerald-950/50 px-2 py-0.5 rounded border border-emerald-800/60 shrink-0">
          ML Tool-Calling
        </span>
      </div>

      {/* Message Feed with independent scroll */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {messages.map((msg, idx) => (
          <MessageBubble key={idx} message={msg} />
        ))}

        {isLoading && (
          <div className="flex items-center gap-2 text-xs text-slate-400 bg-slate-950/80 border border-slate-800 rounded-2xl p-3 w-fit animate-pulse">
            <Loader2 className="w-4 h-4 animate-spin text-emerald-400 shrink-0" />
            <span>Consulting route & predicting dynamic surge rates...</span>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      {/* Quick Suggestion Chips */}
      <div className="px-3 py-2 bg-slate-950/80 border-t border-slate-800/80 flex items-center gap-2 overflow-x-auto no-scrollbar shrink-0">
        <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 shrink-0">Ask:</span>
        {samplePrompts.map((prompt, i) => (
          <button
            key={i}
            onClick={() => handleChipClick(prompt)}
            disabled={isLoading}
            className="text-[11px] text-slate-300 hover:text-emerald-300 bg-slate-850 hover:bg-slate-800 border border-slate-800 rounded-full px-2.5 py-1 whitespace-nowrap transition-all shrink-0 flex items-center gap-1"
          >
            <span>{prompt}</span>
            <ArrowRight className="w-2.5 h-2.5 opacity-60 shrink-0" />
          </button>
        ))}
      </div>

      {/* Input Bar */}
      <form onSubmit={handleSubmit} className="p-3 bg-slate-950/90 border-t border-slate-800 flex items-center gap-2 shrink-0">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Ask: 'Cheapest cab from Delhi to Mumbai' or 'Should I wait an hour?'"
          disabled={isLoading}
          className="flex-1 bg-slate-900 border border-slate-800 rounded-xl px-4 py-2.5 text-xs text-slate-100 placeholder-slate-500 focus:outline-none focus:border-emerald-500/80 focus:ring-1 focus:ring-emerald-500/50 transition-all"
        />
        <button
          type="submit"
          disabled={!input.trim() || isLoading}
          className="bg-emerald-500 hover:bg-emerald-400 disabled:bg-slate-800 text-slate-950 disabled:text-slate-500 font-bold p-2.5 rounded-xl transition-all shadow-md shadow-emerald-500/20 disabled:shadow-none flex items-center justify-center shrink-0"
        >
          {isLoading ? <Loader2 className="w-4 h-4 animate-spin shrink-0" /> : <Send className="w-4 h-4 shrink-0" />}
        </button>
      </form>
    </div>
  );
}
