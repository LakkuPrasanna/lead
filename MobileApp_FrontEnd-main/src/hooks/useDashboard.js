import { useContext, useEffect, useState, useCallback } from 'react';
import axios from 'axios';
import { AuthContext } from '../context/AuthContext';
import { API_DASHBOARD_OVERVIEW } from '../utils/config';

const useDashboard = () => {
  const { userInfo } = useContext(AuthContext);
  const [dashboardData, setDashboardData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchDashboardData = useCallback(async () => {
    setLoading(true);
    try {
      const url = `${API_DASHBOARD_OVERVIEW}`;
      console.log('Fetching dashboard data from URL:', url);
      const response = await axios.get(url, {
        timeout: 30000,
        headers: {
          'Content-Type': 'application/json',
        },
      });

      setDashboardData(response.data);
      setError(null);
    } catch (err) {
      console.error('Error fetching dashboard data:', err);
      console.error('Error details:', {
        message: err.message,
        code: err.code,
        response: err.response?.data,
        url: err.config?.url,
      });
      setError(err.response?.data?.message || err.message || 'Error fetching dashboard data');
    } finally {
      setLoading(false);
    }
  }, []);

  // Fetch on mount
  useEffect(() => {
    fetchDashboardData();
  }, [fetchDashboardData]);

  return {
    dashboardData,
    loading,
    error,
    refetch: fetchDashboardData,
  };
};

export default useDashboard;

