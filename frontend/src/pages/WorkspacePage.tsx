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
      <div style={{ flex: 1, display: 'flex', flexDirection: 'column' }}>
        {/* Top bar with user profile */}
        <div style={{
          display: 'flex',
          justifyContent: 'flex-end',
          alignItems: 'center',
          padding: '12px 24px',
          borderBottom: '1px solid #2a2a2a',
          background: '#1a1a1a'
        }}>
          <div style={{
            display: 'flex',
            alignItems: 'center',
            gap: '12px'
          }}>
            <span style={{ color: '#e0e0e0', fontSize: '14px' }}>
              {user?.name || user?.email}
            </span>
            <div style={{
              width: '36px',
              height: '36px',
              borderRadius: '50%',
              background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'white',
              fontWeight: '600',
              fontSize: '14px'
            }}>
              {getUserInitials()}
            </div>
          </div>
        </div>
        <ChatArea />
      </div>
    </div>
  );
}
