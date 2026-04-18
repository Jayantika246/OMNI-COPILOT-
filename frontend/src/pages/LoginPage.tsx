import { useEffect } from 'react';
import { useNavigate, useSearchParams } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';
import styles from './LoginPage.module.css';

export default function LoginPage() {
  const navigate = useNavigate();
  const [searchParams] = useSearchParams();
  const { login } = useAuthStore();

  useEffect(() => {
    // Handle OAuth callback - but only if we're on login page with params
    const token = searchParams.get('token');
    const userEmail = searchParams.get('email');
    const userName = searchParams.get('name');
    const userId = searchParams.get('id');
    const error = searchParams.get('error');

    console.log('[LOGIN] Checking for OAuth callback params:', { 
      hasToken: !!token, 
      hasEmail: !!userEmail, 
      hasName: !!userName, 
      hasId: !!userId,
      error 
    });

    // Check for error first
    if (error) {
      console.error('[LOGIN] OAuth error:', error);
      alert(`Sign-in failed: ${error}`);
      return;
    }

    // Only process if we have at least token and email
    if (token && userEmail) {
      const user = {
        id: userId ? parseInt(userId) : 0,
        email: userEmail,
        name: userName || userEmail.split('@')[0],
      };
      console.log('[LOGIN] Processing OAuth callback, logging in user:', user);
      login(token, user);
      navigate('/onboarding');
    }
  }, [searchParams, login, navigate]);

  const handleGoogleSignIn = async () => {
    try {
      console.log('Initiating Google OAuth...');
      const response = await fetch('http://localhost:8000/auth/google', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
      });
      
      if (!response.ok) {
        const errorText = await response.text();
        console.error('OAuth initiation failed:', errorText);
        throw new Error('Failed to initiate OAuth');
      }

      const data = await response.json();
      console.log('Redirecting to Google OAuth URL...');
      // Redirect to Google OAuth URL
      window.location.href = data.url;
    } catch (error) {
      console.error('OAuth initiation failed:', error);
      alert('Failed to start Google sign-in. Please check the console for details.');
    }
  };

  const handleDevLogin = async () => {
    try {
      const response = await fetch('http://localhost:8000/auth/dev-login', {
        method: 'POST',
      });
      
      if (!response.ok) {
        throw new Error('Failed to login');
      }

      const data = await response.json();
      login(data.token, data.user);
      navigate('/workspace');
    } catch (error) {
      console.error('Dev login failed:', error);
    }
  };

  return (
    <div className={styles.container}>
      <div className={styles.card}>
        <div className={styles.header}>
          <h1 className={styles.title}>Welcome to Omni Copilot</h1>
          <p className={styles.subtitle}>
            Sign in to access your unified workspace
          </p>
        </div>

        <button 
          className={styles.googleButton}
          onClick={handleGoogleSignIn}
        >
          <svg 
            className={styles.googleIcon}
            viewBox="0 0 24 24" 
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M22.56 12.25c0-.78-.07-1.53-.2-2.25H12v4.26h5.92c-.26 1.37-1.04 2.53-2.21 3.31v2.77h3.57c2.08-1.92 3.28-4.74 3.28-8.09z"
              fill="#4285F4"
            />
            <path
              d="M12 23c2.97 0 5.46-.98 7.28-2.66l-3.57-2.77c-.98.66-2.23 1.06-3.71 1.06-2.86 0-5.29-1.93-6.16-4.53H2.18v2.84C3.99 20.53 7.7 23 12 23z"
              fill="#34A853"
            />
            <path
              d="M5.84 14.09c-.22-.66-.35-1.36-.35-2.09s.13-1.43.35-2.09V7.07H2.18C1.43 8.55 1 10.22 1 12s.43 3.45 1.18 4.93l2.85-2.22.81-.62z"
              fill="#FBBC05"
            />
            <path
              d="M12 5.38c1.62 0 3.06.56 4.21 1.64l3.15-3.15C17.45 2.09 14.97 1 12 1 7.7 1 3.99 3.47 2.18 7.07l3.66 2.84c.87-2.6 3.3-4.53 6.16-4.53z"
              fill="#EA4335"
            />
          </svg>
          Sign in with Google
        </button>

        <div style={{ margin: '20px 0', textAlign: 'center', color: '#666' }}>
          OR
        </div>

        <button 
          className={styles.googleButton}
          onClick={handleDevLogin}
          style={{ background: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }}
        >
          🚀 Dev Login (Skip OAuth)
        </button>
      </div>
    </div>
  );
}
