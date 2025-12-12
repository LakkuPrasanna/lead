import React, { useContext, useState } from 'react';
import { View, StyleSheet } from 'react-native';
import { Button, Text, TextInput, RadioButton, Dialog, Portal } from 'react-native-paper';
import axios from 'axios';
import { API_PIPELINE_PATCH } from '../../utils/config';
import { AuthContext } from '../../context/AuthContext';

const StatusScreen = ({ route, navigation }) => {
  const {userInfo} = useContext(AuthContext);
  const { leadId, Status } = route.params;
  const [status, setStatus] = useState(Status);
  const [remarks, setRemarks] = useState('');
  const [toWhom, setToWhom] = useState('');
  const [visible, setVisible] = useState(false);

  const handleSubmit = () => {
    if (!remarks) {
      setVisible(true);
      return;
    }
  
    const payload = {
      Status: status,
      Manual_Remarks: remarks,
      To_Whom: status === 'Lost' ? toWhom : '',
      Updated_Emp_Name: userInfo?.name,
      Updated_Emp_No: userInfo?.emp_id
    };

    axios.patch(`${API_PIPELINE_PATCH}${leadId}`, payload)
      .then(() => {
        navigation.goBack();
      })
      .catch((error) => {
        console.error('Error updating opportunity:', error);
      });
  };

  return (
    <View style={styles.container}>
      <Text variant="titleLarge" style={styles.title}>Lead ID: {leadId}</Text>
      <Text variant="titleMedium" style={styles.subtitle}>Select Status:</Text>
      
      <RadioButton.Group onValueChange={setStatus} value={status}>
        <RadioButton.Item label="Lead" value="Lead" />
        <RadioButton.Item label="Opportunity" value="Opportunity" />
        <RadioButton.Item label="Prospect" value="Prospect" />
        <RadioButton.Item label="Won To Quote" value="Won To Quote" />
        <RadioButton.Item label="Lost" value="Lost" />
      </RadioButton.Group>
      
      {status === 'Lost' && (
        <TextInput
          label="To Whom"
          value={toWhom}
          onChangeText={setToWhom}
          placeholder="Enter for whom order was lost"
          maxLength={100}
          mode="outlined"
          style={styles.input}
        />
      )}
      
      <TextInput
        label="Add Remarks"
        value={remarks}
        onChangeText={setRemarks}
        placeholder="Enter your remarks"
        maxLength={100}
        mode="outlined"
        multiline
        style={styles.input}
      />
      
      <Button mode="contained" onPress={handleSubmit} style={styles.button}>
        Update Status
      </Button>
      
      <Portal>
        <Dialog visible={visible} onDismiss={() => setVisible(false)}>
          <Dialog.Title>Error</Dialog.Title>
          <Dialog.Content>
            <Text>Please enter remarks before submitting.</Text>
          </Dialog.Content>
          <Dialog.Actions>
            <Button onPress={() => setVisible(false)}>OK</Button>
          </Dialog.Actions>
        </Dialog>
      </Portal>
    </View>
  );
};

const styles = StyleSheet.create({
  button: {
    marginTop: 16,
  },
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
  input: {
    marginTop: 16,
  },
});

export default StatusScreen;

