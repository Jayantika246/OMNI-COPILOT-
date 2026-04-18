import { useState } from 'react';
import FilterPills from './FilterPills';
import MessageBubble from './MessageBubble';
import TypingIndicator from './TypingIndicator';
import ChatInput from './ChatInput';
import { SuggestionChips } from './SuggestionChips';
import { useChatStore } from '../stores/chatStore';
import styles from './ChatArea.module.css';

export default function ChatArea() {
  const [filter, setFilter] = useState<'all' | 'docs' | 'mail' | 'calendar'>('all');
  const { messages, isStreaming, streamingContent, error, sendMessage } = useChatStore();

  const handleSendMessage = (message: string) => {
    sendMessage(message, filter);
  };
  
  const handleSuggestionClick = (suggestion: string) => {
    handleSendMessage(suggestion);
  };

  return (
    <div className={styles.chatArea}>
      <div className={styles.header}>
        <FilterPills activeFilter={filter} onFilterChange={setFilter} />
      </div>
      <div className={styles.messagesContainer}>
        {messages.length === 0 && !isStreaming && (
          <div className={styles.emptyState}>
            <h2>Welcome to Omni Copilot</h2>
            <p>Ask me anything about your connected tools</p>
            <SuggestionChips onSuggestionClick={handleSuggestionClick} />
          </div>
        )}
        {messages.map((message) => (
          <MessageBubble
            key={message.id}
            role={message.role}
            content={message.content}
            sources={message.sources}
            activeFilter={filter}
          />
        ))}
        {isStreaming && streamingContent && (
          <MessageBubble
            role="assistant"
            content={streamingContent}
            activeFilter={filter}
          />
        )}
        {isStreaming && !streamingContent && <TypingIndicator />}
        {error && (
          <div className={styles.errorMessage}>
            <span>Error: {error}</span>
          </div>
        )}
      </div>
      <div className={styles.inputContainer}>
        <ChatInput onSendMessage={handleSendMessage} />
      </div>
    </div>
  );
}
