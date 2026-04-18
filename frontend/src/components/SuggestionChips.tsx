import React from 'react';
import styles from './SuggestionChips.module.css';
import { useIntegrationsStore } from '../stores/integrationsStore';

interface SuggestionChipsProps {
  onSuggestionClick: (suggestion: string) => void;
}

export const SuggestionChips: React.FC<SuggestionChipsProps> = ({ onSuggestionClick }) => {
  const { integrations } = useIntegrationsStore();
  
  // Generate suggestions based on connected integrations
  const getSuggestions = () => {
    const suggestions: string[] = [];
    
    const connectedIntegrations = integrations.filter(i => i.status === 'connected');
    
    if (connectedIntegrations.some(i => i.name === 'Gmail')) {
      suggestions.push('Show my recent emails');
      suggestions.push('Find emails from last week');
    }
    
    if (connectedIntegrations.some(i => i.name === 'Google Drive')) {
      suggestions.push('Search my documents');
      suggestions.push('Find recent files');
    }
    
    if (connectedIntegrations.some(i => i.name === 'Google Calendar')) {
      suggestions.push('What\'s on my calendar today?');
      suggestions.push('Show upcoming meetings');
    }
    
    if (connectedIntegrations.some(i => i.name === 'Notion')) {
      suggestions.push('Search my Notion pages');
      suggestions.push('Find project notes');
    }
    
    if (connectedIntegrations.some(i => i.name === 'Slack')) {
      suggestions.push('Search Slack messages');
      suggestions.push('Find team discussions');
    }
    
    // Default suggestions if no integrations
    if (suggestions.length === 0) {
      suggestions.push('Connect an integration to get started');
      suggestions.push('What can you help me with?');
    }
    
    return suggestions.slice(0, 4); // Show max 4 suggestions
  };
  
  const suggestions = getSuggestions();
  
  return (
    <div className={styles.container}>
      <div className={styles.label}>Try asking:</div>
      <div className={styles.chips}>
        {suggestions.map((suggestion, index) => (
          <button
            key={index}
            className={styles.chip}
            onClick={() => onSuggestionClick(suggestion)}
          >
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );
};
