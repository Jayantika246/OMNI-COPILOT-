import { useEffect, useState } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useIntegrationsStore } from '../stores/integrationsStore';
import { useAuthStore } from '../stores/authStore';
import IntegrationCard from '../components/IntegrationCard';
import styles from './OnboardingPage.module.css';

const providers: Array<'drive' | 'gmail' | 'calendar' | 'notion' | 'slack' | 'discord' | 'meet' | 'github'> = [
  'drive',
  'gmail',
  'calendar',
  'notion',
  'slack',
  'discord',
  'meet',
  'github'
];

export default function OnboardingPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { integrations, connectIntegration, skipIntegration, fetchIntegrations } = useIntegrationsStore();
  const { login, isAuthenticated, user } = useAuthStore();
  const [isLoading, setIsLoading] = useState(true);
  const [justConnected, setJustConnected] = useState<string | null>(null);

  useEffect(() => {
    // Handle OAuth callback with token
    const token = searchParams.get('token');
    const email = searchParams.get('email');
    const name = searchParams.get('name');
    const id = searchParams.get('id');
    
    console.log('[ONBOARDING] URL params:', { token: token?.substring(0, 20), email, name, id });
    
    if (token && email) {
      // Store the token and user info
      const user = {
        id: id ? parseInt(id) : 0,
        email: email,
        name: name || email.split('@')[0], // Use provided name or extract from email
      };
      console.log('[ONBOARDING] Logging in user:', user);
      login(token, user);
      
      // Remove token from URL for security
      window.history.replaceState({}, '', '/onboarding');
    } else {
      console.log('[ONBOARDING] Missing token or email in URL');
    }

    // Handle integration callback success
    const success = searchParams.get('success');
    const provider = searchParams.get('provider');
    
    if (success === 'true' && provider) {
      console.log('[ONBOARDING] Integration connected successfully:', provider);
      setJustConnected(provider);
      
      // Automatically redirect to workspace after connecting
      setTimeout(() => {
        console.log('[ONBOARDING] Auto-redirecting to workspace');
        navigate('/workspace');
      }, 1500);
    }

    // Handle integration callback error
    const error = searchParams.get('error');
    if (error) {
      console.error('Integration error:', error);
      alert(`Failed to connect integration: ${error}`);
      
      // Remove params from URL
      window.history.replaceState({}, '', '/onboarding');
    }
    
    // Fetch integrations on mount if authenticated
    if (isAuthenticated) {
      fetchIntegrations();
    }
  }, [searchParams, login, fetchIntegrations, isAuthenticated]);

  // Redirect to login if not authenticated (but give time for auth to load)
  useEffect(() => {
    console.log('[ONBOARDING] Auth check:', { 
      isAuthenticated, 
      user, 
      hasTokenParam: !!searchParams.get('token'), 
      hasSuccessParam: !!searchParams.get('success'),
      hasProviderParam: !!searchParams.get('provider')
    });
    
    // Don't redirect if we're processing OAuth callback
    if (searchParams.get('token') || searchParams.get('success') || searchParams.get('provider')) {
      console.log('[ONBOARDING] OAuth callback detected, skipping auth redirect');
      setIsLoading(false);
      return;
    }
    
    // Mark as loaded after a short delay
    const loadTimer = setTimeout(() => {
      setIsLoading(false);
    }, 500);
    
    // Don't redirect immediately - give time for auth to load from localStorage
    const redirectTimer = setTimeout(() => {
      if (!isAuthenticated && !isLoading) {
        console.log('[ONBOARDING] Not authenticated after timeout, redirecting to login');
        navigate('/login');
      }
    }, 2000); // Wait 2 seconds for auth to load from localStorage
    
    return () => {
      clearTimeout(loadTimer);
      clearTimeout(redirectTimer);
    };
  }, [isAuthenticated, navigate, searchParams, user, isLoading]);

  const isConnected = (provider: string) => {
    return integrations.some(int => int.provider === provider && int.connected) || justConnected === provider;
  };

  const hasAtLeastOneConnection = integrations.some(int => int.connected) || justConnected !== null;

  console.log('[ONBOARDING] Integrations:', integrations);
  console.log('[ONBOARDING] Just connected:', justConnected);
  console.log('[ONBOARDING] Has at least one connection:', hasAtLeastOneConnection);

  const handleConnect = (provider: string) => {
    connectIntegration(provider);
  };

  const handleSkip = (provider: string) => {
    skipIntegration(provider);
  };

  const handleDisconnect = async (provider: string) => {
    if (confirm(`Are you sure you want to disconnect ${provider}?`)) {
      try {
        const response = await fetch(`http://localhost:8000/api/integrations/disconnect/${provider}`, {
          method: 'DELETE',
          headers: {
            'Authorization': `Bearer ${useAuthStore.getState().token}`,
          },
        });

        if (response.ok) {
          // Refresh integrations list
          fetchIntegrations();
          setJustConnected(null);
        } else {
          alert('Failed to disconnect integration');
        }
      } catch (error) {
        console.error('Error disconnecting:', error);
        alert('Failed to disconnect integration');
      }
    }
  };

  const handleContinue = () => {
    if (hasAtLeastOneConnection) {
      navigate('/workspace');
    }
  };

  return (
    <div className={styles.container}>
      {isLoading ? (
        <div style={{ display: 'flex', justifyContent: 'center', alignItems: 'center', height: '100vh' }}>
          <p>Loading...</p>
        </div>
      ) : (
        <div className={styles.content}>
          <div className={styles.header}>
            <h1 className={styles.title}>Connect Your Tools</h1>
            <p className={styles.subtitle}>
              Connect at least one integration to start using Omni Copilot
            </p>
          </div>

          <div className={styles.grid}>
            {providers.map((provider) => (
              <IntegrationCard
                key={provider}
                provider={provider}
                connected={isConnected(provider)}
                onConnect={() => handleConnect(provider)}
                onSkip={() => handleSkip(provider)}
                onDisconnect={() => handleDisconnect(provider)}
              />
            ))}
          </div>

          <div className={styles.footer}>
            <button
              className={styles.continueButton}
              onClick={handleContinue}
              disabled={!hasAtLeastOneConnection}
            >
              Continue to Workspace
            </button>
            <button
              onClick={() => navigate('/workspace')}
              style={{ 
                marginTop: '10px', 
                padding: '12px 24px',
                background: 'transparent', 
                border: '1px solid #666', 
                color: '#666',
                borderRadius: '8px',
                cursor: 'pointer',
                fontSize: '16px'
              }}
            >
              Skip for now
            </button>
            <p className={styles.footerText}>
              {hasAtLeastOneConnection
                ? 'You can connect more integrations later'
                : 'You can connect integrations later from workspace'}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
