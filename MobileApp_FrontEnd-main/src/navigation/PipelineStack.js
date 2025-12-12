import React from 'react';
import { createStackNavigator } from '@react-navigation/stack';

import Pipeline from '../screens/Pipeline/Pipeline';
import OpportunityDetails from '../screens/Pipeline/OpportunityDetails';
import GeolocationScreen from '../screens/Pipeline/GeolocationScreen';
import PriorityStatusScreen from '../screens/Pipeline/PriorityStatusScreen';
import StatusScreen from '../screens/Pipeline/StatusScreen';
import MenuVisitScreen from '../screens/Pipeline/MenuVisit';
import AssignEmployeeScreen from '../screens/Pipeline/AssignEmployeeScreen';
import AssignLeadQuoteInvoice from '../screens/Pipeline/AssignLeadQuoteInvoice';
import AddLeadOpportunityScreen from '../screens/Pipeline/AddLeadOpportunity';
import StatusUpdateSection from '../screens/Pipeline/StatusUpdateSection';
import RemarksUpdateSection from '../screens/Pipeline/RemarksUpdateSection';
import NextVisitDatesSection from '../screens/Pipeline/NextVisitDatesSection';
import NextVisitDateScreen from '../screens/Pipeline/NextVisitDateScreen';
import LeadDetailsScreen from '../screens/Pipeline/LeadDetailsScreen';
import AddBankScreen from '../screens/Pipeline/AddBankScreen';
import EditLeadStatusScreen from '../screens/Pipeline/EditLeadStatusScreen';

const Stack = createStackNavigator();

const PipelineStack = () => {
  return (
    <Stack.Navigator
      screenOptions={{
        headerShown: true,
      }}
    >
      <Stack.Screen
        name="Pipeline"
        component={Pipeline}
        options={{ title: 'Pipeline Leads' }}
      />
      <Stack.Screen
        name="PriorityStatusScreen"
        component={PriorityStatusScreen}
        options={{ title: 'Priority Status' }}
      />
      <Stack.Screen
        name="StatusScreen"
        component={StatusScreen}
        options={{ title: 'Lead Status' }}
      />
      <Stack.Screen
        name="MenuVisitScreen"
        component={MenuVisitScreen}
        options={{ title: 'Lead Visit Follow Up' }}
      />
      <Stack.Screen
        name="OpportunityInfo"
        component={OpportunityDetails}
        options={{ title: 'Lead Info' }}
      />
      <Stack.Screen
        name="AssignEmployee"
        component={AssignEmployeeScreen}
        options={{ title: 'Assign Employee' }}
      />
      <Stack.Screen
        name="AssignLeadQuoteInvoice"
        component={AssignLeadQuoteInvoice}
        options={{ title: 'Assign Lead, Quote, Invoice' }}
      />
      <Stack.Screen
        name="AddLeadOpportunity"
        component={AddLeadOpportunityScreen}
        options={{ title: 'Add Lead / Opportunity' }}
      />
      <Stack.Screen
        name="StatusUpdateSection"
        component={StatusUpdateSection}
        options={{ title: 'All Status Update' }}
      />
      <Stack.Screen
        name="ALLRemarksSection"
        component={RemarksUpdateSection}
        options={{ title: 'All Remarks' }}
      />
      <Stack.Screen
        name="NextVisitDates"
        component={NextVisitDatesSection}
        options={{ title: 'Next Visit Dates' }}
      />
      <Stack.Screen
        name="NextVisitDateUpdate"
        component={NextVisitDateScreen}
        options={{ title: 'Next Visit Update' }}
      />
      <Stack.Screen
        name="location"
        component={GeolocationScreen}
        options={{ title: 'Location' }}
      />
      <Stack.Screen
        name="LeadDetails"
        component={LeadDetailsScreen}
        options={{ title: 'Lead Details' }}
      />
      <Stack.Screen
        name="AddBank"
        component={AddBankScreen}
        options={{ title: 'Add Bank' }}
      />
      <Stack.Screen
        name="EditLeadStatus"
        component={EditLeadStatusScreen}
        options={{ title: 'Edit Lead Status' }}
      />
    </Stack.Navigator>
  );
};

export default PipelineStack;


