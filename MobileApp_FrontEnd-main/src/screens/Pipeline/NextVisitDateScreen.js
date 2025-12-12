import React, { useState, useContext } from 'react';
import { View, Text, StyleSheet, Alert, ScrollView, TouchableOpacity } from 'react-native';
import DateTimePickerModal from 'react-native-modal-datetime-picker';
import axios from 'axios';
import dayjs from 'dayjs';
import { Button, TextInput } from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialIcons';
import { API_NEXT_VISIT_DATE } from '../../utils/config';
import { AuthContext } from '../../context/AuthContext';

const NextVisitDateScreen = ({ navigation, route }) => {
    const { Lead_OPP_Id } = route.params;
    const { userInfo } = useContext(AuthContext);
    const profileInfo = userInfo;
    const [loading, setLoading] = useState(false);
    const [isDatePickerVisible, setDatePickerVisibility] = useState(false);
    const [selectedDate, setSelectedDate] = useState(dayjs().add(1, 'day').toDate());

    const showDatePicker = () => {
        setDatePickerVisibility(true);
    };

    const hideDatePicker = () => {
        setDatePickerVisibility(false);
    };

    const handleConfirm = (date) => {
        setSelectedDate(date);
        hideDatePicker();
    };

    const handleUpdate = async () => {
        if (!selectedDate) {
            Alert.alert('Error', 'Please select next visit date');
            return;
        }

        try {
            setLoading(true);
            const assignmentData = {
                Updated_Emp_No: profileInfo?.emp_id,
                Updated_Emp_Name: profileInfo?.name,
                Lead_ID: Lead_OPP_Id,
                Next_Visit_Date: dayjs(selectedDate).format('YYYY-MM-DD'),
            };

            await axios.post(API_NEXT_VISIT_DATE, assignmentData); 
            Alert.alert('Success', 'Next visit date updated successfully');
            navigation.goBack();
        } catch (error) {
            console.error('Error updating next visit date:', error);
            Alert.alert('Error', error.response?.data?.message || 'Error updating next visit date');
        } finally {
            setLoading(false);
        }
    };

    return (
        <ScrollView contentContainerStyle={styles.container}>
            <View style={styles.header}>
                <TouchableOpacity onPress={() => navigation.goBack()}>
                    <Icon name="arrow-back" size={24} color="#333" />
                </TouchableOpacity>
                <Text style={styles.headerTitle}>Next Visit Date</Text>
                <View style={{ width: 24 }} />
            </View>

            <View style={styles.content}>
                <Text style={styles.label}>Select Next Visit Date</Text>
                
                <TouchableOpacity 
                    style={styles.dateInputContainer}
                    onPress={showDatePicker}
                >
                    <TextInput
                        style={styles.dateInput}
                        value={selectedDate ? dayjs(selectedDate).format('DD MMM YYYY') : ''}
                        editable={false}
                        mode="outlined"
                        right={<TextInput.Icon name="calendar" onPress={showDatePicker} />}
                    />
                </TouchableOpacity>

                <Text style={styles.note}>
                    Note: Past dates are not allowed. Please select today or a future date.
                </Text>

                <Button
                    mode="contained"
                    style={styles.updateButton}
                    loading={loading}
                    onPress={handleUpdate}
                    disabled={loading}
                >
                    Update Visit Date
                </Button>
            </View>

            <DateTimePickerModal
                isVisible={isDatePickerVisible}
                mode="date"
                onConfirm={handleConfirm}
                onCancel={hideDatePicker}
                date={selectedDate}
                minimumDate={new Date()}
            />
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flexGrow: 1,
        backgroundColor: '#fff',
    },
    header: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        padding: 16,
        borderBottomWidth: 1,
        borderBottomColor: '#eee',
    },
    headerTitle: {
        fontSize: 18,
        fontWeight: 'bold',
        color: '#333',
    },
    content: {
        padding: 20,
    },
    label: {
        fontSize: 16,
        marginBottom: 8,
        color: '#333',
    },
    dateInputContainer: {
        marginBottom: 20,
    },
    dateInput: {
        backgroundColor: '#fff',
    },
    note: {
        fontSize: 14,
        color: '#666',
        marginBottom: 30,
        fontStyle: 'italic',
    },
    updateButton: {
        marginTop: 10,
        paddingVertical: 8,
    },
});

export default NextVisitDateScreen;

