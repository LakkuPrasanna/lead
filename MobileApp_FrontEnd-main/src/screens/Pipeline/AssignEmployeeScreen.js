import React, { useState, useEffect, useContext } from 'react';
import { View, StyleSheet, ScrollView } from 'react-native';
import { Text, TextInput, Button } from 'react-native-paper';
import { Picker } from '@react-native-picker/picker';
import DateTimePickerModal from 'react-native-modal-datetime-picker';
import axios from 'axios';
import { AuthContext } from '../../context/AuthContext';
import SalesServiceContext from '../../context/SalesServiceContext';
import { API_EMP_INFO_DROPDOWN_GET, API_ADD_ASSIGN_POST } from '../../utils/config';
import { useNavigation } from '@react-navigation/native';

const AssignEmployeeScreen = ({ route }) => {
    const navigator = useNavigation();
    const { leadId } = route.params;
    const { userInfo } = useContext(AuthContext);
    const profileInfo = userInfo;

    const [selectedEmployee, setSelectedEmployee] = useState('');
    const [selectedDivision, setSelectedDivision] = useState('');
    const [remarks, setRemarks] = useState('');
    const [employeeList, setEmployeeList] = useState([]);
    const [divisionList, setDivisionList] = useState([]);
    const [assignDate, setAssignDate] = useState(null);
    const [isDatePickerVisible, setDatePickerVisibility] = useState(false);
    const [validationErrors, setValidationErrors] = useState({});

    const { Division } = useContext(SalesServiceContext);

    useEffect(() => {
        fetchEmployeeList();
        fetchDivisionList();
    }, [selectedDivision]);

    const fetchEmployeeList = async () => {
        try {
            const response = await axios.get(`${API_EMP_INFO_DROPDOWN_GET}${selectedDivision}`);
            setEmployeeList(response.data);
        } catch (error) {
            console.error('Error fetching employee list:', error);
        }
    };

    const fetchDivisionList = async () => {
        try {
            const response = await axios.get(`${API_EMP_INFO_DROPDOWN_GET}`);
            setDivisionList(response.data);
        } catch (error) {
            console.error('Error fetching division list:', error);
        }
    };

    const handleDivisionSelectChange = (value) => {
        setSelectedDivision(value);
        setValidationErrors({ ...validationErrors, division: '' });
    };

    const handleEmployeeSelectChange = (value) => {
        setSelectedEmployee(value);
        setValidationErrors({ ...validationErrors, employee: '' });
    };

    const handleRemarksChange = (text) => {
        setRemarks(text);
        setValidationErrors({ ...validationErrors, remarks: '' });
    };

    const validateForm = () => {
        const errors = {};

        if (!selectedDivision) {
            errors.division = 'Division is required';
        }
        if (!selectedEmployee) {
            errors.employee = 'Employee is required';
        }
        if (!remarks) {
            errors.remarks = 'Remarks are required';
        }
        if (!assignDate) {
            errors.assignDate = 'Assign date is required';
        }

        setValidationErrors(errors);
        return Object.keys(errors).length === 0;
    };

    const handleAssignClick = async () => {
        if (!validateForm()) {
            return;
        }

        const [employeeName, employeeId] = selectedEmployee.split('-');

        const assignmentData = {
            Lead_OPP_Id: leadId,
            Updated_Emp_Name: profileInfo?.name,
            Updated_Emp_No: profileInfo?.emp_id,
            Assign_Emp_Name: employeeName,
            Assign_Emp_No: employeeId,
            Assign_Remarks: remarks,
            Assign_Date: assignDate ? assignDate.toISOString().split('T')[0] : '',
        };

        try {
            const response = await axios.post(API_ADD_ASSIGN_POST, assignmentData);
            setRemarks('');
            setSelectedDivision('');
            setSelectedEmployee('');
            setAssignDate(null);
            setTimeout(() => {
                navigator.goBack();
            }, 1000);
        } catch (error) {
            console.error('Error assigning opportunity:', error);
        }
    };

    const employeeOptions = employeeList.map((employee) => ({
        label: `${employee.Emp_Name} - ${employee.Emp_No}`,
        value: `${employee.Emp_Name}-${employee.Emp_No}`,
    }));

    const divisionOptions = Division ? Division.map((division) => ({
        label: division.Division,
        value: division.Division,
    })) : [];

    const showDatePicker = () => {
        setDatePickerVisibility(true);
    };

    const hideDatePicker = () => {
        setDatePickerVisibility(false);
    };

    const handleDateConfirm = (date) => {
        setAssignDate(date);
        setValidationErrors({ ...validationErrors, assignDate: '' });
        hideDatePicker();
    };

    return (
        <ScrollView style={styles.container}>
            <View style={styles.content}>
                <View style={styles.dropdownContainer}>
                    <Text style={styles.label}>Division</Text>
                    <Picker
                        selectedValue={selectedDivision}
                        onValueChange={handleDivisionSelectChange}
                        style={styles.picker}
                    >
                        <Picker.Item label="Select Division" value="" />
                        {divisionOptions.map((option, index) => (
                            <Picker.Item key={index} label={option.label} value={option.value} />
                        ))}
                    </Picker>
                    {validationErrors.division && <Text style={styles.errorText}>{validationErrors.division}</Text>}
                </View>
                <View style={styles.dropdownContainer}>
                    <Text style={styles.label}>Employee</Text>
                    <Picker
                        selectedValue={selectedEmployee}
                        onValueChange={handleEmployeeSelectChange}
                        style={styles.picker}
                    >
                        <Picker.Item label="Select Employee" value="" />
                        {employeeOptions.map((option, index) => (
                            <Picker.Item key={index} label={option.label} value={option.value} />
                        ))}
                    </Picker>
                    {validationErrors.employee && <Text style={styles.errorText}>{validationErrors.employee}</Text>}
                </View>
                <View style={styles.dateButtonContainer}>
                    <Text style={styles.label}>Assign Date</Text>
                    <Button onPress={showDatePicker} style={styles.dateButton} mode="outlined">
                        {assignDate ? assignDate.toDateString() : 'Select Date'}
                    </Button>
                </View>
                {validationErrors.assignDate && <Text style={styles.errorText}>{validationErrors.assignDate}</Text>}
                <DateTimePickerModal
                    isVisible={isDatePickerVisible}
                    mode="date"
                    onConfirm={handleDateConfirm}
                    onCancel={hideDatePicker}
                />
                <TextInput
                    label="Remarks"
                    value={remarks}
                    onChangeText={handleRemarksChange}
                    style={styles.input}
                    multiline
                    numberOfLines={3}
                />
                {validationErrors.remarks && <Text style={styles.errorText}>{validationErrors.remarks}</Text>}
            
                <View style={styles.buttonRow}>
                    <Button mode="outlined" onPress={() => navigator.goBack()} style={styles.cancelButton}>
                        Cancel
                    </Button>
                    <Button mode="contained" onPress={handleAssignClick} style={styles.assignButton}>
                        Assign
                    </Button>
                </View>
            </View>
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#fff',
    },
    content: {
        padding: 20,
    },
    label: {
        fontSize: 16,
        marginBottom: 8,
        fontWeight: '500',
    },
    dropdownContainer: {
        marginBottom: 16,
    },
    picker: {
        backgroundColor: '#f5f5f5',
        borderRadius: 5,
    },
    input: {
        marginBottom: 16,
    },
    errorText: {
        color: 'red',
        fontSize: 12,
        marginTop: 4,
    },
    dateButtonContainer: {
        marginBottom: 16,
    },
    dateButton: {
        marginTop: 8,
    },
    buttonRow: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        marginTop: 20,
    },
    assignButton: {
        flex: 1,
        marginLeft: 8,
    },
    cancelButton: {
        flex: 1,
        marginRight: 8,
    },
});

export default AssignEmployeeScreen;

