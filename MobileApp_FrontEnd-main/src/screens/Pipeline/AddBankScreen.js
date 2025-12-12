import React, { useState } from "react";
import {
  View,
  Text,
  ScrollView,
  StyleSheet,
  Alert,
  TouchableOpacity,
  Modal,
  Platform,
} from "react-native";
import { Card, TextInput, Button, HelperText } from "react-native-paper";
import { Picker } from "@react-native-picker/picker";
import DateTimePicker from "@react-native-community/datetimepicker";
import { useRoute, useNavigation } from "@react-navigation/native";
import { Formik } from "formik";
import * as Yup from "yup";
import axios from "axios";
import Icon from "react-native-vector-icons/MaterialCommunityIcons";
import { API_POST_BANK } from "../../utils/config";

// VALIDATION
const validationSchema = Yup.object().shape({
  Bank_Name: Yup.string().required("Bank Name is required"),
  Contact: Yup.string()
    .matches(/^[0-9]{10,11}$/, "Contact must be 10-11 digits")
    .required("Contact is required"),
  Lead_Eligibilty: Yup.string().required("Lead Eligibility is required"),
  given_date: Yup.date().nullable(),
  next_visit: Yup.date().nullable(),
});

const AddBankScreen = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const leadData = route.params?.leadData || {};

  const [submitting, setSubmitting] = useState(false);
  const [showDatePicker, setShowDatePicker] = useState(false);
  const [showNextVisitPicker, setShowNextVisitPicker] = useState(false);

  const handleSubmit = async (values) => {
    // Try multiple possible field names for Lead ID
    const leadId = leadData.Lead_Id || 
                   leadData.Lead_OPP_Id || 
                   leadData.id?.toString() || 
                   leadData.Lead_OPP_Id?.toString() || 
                   "";
    
    if (!leadId) {
      Alert.alert("Error", "Lead ID is missing. Please go back and try again.");
      return;
    }

    if (submitting) {
      return;
    }
    setSubmitting(true);

    const payload = {
      Lead_Id: leadId,
      Bank_Name: values.Bank_Name,
      Contact: values.Contact,
      Lead_Eligibilty: values.Lead_Eligibilty,
      given_date: values.given_date
        ? values.given_date.toISOString().split("T")[0]
        : null,
      next_visit: values.next_visit
        ? values.next_visit.toISOString().split("T")[0]
        : null,
    };

    try {
      console.log('Submitting bank data to:', API_POST_BANK);
      console.log('Payload:', payload);
      const response = await axios.post(API_POST_BANK, payload, {
        headers: {
          'Content-Type': 'application/json',
        },
        timeout: 30000,
      });

      console.log('Bank added successfully:', response.data);
      Alert.alert("Success", "Bank details added successfully", [
        { text: "OK", onPress: () => navigation.goBack() },
      ]);
    } catch (error) {
      console.error('Error adding bank:', error);
      console.error('Error response:', error.response?.data);
      console.error('Error status:', error.response?.status);
      
      let errorMessage = "Failed to add bank details. Please try again.";
      
      if (error.response?.data) {
        // Handle validation errors from Django
        if (typeof error.response.data === 'object') {
          const errorFields = Object.keys(error.response.data);
          if (errorFields.length > 0) {
            const firstError = errorFields[0];
            const firstErrorMsg = Array.isArray(error.response.data[firstError])
              ? error.response.data[firstError][0]
              : error.response.data[firstError];
            errorMessage = `${firstError}: ${firstErrorMsg}`;
          } else {
            errorMessage = error.response.data.message || error.response.data.error || errorMessage;
          }
        } else {
          errorMessage = error.response.data;
        }
      } else if (error.message) {
        errorMessage = error.message;
      }
      
      Alert.alert("Error", errorMessage);
    } finally {
      setSubmitting(false);
    }
  };

  const formatDate = (date) => {
    if (!date) return "Select Date";
    return date.toLocaleDateString("en-GB");
  };

  // Custom Picker Component with Modal
  const CustomPicker = ({ label, value, onValueChange, items, error, touched, placeholder }) => {
    const [modalVisible, setModalVisible] = useState(false);
    const [tempValue, setTempValue] = useState(value);

    const handleDone = () => {
      onValueChange(tempValue);
      setModalVisible(false);
    };

    const displayValue = value 
      ? items.find(item => item.value === value)?.label 
      : placeholder;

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
          <Icon name="chevron-down" size={24} color="#666" />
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
                  <Picker.Item key={index} label={item.label} value={item.value} />
                ))}
              </Picker>
            </View>
          </View>
        </Modal>
      </View>
    );
  };

  const eligibilityOptions = [
    { label: "Yes", value: "yes" },
    { label: "No", value: "no" },
  ];

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.contentContainer}>
      <Card style={styles.card}>
        <Card.Content>
          <Text style={styles.sectionTitle}>Add Bank</Text>

          <Text style={styles.leadInfo}>
            Lead ID: {leadData.Lead_Id || leadData.Lead_OPP_Id || leadData.id || "N/A"}
          </Text>

          <Formik
            initialValues={{
              Bank_Name: "",
              Contact: "",
              Lead_Eligibilty: "",
              given_date: null,
              next_visit: null,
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
              setFieldTouched,
            }) => (
              <View>
                <TextInput
                  label="Bank Name *"
                  value={values.Bank_Name}
                  onChangeText={handleChange("Bank_Name")}
                  onBlur={handleBlur("Bank_Name")}
                  error={!!errors.Bank_Name && touched.Bank_Name}
                  style={styles.input}
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                />
                {errors.Bank_Name && touched.Bank_Name && (
                  <HelperText type="error" style={styles.errorText}>
                    {errors.Bank_Name}
                  </HelperText>
                )}

                <TextInput
                  label="Contact *"
                  value={values.Contact}
                  onChangeText={handleChange("Contact")}
                  onBlur={handleBlur("Contact")}
                  error={!!errors.Contact && touched.Contact}
                  style={styles.input}
                  keyboardType="phone-pad"
                  mode="outlined"
                  outlineColor="#ddd"
                  activeOutlineColor="#6200ee"
                  maxLength={11}
                />
                {errors.Contact && touched.Contact && (
                  <HelperText type="error" style={styles.errorText}>
                    {errors.Contact}
                  </HelperText>
                )}

                {/* Lead Eligibility Custom Picker */}
                <CustomPicker
                  label="Lead Eligibility *"
                  value={values.Lead_Eligibilty}
                  onValueChange={(value) => setFieldValue("Lead_Eligibilty", value)}
                  items={eligibilityOptions}
                  placeholder="Select Eligibility"
                  error={errors.Lead_Eligibilty}
                  touched={touched.Lead_Eligibilty}
                />
                {errors.Lead_Eligibilty && touched.Lead_Eligibilty && (
                  <HelperText type="error" style={styles.errorText}>
                    {errors.Lead_Eligibilty}
                  </HelperText>
                )}

                
               

                {/* Next Visit */}
                <View style={styles.datePickerContainer}>
                  <Text style={styles.dateLabel}>Next Visit (Optional)</Text>
                  <TouchableOpacity
                    style={[
                      styles.dateButton,
                      errors.next_visit && touched.next_visit && styles.dateButtonError,
                    ]}
                    onPress={() => setShowNextVisitPicker(!showNextVisitPicker)}
                  >
                    <Icon name="calendar" size={20} color="#666" style={styles.dateIcon} />
                    <Text
                      style={[
                        styles.dateButtonText,
                        !values.next_visit && styles.placeholderText,
                      ]}
                    >
                      {formatDate(values.next_visit)}
                    </Text>
                  </TouchableOpacity>

                  {showNextVisitPicker && (
                    <View style={styles.datePickerWrapper}>
                      <DateTimePicker
                        value={values.next_visit || new Date()}
                        mode="date"
                        display={Platform.OS === "ios" ? "spinner" : "default"}
                        onChange={(event, selectedDate) => {
                          if (Platform.OS === "android") {
                            setShowNextVisitPicker(false);
                          }
                          if (event.type === "set" && selectedDate) {
                            setFieldValue("next_visit", selectedDate);
                            if (Platform.OS === "ios") {
                              setShowNextVisitPicker(false);
                            }
                          } else if (event.type === "dismissed") {
                            setShowNextVisitPicker(false);
                          }
                        }}
                        style={styles.dateTimePicker}
                      />
                      {Platform.OS === "ios" && (
                        <View style={styles.iosDatePickerButtons}>
                          <Button
                            mode="text"
                            onPress={() => setShowNextVisitPicker(false)}
                            textColor="#666"
                          >
                            Cancel
                          </Button>
                          <Button
                            mode="contained"
                            onPress={() => setShowNextVisitPicker(false)}
                            buttonColor="#6200ee"
                          >
                            Done
                          </Button>
                        </View>
                      )}
                    </View>
                  )}
                </View>

                {/* Clear Next Visit Button */}
                {values.next_visit && (
                  <TouchableOpacity
                    style={styles.clearDateButton}
                    onPress={() => {
                      setFieldValue("next_visit", null);
                      setShowNextVisitPicker(false);
                    }}
                  >
                    <Icon name="close-circle" size={16} color="#666" />
                    <Text style={styles.clearDateText}>Clear Next Visit</Text>
                  </TouchableOpacity>
                )}

                {/* Submit */}
                <Button
                  mode="contained"
                  onPress={handleSubmit}
                  style={styles.submitButton}
                  contentStyle={styles.buttonContent}
                  buttonColor="#6200ee"
                  loading={submitting}
                  disabled={submitting}
                >
                  Submit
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
    backgroundColor: "#f5f5f5" 
  },
  contentContainer: { 
    padding: 16,
    paddingBottom: 32,
  },
  card: { 
    borderRadius: 12, 
    elevation: 2,
    backgroundColor: "#fff",
  },
  sectionTitle: { 
    fontSize: 20, 
    fontWeight: "700", 
    marginBottom: 8,
    color: "#212529",
  },
  leadInfo: { 
    fontSize: 14, 
    color: "#868e96", 
    marginBottom: 20 
  },
  input: { 
    marginBottom: 4, 
    backgroundColor: "#fff" 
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
    color: "#666",
    fontWeight: "500",
  },
  customPickerButton: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    backgroundColor: "#fff",
    borderWidth: 1,
    borderColor: "#ddd",
    borderRadius: 4,
    padding: 16,
    minHeight: 56,
  },
  pickerError: {
    borderColor: "#B00020",
  },
  customPickerText: {
    fontSize: 16,
    color: "#333",
    flex: 1,
  },
  placeholderText: {
    color: "#999",
  },
  modalOverlay: {
    flex: 1,
    backgroundColor: "rgba(0, 0, 0, 0.5)",
    justifyContent: "flex-end",
  },
  modalContent: {
    backgroundColor: "#fff",
    borderTopLeftRadius: 20,
    borderTopRightRadius: 20,
    paddingBottom: 20,
  },
  modalHeader: {
    flexDirection: "row",
    justifyContent: "space-between",
    alignItems: "center",
    padding: 16,
    borderBottomWidth: 1,
    borderBottomColor: "#eee",
  },
  modalTitle: {
    fontSize: 18,
    fontWeight: "600",
    color: "#333",
  },
  modalCancelText: {
    fontSize: 16,
    color: "#666",
  },
  modalDoneText: {
    fontSize: 16,
    color: "#6200ee",
    fontWeight: "600",
  },
  modalPicker: {
    width: "100%",
  },
  datePickerContainer: { 
    marginBottom: 8,
  },
  dateLabel: { 
    fontSize: 14,
    marginBottom: 8, 
    color: "#666",
    fontWeight: "500",
  },
  dateButton: {
    flexDirection: "row",
    alignItems: "center",
    padding: 16,
    borderWidth: 1,
    borderColor: "#ddd",
    borderRadius: 4,
    backgroundColor: "#fff",
    minHeight: 56,
  },
  dateButtonError: {
    borderColor: "#B00020",
  },
  dateIcon: {
    marginRight: 12,
  },
  dateButtonText: { 
    fontSize: 16, 
    color: "#333" 
  },
  datePickerWrapper: {
    marginTop: 12,
    backgroundColor: "#fff",
    borderRadius: 8,
    borderWidth: 1,
    borderColor: "#ddd",
    overflow: "hidden",
  },
  dateTimePicker: {
    width: "100%",
    height: Platform.OS === "ios" ? 200 : "auto",
  },
  iosDatePickerButtons: {
    flexDirection: "row",
    justifyContent: "space-between",
    padding: 12,
    borderTopWidth: 1,
    borderTopColor: "#eee",
  },
  clearDateButton: {
    flexDirection: "row",
    alignItems: "center",
    alignSelf: "flex-start",
    marginBottom: 12,
    paddingVertical: 4,
  },
  clearDateText: {
    fontSize: 14,
    color: "#666",
    marginLeft: 6,
  },
  submitButton: { 
    marginTop: 20,
    borderRadius: 8,
    elevation: 3,
  },
  buttonContent: {
    paddingVertical: 8,
  },
});

export default AddBankScreen;