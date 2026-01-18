// 'use client';

// /**
//  * Chatbot widget component for AI-powered todo management.
//  *
//  * Per US1-US6: Support natural language task creation, querying, and management.
//  * Per FR-006: Persist conversation across page refreshes.
//  */

// import { useState, useEffect, useRef } from 'react';
// import {
//   sendChatMessage,
//   getAccessToken,
//   getUserId,
//   ChatAPIError,
//   type ChatResponse,
// } from '@/lib/chat-api';

// interface Message {
//   id: string;
//   role: 'user' | 'assistant';
//   content: string;
//   timestamp: string;
//   isLoading?: boolean;
// }

// interface ChatbotWidgetProps {
//   isOpen: boolean;
//   onClose: () => void;
// }

// export default function ChatbotWidget({ isOpen, onClose }: ChatbotWidgetProps) {
//   const [messages, setMessages] = useState<Message[]>([]);
//   const [input, setInput] = useState('');
//   const [isLoading, setIsLoading] = useState(false);
//   const [error, setError] = useState<string | null>(null);
//   const [conversationId, setConversationId] = useState<number | null>(null);
//   const messagesEndRef = useRef<HTMLDivElement>(null);

//   // TASK-094: Load conversation ID from localStorage on mount
//   useEffect(() => {
//     if (typeof window !== 'undefined') {
//       const savedConversationId = localStorage.getItem('chat_conversation_id');
//       if (savedConversationId) {
//         setConversationId(parseInt(savedConversationId, 10));
//       }
//     }
//   }, []);

//   // TASK-094: Save conversation ID to localStorage when it changes
//   useEffect(() => {
//     if (conversationId !== null && typeof window !== 'undefined') {
//       localStorage.setItem('chat_conversation_id', conversationId.toString());
//     }
//   }, [conversationId]);

//   // Auto-scroll to bottom when messages change
//   useEffect(() => {
//     messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
//   }, [messages]);

//   // TASK-086: Handle message send
//   const handleSend = async () => {
//     if (!input.trim() || isLoading) return;

//     const userMessage = input.trim();
//     setInput('');
//     setError(null);

//     // Add user message to UI
//     const userMessageObj: Message = {
//       id: `user-${Date.now()}`,
//       role: 'user',
//       content: userMessage,
//       timestamp: new Date().toISOString(),
//     };

//     setMessages((prev) => [...prev, userMessageObj]);

//     // Add loading indicator
//     const loadingMessageObj: Message = {
//       id: `loading-${Date.now()}`,
//       role: 'assistant',
//       content: 'Thinking...',
//       timestamp: new Date().toISOString(),
//       isLoading: true,
//     };

//     setMessages((prev) => [...prev, loadingMessageObj]);
//     setIsLoading(true);

//     try {
//       // TASK-087: Get JWT token and user ID
//       const token = getAccessToken();
//       const userId = getUserId();

//       if (!token || !userId) {
//         throw new Error('Please log in to use the chat');
//       }

//       // Send message to API
//       const response: ChatResponse = await sendChatMessage(
//         userId,
//         {
//           conversation_id: conversationId,
//           message: userMessage,
//         },
//         token
//       );

//       // Update conversation ID if this is a new conversation
//       if (!conversationId && response.conversation_id) {
//         setConversationId(response.conversation_id);
//       }

//       // Remove loading indicator and add assistant response
//       setMessages((prev) =>
//         prev
//           .filter((msg) => !msg.isLoading)
//           .concat({
//             id: `assistant-${response.message_id}`,
//             role: 'assistant',
//             content: response.response,
//             timestamp: response.timestamp,
//           })
//       );
//     } catch (err) {
//       // TASK-093: Handle errors
//       console.error('Chat error:', err);

//       let errorMessage = 'Something went wrong. Please try again.';

//       if (err instanceof ChatAPIError) {
//         errorMessage = err.message;

//         // Handle authentication errors
//         if (err.statusCode === 401) {
//           errorMessage = 'Your session has expired. Please log in again.';
//           // Optionally redirect to login
//           setTimeout(() => {
//             if (typeof window !== 'undefined') {
//               window.location.href = '/login';
//             }
//           }, 2000);
//         }
//       } else if (err instanceof Error) {
//         errorMessage = err.message;
//       }

//       setError(errorMessage);

//       // Remove loading indicator and add error message
//       setMessages((prev) =>
//         prev
//           .filter((msg) => !msg.isLoading)
//           .concat({
//             id: `error-${Date.now()}`,
//             role: 'assistant',
//             content: `❌ ${errorMessage}`,
//             timestamp: new Date().toISOString(),
//           })
//       );
//     } finally {
//       setIsLoading(false);
//     }
//   };

//   // Handle Enter key press
//   const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
//     if (e.key === 'Enter' && !e.shiftKey) {
//       e.preventDefault();
//       handleSend();
//     }
//   };

//   // Handle new conversation
//   const handleNewConversation = () => {
//     setMessages([]);
//     setConversationId(null);
//     setError(null);
//     if (typeof window !== 'undefined') {
//       localStorage.removeItem('chat_conversation_id');
//     }
//   };

//   if (!isOpen) return null;

//   return (
//     <div
//       className="fixed bottom-4 right-4 w-96 max-w-[calc(100vw-2rem)] h-[600px] max-h-[calc(100vh-6rem)] bg-white rounded-lg shadow-2xl flex flex-col border border-gray-200 z-50 sm:bottom-4 sm:right-4"
//       role="dialog"
//       aria-label="Todo Assistant Chat"
//       aria-describedby="chat-description"
//     >
//       {/* Header */}
//       <header className="flex items-center justify-between p-4 border-b border-gray-200 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-t-lg">
//         <div>
//           <h2 id="chat-title" className="font-semibold text-lg">Todo Assistant</h2>
//           <p id="chat-description" className="text-xs text-blue-100">AI-powered task management</p>
//         </div>
//         <div className="flex items-center gap-2" role="toolbar" aria-label="Chat controls">
//           <button
//             onClick={handleNewConversation}
//             className="text-white hover:bg-blue-700 p-2 rounded transition-colors focus:outline-none focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-blue-600"
//             title="New conversation"
//             aria-label="Start new conversation"
//           >
//             <svg
//               className="w-5 h-5"
//               fill="none"
//               stroke="currentColor"
//               viewBox="0 0 24 24"
//               aria-hidden="true"
//             >
//               <path
//                 strokeLinecap="round"
//                 strokeLinejoin="round"
//                 strokeWidth={2}
//                 d="M12 4v16m8-8H4"
//               />
//             </svg>
//           </button>
//           <button
//             onClick={onClose}
//             className="text-white hover:bg-blue-700 p-2 rounded transition-colors focus:outline-none focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-blue-600"
//             aria-label="Close chat"
//           >
//             <svg
//               className="w-5 h-5"
//               fill="none"
//               stroke="currentColor"
//               viewBox="0 0 24 24"
//               aria-hidden="true"
//             >
//               <path
//                 strokeLinecap="round"
//                 strokeLinejoin="round"
//                 strokeWidth={2}
//                 d="M6 18L18 6M6 6l12 12"
//               />
//             </svg>
//           </button>
//         </div>
//       </header>

//       {/* Messages */}
//       <main
//         className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50"
//         role="log"
//         aria-label="Chat messages"
//         aria-live="polite"
//       >
//         {messages.length === 0 && (
//           <div className="text-center text-gray-500 mt-8" role="status">
//             <p className="text-lg mb-2">👋 Hi! I'm your Todo Assistant</p>
//             <p className="text-sm mb-4">
//               I can help you manage your tasks with natural language!
//             </p>
//             <div className="text-left max-w-xs mx-auto text-xs space-y-2">
//               <p className="font-semibold text-gray-700">Try saying:</p>
//               <ul className="list-disc list-inside text-gray-600 space-y-1">
//                 <li>&quot;Add buy groceries&quot;</li>
//                 <li>&quot;Show my tasks&quot;</li>
//                 <li>&quot;Mark task 3 as done&quot;</li>
//                 <li>&quot;What&apos;s pending?&quot;</li>
//               </ul>
//             </div>
//           </div>
//         )}

//         {messages.map((message) => (
//           <div
//             key={message.id}
//             className={`flex ${
//               message.role === 'user' ? 'justify-end' : 'justify-start'
//             }`}
//           >
//             <div
//               className={`max-w-[80%] rounded-lg p-3 ${
//                 message.role === 'user'
//                   ? 'bg-blue-500 text-white'
//                   : message.isLoading
//                   ? 'bg-gray-200 text-gray-600 animate-pulse'
//                   : 'bg-white text-gray-800 border border-gray-200'
//               }`}
//             >
//               <p className="text-sm whitespace-pre-wrap">{message.content}</p>
//               <p
//                 className={`text-xs mt-1 ${
//                   message.role === 'user'
//                     ? 'text-blue-100'
//                     : 'text-gray-500'
//                 }`}
//               >
//                 {new Date(message.timestamp).toLocaleTimeString()}
//               </p>
//             </div>
//           </div>
//         ))}

//         <div ref={messagesEndRef} />
//       </div>

//       {/* Error display */}
//       {error && (
//         <div className="px-4 py-2 bg-red-50 border-t border-red-200">
//           <p className="text-xs text-red-600">{error}</p>
//         </div>
//       )}

//       {/* Input */}
//       <footer className="p-4 border-t border-gray-200 bg-white rounded-b-lg">
//         <form
//           onSubmit={(e) => {
//             e.preventDefault();
//             handleSend();
//           }}
//           className="flex gap-2"
//         >
//           <label htmlFor="chat-input" className="sr-only">
//             Type your message
//           </label>
//           <textarea
//             id="chat-input"
//             value={input}
//             onChange={(e) => setInput(e.target.value)}
//             onKeyPress={handleKeyPress}
//             placeholder="Type your message... (Enter to send, Shift+Enter for new line)"
//             className="flex-1 resize-none border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
//             rows={2}
//             disabled={isLoading}
//             aria-describedby="chat-input-hint"
//           />
//           <button
//             type="submit"
//             disabled={!input.trim() || isLoading}
//             className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
//             aria-label="Send message"
//           >
//             <svg
//               className="w-5 h-5"
//               fill="none"
//               stroke="currentColor"
//               viewBox="0 0 24 24"
//               aria-hidden="true"
//             >
//               <path
//                 strokeLinecap="round"
//                 strokeLinejoin="round"
//                 strokeWidth={2}
//                 d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8"
//               />
//             </svg>
//           </button>
//         </form>
//         <p id="chat-input-hint" className="text-xs text-gray-500 mt-2">
//           💡 Tip: Reference tasks by their number (e.g., &quot;complete task 5&quot;)
//         </p>
//       </footer>
//     </div>
//   );
// }


'use client';

import { useState, useEffect, useRef } from 'react';
import {
  sendChatMessage,
  getAccessToken,
  getUserId,
  ChatAPIError,
  type ChatResponse,
} from '@/lib/chat-api';

interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
  isLoading?: boolean;
}

interface ChatbotWidgetProps {
  isOpen: boolean;
  onClose: () => void;
}

// Custom event name for task list refresh
export const TASK_REFRESH_EVENT = 'taskListRefresh';

// Tool names that modify tasks and require a refresh
const TASK_MODIFYING_TOOLS = ['add_task', 'complete_task', 'update_task', 'delete_task'];

/**
 * Dispatch a custom event to refresh the task list.
 * Used when chatbot successfully modifies tasks.
 */
function dispatchTaskRefresh() {
  if (typeof window !== 'undefined') {
    window.dispatchEvent(new CustomEvent(TASK_REFRESH_EVENT));
  }
}

/**
 * Check if the chat response contains successful task-modifying operations.
 */
function hasSuccessfulTaskOperation(response: ChatResponse): boolean {
  if (!response.tool_calls || response.tool_calls.length === 0) {
    return false;
  }

  return response.tool_calls.some((toolCall) => {
    const isTaskModifyingTool = TASK_MODIFYING_TOOLS.includes(toolCall.call?.name || '');
    const isSuccessful = toolCall.outputs?.[0]?.success === true;
    return isTaskModifyingTool && isSuccessful;
  });
}

export default function ChatbotWidget({ isOpen, onClose }: ChatbotWidgetProps) {
  const [messages, setMessages] = useState<Message[]>([]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [conversationId, setConversationId] = useState<number | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (typeof window !== 'undefined') {
      const savedConversationId = localStorage.getItem('chat_conversation_id');
      if (savedConversationId) setConversationId(parseInt(savedConversationId, 10));
    }
  }, []);

  useEffect(() => {
    if (conversationId !== null && typeof window !== 'undefined') {
      localStorage.setItem('chat_conversation_id', conversationId.toString());
    }
  }, [conversationId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage = input.trim();
    setInput('');
    setError(null);

    const userMessageObj: Message = {
      id: `user-${Date.now()}`,
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString(),
    };

    setMessages((prev) => [...prev, userMessageObj]);

    const loadingMessageObj: Message = {
      id: `loading-${Date.now()}`,
      role: 'assistant',
      content: 'Thinking...',
      timestamp: new Date().toISOString(),
      isLoading: true,
    };

    setMessages((prev) => [...prev, loadingMessageObj]);
    setIsLoading(true);

    try {
      const token = getAccessToken();
      const userId = getUserId();

      if (!token || !userId) throw new Error('Please log in to use the chat');

      const response: ChatResponse = await sendChatMessage(
        userId,
        { conversation_id: conversationId, message: userMessage },
        token
      );

      if (!conversationId && response.conversation_id) {
        setConversationId(response.conversation_id);
      }

      // Check if task was modified and dispatch refresh event
      if (hasSuccessfulTaskOperation(response)) {
        dispatchTaskRefresh();
      }

      setMessages((prev) =>
        prev
          .filter((msg) => !msg.isLoading)
          .concat({
            id: `assistant-${response.message_id}`,
            role: 'assistant',
            content: response.response,
            timestamp: response.timestamp,
          })
      );
    } catch (err) {
      console.error('Chat error:', err);

      let errorMessage = 'Something went wrong. Please try again.';

      if (err instanceof ChatAPIError) {
        errorMessage = err.message;
        if (err.statusCode === 401) {
          errorMessage = 'Your session has expired. Please log in again.';
          setTimeout(() => {
            if (typeof window !== 'undefined') window.location.href = '/login';
          }, 2000);
        }
      } else if (err instanceof Error) {
        errorMessage = err.message;
      }

      setError(errorMessage);

      setMessages((prev) =>
        prev
          .filter((msg) => !msg.isLoading)
          .concat({
            id: `error-${Date.now()}`,
            role: 'assistant',
            content: `❌ ${errorMessage}`,
            timestamp: new Date().toISOString(),
          })
      );
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const handleNewConversation = () => {
    setMessages([]);
    setConversationId(null);
    setError(null);
    if (typeof window !== 'undefined') localStorage.removeItem('chat_conversation_id');
  };

  if (!isOpen) return null;

  return (
    <div
      className="fixed bottom-4 right-4 w-96 max-w-[calc(100vw-2rem)] h-[600px] max-h-[calc(100vh-6rem)] bg-white rounded-lg shadow-2xl flex flex-col border border-gray-200 z-50 sm:bottom-4 sm:right-4"
      role="dialog"
      aria-label="Todo Assistant Chat"
      aria-describedby="chat-description"
    >
      {/* Header */}
      <header className="flex items-center justify-between p-4 border-b border-gray-200 bg-gradient-to-r from-blue-500 to-blue-600 text-white rounded-t-lg">
        <div>
          <h2 id="chat-title" className="font-semibold text-lg">Todo Assistant</h2>
          <p id="chat-description" className="text-xs text-blue-100">AI-powered task management</p>
        </div>
        <div className="flex items-center gap-2" role="toolbar" aria-label="Chat controls">
          <button
            onClick={handleNewConversation}
            className="text-white hover:bg-blue-700 p-2 rounded transition-colors focus:outline-none focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-blue-600"
            title="New conversation"
            aria-label="Start new conversation"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 4v16m8-8H4" />
            </svg>
          </button>
          <button
            onClick={onClose}
            className="text-white hover:bg-blue-700 p-2 rounded transition-colors focus:outline-none focus:ring-2 focus:ring-white focus:ring-offset-2 focus:ring-offset-blue-600"
            aria-label="Close chat"
          >
            <svg
              className="w-5 h-5"
              fill="none"
              stroke="currentColor"
              viewBox="0 0 24 24"
              aria-hidden="true"
            >
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </header>

      {/* Messages */}
      <main className="flex-1 overflow-y-auto p-4 space-y-4 bg-gray-50" role="log" aria-label="Chat messages" aria-live="polite">
        {messages.length === 0 && (
          <div className="text-center text-gray-500 mt-8" role="status">
            <p className="text-lg mb-2">👋 Hi! I'm your Todo Assistant</p>
            <p className="text-sm mb-4">I can help you manage your tasks with natural language!</p>
            <div className="text-left max-w-xs mx-auto text-xs space-y-2">
              <p className="font-semibold text-gray-700">Try saying:</p>
              <ul className="list-disc list-inside text-gray-600 space-y-1">
                <li>&quot;Add buy groceries&quot;</li>
                <li>&quot;Show my tasks&quot;</li>
                <li>&quot;Mark task 3 as done&quot;</li>
                <li>&quot;What&apos;s pending?&quot;</li>
              </ul>
            </div>
          </div>
        )}

        {messages.map((message) => (
          <div key={message.id} className={`flex ${message.role === 'user' ? 'justify-end' : 'justify-start'}`}>
            <div className={`max-w-[80%] rounded-lg p-3 ${
              message.role === 'user'
                ? 'bg-blue-500 text-white'
                : message.isLoading
                ? 'bg-gray-200 text-gray-600 animate-pulse'
                : 'bg-white text-gray-800 border border-gray-200'
            }`}>
              <p className="text-sm whitespace-pre-wrap">{message.content}</p>
              <p className={`text-xs mt-1 ${message.role === 'user' ? 'text-blue-100' : 'text-gray-500'}`}>
                {new Date(message.timestamp).toLocaleTimeString()}
              </p>
            </div>
          </div>
        ))}

        <div ref={messagesEndRef} />
      </main>

      {/* Error display */}
      {error && (
        <div className="px-4 py-2 bg-red-50 border-t border-red-200">
          <p className="text-xs text-red-600">{error}</p>
        </div>
      )}

      {/* Input */}
      <footer className="p-4 border-t border-gray-200 bg-white rounded-b-lg">
        <form
          onSubmit={(e) => { e.preventDefault(); handleSend(); }}
          className="flex gap-2"
        >
          <label htmlFor="chat-input" className="sr-only">Type your message</label>
          <textarea
            id="chat-input"
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Type your message... (Enter to send, Shift+Enter for new line)"
            className="flex-1 resize-none border border-gray-300 rounded-lg px-3 py-2 text-sm text-gray-900 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            rows={2}
            disabled={isLoading}
            aria-describedby="chat-input-hint"
          />
          <button
            type="submit"
            disabled={!input.trim() || isLoading}
            className="px-4 py-2 bg-blue-500 text-white rounded-lg hover:bg-blue-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            aria-label="Send message"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24" aria-hidden="true">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M12 19l9 2-9-18-9 18 9-2zm0 0v-8" />
            </svg>
          </button>
        </form>
        <p id="chat-input-hint" className="text-xs text-gray-500 mt-2">
          💡 Tip: Reference tasks by their number (e.g., &quot;complete task 5&quot;)
        </p>
      </footer>
    </div>
  );
}
