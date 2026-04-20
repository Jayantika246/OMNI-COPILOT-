import { useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useIntegrationsStore } from '../stores/integrationsStore';
import { useConversationsStore } from '../stores/conversationsStore';
import { useChatStore } from '../stores/chatStore';
import styles from './IntegrationsPanelSidebar.module.css';

export default function IntegrationsPanelSidebar() {
  const { integrations, fetchIntegrations } = useIntegrationsStore();
  const {
    conversations,
    currentConversationId,
    fetchConversations,
    setCurrentConversation,
  } = useConversationsStore();
  const { setMessages, setCurrentConversation: setChatConversation } = useChatStore();
  const navigate = useNavigate();

  useEffect(() => {
    fetchIntegrations();
    fetchConversations();
    // Cleanup empty conversations on load
    cleanupEmptyConversations();
  }, [fetchIntegrations, fetchConversations]);

  const cleanupEmptyConversations = async () => {
    try {
      const token = localStorage.getItem('token');
      await fetch('http://localhost:8000/api/conversations/cleanup', {
        method: 'POST',
        headers: {
          'Authorization': `Bearer ${token}`,
        },
      });
    } catch (error) {
      console.error('Failed to cleanup empty conversations:', error);
    }
  };

  const handleNewChat = () => {
    // Clear current conversation and messages
    setCurrentConversation(null);
    setChatConversation(null);
    setMessages([]);
  };

  const handleSelectConversation = async (id: number) => {
    setCurrentConversation(id);
    setChatConversation(id);
    
    const conversationMessages = await useConversationsStore.getState().fetchConversationMessages(id);
    const typedMessages = conversationMessages.map(msg => ({
      ...msg,
      role: msg.role as 'user' | 'assistant',
    }));
    setMessages(typedMessages);
  };

  const handleDeleteConversation = async (e: React.MouseEvent, id: number) => {
    e.stopPropagation();
    if (confirm('Delete this conversation?')) {
      await useConversationsStore.getState().deleteConversation(id);
      // If we deleted the current conversation, clear the chat
      if (id === currentConversationId) {
        setCurrentConversation(null);
        setChatConversation(null);
        setMessages([]);
      }
    }
  };

  const truncateTitle = (title: string, maxLength: number = 35) => {
    if (title.length <= maxLength) return title;
    return title.substring(0, maxLength) + '...';
  };

  const getProviderIcon = (provider: string) => {
    switch (provider) {
      case 'drive':
        return (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M7.71 3.5L1.15 15L4.58 21L11.13 9.5L7.71 3.5ZM8.43 21H22.57L19.14 15H5L8.43 21ZM12.87 9.5L19.42 21L22.85 15L16.29 3.5L12.87 9.5Z" fill="currentColor"/>
          </svg>
        );
      case 'gmail':
        return (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M20 4H4C2.9 4 2.01 4.9 2.01 6L2 18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V6C22 4.9 21.1 4 20 4ZM20 8L12 13L4 8V6L12 11L20 6V8Z" fill="currentColor"/>
          </svg>
        );
      case 'calendar':
        return (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M19 3H18V1H16V3H8V1H6V3H5C3.89 3 3 3.9 3 5V19C3 20.1 3.89 21 5 21H19C20.1 21 21 20.1 21 19V5C21 3.9 20.1 3 19 3ZM19 19H5V8H19V19Z" fill="currentColor"/>
          </svg>
        );
      case 'notion':
        return (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M4 6H2V20C2 21.1 2.9 22 4 22H18V20H4V6ZM20 2H8C6.9 2 6 2.9 6 4V16C6 17.1 6.9 18 8 18H20C21.1 18 22 17.1 22 16V4C22 2.9 21.1 2 20 2ZM20 16H8V4H20V16Z" fill="currentColor"/>
          </svg>
        );
      case 'slack':
        return (
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path d="M6 2C4.9 2 4 2.9 4 4V16C4 17.1 4.9 18 6 18H18C19.1 18 20 17.1 20 16V4C20 2.9 19.1 2 18 2H6ZM6 4H18V16H6V4ZM7 6V8H17V6H7ZM7 10V12H14V10H7Z" fill="currentColor"/>
          </svg>
        );
      default:
        return null;
    }
  };

  const getProviderName = (provider: string) => {
    switch (provider) {
      case 'drive':
        return 'Google Drive';
      case 'gmail':
        return 'Gmail';
      case 'calendar':
        return 'Google Calendar';
      case 'notion':
        return 'Notion';
      case 'slack':
        return 'Slack';
      default:
        return provider;
    }
  };

  // Show only last 5 conversations
  const recentConversations = conversations.slice(0, 5);

  return (
    <div className={styles.panel}>
      {/* Conversations Section */}
      <div className={styles.conversationsSection}>
        <div className={styles.sectionHeader}>
          <h3 className={styles.sectionTitle}>Conversations</h3>
          <button className={styles.newChatButton} onClick={handleNewChat} title="New chat">
            +
          </button>
        </div>
        <div className={styles.conversationsList}>
          {recentConversations.length === 0 ? (
            <div className={styles.emptyState}>No conversations yet</div>
          ) : (
            recentConversations.map((conversation) => (
              <div
                key={conversation.id}
                className={`${styles.conversationItem} ${
                  conversation.id === currentConversationId ? styles.active : ''
                }`}
                onClick={() => handleSelectConversation(conversation.id)}
                title={conversation.title}
              >
                <svg width="16" height="16" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
                  <path d="M20 2H4C2.9 2 2 2.9 2 4V22L6 18H20C21.1 18 22 17.1 22 16V4C22 2.9 21.1 2 20 2Z" fill="currentColor"/>
                </svg>
                <span className={styles.conversationTitle}>
                  {truncateTitle(conversation.title)}
                </span>
                <button
                  className={styles.deleteButton}
                  onClick={(e) => handleDeleteConversation(e, conversation.id)}
                  title="Delete conversation"
                  aria-label="Delete conversation"
                >
                  ×
                </button>
              </div>
            ))
          )}
        </div>
      </div>

      {/* Integrations Section */}
      <div className={styles.integrationsSection}>
        <div className={styles.sectionHeader}>
          <h3 className={styles.sectionTitle}>Integrations</h3>
        </div>
        <div className={styles.integrationsList}>
          {integrations.map((integration) => (
            <div key={integration.id} className={styles.integrationItem}>
              <div className={styles.integrationIcon}>
                {getProviderIcon(integration.provider)}
              </div>
              <div className={styles.integrationInfo}>
                <span className={styles.integrationName}>
                  {getProviderName(integration.provider)}
                </span>
              </div>
              <div
                className={`${styles.statusDot} ${
                  integration.connected ? styles.connected : styles.disconnected
                }`}
                aria-label={integration.connected ? 'Connected' : 'Disconnected'}
              />
            </div>
          ))}
        </div>
      </div>

      <button 
        className={styles.connectMoreButton}
        onClick={() => navigate('/onboarding')}
      >
        + Connect more
      </button>
    </div>
  );
}
