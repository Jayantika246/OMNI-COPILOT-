import type { Source } from '../types';
import styles from './SourceCard.module.css';
import { FileCard } from './FileCard';
import { EmailCard } from './EmailCard';
import { EmailSentCard } from './EmailSentCard';

interface SourceCardProps {
  source: Source;
}

// Tool-specific icon components
const DriveIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M7.71 3.5L1.15 15L4.58 21L11.13 9.5L7.71 3.5ZM8.43 21L12.85 21L19.42 9.5L14.99 9.5L8.43 21ZM22.28 21L18.86 15L12.29 15L15.71 21L22.28 21Z" fill="currentColor"/>
  </svg>
);

const GmailIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M20 4H4C2.9 4 2.01 4.9 2.01 6L2 18C2 19.1 2.9 20 4 20H20C21.1 20 22 19.1 22 18V6C22 4.9 21.1 4 20 4ZM20 8L12 13L4 8V6L12 11L20 6V8Z" fill="currentColor"/>
  </svg>
);

const CalendarIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M19 4H18V2H16V4H8V2H6V4H5C3.89 4 3.01 4.9 3.01 6L3 20C3 21.1 3.89 22 5 22H19C20.1 22 21 21.1 21 20V6C21 4.9 20.1 4 19 4ZM19 20H5V10H19V20ZM19 8H5V6H19V8ZM7 12H12V17H7V12Z" fill="currentColor"/>
  </svg>
);

const NotionIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M4 4H20V20H4V4ZM6 6V18H18V6H6ZM8 8H16V10H8V8ZM8 12H16V14H8V12Z" fill="currentColor"/>
  </svg>
);

const SlackIcon = () => (
  <svg width="20" height="20" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
    <path d="M6 15C6 16.1 5.1 17 4 17C2.9 17 2 16.1 2 15C2 13.9 2.9 13 4 13H6V15ZM7 15C7 13.9 7.9 13 9 13C10.1 13 11 13.9 11 15V20C11 21.1 10.1 22 9 22C7.9 22 7 21.1 7 20V15Z" fill="currentColor"/>
    <path d="M9 6C7.9 6 7 5.1 7 4C7 2.9 7.9 2 9 2C10.1 2 11 2.9 11 4V6H9ZM9 7C10.1 7 11 7.9 11 9C11 10.1 10.1 11 9 11H4C2.9 11 2 10.1 2 9C2 7.9 2.9 7 4 7H9Z" fill="currentColor"/>
    <path d="M18 9C18 7.9 18.9 7 20 7C21.1 7 22 7.9 22 9C22 10.1 21.1 11 20 11H18V9ZM17 9C17 10.1 16.1 11 15 11C13.9 11 13 10.1 13 9V4C13 2.9 13.9 2 15 2C16.1 2 17 2.9 17 4V9Z" fill="currentColor"/>
    <path d="M15 18C16.1 18 17 18.9 17 20C17 21.1 16.1 22 15 22C13.9 22 13 21.1 13 20V18H15ZM15 17C13.9 17 13 16.1 13 15C13 13.9 13.9 13 15 13H20C21.1 13 22 13.9 22 15C22 16.1 21.1 17 20 17H15Z" fill="currentColor"/>
  </svg>
);

const getToolIcon = (tool: Source['tool']) => {
  switch (tool) {
    case 'drive':
      return <DriveIcon />;
    case 'gmail':
      return <GmailIcon />;
    case 'calendar':
      return <CalendarIcon />;
    case 'notion':
      return <NotionIcon />;
    case 'slack':
      return <SlackIcon />;
    default:
      return null;
  }
};

export default function SourceCard({ source }: SourceCardProps) {
  // Use specialized card for email sent confirmation
  if (source.tool === 'gmail' && source.type === 'email_sent' && source.metadata) {
    const meta = source.metadata;
    return (
      <EmailSentCard
        to={meta.to || source.subtitle?.replace('To: ', '') || 'Unknown'}
        subject={meta.subject || source.title?.replace('Email sent: ', '') || 'No Subject'}
        timestamp={meta.timestamp}
      />
    );
  }

  // Use specialized card for Drive files with metadata
  if (source.tool === 'drive' && source.type === 'file' && source.metadata) {
    const meta = source.metadata;
    return (
      <FileCard
        name={source.title}
        type={meta.fileType || 'FILE'}
        icon={meta.icon || '📄'}
        color={meta.color || '#5F6368'}
        owner={source.subtitle?.split('•')[0]?.trim() || 'Unknown'}
        modified={source.subtitle?.split('•')[1]?.trim() || 'Unknown'}
        size={meta.size}
        description={meta.description}
        url={source.url || ''}
      />
    );
  }

  // Use specialized card for Gmail emails with metadata
  if (source.tool === 'gmail' && source.type === 'email' && source.metadata) {
    const meta = source.metadata;
    return (
      <EmailCard
        subject={source.title}
        from={source.subtitle?.split('•')[0]?.trim() || 'Unknown'}
        date={source.subtitle?.split('•')[1]?.trim() || 'Unknown'}
        snippet={meta.snippet || ''}
        url={source.url || ''}
      />
    );
  }

  // Fallback to default card
  const handleClick = () => {
    if (source.url) {
      window.open(source.url, '_blank', 'noopener,noreferrer');
    }
  };

  return (
    <div 
      className={`${styles.sourceCard} ${source.url ? styles.clickable : ''}`}
      onClick={handleClick}
      role={source.url ? 'button' : undefined}
      tabIndex={source.url ? 0 : undefined}
    >
      <div className={styles.sourceIcon} data-tool={source.tool}>
        {getToolIcon(source.tool)}
      </div>
      <div className={styles.sourceInfo}>
        <div className={styles.sourceTitle}>{source.title}</div>
        <div className={styles.sourceSubtitle}>{source.subtitle}</div>
      </div>
      <div className={styles.sourceStatus}>{source.status}</div>
    </div>
  );
}
