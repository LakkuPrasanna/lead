import React, { useContext, useState } from 'react';
import { View, Text, ScrollView, StyleSheet, TouchableOpacity, Modal, Platform } from 'react-native';
import { Button, TextInput, HelperText, Card } from 'react-native-paper';
import { Formik } from 'formik';
import * as Yup from 'yup';
import axios from 'axios';
import { Picker } from '@react-native-picker/picker';
import DateTimePicker from '@react-native-community/datetimepicker';
import { AuthContext } from '../../context/AuthContext';
import { API_ADD_LEADS_POST } from '../../utils/config';
import Icon from 'react-native-vector-icons/MaterialIcons';

const AddLeadOpportunityScreen = ({ route, navigation }) => {
  const { status } = route.params;
  const { userInfo } = useContext(AuthContext);
  const [showDatePicker, setShowDatePicker] = useState(false);

  const loanTypes = ['Home Loan', 'Personal Loan', 'Business Loan', 'Car Loan', 'Education Loan'];
  const leadSources = ['Online', 'Offline', 'Friend', 'Social Media', 'Website', 'Referral', 'Advertisement', 'Walk-in'];
  const yesNoOptions = ['YES', 'NO'];

  const formatDate = (date) => {
    if (!date) return 'Select Date';
    const d = new Date(date);
    return d.toLocaleDateString('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' });
  };

  const validationSchema = Yup.object().shape({
    Lead_Name: Yup.string().required('Lead Name is required'),
    Lead_Address: Yup.string().required('Lead Address is required'),
    Lead_contact: Yup.string()
      .matches(/^(6|7|8|9)[0-9]{9}$/, 'Phone must be 10 digits and start with 6, 7, 8, or 9')
      .required('Contact is required'),
    loan_type: Yup.string().required('Loan Type is required'),
    Expecting_Amount: Yup.number()
      .positive('Expecting amount must be positive')
      .required('Expecting Amount is required'),
    cibil: Yup.number()
      .min(300, 'CIBIL score must be between 300 and 900')
      .max(900, 'CIBIL score must be between 300 and 900')
      .required('CIBIL score is required'),
    Any_previous_loan: Yup.string().required('Please select if there is any previous loan'),
    Status_previous_loan: Yup.string().required('Please select previous loan status'),
    Remarks: Yup.string().required('Remarks are required'),
    Source_of_Lead: Yup.string().required('Source of Lead is required'),
    Refernce: Yup.string().nullable(),
    Lead_Date: Yup.date().required('Lead Date is required'),
  });

  const handleFormSubmit = async (values) => {
    const obj = {
      Lead_Name: values.Lead_Name,
      Lead_Address: values.Lead_Address,
      Lead_contact: values.Lead_contact,
      loan_type: values.loan_type,
      Expecting_Amount: values.Expecting_Amount,
      cibil: values.cibil,
      Any_previous_loan: values.Any_previous_loan,
      Status_previous_loan: values.Status_previous_loan,
      Remarks: values.Remarks,
      Source_of_Lead: values.Source_of_Lead,
      Refernce: values.Refernce,
      // Include current date and time when creating a lead
      Date: (() => {
        const now = new Date();
        const dateStr = now.toISOString().split('T')[0];
        const hours = now.getHours().toString().padStart(2, '0');
        const minutes = now.getMinutes().toString().padStart(2, '0');
        const seconds = now.getSeconds().toString().padStart(2, '0');
        // Format: YYYY-MM-DDTHH:MM:SS (ISO 8601 format)
        return `${dateStr}T${hours}:${minutes}:${seconds}`;
      })(),
      Status: status || 'new',
    };
    
    try {
      console.log('Submitting lead to:', API_ADD_LEADS_POST);
      console.log('Lead data being sent:', obj);
      const response = await axios.post(API_ADD_LEADS_POST, obj);
      console.log('Lead created successfully:', response.data);
      navigation.goBack();
    } catch (error) {
      console.error('Error submitting the form:', error);
      if (error.response) {
        console.error('Error response data:', error.response.data);
      }
    }
  };

  const CustomPicker = ({ label, value, onValueChange, items, error, touched, placeholder }) => {
    const [modalVisible, setModalVisible] = useState(false);
    const [tempValue, setTempValue] = useState(value);

    const handleDone = () => {
      onValueChange(tempValue);
      setModalVisible(false);
    };

    const displayValue = value || placeholder;

    return (
      <View style={styles.customPickerContainer}>
        <Text style={styles.pickerLabel}>{label}</Text>
        <TouchableOpacity
          style={[styles.customPickerButton, error && touched && styles.pickerError]}
          onPress={() => {
            setTempValue(value);
            setModalVisible(true);
          }}
        >
          <Text style={[styles.customPickerText, !value && styles.placeholderText]}>
            {displayValue}
          </Text>
          <Icon name="arrow-drop-down" size={24} color="#666" />
        </TouchableOpacity>

        <Modal
          visible={modalVisible}
          transparent={true}
          animationType="slide"
          onRequestClose={() => setModalVisible(false)}
        >
          <View style={styles.modalOverlay}>
            <View style={styles.modalContent}>
              <View style={styles.modalHeader}>
                <TouchableOpacity onPress={() => setModalVisible(false)}>
                  <Text style={styles.modalCancelText}>Cancel</Text>
                </TouchableOpacity>
                <Text style={styles.modalTitle}>{label}</Text>
                <TouchableOpacity onPress={handleDone}>
                  <Text style={styles.modalDoneText}>Done</Text>
                </TouchableOpacity>
              </View>
              <Picker
                selectedValue={tempValue}
                onValueChange={(itemValue) => setTempValue(itemValue)}
                style={styles.modalPicker}
              >
                <Picker.Item label={placeholder} value="" />
                {items.map((item, index) => (
                  <Picker.Item key={index} label={item} value={item} />
                ))}
              </Picker>
            </View>
          </View>
        </Modal>
      </View>
    );
  };

  return (
    <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled">
      <Text style={styles.title}>Add New Lead Opportunity</Text>
      <Text style={styles.subtitle}>Fill in the details below</Text>
      
      <Formik
        initialValues={{
          Lead_Name: '',
          Lead_Address: '',
          Lead_contact: '',
          loan_type: '',
          Expecting_Amount: '',
          cibil: '',
          Any_previous_loan: '',
          Status_previous_loan: '',
          Remarks: '',
          Source_of_Lead: '',
          Refernce: '',
          Lead_Date: new Date(),
        }}
        validationSchema={validationSchema}
        onSubmit={handleFormSubmit}
      >
        {({ values, errors, touched, handleChange, handleBlur, handleSubmit, setFieldValue }) => (
          <View style={styles.form}>
            {/* Customer Information Section */}
            <Card style={styles.sectionCard}>
              <Card.Content>
                <Text style={styles.sectionTitle}>Customer Information</Text>
                
                <TextInput
                  label="Lead Name *"
                  value={values.Lead_Name}
                  onChangeText={handleChange('Lead_Name')}
                  onBlur={handleBlur('Lead_Name')}
                  error={!!errors.Lead_Name && touched.Lead_Name}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                />
                {errors.Lead_Name && touched.Lead_Name && (
                  <HelperText type="error" style={styles.errorText}>{errors.Lead_Name}</HelperText>
                )}

                <TextInput
                  label="Lead Address *"
                  value={values.Lead_Address}
                  onChangeText={handleChange('Lead_Address')}
                  onBlur={handleBlur('Lead_Address')}
                  error={!!errors.Lead_Address && touched.Lead_Address}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  multiline
                  numberOfLines={2}
                />
                {errors.Lead_Address && touched.Lead_Address && (
                  <HelperText type="error" style={styles.errorText}>{errors.Lead_Address}</HelperText>
                )}

                <TextInput
                  label="Contact Number *"
                  value={values.Lead_contact}
                  onChangeText={handleChange('Lead_contact')}
                  onBlur={handleBlur('Lead_contact')}
                  error={!!errors.Lead_contact && touched.Lead_contact}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  keyboardType="phone-pad"
                  maxLength={10}
                />
                {errors.Lead_contact && touched.Lead_contact && (
                  <HelperText type="error" style={styles.errorText}>{errors.Lead_contact}</HelperText>
                )}

                <Text style={styles.pickerLabel}>Lead Date *</Text>
                <TouchableOpacity
                  style={[styles.customPickerButton, errors.Lead_Date && touched.Lead_Date && styles.pickerError]}
                  onPress={() => setShowDatePicker(true)}
                >
                  <Text style={[styles.customPickerText, !values.Lead_Date && styles.placeholderText]}>
                    {formatDate(values.Lead_Date)}
                  </Text>
                  <Icon name="calendar-today" size={24} color="#666" />
                </TouchableOpacity>
                {errors.Lead_Date && touched.Lead_Date && (
                  <HelperText type="error" style={styles.errorText}>{errors.Lead_Date}</HelperText>
                )}

                {showDatePicker && (
                  <View style={styles.datePickerWrapper}>
                    <DateTimePicker
                      value={values.Lead_Date || new Date()}
                      mode="date"
                      display={Platform.OS === 'ios' ? 'spinner' : 'default'}
                      onChange={(event, selectedDate) => {
                        if (Platform.OS === 'android') {
                          setShowDatePicker(false);
                        }
                        if (event.type === 'set' && selectedDate) {
                          setFieldValue('Lead_Date', selectedDate);
                          if (Platform.OS === 'ios') {
                            setShowDatePicker(false);
                          }
                        } else if (event.type === 'dismissed') {
                          setShowDatePicker(false);
                        }
                      }}
                      style={styles.dateTimePicker}
                    />
                    {Platform.OS === 'ios' && (
                      <View style={styles.iosDatePickerButtons}>
                        <Button
                          mode="text"
                          onPress={() => setShowDatePicker(false)}
                          textColor="#666"
                        >
                          Cancel
                        </Button>
                        <Button
                          mode="contained"
                          onPress={() => setShowDatePicker(false)}
                          buttonColor="#6200ee"
                        >
                          Done
                        </Button>
                      </View>
                    )}
                  </View>
                )}
              </Card.Content>
            </Card>

            {/* Loan Details Section */}
            <Card style={styles.sectionCard}>
              <Card.Content>
                <Text style={styles.sectionTitle}>Loan Details</Text>
                
                <CustomPicker
                  label="Loan Type *"
                  value={values.loan_type}
                  onValueChange={(value) => setFieldValue('loan_type', value)}
                  items={loanTypes}
                  placeholder="Select Loan Type"
                  error={errors.loan_type}
                  touched={touched.loan_type}
                />
                {errors.loan_type && touched.loan_type && (
                  <HelperText type="error" style={styles.errorText}>{errors.loan_type}</HelperText>
                )}

                <TextInput
                  label="Expecting Amount *"
                  value={values.Expecting_Amount}
                  onChangeText={handleChange('Expecting_Amount')}
                  onBlur={handleBlur('Expecting_Amount')}
                  error={!!errors.Expecting_Amount && touched.Expecting_Amount}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  keyboardType="numeric"
                  left={<TextInput.Affix text="₹" />}
                />
                {errors.Expecting_Amount && touched.Expecting_Amount && (
                  <HelperText type="error" style={styles.errorText}>{errors.Expecting_Amount}</HelperText>
                )}

                <TextInput
                  label="CIBIL Score *"
                  value={values.cibil}
                  onChangeText={handleChange('cibil')}
                  onBlur={handleBlur('cibil')}
                  error={!!errors.cibil && touched.cibil}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  keyboardType="numeric"
                  placeholder="Enter score (300-900)"
                />
                {errors.cibil && touched.cibil && (
                  <HelperText type="error" style={styles.errorText}>{errors.cibil}</HelperText>
                )}
              </Card.Content>
            </Card>

            {/* Previous Loan Information Section */}
            <Card style={styles.sectionCard}>
              <Card.Content>
                <Text style={styles.sectionTitle}>Previous Loan Information</Text>
                
                <CustomPicker
                  label="Any Previous Loan? *"
                  value={values.Any_previous_loan}
                  onValueChange={(value) => setFieldValue('Any_previous_loan', value)}
                  items={yesNoOptions}
                  placeholder="Select YES or NO"
                  error={errors.Any_previous_loan}
                  touched={touched.Any_previous_loan}
                />
                {errors.Any_previous_loan && touched.Any_previous_loan && (
                  <HelperText type="error" style={styles.errorText}>{errors.Any_previous_loan}</HelperText>
                )}

                <CustomPicker
                  label="Status of Previous Loan *"
                  value={values.Status_previous_loan}
                  onValueChange={(value) => setFieldValue('Status_previous_loan', value)}
                  items={yesNoOptions}
                  placeholder="Select YES or NO"
                  error={errors.Status_previous_loan}
                  touched={touched.Status_previous_loan}
                />
                {errors.Status_previous_loan && touched.Status_previous_loan && (
                  <HelperText type="error" style={styles.errorText}>{errors.Status_previous_loan}</HelperText>
                )}
              </Card.Content>
            </Card>

            {/* Remarks Section */}
            <Card style={styles.sectionCard}>
              <Card.Content>
                <Text style={styles.sectionTitle}>Additional Information</Text>
                
                <TextInput
                  label="Remarks *"
                  value={values.Remarks}
                  onChangeText={handleChange('Remarks')}
                  onBlur={handleBlur('Remarks')}
                  error={!!errors.Remarks && touched.Remarks}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  multiline
                  numberOfLines={3}
                  placeholder="Enter any remarks or notes"
                />
                {errors.Remarks && touched.Remarks && (
                  <HelperText type="error" style={styles.errorText}>{errors.Remarks}</HelperText>
                )}
              </Card.Content>
            </Card>

            {/* Lead Source Section */}
            <Card style={styles.sectionCard}>
              <Card.Content>
                <Text style={styles.sectionTitle}>Lead Source</Text>
                
                <CustomPicker
                  label="Source of Lead *"
                  value={values.Source_of_Lead}
                  onValueChange={(value) => setFieldValue('Source_of_Lead', value)}
                  items={leadSources}
                  placeholder="Select Source"
                  error={errors.Source_of_Lead}
                  touched={touched.Source_of_Lead}
                />
                {errors.Source_of_Lead && touched.Source_of_Lead && (
                  <HelperText type="error" style={styles.errorText}>{errors.Source_of_Lead}</HelperText>
                )}

                <TextInput
                  label="Reference (Optional)"
                  value={values.Refernce}
                  onChangeText={handleChange('Refernce')}
                  onBlur={handleBlur('Refernce')}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  placeholder="Enter reference name or details"
                />
              </Card.Content>
            </Card>

            <Button 
              mode="contained" 
              onPress={handleSubmit} 
              style={styles.button}
              contentStyle={styles.buttonContent}
              buttonColor="#6200ee"
            >
              Save Lead
            </Button>
          </View>
        )}
      </Formik>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flexGrow: 1,
    padding: 16,
    backgroundColor: '#f5f5f5',
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 4,
    textAlign: 'center',
    color: '#333',
  },
  subtitle: {
    fontSize: 14,
    marginBottom: 20,
    textAlign: 'center',
    color: '#666',
  },
  form: {
    marginBottom: 20,
  },
  sectionCard: {
    marginBottom: 16,
    elevation: 2,
    borderRadius: 12,
    backgroundColor: '#fff',
  },
  sectionTitle: {
    fontSize: 18,
    fontWeight: '600',
    marginBottom: 16,
    color: '#6200ee',
  },
  input: {
    marginBottom: 4,
    backgroundColor: '#fff',
  },
  errorText: {
    marginBottom: 8,
    marginTop: -4,
  },
  customPickerContainer: {
    marginBottom: 12,
  },
  pickerLabel: {
    fontSize: 14,
    marginBottom: 8,
    color: '#666',
    fontWeight: '500',
  },
  customPickerButton: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 4,
    padding: 16,
    minHeight: 56,
  },
  pickerError: {
    borderColor: '#B00020',
  },
  customPickerText: {
    fontSize: 16,
    color: '#333',
    flex: 1,
  },
  placeholderText: {
    color: '#999',
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'flex-end',
  },
  modalContent: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    paddingBottom: 20,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  modalTitle: {
    fontSize: 18,
    fontWeight: '600',
    color: '#333',
  },
  modalCancelText: {
    fontSize: 16,
    color: '#666',
  },
  modalDoneText: {
    fontSize: 16,
    color: '#6200ee',
    fontWeight: '600',
  },
  modalPicker: {
    width: '100%',
  },
  button: {
    marginTop: 20,
    marginBottom: 40,
    borderRadius: 8,
    elevation: 3,
  },
  buttonContent: {
    paddingVertical: 8,
  },
  datePickerWrapper: {
    marginTop: 8,
    marginBottom: 8,
  },
  dateTimePicker: {
    width: '100%',
  },
  iosDatePickerButtons: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    padding: 16,
    borderTopWidth: 1,
    borderTopColor: '#eee',
  },
});

export default AddLeadOpportunityScreen;