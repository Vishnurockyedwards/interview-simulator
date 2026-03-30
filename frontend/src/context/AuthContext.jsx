import { createContext, useState, useEffect, useCallback } from 'react';
import authService from '../services/authService';
import toast from 'react-hot-toast';

export const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [token, setToken] = useState(localStorage.getItem('token'));
  const [loading, setLoading] = useState(true);

  // Load user profile on mount if token exists
  useEffect(() => {
    if (token) {
      authService
        .getProfile()
        .then((data) => {
          setUser(data.user || data);
        })
        .catch(() => {
          localStorage.removeItem('token');
          localStorage.removeItem('user');
          setToken(null);
          setUser(null);
        })
        .finally(() => setLoading(false));
    } else {
      setLoading(false);
    }
  }, [token]);

  const login = useCallback(async (email, password) => {
    const data = await authService.login(email, password);
    const accessToken = data.token || data.access_token;
    localStorage.setItem('token', accessToken);
    setToken(accessToken);
    // Fetch user profile since login only returns tokens
    const profile = await authService.getProfile();
    const userData = profile.user || profile;
    localStorage.setItem('user', JSON.stringify(userData));
    setUser(userData);
    toast.success('Welcome back!');
    return data;
  }, []);

  const register = useCallback(async (name, email, password) => {
    const data = await authService.register(name, email, password);
    const accessToken = data.token || data.access_token;
    if (accessToken) {
      localStorage.setItem('token', accessToken);
      setToken(accessToken);
      // Fetch user profile since register only returns tokens
      const profile = await authService.getProfile();
      const userData = profile.user || profile;
      localStorage.setItem('user', JSON.stringify(userData));
      setUser(userData);
    }
    toast.success('Account created successfully!');
    return data;
  }, []);

  const logout = useCallback(() => {
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setToken(null);
    setUser(null);
    toast.success('Logged out successfully');
  }, []);

  const value = {
    user,
    token,
    loading,
    isAuthenticated: !!token && !!user,
    login,
    register,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}
