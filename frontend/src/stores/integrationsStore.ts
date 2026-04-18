import { create } from 'zustand';
import type { Integration } from '../types';

interface IntegrationsState {
  integrations: Integration[];
  skippedIntegrations: string[];
  fetchIntegrations: () => Promise<void>;
  connectIntegration: (provider: string) => void;
  skipIntegration: (provider: string) => void;
  markIntegrationConnected: (provider: string) => void;
}

export const useIntegrationsStore = create<IntegrationsState>((set) => ({
  integrations: [],
  skippedIntegrations: [],
  
  fetchIntegrations: async () => {
    try {
      const backendUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
      const token = localStorage.getItem('token');
      
      if (!token) {
        console.log('No token found, skipping integrations fetch');
        return;
      }
      
      const response = await fetch(`${backendUrl}/api/integrations`, {
        headers: {
          'Authorization': `Bearer ${token}`
        }
      });
      
      if (response.ok) {
        const integrations = await response.json();
        set({ integrations });
      } else {
        console.error('Failed to fetch integrations:', response.status);
      }
    } catch (error) {
      console.error('Error fetching integrations:', error);
    }
  },
  
  connectIntegration: (provider: string) => {
    // Initiate OAuth flow
    const backendUrl = import.meta.env.VITE_API_URL || 'http://localhost:8000';
    const token = localStorage.getItem('token');
    
    console.log('[INTEGRATIONS] Connecting integration:', provider);
    console.log('[INTEGRATIONS] Token:', token ? token.substring(0, 20) + '...' : 'NO TOKEN');
    console.log('[INTEGRATIONS] Backend URL:', backendUrl);
    
    // First, call the backend to get the OAuth URL
    fetch(`${backendUrl}/api/integrations/connect/${provider}`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Content-Type': 'application/json'
      }
    })
      .then(response => {
        console.log('[INTEGRATIONS] Response status:', response.status);
        if (!response.ok) {
          return response.text().then(text => {
            console.error('[INTEGRATIONS] Error response:', text);
            throw new Error(`HTTP ${response.status}: ${text}`);
          });
        }
        return response.json();
      })
      .then(data => {
        console.log('[INTEGRATIONS] OAuth URL received:', data.url);
        // Redirect to OAuth URL
        window.location.href = data.url;
      })
      .catch(error => {
        console.error('[INTEGRATIONS] Failed to initiate OAuth:', error);
        alert('Failed to connect integration. Please try again.');
      });
  },
  
  skipIntegration: (provider: string) => {
    set((state) => ({
      skippedIntegrations: [...state.skippedIntegrations, provider]
    }));
  },
  
  markIntegrationConnected: (provider: string) => {
    set((state) => ({
      integrations: [
        ...state.integrations,
        {
          id: Date.now(),
          provider: provider as Integration['provider'],
          connected: true,
          scope: ''
        }
      ]
    }));
  },
}));
