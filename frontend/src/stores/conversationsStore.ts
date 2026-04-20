import { create } from 'zustand';

export interface Conversation {
  id: number;
  user_id: number;
  title: string;
  created_at: string;
}

interface Message {
  id: number;
  role: string;
  content: string;
  sources: any[];
  createdAt: string;
}

interface ConversationsState {
  conversations: Conversation[];
  currentConversationId: number | null;
  loading: boolean;
  error: string | null;
  
  fetchConversations: () => Promise<void>;
  createConversation: (title: string) => Promise<Conversation | null>;
  deleteConversation: (id: number) => Promise<void>;
  setCurrentConversation: (id: number | null) => void;
  fetchConversationMessages: (id: number) => Promise<Message[]>;
}

export const useConversationsStore = create<ConversationsState>((set, get) => ({
  conversations: [],
  currentConversationId: null,
  loading: false,
  error: null,
  
  fetchConversations: async () => {
    set({ loading: true, error: null });
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/conversations/', {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      
      if (!response.ok) {
        throw new Error('Failed to fetch conversations');
      }
      
      const data = await response.json();
      set({ conversations: data, loading: false });
    } catch (error) {
      set({ error: (error as Error).message, loading: false });
    }
  },
  
  createConversation: async (title: string) => {
    set({ loading: true, error: null });
    try {
      const token = localStorage.getItem('token');
      const response = await fetch('http://localhost:8000/api/conversations/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`,
        },
        body: JSON.stringify({ title }),
      });
      
      if (!response.ok) {
        throw new Error('Failed to create conversation');
      }
      
      const conversation = await response.json();
      set(state => ({
        conversations: [conversation, ...state.conversations],
        currentConversationId: conversation.id,
        loading: false,
      }));
      
      return conversation;
    } catch (error) {
      set({ error: (error as Error).message, loading: false });
      return null;
    }
  },
  
  deleteConversation: async (id: number) => {
    set({ loading: true, error: null });
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/conversations/${id}`, {
        method: 'DELETE',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      
      if (!response.ok) {
        throw new Error('Failed to delete conversation');
      }
      
      set(state => ({
        conversations: state.conversations.filter(c => c.id !== id),
        currentConversationId: state.currentConversationId === id ? null : state.currentConversationId,
        loading: false,
      }));
    } catch (error) {
      set({ error: (error as Error).message, loading: false });
    }
  },
  
  setCurrentConversation: (id: number | null) => {
    set({ currentConversationId: id });
  },
  
  fetchConversationMessages: async (id: number) => {
    try {
      const token = localStorage.getItem('token');
      const response = await fetch(`http://localhost:8000/api/conversations/${id}/messages`, {
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
      
      if (!response.ok) {
        throw new Error('Failed to fetch messages');
      }
      
      const messages = await response.json();
      return messages;
    } catch (error) {
      console.error('Error fetching messages:', error);
      return [];
    }
  },
}));
