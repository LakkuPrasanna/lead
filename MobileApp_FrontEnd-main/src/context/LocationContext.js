import React, { createContext, useState } from 'react';
import { PermissionsAndroid, Platform } from 'react-native';

export const LocationContext = createContext();

const requestLocationPermission = async () => {
  if (Platform.OS !== 'android') {
    return true;
  }

  try {
    const granted = await PermissionsAndroid.request(
      PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
      {
        title: 'Location Permission',
        message: 'Allow this app to access your location to track lead visits.',
        buttonPositive: 'OK',
        buttonNegative: 'Cancel',
      },
    );
    return granted === PermissionsAndroid.RESULTS.GRANTED;
  } catch (err) {
    console.warn(err);
    return false;
  }
};

export const LocationProvider = ({ children }) => {
  const [currentLocation, setCurrentLocation] = useState(null);
  const [locationStatus, setLocationStatus] = useState('idle');
  const [errorMsg, setErrorMsg] = useState(null);

  const refreshLocation = async () => {
    setLocationStatus('searching');
    setErrorMsg(null);

    const hasPermission = await requestLocationPermission();
    if (!hasPermission) {
      setLocationStatus('error');
      setErrorMsg('Location permission denied');
      return false;
    }

    return new Promise(resolve => {
      navigator.geolocation.getCurrentPosition(
        position => {
          const { latitude, longitude } = position.coords;
          setCurrentLocation({ latitude, longitude });
          setLocationStatus('found');
          resolve(true);
        },
        error => {
          console.error('Error getting location:', error);
          setErrorMsg('Failed to get current location');
          setLocationStatus('error');
          resolve(false);
        },
        {
          enableHighAccuracy: true,
          timeout: 15000,
          maximumAge: 10000,
        },
      );
    });
  };

  const calculateDistance = (lat1, lon1, lat2, lon2) => {
    const toRadians = degree => degree * (Math.PI / 180);
    const R = 6371;

    const dLat = toRadians(lat2 - lat1);
    const dLon = toRadians(lon2 - lon1);

    const a =
      Math.sin(dLat / 2) * Math.sin(dLat / 2) +
      Math.cos(toRadians(lat1)) *
        Math.cos(toRadians(lat2)) *
        Math.sin(dLon / 2) *
        Math.sin(dLon / 2);

    const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
    const distance = R * c * 1000;

    return Math.round(distance);
  };

  return (
    <LocationContext.Provider
      value={{
        currentLocation,
        locationStatus,
        errorMsg,
        refreshLocation,
        calculateDistance,
      }}
    >
      {children}
    </LocationContext.Provider>
  );
};


