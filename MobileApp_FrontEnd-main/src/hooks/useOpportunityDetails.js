import { useContext, useEffect, useState } from 'react';
import axios from 'axios';
import { AuthContext } from '../context/AuthContext';
import { API_PIPELINE_PATCH } from '../utils/config';

const useOpportunityDetails = id => {
  const { userInfo } = useContext(AuthContext);
  const [opportunityDetails, setOpportunityDetails] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  const fetchOpportunityDetails = async opportunityId => {
    if (!opportunityId) {
      return;
    }
    setLoading(true);
    try {
      const response = await axios.get(`${API_PIPELINE_PATCH}${opportunityId}`);
      setOpportunityDetails(response.data);
      setLoading(false);
    } catch (err) {
      console.error('Error fetching opportunity details:', err);
      setError('Error fetching opportunities');
      setLoading(false);
    }
  };

  useEffect(() => {
    if (id) {
      fetchOpportunityDetails(id);
    }
  }, [userInfo, id]);

  return { opportunityDetails, loading, error, setOpportunityDetails, fetchOpportunityDetails };
};

export default useOpportunityDetails;


