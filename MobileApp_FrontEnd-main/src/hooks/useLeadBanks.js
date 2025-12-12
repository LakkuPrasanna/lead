import { useState, useEffect } from 'react';
import axios from 'axios';
import { API_GET_BANKS } from '../utils/config';

const useLeadBanks = (leadId) => {
  const [banks, setBanks] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchBanks = async () => {
    if (!leadId) {
      setLoading(false);
      return;
    }

    setLoading(true);
    setError(null);
    try {
      const url = `${API_GET_BANKS}?Lead_Id=${leadId}`;
      console.log('Fetching banks from URL:', url);
      const response = await axios.get(url, {
        timeout: 30000,
        headers: {
          'Content-Type': 'application/json',
        },
      });

      console.log('Banks fetched successfully:', response.data);
      setBanks(Array.isArray(response.data) ? response.data : []);
      setError(null);
    } catch (err) {
      console.error('Error fetching banks:', err);
      console.error('Error details:', {
        message: err.message,
        code: err.code,
        response: err.response?.data,
        url: err.config?.url,
      });
      setError(err.response?.data?.message || err.message || 'Error fetching banks');
      setBanks([]);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchBanks();
  }, [leadId]);

  return {
    banks,
    loading,
    error,
    refetch: fetchBanks,
  };
};

export default useLeadBanks;

