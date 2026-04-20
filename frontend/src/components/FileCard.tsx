import React from 'react';
import styles from './FileCard.module.css';

interface FileCardProps {
  name: string;
  type: string;
  icon: string;
  color: string;
  owner: string;
  modified: string;
  size?: string;
  description?: string;
  url: string;
}

export const FileCard: React.FC<FileCardProps> = ({
  name,
  type,
  icon,
  color,
  owner,
  modified,
  size,
  description,
  url,
}) => {
  const handleOpen = (e: React.MouseEvent) => {
    e.stopPropagation();
    window.open(url, '_blank', 'noopener,noreferrer');
  };

  return (
    <div className={styles.fileCard} onClick={handleOpen}>
      <div className={styles.fileIcon}>{icon}</div>
      <div className={styles.fileContent}>
        <div className={styles.fileHeader}>
          <div className={styles.fileName} title={name}>
            {name}
          </div>
          <div
            className={styles.fileTypeBadge}
            style={{ backgroundColor: color, color: 'white' }}
          >
            {type}
          </div>
        </div>
        <div className={styles.fileMetadata}>
          <span>{owner}</span>
          <span className={styles.fileSeparator}>•</span>
          <span>{modified}</span>
          {size && (
            <>
              <span className={styles.fileSeparator}>•</span>
              <span>{size}</span>
            </>
          )}
        </div>
        {description && (
          <div className={styles.fileDescription}>{description}</div>
        )}
        <div className={styles.fileActions}>
          <button className={styles.openButton} onClick={handleOpen}>
            Open in Drive →
          </button>
        </div>
      </div>
    </div>
  );
};
