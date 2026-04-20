import styles from './IntegrationCard.module.css';

interface IntegrationCardProps {
  provider: 'drive' | 'gmail' | 'calendar' | 'notion' | 'slack' | 'discord' | 'meet' | 'github';
  connected: boolean;
  onConnect: () => void;
  onSkip: () => void;
  onDisconnect?: () => void;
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
  },
  discord: {
    name: 'Discord',
    logo: '🎮',
    description: 'Search your Discord messages and servers'
  },
  meet: {
    name: 'Google Meet',
    logo: '📹',
    description: 'Schedule and manage Google Meet calls'
  },
  github: {
    name: 'GitHub',
    logo: '⚫',
    description: 'Manage repos, issues, and pull requests'
  }
};

export default function IntegrationCard({ provider, connected, onConnect, onSkip, onDisconnect }: IntegrationCardProps) {
  const info = providerInfo[provider];

  return (
    <div className={`${styles.card} ${connected ? styles.connected : ''}`}>
      <div className={styles.logo}>{info.logo}</div>
      <h3 className={styles.name}>{info.name}</h3>
      <p className={styles.description}>{info.description}</p>
      
      {connected ? (
        <div className={styles.connectedSection}>
          <div className={styles.connectedBadge}>✓ Connected</div>
          {onDisconnect && (
            <button className={styles.disconnectButton} onClick={onDisconnect}>
              Disconnect
            </button>
          )}
        </div>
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
