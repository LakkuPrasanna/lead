import React, { useState, useContext } from 'react';
import { View, Text, ScrollView, StyleSheet, Alert, Platform, TouchableOpacity } from 'react-native';
import { Card, TextInput, Button, HelperText } from 'react-native-paper';
import { Picker } from '@react-native-picker/picker';
import DateTimePicker from '@react-native-community/datetimepicker';
import { useRoute, useNavigation } from '@react-navigation/native';
import { Formik } from 'formik';
import * as Yup from 'yup';
import axios from 'axios';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons';
import { AuthContext } from '../../context/AuthContext';
import { API_PIPELINE_GET, API_NEXT_VISIT_DATE } from '../../utils/config';

const validationSchema = Yup.object().shape({
  Status: Yup.string().required('Status is required'),
  Incentive_Applicable: Yup.string()
    .oneOf(['yes', 'no'], 'Select Yes or No')
    .required('Please choose Yes or No'),
  Incentive_Amount: Yup.number()
    .transform((value, originalValue) =>
      originalValue === '' || originalValue === null ? null : value
    )
    .nullable()
    .when('Incentive_Applicable', {
      is: 'yes',
      then: (schema) =>
        schema
          .typeError('Incentive amount must be a number')
          .required('Incentive amount is required when incentive is Yes'),
    }),
  Next_Visit_Date: Yup.date().nullable(),
  Next_Visit_Time: Yup.date().nullable(),
});

const EditLeadStatusScreen = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const { userInfo } = useContext(AuthContext);
  const leadData = route.params?.leadData || {};

  const [showNextVisitDatePicker, setShowNextVisitDatePicker] = useState(false);
  const [showNextVisitTimePicker, setShowNextVisitTimePicker] = useState(false);

  const handleSubmit = async (values) => {
    const leadId = leadData.Lead_Id || leadData.Lead_OPP_Id || leadData.id?.toString() || '';
    
    if (!leadId) {
      Alert.alert('Error', 'Lead ID is missing');
      return;
    }

    try {
      // Update lead status - use lead_view endpoint for new Lead model
      const payload = {
        // Send status in multiple casings to satisfy differing backend expectations
        Status: values.Status,
        status: values.Status,
        Incentive_Applicable: values.Incentive_Applicable === 'yes',
      };
      
      // Only include Approved_amount if it has a value (it's a DecimalField)
      if (values.Incentive_Amount && values.Incentive_Amount.trim() !== '') {
        const amount = parseFloat(values.Incentive_Amount);
        if (!isNaN(amount)) {
          // Send multiple keys to match whichever field the backend persists
          payload.Approved_amount = amount.toString();
          payload.Approved_Amount = amount.toString();
          payload.Incentive_Amount = amount.toString();
          payload.incentive_amount = amount.toString();
        }
      }

      // Use lead_view endpoint which supports PATCH for the new Lead model.
      // If that fails (some backends require Lead_Opp_View), retry with the alternate endpoint.
      const updateUrl = `${API_PIPELINE_GET}?Lead_Id=${leadId}`;
      console.log('Updating lead with URL:', updateUrl);
      console.log('Payload:', payload);
      
      const response = await axios.patch(updateUrl, payload, {
        headers: {
          'Content-Type': 'application/json',
        },
        timeout: 30000,
      });
      console.log('Lead update response:', response.data);

      // If Next Visit Date is provided, create/update it with time
      if (values.Next_Visit_Date) {
        // Combine Next Visit Date and Time into datetime string
        // Extract date components from Next_Visit_Date (local time)
        const dateYear = values.Next_Visit_Date.getFullYear();
        const dateMonth = values.Next_Visit_Date.getMonth() + 1;
        const dateDay = values.Next_Visit_Date.getDate();
        const nextVisitDateStr = `${dateYear}-${String(dateMonth).padStart(2, '0')}-${String(dateDay).padStart(2, '0')}`;
        
        // Get time from Next_Visit_Time if provided, otherwise use current time or default to 9:00 AM
        let hours = 9;
        let minutes = 0;
        if (values.Next_Visit_Time) {
          hours = values.Next_Visit_Time.getHours();
          minutes = values.Next_Visit_Time.getMinutes();
        }
        
        // Create a Date object with the combined date and time in local timezone
        // This ensures the time is preserved correctly
        const combinedDateTime = new Date(
          dateYear,
          dateMonth - 1,
          dateDay,
          hours,
          minutes,
          0
        );
        
        // Get timezone offset in minutes and convert to HH:MM format
        const timezoneOffset = -combinedDateTime.getTimezoneOffset(); // Negative because getTimezoneOffset returns offset from UTC
        const offsetHours = Math.floor(Math.abs(timezoneOffset) / 60);
        const offsetMinutes = Math.abs(timezoneOffset) % 60;
        const offsetSign = timezoneOffset >= 0 ? '+' : '-';
        const timezoneStr = `${offsetSign}${String(offsetHours).padStart(2, '0')}:${String(offsetMinutes).padStart(2, '0')}`;
        
        // Format: YYYY-MM-DDTHH:MM:SS+HH:MM (ISO 8601 format with timezone)
        const nextVisitDateTimeStr = `${nextVisitDateStr}T${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:00${timezoneStr}`;
        
        console.log('Next Visit DateTime String:', nextVisitDateTimeStr);
        console.log('Selected Time:', hours, minutes);
        console.log('Timezone Offset:', timezoneStr);
        
        const nextVisitPayload = {
          Lead_ID: leadId,
          Next_Visit_Date: nextVisitDateTimeStr,
          Updated_Emp_No: userInfo?.emp_id || '',
          Updated_Emp_Name: userInfo?.name || '',
        };

        await axios.post(API_NEXT_VISIT_DATE, nextVisitPayload, {
          headers: {
            'Content-Type': 'application/json',
          },
          timeout: 30000,
        });
      }

      Alert.alert('Success', 'Lead status updated successfully', [
        {
          text: 'OK',
          onPress: () => navigation.goBack(),
        },
      ]);
    } catch (error) {
      console.error('Error updating lead status:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      
      // Show detailed error message
      let errorMessage = 'Failed to update lead status. Please try again.';
      if (error.response?.data) {
        if (typeof error.response.data === 'object') {
          // Handle validation errors
          const errorFields = Object.keys(error.response.data);
          if (errorFields.length > 0) {
            const firstError = errorFields[0];
            const firstErrorMsg = Array.isArray(error.response.data[firstError])
              ? error.response.data[firstError][0]
              : error.response.data[firstError];
            errorMessage = `${firstError}: ${firstErrorMsg}`;
          } else if (error.response.data.error) {
            errorMessage = error.response.data.error;
          } else if (error.response.data.message) {
            errorMessage = error.response.data.message;
          }
        } else {
          errorMessage = error.response.data;
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      Alert.alert('Error', errorMessage);
    }
  };

  const formatDate = (date) => {
    if (!date) return 'Select Date';
    return date.toLocaleDateString('en-GB');
  };

  const formatTime = (time) => {
    if (!time) return 'Select Time';
    return time.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.contentContainer}>
      <Card style={styles.card}>
        <Card.Content>
          <Text style={styles.sectionTitle}>Edit Lead Status</Text>
          <Text style={styles.leadInfo}>
            Lead: {leadData.Lead_Name || 'N/A'} ({leadData.Lead_Id || 'N/A'})
          </Text>

          <Formik
            initialValues={{
              Status: leadData.Status || '',
          Incentive_Applicable:
            leadData?.Incentive_Applicable === true
              ? 'yes'
              : leadData?.Incentive_Applicable === false
              ? 'no'
              : leadData?.Approved_amount
              ? 'yes'
              : 'no',
          Incentive_Amount: leadData.Approved_amount || '',
              Next_Visit_Date: leadData.Next_Visit_Date ? new Date(leadData.Next_Visit_Date) : null,
              Next_Visit_Time: leadData.Next_Visit_Date ? new Date(leadData.Next_Visit_Date) : new Date(),
            }}
            validationSchema={validationSchema}
            onSubmit={handleSubmit}
          >
            {({
              values,
              errors,
              touched,
              handleChange,
              handleBlur,
              handleSubmit,
              setFieldValue,
            }) => (
              <View>
                <View style={styles.pickerContainer}>
                  <Text style={styles.pickerLabel}>Status *</Text>
                  <View style={styles.pickerWrapper}>
                    <Picker
                      selectedValue={values.Status}
                      onValueChange={(itemValue) => setFieldValue('Status', itemValue)}
                      style={styles.picker}
                    >
                      <Picker.Item label="Select Status" value="" />
                      <Picker.Item label="New" value="new" />
                      <Picker.Item label="In Progress" value="inprogress" />
                      <Picker.Item label="Rejected" value="rejected" />
                    </Picker>
                  </View>
                  {errors.Status && touched.Status && (
                    <HelperText type="error" style={styles.errorText}>
                      {errors.Status}
                    </HelperText>
                  )}
                </View>

                <View style={styles.pickerContainer}>
                  <Text style={styles.pickerLabel}>Incentive Applicable *</Text>
                  <View style={styles.pickerWrapper}>
                    <Picker
                      selectedValue={values.Incentive_Applicable}
                      onValueChange={(itemValue) => {
                        setFieldValue('Incentive_Applicable', itemValue);
                        if (itemValue === 'no') {
                          setFieldValue('Incentive_Amount', '');
                        }
                      }}
                      style={styles.picker}
                    >
                      <Picker.Item label="Select" value="" />
                      <Picker.Item label="Yes" value="yes" />
                      <Picker.Item label="No" value="no" />
                    </Picker>
                  </View>
                  {errors.Incentive_Applicable && touched.Incentive_Applicable && (
                    <HelperText type="error" style={styles.errorText}>
                      {errors.Incentive_Applicable}
                    </HelperText>
                  )}
                </View>

                {values.Incentive_Applicable === 'yes' && (
                  <View>
                    <TextInput
                      label="Incentive Amount *"
                      value={values.Incentive_Amount?.toString() || ''}
                      onChangeText={handleChange('Incentive_Amount')}
                      onBlur={handleBlur('Incentive_Amount')}
                      style={styles.input}
                      mode="outlined"
                      outlineColor="#ddd"
                      activeOutlineColor="#6200ee"
                      keyboardType="numeric"
                      left={<TextInput.Affix text="₹" />}
                    />
                    {errors.Incentive_Amount && touched.Incentive_Amount && (
                      <HelperText type="error" style={styles.errorText}>
                        {errors.Incentive_Amount}
                      </HelperText>
                    )}
                  </View>
                )}

                <View style={styles.datePickerContainer}>
                  <Text style={styles.dateLabel}>Next Visit Date (Optional)</Text>
                  <View style={styles.dateButton}>
                    <TouchableOpacity
                      style={styles.dateButtonInner}
                      onPress={() => setShowNextVisitDatePicker(true)}
                    >
                      <Icon name="calendar-clock" size={20} color="#666" style={styles.dateIcon} />
                      <Text
                        style={[
                          styles.dateButtonText,
                          !values.Next_Visit_Date && styles.placeholderText,
                        ]}
                      >
                        {formatDate(values.Next_Visit_Date)}
                      </Text>
                    </TouchableOpacity>
                  </View>
                  {showNextVisitDatePicker && (
                    <DateTimePicker
                      value={values.Next_Visit_Date || new Date()}
                      mode="date"
                      display="default"
                      minimumDate={new Date()}
                      onChange={(event, selectedDate) => {
                        setShowNextVisitDatePicker(Platform.OS === 'ios');
                        if (selectedDate) {
                          setFieldValue('Next_Visit_Date', selectedDate);
                        }
                      }}
                    />
                  )}
                </View>

                {values.Next_Visit_Date && (
                  <View style={styles.datePickerContainer}>
                    <Text style={styles.dateLabel}>Next Visit Time (Optional)</Text>
                    <View style={styles.dateButton}>
                      <TouchableOpacity
                        style={styles.dateButtonInner}
                        onPress={() => setShowNextVisitTimePicker(true)}
                      >
                        <Icon name="clock-outline" size={20} color="#666" style={styles.dateIcon} />
                        <Text
                          style={[
                            styles.dateButtonText,
                            !values.Next_Visit_Time && styles.placeholderText,
                          ]}
                        >
                          {formatTime(values.Next_Visit_Time)}
                        </Text>
                      </TouchableOpacity>
                    </View>
                    {showNextVisitTimePicker && (
                      <DateTimePicker
                        value={values.Next_Visit_Time || new Date()}
                        mode="time"
                        display="default"
                        is24Hour={false}
                        onChange={(event, selectedTime) => {
                          setShowNextVisitTimePicker(Platform.OS === 'ios');
                          if (selectedTime) {
                            setFieldValue('Next_Visit_Time', selectedTime);
                          }
                        }}
                      />
                    )}
                  </View>
                )}

                {values.Next_Visit_Date && (
                  <TouchableOpacity
                    style={styles.clearDateButton}
                    onPress={() => {
                      setFieldValue('Next_Visit_Date', null);
                      setFieldValue('Next_Visit_Time', new Date());
                      setShowNextVisitDatePicker(false);
                      setShowNextVisitTimePicker(false);
                    }}
                  >
                    <Icon name="close-circle" size={16} color="#666" />
                    <Text style={styles.clearDateText}>Clear Date</Text>
                  </TouchableOpacity>
                )}

                <Button
                  mode="contained"
                  onPress={handleSubmit}
                  style={styles.submitButton}
                  contentStyle={styles.buttonContent}
                  buttonColor="#6200ee"
                >
                  Save
                </Button>
              </View>
            )}
          </Formik>
        </Card.Content>
      </Card>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f5f5f5',
  },
  contentContainer: {
    padding: 16,
    paddingBottom: 32,
  },
  card: {
    borderRadius: 12,
    elevation: 2,
    backgroundColor: '#fff',
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#212529',
    marginBottom: 8,
  },
  leadInfo: {
    fontSize: 14,
    color: '#868e96',
    marginBottom: 20,
  },
  pickerContainer: {
    marginBottom: 16,
  },
  pickerLabel: {
    fontSize: 14,
    marginBottom: 8,
    color: '#666',
    fontWeight: '500',
  },
  pickerWrapper: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 4,
    backgroundColor: '#fff',
  },
  picker: {
    height: 50,
  },
  datePickerContainer: {
    marginBottom: 16,
  },
  dateLabel: {
    fontSize: 14,
    marginBottom: 8,
    color: '#666',
    fontWeight: '500',
  },
  dateButton: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 4,
    backgroundColor: '#fff',
  },
  dateButtonError: {
    borderColor: '#B00020',
  },
  dateButtonInner: {
    flexDirection: 'row',
    alignItems: 'center',
    padding: 16,
    minHeight: 56,
  },
  dateIcon: {
    marginRight: 12,
  },
  dateButtonText: {
    fontSize: 16,
    color: '#333',
  },
  placeholderText: {
    color: '#999',
  },
  input: {
    marginBottom: 4,
    backgroundColor: '#fff',
  },
  errorText: {
    marginBottom: 8,
    marginTop: -4,
  },
  submitButton: {
    marginTop: 20,
    borderRadius: 8,
    elevation: 3,
  },
  buttonContent: {
    paddingVertical: 8,
  },
  clearDateButton: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    marginTop: 8,
    paddingVertical: 4,
  },
  clearDateText: {
    fontSize: 14,
    color: '#666',
    marginLeft: 6,
  },
});

export default EditLeadStatusScreen;

