import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import liff from '@line/liff';
import { LIFF_CONFIG, LIFF_INIT_OPTIONS } from '../config/liff';
import { setTokens, clearTokens } from '../api/client';
import apiClient from '../api/client';

interface User {
  id: string;
  line_user_id?: string;
  display_name: string;
  email?: string;
  phone?: string;
  registration_source: string;
}

interface AuthContextType {
  user: User | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  isLiffReady: boolean;
  login: () => Promise<void>;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);
  const [isLiffReady, setIsLiffReady] = useState(false);

  // Initialize LIFF
  useEffect(() => {
    const initializeLiff = async () => {
      try {
        await liff.init({ liffId: LIFF_CONFIG.liffId, ...LIFF_INIT_OPTIONS });
        setIsLiffReady(true);
        
        // Check if user is already logged in
        if (liff.isLoggedIn()) {
          await handleLiffLogin();
        } else {
          setIsLoading(false);
        }
      } catch (error) {
        console.error('LIFF initialization failed:', error);
        setIsLoading(false);
      }
    };

    initializeLiff();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleLiffLogin = async () => {
    try {
      setIsLoading(true);
      
      // Get LINE access token
      const accessToken = liff.getAccessToken();
      if (!accessToken) {
        console.warn('LIFF access token is not available yet. Triggering login.');
        // Attempt to trigger login to acquire access token
        if (!liff.isLoggedIn()) {
          liff.login();
          return;
        }
        // If already logged in but token missing, avoid loop; surface error and stop
        setIsLoading(false);
        return;
      }

      // Send LINE access token to backend for JWT authentication
      const response = await apiClient.post('/api/v1/auth/line-login/', {
        access_token: accessToken,
      });

      const { access, refresh, user: userData } = response.data;
      
      // Store JWT tokens
      setTokens(access, refresh);
      
      // Set user data
      setUser(userData);
      setIsAuthenticated(true);
    } catch (error) {
      console.error('Authentication failed:', error);
      // Avoid immediate logout/login loop; clear local tokens only
      clearTokens();
    } finally {
      setIsLoading(false);
    }
  };

  const login = async () => {
    try {
      if (!isLiffReady) {
        throw new Error('LIFF is not ready');
      }

      if (!liff.isLoggedIn()) {
        liff.login();
        return;
      }

      await handleLiffLogin();
    } catch (error) {
      console.error('Login failed:', error);
      throw error;
    }
  };

  const logout = async () => {
    try {
      // Clear local tokens
      clearTokens();
      setUser(null);
      setIsAuthenticated(false);

      // Logout from LIFF if ready
      if (isLiffReady && liff.isLoggedIn()) {
        liff.logout();
      }
    } catch (error) {
      console.error('Logout failed:', error);
    }
  };

  const refreshUser = async () => {
    try {
      const response = await apiClient.get('/api/v1/auth/me/');
      setUser(response.data);
    } catch (error) {
      console.error('Failed to refresh user:', error);
      await logout();
    }
  };

  const value: AuthContextType = {
    user,
    isAuthenticated,
    isLoading,
    isLiffReady,
    login,
    logout,
    refreshUser,
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = (): AuthContextType => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
