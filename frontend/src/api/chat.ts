import type { ChatRequest } from '../types';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface SSEMessage {
  type: 'token' | 'sources' | 'error' | 'done';
  data?: string;
  sources?: any[];
  error?: string;
}

export async function sendChatMessage(
  request: ChatRequest,
  token: string,
  onToken: (token: string) => void,
  onSources: (sources: any[]) => void,
  onError: (error: string) => void,
  onDone: () => void,
  onConversationId?: (conversationId: number) => void
): Promise<void> {
  try {
    const response = await fetch(`${API_BASE_URL}/api/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        'Authorization': `Bearer ${token}`,
      },
      body: JSON.stringify(request),
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(errorData.detail || `HTTP error! status: ${response.status}`);
    }

    // Extract conversation ID from headers
    const conversationIdHeader = response.headers.get('X-Conversation-Id');
    if (conversationIdHeader && onConversationId) {
      onConversationId(parseInt(conversationIdHeader, 10));
    }

    if (!response.body) {
      throw new Error('Response body is null');
    }

    const reader = response.body.getReader();
    const decoder = new TextDecoder();
    let buffer = '';

    while (true) {
      const { done, value } = await reader.read();
      
      if (done) {
        onDone();
        break;
      }

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split('\n');
      buffer = lines.pop() || '';

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.slice(6);
          
          if (data === '[DONE]') {
            onDone();
            return;
          }

          try {
            const message: SSEMessage = JSON.parse(data);
            
            switch (message.type) {
              case 'token':
                if (message.data) {
                  onToken(message.data);
                }
                break;
              case 'sources':
                if (message.sources) {
                  onSources(message.sources);
                }
                break;
              case 'error':
                if (message.error) {
                  onError(message.error);
                }
                break;
              case 'done':
                onDone();
                return;
            }
          } catch (e) {
            console.error('Failed to parse SSE message:', e);
          }
        }
      }
    }
  } catch (error) {
    const errorMessage = error instanceof Error ? error.message : 'Failed to send message';
    onError(errorMessage);
  }
}
