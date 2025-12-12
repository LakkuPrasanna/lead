import React, { useState } from 'react';
import {
  View,
  StyleSheet,
  Alert,
  Platform,
  PermissionsAndroid,
} from 'react-native';
import { Button, Card, Text, ActivityIndicator } from 'react-native-paper';
import Geolocation from 'react-native-geolocation-service';

const GeolocationScreen = () => {
  const [startLocation, setStartLocation] = useState(null);
  const [endLocation, setEndLocation] = useState(null);
  const [isLoading, setIsLoading] = useState(false);

  const requestPermission = async () => {
    if (Platform.OS === 'ios') {
      const status = await Geolocation.requestAuthorization('whenInUse');
      return status === 'granted';
    }

    const granted = await PermissionsAndroid.request(
      PermissionsAndroid.PERMISSIONS.ACCESS_FINE_LOCATION,
      {
        title: 'Location Permission',
        message: 'LeadMobileApp needs access to your location for visit tracking.',
        buttonNegative: 'Cancel',
        buttonPositive: 'OK',
      },
    );

    return granted === PermissionsAndroid.RESULTS.GRANTED;
  };

  const getCurrentLocation = async (isStart) => {
    setIsLoading(true);
    try {
      const hasPermission = await requestPermission();
      if (!hasPermission) {
        Alert.alert('Permission Denied', 'Permission to access location was denied');
        setIsLoading(false);
        return;
      }

      Geolocation.getCurrentPosition(
        (position) => {
          const { latitude, longitude } = position.coords;

          if (isStart) {
            setStartLocation({ latitude, longitude });
            Alert.alert('Start Location Set');
          } else {
            setEndLocation({ latitude, longitude });
            Alert.alert('End Location Set');
          }
          setIsLoading(false);
        },
        (error) => {
          console.error('Geolocation error:', error);
          Alert.alert('Error', error.message || 'Failed to fetch location');
          setIsLoading(false);
        },
        {
          enableHighAccuracy: true,
          timeout: 15000,
          maximumAge: 10000,
          forceRequestLocation: true,
          showLocationDialog: true,
        },
      );
    } catch (error) {
      console.error('Geolocation error:', error);
      Alert.alert('Error', 'Failed to fetch location');
      setIsLoading(false);
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>Geolocation</Text>
      <View style={styles.buttonContainer}>
        <Button mode="contained" onPress={() => getCurrentLocation(true)} disabled={isLoading}>
          Set Start Location
        </Button>
        <Button mode="contained" onPress={() => getCurrentLocation(false)} disabled={isLoading}>
          Set End Location
        </Button>
      </View>
      {isLoading && <ActivityIndicator animating size="large" style={styles.loader} />}
      <Card style={styles.card}>
        <Card.Content>
          <Text variant="titleMedium">Start Location:</Text>
          <Text>{startLocation ? `${startLocation.latitude}, ${startLocation.longitude}` : 'Not set'}</Text>
          <Text variant="titleMedium">End Location:</Text>
          <Text>{endLocation ? `${endLocation.latitude}, ${endLocation.longitude}` : 'Not set'}</Text>
        </Card.Content>
      </Card>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    justifyContent: 'center',
    padding: 20,
    backgroundColor: '#ffffff',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    textAlign: 'center',
    marginBottom: 20,
  },
  buttonContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 20,
  },
  loader: {
    marginBottom: 20,
  },
  card: {
    padding: 10,
    elevation: 3,
  },
});

export default GeolocationScreen;

