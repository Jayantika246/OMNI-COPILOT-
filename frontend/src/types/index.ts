export interface User {
  id: number;
  email: string;
  name: string;
}

export interface Integration {
  id: number;
  provider: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack' | 'discord' | 'meet' | 'github';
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
  type?: string;
  title: string;
  subtitle: string;
  status: string;
  url?: string;
  metadata?: {
    fileType?: string;
    icon?: string;
    color?: string;
    size?: string;
    description?: string;
    thumbnail?: string;
    from?: string;
    date?: string;
    snippet?: string;
    [key: string]: any;
  };
}

export interface ChatRequest {
  message: string;
  conversationId?: number;
  filter?: 'all' | 'docs' | 'mail' | 'calendar';
}
