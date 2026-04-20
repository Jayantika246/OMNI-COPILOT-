import React from 'react';
import styles from './EmailCard.module.css';

interface EmailCardProps {
  subject: string;
  from: string;
  date: string;
  snippet: string;
  url: string;
}

export const EmailCard: React.FC<EmailCardProps> = ({
  subject,
  from,
  date,
  snippet,
  url,
}) => {
  const handleOpen = (e: React.MouseEvent) => {
    e.stopPropagation();
    window.open(url, '_blank', 'noopener,noreferrer');
  };

  return (
    <div className={styles.emailCard} onClick={handleOpen}>
      <div className={styles.emailIcon}>📧</div>
      <div className={styles.emailContent}>
        <div className={styles.emailSubject}>{subject}</div>
        <div className={styles.emailMetadata}>
          <span className={styles.emailFrom}>{from}</span>
          <span className={styles.emailSeparator}>•</span>
          <span>{date}</span>
        </div>
        <div className={styles.emailPreview}>{snippet}</div>
        <div className={styles.emailActions}>
          <button className={styles.openButton} onClick={handleOpen}>
            Open in Gmail →
          </button>
        </div>
      </div>
    </div>
  );
};
