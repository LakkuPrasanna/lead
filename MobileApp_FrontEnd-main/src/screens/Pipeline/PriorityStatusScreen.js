import React, { useContext, useState } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity } from 'react-native';
import { RadioButton, TextInput, Button, Snackbar } from 'react-native-paper';
import axios from 'axios';
import { API_PIPELINE_PATCH } from '../../utils/config';
import { AuthContext } from '../../context/AuthContext';

const PriorityStatusScreen = ({ route, navigation }) => {
    const { leadId, Priority_Status } = route.params;
    const {userInfo} = useContext(AuthContext);
    const [priority, setPriority] = useState(Priority_Status);
    const [remarks, setRemarks] = useState('');
    const [visibleSnackbar, setVisibleSnackbar] = useState(false);
    const [snackbarMessage, setSnackbarMessage] = useState('');

    const handleSave = async () => {
        if (!remarks) {
            setSnackbarMessage('Please write remarks');
            setVisibleSnackbar(true);
            return;
        }

        try {
            const payload = {
                Priority_Status: priority,
                Manual_Priority_Remark: remarks,
                Updated_Emp_Name: userInfo?.name,
                Updated_Emp_No: userInfo?.emp_id,
            };

            const apiEndpoint = `${API_PIPELINE_PATCH}${leadId}`;

            const response = await axios.patch(apiEndpoint, payload);

            if (response.status === 200) {
                setSnackbarMessage('Priority updated successfully');
                setVisibleSnackbar(true);
                setTimeout(() => {
                    navigation.goBack();
                }, 1000);
            } else {
                setSnackbarMessage('Update failed');
                setVisibleSnackbar(true);
            }
        } catch (error) {
            console.error('Error updating opportunity:', error);
            setSnackbarMessage('Error updating opportunity');
            setVisibleSnackbar(true);
        }
    };

    const onDismissSnackbar = () => {
        setVisibleSnackbar(false);
    };

    return (
        <ScrollView contentContainerStyle={styles.container}>
            <Text style={styles.title}>Lead ID: {leadId}</Text>
            <Text style={styles.subtitle}>Select Priority Status:</Text>
            <View style={styles.radioGroup}>
                <TouchableOpacity style={styles.radioButton} onPress={() => setPriority('Cold')}>
                    <RadioButton
                        value="Cold"
                        status={priority === 'Cold' ? 'checked' : 'unchecked'}
                        color="#6200ee"
                    />
                    <Text style={styles.radioLabel}>Cold</Text>
                </TouchableOpacity>
                <TouchableOpacity style={styles.radioButton} onPress={() => setPriority('Warm')}>
                    <RadioButton
                        value="Warm"
                        status={priority === 'Warm' ? 'checked' : 'unchecked'}
                        color="#6200ee"
                    />
                    <Text style={styles.radioLabel}>Warm</Text>
                </TouchableOpacity>
                <TouchableOpacity style={styles.radioButton} onPress={() => setPriority('Hot')}>
                    <RadioButton
                        value="Hot"
                        status={priority === 'Hot' ? 'checked' : 'unchecked'}
                        color="#6200ee"
                    />
                    <Text style={styles.radioLabel}>Hot</Text>
                </TouchableOpacity>
            </View>
            <TextInput
                label="Remarks"
                value={remarks}
                onChangeText={(text) => setRemarks(text)}
                multiline
                numberOfLines={4}
                style={styles.remarksInput}
                theme={{ colors: { primary: '#6200ee', underlineColor: 'transparent' } }}
            />
            <Button mode="contained" onPress={handleSave} style={styles.saveButton} labelStyle={styles.buttonLabel}>
                Save Changes
            </Button>
            <Snackbar
                visible={visibleSnackbar}
                onDismiss={onDismissSnackbar}
                duration={2000}
                style={styles.snackbar}
            >
                {snackbarMessage}
            </Snackbar>
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flexGrow: 1,
        padding: 20,
        backgroundColor: '#fff',
    },
    title: {
        fontSize: 22,
        fontWeight: 'bold',
        marginBottom: 20,
        color: '#333',
    },
    subtitle: {
        fontSize: 16,
        marginBottom: 16,
        color: '#555',
    },
    radioGroup: {
        marginBottom: 20,
    },
    radioButton: {
        flexDirection: 'row',
        alignItems: 'center',
        marginBottom: 10,
    },
    radioLabel: {
        marginLeft: 8,
        fontSize: 16,
        color: '#333',
    },
    remarksInput: {
        marginTop: 16,
        marginBottom: 24,
        backgroundColor: '#f9f9f9',
    },
    saveButton: {
        marginTop: 16,
        backgroundColor: '#6200ee',
        borderRadius: 8,
        paddingVertical: 8,
    },
    buttonLabel: {
        color: '#fff',
        fontWeight: 'bold',
        fontSize: 16,
    },
    snackbar: {
        backgroundColor: '#323232',
    },
});

export default PriorityStatusScreen;

