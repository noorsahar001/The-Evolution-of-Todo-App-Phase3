'use client';

/**
 * Chatbot icon button to toggle chat widget.
 *
 * Per Phase 6: Floating action button in dashboard.
 * Styled to match dark purple/indigo theme.
 */

import { useState } from 'react';
import ChatbotWidget from './ChatbotWidget';

export default function ChatbotIcon() {
  const [isOpen, setIsOpen] = useState(false);

  return (
    <>
      {/* Floating action button - themed purple/violet */}
      {!isOpen && (
        <button
          onClick={() => setIsOpen(true)}
          className="
            fixed bottom-6 right-6 z-40
            w-14 h-14
            bg-gradient-to-br from-violet-500 via-purple-600 to-indigo-600
            hover:from-violet-400 hover:via-purple-500 hover:to-indigo-500
            text-white rounded-full
            shadow-lg shadow-purple-500/30
            hover:shadow-xl hover:shadow-purple-500/40
            hover:scale-105
            active:scale-95
            transition-all duration-300 ease-out
            group
            focus:outline-none focus:ring-2 focus:ring-violet-400 focus:ring-offset-2 focus:ring-offset-slate-900
            animate-float
          "
          aria-label="Open chat assistant"
          aria-haspopup="dialog"
          aria-expanded={isOpen}
        >
          {/* Modern chat bubble icon */}
          <svg
            className="w-6 h-6 mx-auto transition-transform duration-300 group-hover:scale-110"
            fill="none"
            stroke="currentColor"
            strokeWidth={1.5}
            viewBox="0 0 24 24"
            aria-hidden="true"
          >
            <path
              strokeLinecap="round"
              strokeLinejoin="round"
              d="M7.5 8.25h9m-9 3H12m-9.75 1.51c0 1.6 1.123 2.994 2.707 3.227 1.129.166 2.27.293 3.423.379.35.026.67.21.865.501L12 21l2.755-4.133a1.14 1.14 0 01.865-.501 48.172 48.172 0 003.423-.379c1.584-.233 2.707-1.626 2.707-3.228V6.741c0-1.602-1.123-2.995-2.707-3.228A48.394 48.394 0 0012 3c-2.392 0-4.744.175-7.043.513C3.373 3.746 2.25 5.14 2.25 6.741v6.018z"
            />
          </svg>

          {/* Tooltip - themed */}
          <span
            className="
              absolute bottom-full right-0 mb-3
              px-3 py-1.5
              bg-slate-800/95 backdrop-blur-sm
              text-violet-100 text-sm font-medium
              rounded-lg
              whitespace-nowrap
              opacity-0 group-hover:opacity-100
              translate-y-1 group-hover:translate-y-0
              transition-all duration-200
              pointer-events-none
              border border-violet-500/20
              shadow-lg
            "
            role="tooltip"
          >
            Chat with AI Assistant
            {/* Tooltip arrow */}
            <span className="absolute -bottom-1 right-4 w-2 h-2 bg-slate-800/95 rotate-45 border-r border-b border-violet-500/20" />
          </span>

          {/* Notification badge - soft violet glow */}
          <span
            className="
              absolute -top-0.5 -right-0.5
              w-3.5 h-3.5
              bg-gradient-to-r from-emerald-400 to-teal-400
              rounded-full
              border-2 border-slate-900
              shadow-lg shadow-emerald-400/50
              animate-pulse
            "
            aria-label="Assistant available"
          />

          {/* Subtle ring animation on hover */}
          <span
            className="
              absolute inset-0
              rounded-full
              border-2 border-violet-400/0
              group-hover:border-violet-400/30
              group-hover:scale-110
              transition-all duration-500
              pointer-events-none
            "
            aria-hidden="true"
          />
        </button>
      )}

      {/* Chat widget */}
      <ChatbotWidget isOpen={isOpen} onClose={() => setIsOpen(false)} />
    </>
  );
}
