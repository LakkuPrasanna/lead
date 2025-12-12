import React, { useContext, useEffect, useState } from 'react';
import SalesServiceContext from './SalesServiceContext';
import { API_SALES_SERVICE_DROPDOWN_GET } from '../utils/config';
import { AuthContext } from './AuthContext';

const SalesServiceProvider = ({ children }) => {
  const { userInfo } = useContext(AuthContext);
  const [data, setData] = useState({});

  const getData = async () => {
    try {
      const division = userInfo?.division;
      if (!division) {
        return;
      }
      const response = await fetch(`${API_SALES_SERVICE_DROPDOWN_GET}?Division=${division}`);
      if (!response.ok) {
        throw new Error('Failed to fetch dropdown data');
      }
      const json = await response.json();
      setData(json);
    } catch (error) {
      console.error('Error fetching Sales/Service dropdown data:', error);
    }
  };

  useEffect(() => {
    getData();
  }, [userInfo?.division]);

  return (
    <SalesServiceContext.Provider value={data}>
      {children}
    </SalesServiceContext.Provider>
  );
};

export default SalesServiceProvider;


