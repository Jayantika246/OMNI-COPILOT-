import styles from './IconRailSidebar.module.css';

interface IconRailSidebarProps {
  activeView: 'chat' | 'search' | 'tasks' | 'integrations';
  onViewChange: (view: 'chat' | 'search' | 'tasks' | 'integrations') => void;
}

export default function IconRailSidebar({ activeView, onViewChange }: IconRailSidebarProps) {
  return (
    <div className={styles.iconRail}>
      <button
        className={`${styles.iconButton} ${activeView === 'chat' ? styles.active : ''}`}
        onClick={() => onViewChange('chat')}
        aria-label="Chat"
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M20 2H4C2.9 2 2 2.9 2 4V22L6 18H20C21.1 18 22 17.1 22 16V4C22 2.9 21.1 2 20 2Z" fill="currentColor"/>
        </svg>
      </button>
      <button
        className={`${styles.iconButton} ${activeView === 'search' ? styles.active : ''}`}
        onClick={() => onViewChange('search')}
        aria-label="Search"
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M15.5 14H14.71L14.43 13.73C15.41 12.59 16 11.11 16 9.5C16 5.91 13.09 3 9.5 3C5.91 3 3 5.91 3 9.5C3 13.09 5.91 16 9.5 16C11.11 16 12.59 15.41 13.73 14.43L14 14.71V15.5L19 20.49L20.49 19L15.5 14ZM9.5 14C7.01 14 5 11.99 5 9.5C5 7.01 7.01 5 9.5 5C11.99 5 14 7.01 14 9.5C14 11.99 11.99 14 9.5 14Z" fill="currentColor"/>
        </svg>
      </button>
      <button
        className={`${styles.iconButton} ${activeView === 'tasks' ? styles.active : ''}`}
        onClick={() => onViewChange('tasks')}
        aria-label="Tasks"
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M19 3H5C3.9 3 3 3.9 3 5V19C3 20.1 3.9 21 5 21H19C20.1 21 21 20.1 21 19V5C21 3.9 20.1 3 19 3ZM10 17L5 12L6.41 10.59L10 14.17L17.59 6.58L19 8L10 17Z" fill="currentColor"/>
        </svg>
      </button>
      <button
        className={`${styles.iconButton} ${activeView === 'integrations' ? styles.active : ''}`}
        onClick={() => onViewChange('integrations')}
        aria-label="Integrations"
      >
        <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M3 13H11V3H3V13ZM3 21H11V15H3V21ZM13 21H21V11H13V21ZM13 3V9H21V3H13Z" fill="currentColor"/>
        </svg>
      </button>
    </div>
  );
}
