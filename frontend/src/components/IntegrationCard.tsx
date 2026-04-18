import styles from './IntegrationCard.module.css';

interface IntegrationCardProps {
  provider: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack';
  connected: boolean;
  onConnect: () => void;
  onSkip: () => void;
}

const providerInfo = {
  drive: {
    name: 'Google Drive',
    logo: '📁',
    description: 'Search your documents and files'
  },
  gmail: {
    name: 'Gmail',
    logo: '📧',
    description: 'Search your email conversations'
  },
  calendar: {
    name: 'Google Calendar',
    logo: '📅',
    description: 'Access your schedule and events'
  },
  notion: {
    name: 'Notion',
    logo: '📝',
    description: 'Search your notes and pages'
  },
  slack: {
    name: 'Slack',
    logo: '💬',
    description: 'Search team messages and channels'
  }
};

export default function IntegrationCard({ provider, connected, onConnect, onSkip }: IntegrationCardProps) {
  const info = providerInfo[provider];

  return (
    <div className={`${styles.card} ${connected ? styles.connected : ''}`}>
      <div className={styles.logo}>{info.logo}</div>
      <h3 className={styles.name}>{info.name}</h3>
      <p className={styles.description}>{info.description}</p>
      
      {connected ? (
        <div className={styles.connectedBadge}>✓ Connected</div>
      ) : (
        <div className={styles.actions}>
          <button className={styles.connectButton} onClick={onConnect}>
            Connect
          </button>
          <button className={styles.skipButton} onClick={onSkip}>
            Skip
          </button>
        </div>
      )}
    </div>
  );
}
