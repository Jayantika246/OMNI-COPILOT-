import { useState } from 'react';
import { useAuthStore } from '../stores/authStore';
import IconRailSidebar from '../components/IconRailSidebar';
import IntegrationsPanelSidebar from '../components/IntegrationsPanelSidebar';
import ChatArea from '../components/ChatArea';
import styles from './WorkspacePage.module.css';

export default function WorkspacePage() {
  const [activeView, setActiveView] = useState<'chat' | 'search' | 'tasks' | 'integrations'>('chat');
  const { user } = useAuthStore();

  // Get user initials for avatar
  const getUserInitials = () => {
    if (!user?.name) return user?.email?.charAt(0).toUpperCase() || 'U';
    const names = user.name.split(' ');
    if (names.length >= 2) {
      return (names[0].charAt(0) + names[names.length - 1].charAt(0)).toUpperCase();
    }
    return user.name.charAt(0).toUpperCase();
  };

  return (
    <div className={styles.workspace}>
      <IconRailSidebar activeView={activeView} onViewChange={setActiveView} />
      <IntegrationsPanelSidebar />
      <div className={styles.mainContent}>
        {/* Top bar with user profile */}
        <div className={styles.topBar}>
          <div className={styles.userProfile}>
            <span className={styles.userName}>
              {user?.name || user?.email}
            </span>
            <div className={styles.userAvatar}>
              {getUserInitials()}
            </div>
          </div>
        </div>
        <ChatArea />
      </div>
    </div>
  );
}
