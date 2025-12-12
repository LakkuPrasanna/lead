import React, { useState, useContext, useCallback, useMemo } from 'react';
import { Alert, View, StyleSheet, TouchableOpacity, Text, ActivityIndicator } from 'react-native';
import { useNavigation, useFocusEffect } from '@react-navigation/native';
import axios from 'axios';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { AuthContext } from '../../context/AuthContext';
import { LocationContext } from '../../context/LocationContext';
import { API_DISCUSSION_END_POST, API_SALES_POST } from '../../utils/config';

const LocationSection = ({ lead_opportunity, data, getData, menuData }) => {
    const navigation = useNavigation();
    const { userInfo } = useContext(AuthContext);
    const { currentLocation, locationStatus, errorMsg, refreshLocation, calculateDistance } = useContext(LocationContext);
    
    const [startLocation, setStartLocation] = useState(null);
    const [endLocation, setEndLocation] = useState(null);
    const [distance, setDistance] = useState(null);
    const [isLoading, setIsLoading] = useState(false);
    
    const leadId = useMemo(() => lead_opportunity?.Lead_OPP_Id, [lead_opportunity]);
    const empId = useMemo(() => userInfo?.emp_id, [userInfo]);
    const visitId = useMemo(() => data && data[0]?.visit, [data]);
    const hasDiscussionStarted = useMemo(() => data && data.length > 0, [data]);
    const canShowMenuVisit = useMemo(() => menuData?.Discussion_Complete?.length > 0, [menuData]);
    
    useFocusEffect(
        useCallback(() => {
            if (locationStatus === 'error' || !currentLocation) {
                refreshLocation();
            }
        }, [locationStatus, currentLocation, refreshLocation])
    );

    const ensureLocationAvailable = useCallback(async () => {
        if (locationStatus !== 'found' || !currentLocation) {
            const success = await refreshLocation();
            if (!success) {
                Alert.alert('Error', 'Unable to get your current location. Please ensure your GPS is enabled and try again.');
                return false;
            }
        }
        return true;
    }, [locationStatus, currentLocation, refreshLocation]);

    const handleStartDiscussion = useCallback(async () => {
        if (isLoading) return;
        
        const locationReady = await ensureLocationAvailable();
        if (!locationReady) return;
        
        setIsLoading(true);
        setStartLocation(currentLocation);
        
        try {
            await axios.post(API_SALES_POST, {
                Start_Latitude: currentLocation.latitude,
                Start_Longitude: currentLocation.longitude,
                Emp_No: empId,
                Lead_ID: leadId,
            });
            
            if (getData) getData();
            Alert.alert('Success', 'Discussion started successfully!');
        } catch (error) {
            console.error('API Error:', error);
            Alert.alert('Error', error?.response?.data?.error || 'Failed to start discussion. Please try again.');
        } finally {
            setIsLoading(false);
        }
    }, [currentLocation, empId, leadId, getData, ensureLocationAvailable, isLoading]);
    
    const handleEndDiscussion = useCallback(async () => {
        if (isLoading) return;
        
        const locationReady = await ensureLocationAvailable();
        if (!locationReady) return;
        
        setIsLoading(true);
        setEndLocation(currentLocation);
        
        try {
            await axios.post(API_DISCUSSION_END_POST, {
                Visit_Id: visitId,
                End_Latitude: currentLocation.latitude,
                End_Longitude: currentLocation.longitude,
                Emp_No: empId,
                Lead_ID: leadId,
            });
            
            if (startLocation && calculateDistance) {
                const distanceInMeters = calculateDistance(
                    startLocation.latitude, 
                    startLocation.longitude,
                    currentLocation.latitude,
                    currentLocation.longitude
                );
                setDistance(distanceInMeters);
            }
            
            if (getData) getData();
            Alert.alert('Success', 'Discussion ended successfully!');
        } catch (error) {
            console.error('API Error:', error);
            Alert.alert('Error', error?.response?.data?.error || 'Failed to end discussion. Please try again.');
        } finally {
            setIsLoading(false);
        }
    }, [currentLocation, empId, leadId, visitId, getData, startLocation, calculateDistance, ensureLocationAvailable, isLoading]);

    const navigateToMenuVisit = useCallback(() => {
        navigation.navigate('MenuVisitScreen', {
            menuData,
            leadId: leadId,
        });
    }, [navigation, menuData, leadId]);

    const renderLocationStatusIndicator = useCallback(() => {
        switch (locationStatus) {
            case 'initializing':
                return (
                    <View style={styles.statusContainer}>
                        <ActivityIndicator size="small" color="#888" />
                        <Text style={styles.statusText}>Initializing location services...</Text>
                    </View>
                );
            case 'searching':
                return (
                    <View style={styles.statusContainer}>
                        <ActivityIndicator size="small" color="#2196F3" />
                        <Text style={styles.statusText}>Searching for your location...</Text>
                    </View>
                );
            case 'error':
                return (
                    <TouchableOpacity 
                        style={styles.refreshButton}
                        onPress={refreshLocation}
                    >
                        <Icon name="refresh" size={20} color="white" />
                        <Text style={styles.refreshText}>Refresh Location</Text>
                    </TouchableOpacity>
                );
            case 'found':
                return (
                    <View style={styles.statusContainer}>
                        <Icon name="location-on" size={16} color="#4CAF50" />
                        <Text style={styles.locationFoundText}>Location found</Text>
                    </View>
                );
            default:
                return null;
        }
    }, [locationStatus, refreshLocation]);

    const locationFound = locationStatus === 'found';

    return (
        <>
            <View style={styles.container}>
                {isLoading ? (
                    <View style={styles.loadingContainer}>
                        <ActivityIndicator size="large" color="#0000ff" />
                        <Text style={styles.loadingText}>Processing...</Text>
                    </View>
                ) : (
                    <>
                        {!hasDiscussionStarted && (
                            <TouchableOpacity
                                style={[
                                    styles.button, 
                                    styles.startButton,
                                    !locationFound && styles.disabledButton
                                ]}
                                onPress={handleStartDiscussion}
                                disabled={!locationFound}
                            >
                                <Icon name="play-arrow" size={24} color="white" />
                                <Text style={styles.buttonText}>Discussion Start</Text>
                            </TouchableOpacity>
                        )}
                        {hasDiscussionStarted && (
                            <TouchableOpacity
                                style={[
                                    styles.button, 
                                    styles.endButton,
                                    !locationFound && styles.disabledButton
                                ]}
                                onPress={handleEndDiscussion}
                                disabled={!locationFound}
                            >
                                <Icon name="stop" size={24} color="white" />
                                <Text style={styles.buttonText}>Discussion End</Text>
                            </TouchableOpacity>
                        )}
                        {canShowMenuVisit && (
                            <TouchableOpacity
                                style={[styles.button, styles.menuButton]}
                                onPress={navigateToMenuVisit}
                            >
                                <Text style={styles.buttonText}>Menu Visit</Text>
                            </TouchableOpacity>
                        )}
                    </>
                )}
            </View>

            {errorMsg && <Text style={styles.ErrorMsg}>{errorMsg}</Text>}
            
            {renderLocationStatusIndicator()}
        </>
    );
};

const styles = StyleSheet.create({
    container: {
        flexDirection: 'row',
        margin: 8,
        justifyContent: 'center',
    },
    button: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'center',
        paddingVertical: 12,
        paddingHorizontal: 24,
        borderRadius: 8,
        elevation: 3,
        margin: 2,
        minWidth: 150,
    },
    startButton: {
        backgroundColor: '#4CAF50',
    },
    endButton: {
        backgroundColor: '#F44336',
    },
    menuButton: {
        backgroundColor: '#2196F3',
    },
    disabledButton: {
        opacity: 0.6,
    },
    buttonText: {
        marginLeft: 8,
        color: 'white',
        fontSize: 16,
        fontWeight: 'bold',
    },
    ErrorMsg: {
        color: 'red',
        fontSize: 12,
        marginTop: 5,
        textAlign: 'center',
    },
    loadingContainer: {
        alignItems: 'center',
        justifyContent: 'center',
        padding: 20,
    },
    loadingText: {
        marginTop: 8,
        color: '#333',
    },
    refreshButton: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'center',
        backgroundColor: '#607D8B',
        padding: 8,
        borderRadius: 20,
        alignSelf: 'center',
        marginTop: 10,
    },
    refreshText: {
        color: 'white',
        marginLeft: 5,
        fontSize: 14,
    },
    statusContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        justifyContent: 'center',
        marginTop: 10,
        padding: 5,
    },
    statusText: {
        color: '#666',
        marginLeft: 5,
        fontSize: 14,
    },
    locationFoundText: {
        color: '#4CAF50',
        marginLeft: 5,
        fontSize: 14,
    }
});

export default React.memo(LocationSection);

