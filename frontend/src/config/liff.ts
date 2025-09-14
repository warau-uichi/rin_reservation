// LIFF configuration
export const LIFF_CONFIG = {
  liffId: process.env.REACT_APP_LIFF_ID || 'your-liff-id-here',
  apiBaseUrl: process.env.REACT_APP_API_URL || 'http://localhost:8000',
};

// LIFF initialization options
export const LIFF_INIT_OPTIONS = {
  withLoginOnExternalBrowser: true,
  scope: ['profile', 'openid'],
};
