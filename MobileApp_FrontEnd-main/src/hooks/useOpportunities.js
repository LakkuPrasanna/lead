import { useContext, useEffect, useState, useCallback } from 'react';
import axios from 'axios';
import { AuthContext } from '../context/AuthContext';
import { API_PIPELINE_GET } from '../utils/config';

const useOpportunities = () => {
  const { userInfo } = useContext(AuthContext);
  const [opportunities, setOpportunities] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [count, setCount] = useState(0);
  const [totalPages, setTotalPages] = useState(0);

  const fetchOpportunities = useCallback(async (searchQuery = '', page = 1, pageSize = 10) => {
    setLoading(true);
    try {
      const url = `${API_PIPELINE_GET}?Search=${searchQuery || 'null'}&page=${page}&page_size=${pageSize}`;
      console.log('Fetching opportunities from URL:', url);
      const response = await axios.get(url, {
        timeout: 30000, // 30 seconds timeout
        headers: {
          'Content-Type': 'application/json',
        },
      });

      // New endpoint returns a plain array instead of paginated results
      const rawResults = Array.isArray(response.data)
        ? response.data
        : response.data.results || [];

      // Normalize API shape to what the UI expects
      const results = rawResults.map(item => ({
        ...item,
        Lead_OPP_Id: item.Lead_OPP_Id || item.Lead_Id || item.id?.toString(),
        Customer_Name: item.Customer_Name || item.Lead_Name,
        Contact_Phone: item.Contact_Phone || item.Lead_contact,
        Status: item.Status || item.status || null, // Use actual Status from database, no default
        Next_Visit_Date: item.Next_Visit_Date || item.next_visit_date || null, // Include next visit date
      }));

      if (page === 1) {
        setOpportunities(results);
      } else {
        setOpportunities(prev => [...prev, ...results]);
      }

      const derivedCount = Array.isArray(response.data)
        ? response.data.length
        : response.data.count || results.length || 0;

      setCount(derivedCount);
      setTotalPages(response.data.total_pages || 0);
      setError(null);
    } catch (err) {
      console.error('Error fetching opportunities:', err);
      console.error('Error details:', {
        message: err.message,
        code: err.code,
        response: err.response?.data,
        url: err.config?.url,
      });
      setError(err.response?.data?.message || err.message || 'Error fetching opportunities');
    } finally {
      setLoading(false);
    }
  }, []);

  // Fetch on mount
  useEffect(() => {
    fetchOpportunities();
  }, [fetchOpportunities]);

  return {
    opportunities,
    loading,
    error,
    count,
    totalPages,
    fetchOpportunities,
  };
};

export default useOpportunities;


