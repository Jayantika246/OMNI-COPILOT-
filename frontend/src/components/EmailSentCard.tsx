import React from 'react';
import styles from './EmailSentCard.module.css';

interface EmailSentCardProps {
  to: string;
  subject: string;
  timestamp?: string;
}

export const EmailSentCard: React.FC<EmailSentCardProps> = ({
  to,
  subject,
  timestamp,
}) => {
  const formatTime = () => {
    if (timestamp) {
      return new Date(timestamp).toLocaleTimeString('en-US', {
        hour: 'numeric',
        minute: '2-digit',
        hour12: true
      });
    }
    return new Date().toLocaleTimeString('en-US', {
      hour: 'numeric',
      minute: '2-digit',
      hour12: true
    });
  };

  return (
    <div className={styles.emailSentCard}>
      <div className={styles.checkIcon}>✅</div>
      <div className={styles.emailContent}>
        <div className={styles.emailTitle}>Email Sent Successfully</div>
        <div className={styles.emailDetails}>
          <div className={styles.emailDetail}>
            <span className={styles.emailLabel}>To:</span>
            <span className={styles.emailValue}>{to}</span>
          </div>
          <div className={styles.emailDetail}>
            <span className={styles.emailLabel}>Subject:</span>
            <span className={styles.emailValue}>{subject}</span>
          </div>
          <div className={styles.emailDetail}>
            <span className={styles.emailLabel}>Sent:</span>
            <span className={styles.emailValue}>{formatTime()}</span>
          </div>
        </div>
      </div>
    </div>
  );
};
