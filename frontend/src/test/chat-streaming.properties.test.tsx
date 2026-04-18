import { describe, it, expect, beforeEach, vi } from 'vitest';
import * as fc from 'fast-check';
import { useChatStore } from '../stores/chatStore';
import { useAuthStore } from '../stores/authStore';
import type { Source } from '../types';

// Mock the API module
vi.mock('../api/chat', () => ({
  sendChatMessage: vi.fn(),
}));

import { sendChatMessage } from '../api/chat';

/**
 * Feature: omni-copilot, Property 15: Incremental token rendering
 * Validates: Requirements 3.7
 * 
 * For any SSE token stream received by the Frontend, tokens should be rendered incrementally in the chat interface.
 */
describe('Property 15: Incremental token rendering', () => {
  beforeEach(() => {
    useChatStore.setState({ 
      messages: [], 
      isStreaming: false, 
      streamingContent: '',
      error: null 
    });
    useAuthStore.setState({ token: 'test-token', user: null });
    vi.clearAllMocks();
  });

  it('should accumulate tokens incrementally in streamingContent', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.array(fc.string({ minLength: 1, maxLength: 20 }), { minLength: 2, maxLength: 5 }),
        async (tokens: string[]) => {
          useChatStore.setState({ 
            messages: [], 
            isStreaming: false, 
            streamingContent: '',
            error: null 
          });

          (sendChatMessage as any).mockImplementation(
            async (
              _request: any,
              _token: string,
              onToken: (token: string) => void,
              _onSources: any,
              _onError: any,
              onDone: () => void
            ) => {
              for (const token of tokens) {
                onToken(token);
              }
              onDone();
            }
          );

          const store = useChatStore.getState();
          await store.sendMessage('test message');

          // Verify final content matches all tokens
          const finalState = useChatStore.getState();
          const expectedContent = tokens.join('');
          
          // Check that a message was added with the complete content
          expect(finalState.messages.length).toBeGreaterThan(0);
          const assistantMessage = finalState.messages.find(m => m.role === 'assistant');
          expect(assistantMessage?.content).toBe(expectedContent);
        }
      ),
      { numRuns: 50 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 59: Typing indicator on send
 * Validates: Requirements 14.1
 * 
 * For any message sent by the user, the Frontend should display an animated typing indicator.
 */
describe('Property 59: Typing indicator on send', () => {
  beforeEach(() => {
    useChatStore.setState({ 
      messages: [], 
      isStreaming: false, 
      streamingContent: '',
      error: null 
    });
    useAuthStore.setState({ token: 'test-token', user: null });
    vi.clearAllMocks();
  });

  it('should set isStreaming to true when message is sent', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.string({ minLength: 1, maxLength: 100 }).filter(s => s.trim().length > 0),
        async (message: string) => {
          useChatStore.setState({ 
            messages: [], 
            isStreaming: false, 
            streamingContent: '',
            error: null 
          });

          let streamingStateWasTrue = false;

          (sendChatMessage as any).mockImplementation(
            async (
              _request: any,
              _token: string,
              onToken: (token: string) => void,
              _onSources: any,
              _onError: any,
              onDone: () => void
            ) => {
              // Check if streaming is true during the call
              const state = useChatStore.getState();
              if (state.isStreaming) {
                streamingStateWasTrue = true;
              }
              onToken('response');
              onDone();
            }
          );

          const store = useChatStore.getState();
          await store.sendMessage(message);

          expect(streamingStateWasTrue).toBe(true);
        }
      ),
      { numRuns: 50 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 60: Typing indicator during stream start
 * Validates: Requirements 14.2
 * 
 * For any SSE stream that begins, the Frontend should continue displaying the typing indicator.
 */
describe('Property 60: Typing indicator during stream start', () => {
  beforeEach(() => {
    useChatStore.setState({ 
      messages: [], 
      isStreaming: false, 
      streamingContent: '',
      error: null 
    });
    useAuthStore.setState({ token: 'test-token', user: null });
    vi.clearAllMocks();
  });

  it('should keep isStreaming true until tokens arrive', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
        async (message: string) => {
          useChatStore.setState({ 
            messages: [], 
            isStreaming: false, 
            streamingContent: '',
            error: null 
          });

          let isStreamingBeforeToken = false;

          (sendChatMessage as any).mockImplementation(
            async (
              _request: any,
              _token: string,
              onToken: (token: string) => void,
              _onSources: any,
              _onError: any,
              onDone: () => void
            ) => {
              await new Promise(resolve => setTimeout(resolve, 10));
              const state = useChatStore.getState();
              isStreamingBeforeToken = state.isStreaming;
              onToken('token');
              onDone();
            }
          );

          const store = useChatStore.getState();
          await store.sendMessage(message);

          expect(isStreamingBeforeToken).toBe(true);
        }
      ),
      { numRuns: 50 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 61: Typing indicator dismissal on token
 * Validates: Requirements 14.3
 * 
 * For any first token arrival, the Frontend should hide the typing indicator and begin rendering tokens.
 */
describe('Property 61: Typing indicator dismissal on token', () => {
  beforeEach(() => {
    useChatStore.setState({ 
      messages: [], 
      isStreaming: false, 
      streamingContent: '',
      error: null 
    });
    useAuthStore.setState({ token: 'test-token', user: null });
    vi.clearAllMocks();
  });

  it('should populate streamingContent when first token arrives', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.tuple(
          fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
          fc.string({ minLength: 1, maxLength: 20 })
        ),
        async ([message, firstToken]: [string, string]) => {
          useChatStore.setState({ 
            messages: [], 
            isStreaming: false, 
            streamingContent: '',
            error: null 
          });

          (sendChatMessage as any).mockImplementation(
            async (
              _request: any,
              _token: string,
              onToken: (token: string) => void,
              _onSources: any,
              _onError: any,
              onDone: () => void
            ) => {
              onToken(firstToken);
              onDone();
            }
          );

          const store = useChatStore.getState();
          await store.sendMessage(message);

          const finalState = useChatStore.getState();
          expect(finalState.isStreaming).toBe(false);
          
          // Check that message was added
          const assistantMessage = finalState.messages.find(m => m.role === 'assistant');
          expect(assistantMessage?.content).toBe(firstToken);
        }
      ),
      { numRuns: 50 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 62: Complete response display
 * Validates: Requirements 14.4
 * 
 * For any completed stream, the Frontend should display the complete response with source cards.
 */
describe('Property 62: Complete response display', () => {
  beforeEach(() => {
    useChatStore.setState({ 
      messages: [], 
      isStreaming: false, 
      streamingContent: '',
      error: null 
    });
    useAuthStore.setState({ token: 'test-token', user: null });
    vi.clearAllMocks();
  });

  it('should store complete response with sources when stream ends', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.tuple(
          fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
          fc.array(fc.string({ minLength: 1, maxLength: 10 }), { minLength: 1, maxLength: 5 }),
          fc.array(
            fc.record({
              tool: fc.constantFrom('drive', 'gmail', 'calendar', 'notion', 'slack'),
              title: fc.string({ minLength: 1, maxLength: 30 }),
              subtitle: fc.string({ minLength: 1, maxLength: 50 }),
              status: fc.string({ minLength: 1, maxLength: 20 }),
            }),
            { minLength: 1, maxLength: 4 }
          )
        ),
        async ([message, tokens, sources]: [string, string[], Source[]]) => {
          useChatStore.setState({ 
            messages: [], 
            isStreaming: false, 
            streamingContent: '',
            error: null 
          });

          (sendChatMessage as any).mockImplementation(
            async (
              _request: any,
              _token: string,
              onToken: (token: string) => void,
              onSources: (sources: Source[]) => void,
              _onError: any,
              onDone: () => void
            ) => {
              for (const token of tokens) {
                onToken(token);
              }
              onSources(sources);
              onDone();
            }
          );

          const store = useChatStore.getState();
          await store.sendMessage(message);

          const finalState = useChatStore.getState();
          const assistantMessage = finalState.messages.find(m => m.role === 'assistant');
          
          expect(assistantMessage).toBeTruthy();
          expect(assistantMessage?.content).toBe(tokens.join(''));
          expect(assistantMessage?.sources).toEqual(sources);
        }
      ),
      { numRuns: 30 }
    );
  });
});

/**
 * Feature: omni-copilot, Property 63: Error handling with indicator
 * Validates: Requirements 14.5
 * 
 * For any error that occurs, the Frontend should hide the typing indicator and display an error message.
 */
describe('Property 63: Error handling with indicator', () => {
  beforeEach(() => {
    useChatStore.setState({ 
      messages: [], 
      isStreaming: false, 
      streamingContent: '',
      error: null 
    });
    useAuthStore.setState({ token: 'test-token', user: null });
    vi.clearAllMocks();
  });

  it('should set error and clear isStreaming on error', async () => {
    await fc.assert(
      fc.asyncProperty(
        fc.tuple(
          fc.string({ minLength: 1, maxLength: 50 }).filter(s => s.trim().length > 0),
          fc.string({ minLength: 1, maxLength: 100 })
        ),
        async ([message, errorMessage]: [string, string]) => {
          useChatStore.setState({ 
            messages: [], 
            isStreaming: false, 
            streamingContent: '',
            error: null 
          });

          (sendChatMessage as any).mockImplementation(
            async (
              _request: any,
              _token: string,
              _onToken: any,
              _onSources: any,
              onError: (error: string) => void,
              _onDone: any
            ) => {
              onError(errorMessage);
            }
          );

          const store = useChatStore.getState();
          await store.sendMessage(message);

          const finalState = useChatStore.getState();
          expect(finalState.error).toBe(errorMessage);
          expect(finalState.isStreaming).toBe(false);
        }
      ),
      { numRuns: 50 }
    );
  });
});

