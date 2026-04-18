import { create } from 'zustand';
import type { Conversation, Message, Source } from '../types';
import { sendChatMessage } from '../api/chat';
import { useAuthStore } from './authStore';

interface ChatState {
  conversations: Conversation[];
  currentConversation: Conversation | null;
  messages: Message[];
  isStreaming: boolean;
  streamingContent: string;
  error: string | null;
  sendMessage: (content: string, filter?: string) => Promise<void>;
  streamResponse: (conversationId: number) => void;
  addMessage: (message: Message) => void;
  setStreaming: (isStreaming: boolean) => void;
  appendStreamingContent: (token: string) => void;
  clearStreamingContent: () => void;
  setError: (error: string | null) => void;
  completeStreamingMessage: (sources?: Source[]) => void;
}

export const useChatStore = create<ChatState>((set, get) => ({
  conversations: [],
  currentConversation: null,
  messages: [],
  isStreaming: false,
  streamingContent: '',
  error: null,

  addMessage: (message: Message) => {
    set((state) => ({
      messages: [...state.messages, message],
    }));
  },

  setStreaming: (isStreaming: boolean) => {
    set({ isStreaming });
  },

  appendStreamingContent: (token: string) => {
    set((state) => ({
      streamingContent: state.streamingContent + token,
    }));
  },

  clearStreamingContent: () => {
    set({ streamingContent: '' });
  },

  setError: (error: string | null) => {
    set({ error, isStreaming: false });
  },

  completeStreamingMessage: (sources?: Source[]) => {
    const { streamingContent } = get();
    if (streamingContent) {
      const assistantMessage: Message = {
        id: Date.now(),
        role: 'assistant',
        content: streamingContent,
        sources,
        createdAt: new Date().toISOString(),
      };
      get().addMessage(assistantMessage);
    }
    set({ streamingContent: '', isStreaming: false });
  },

  sendMessage: async (content: string, filter?: string) => {
    const token = useAuthStore.getState().token;
    
    if (!token) {
      set({ error: 'Not authenticated' });
      return;
    }

    // Add user message
    const userMessage: Message = {
      id: Date.now(),
      role: 'user',
      content,
      createdAt: new Date().toISOString(),
    };
    get().addMessage(userMessage);

    // Clear previous error and streaming content
    set({ error: null, streamingContent: '', isStreaming: true });

    const conversationId = get().currentConversation?.id;

    await sendChatMessage(
      {
        message: content,
        conversationId,
        filter: filter as 'all' | 'docs' | 'mail' | 'calendar' | undefined,
      },
      token,
      // onToken
      (token: string) => {
        get().appendStreamingContent(token);
      },
      // onSources
      (sources: Source[]) => {
        get().completeStreamingMessage(sources);
      },
      // onError
      (error: string) => {
        get().setError(error);
      },
      // onDone
      () => {
        const { streamingContent } = get();
        if (streamingContent) {
          get().completeStreamingMessage();
        }
      }
    );
  },

  streamResponse: (conversationId: number) => {
    // This method is kept for backward compatibility but not used in SSE implementation
    console.log('Streaming response for conversation:', conversationId);
  },
}));
