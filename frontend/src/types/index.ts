export interface User {
  id: number;
  email: string;
  name: string;
}

export interface Integration {
  id: number;
  provider: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack';
  connected: boolean;
  scope: string;
}

export interface Conversation {
  id: number;
  title: string;
  createdAt: string;
}

export interface Message {
  id: number;
  role: 'user' | 'assistant';
  content: string;
  sources?: Source[];
  createdAt: string;
}

export interface Source {
  tool: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack';
  title: string;
  subtitle: string;
  status: string;
  url?: string;
}

export interface ChatRequest {
  message: string;
  conversationId?: number;
  filter?: 'all' | 'docs' | 'mail' | 'calendar';
}
