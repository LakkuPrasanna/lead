import React, { createContext, useEffect, useState } from 'react';
import AsyncStorage from '@react-native-async-storage/async-storage';

export const AuthContext = createContext();

// Simple default employee so the standalone Pipeline app can work
// without a full login flow. You can replace these with real values
// from your backend later.
const DEFAULT_USER = {
  emp_id: 'emp1',
  division: 'CRM',
  name: 'Demo User',
};

// Lightweight JWT decoder (same logic as original app, without Expo dependencies)
const decodeJWT = token => {
  try {
    const base64Url = token.split('.')[1];
    const base64 = base64Url.replace(/-/g, '+').replace(/_/g, '/');
    const decodedData = JSON.parse(
      global.atob
        ? global.atob(base64)
        : Buffer.from(base64, 'base64').toString('binary'),
    );
    return decodedData;
  } catch (error) {
    console.error('Error decoding token:', error);
    return null;
  }
};

export const AuthProvider = ({ children }) => {
  const [userToken, setUserToken] = useState(null);
  // Start with a default user so Pipeline APIs have emp_id and division
  const [userInfo, setUserInfo] = useState(DEFAULT_USER);

  useEffect(() => {
    const loadToken = async () => {
      try {
        const storedToken = await AsyncStorage.getItem('userToken');
        if (storedToken) {
          setUserToken(storedToken);
          const decoded = decodeJWT(storedToken);
          // Fallback to DEFAULT_USER if token cannot be decoded
          setUserInfo(decoded || DEFAULT_USER);
        } else {
          // No stored token yet – use the default employee
          setUserInfo(DEFAULT_USER);
        }
      } catch (error) {
        console.error('Error loading token:', error);
      }
    };

    loadToken();
  }, []);

  const login = async token => {
    try {
      await AsyncStorage.setItem('userToken', token);
      setUserToken(token);
      const decoded = decodeJWT(token);
      setUserInfo(decoded);
    } catch (error) {
      console.error('Error storing token:', error);
    }
  };

  const logout = async () => {
    try {
      await AsyncStorage.removeItem('userToken');
      setUserToken(null);
      setUserInfo(null);
    } catch (error) {
      console.error('Error removing token:', error);
    }
  };

  return (
    <AuthContext.Provider value={{ userToken, userInfo, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
};


