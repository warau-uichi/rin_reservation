import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import liff from '@line/liff';
import { LIFF_CONFIG, LIFF_INIT_OPTIONS } from '../config/liff';
import { setTokens, clearTokens, getAccessToken } from '../api/client';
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
  staffLogin: (identifier: string, password: string) => Promise<void>;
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
    const bootstrapAuth = async () => {
      setIsLoading(true);
      const isStaffPath = window.location.pathname.startsWith('/staff');
      const token = getAccessToken();

      if (token) {
        try {
          const response = await apiClient.get('/api/v1/auth/me/');
          setUser(response.data);
          setIsAuthenticated(true);
          return;
        } catch (error) {
          clearTokens();
        }
      }

      if (isStaffPath) {
        return;
      }

      await initializeLiff();
    };

    const initializeLiff = async () => {
      if (!LIFF_CONFIG.liffId) {
        setIsLiffReady(false);
        return;
      }

      try {
        await liff.init({ liffId: LIFF_CONFIG.liffId, ...LIFF_INIT_OPTIONS });
        setIsLiffReady(true);

        if (liff.isLoggedIn()) {
          await handleLiffLogin();
        }
      } catch (error) {
        console.error('LIFF initialization failed:', error);
        setIsLiffReady(false);
      }
    };

    bootstrapAuth().finally(() => setIsLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const handleLiffLogin = async () => {
    try {
      setIsLoading(true);

      // Get LINE access token
      const accessToken = liff.getAccessToken();
      if (!accessToken) {
        console.warn('LIFF access token is not available yet. Triggering login.');
        // Attempt to trigger login only within LIFF client
        if (liff.isInClient() && !liff.isLoggedIn()) {
          liff.login();
        }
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

  const staffLogin = async (identifier: string, password: string) => {
    try {
      setIsLoading(true);
      const payload = identifier.includes('@')
        ? { email: identifier, password }
        : { username: identifier, password };

      const response = await apiClient.post('/api/v1/auth/staff-login/', payload);
      const { access, refresh, user: userData } = response.data;
      setTokens(access, refresh);
      setUser(userData);
      setIsAuthenticated(true);
    } catch (error) {
      clearTokens();
      throw error;
    } finally {
      setIsLoading(false);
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
     staffLogin,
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
