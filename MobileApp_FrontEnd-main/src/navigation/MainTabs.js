import React from 'react';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons';

import BrokerHomeScreen from '../screens/Home/BrokerHomeScreen';
import PipelineStack from './PipelineStack';

const Tab = createBottomTabNavigator();

const MainTabs = () => {
  return (
    <Tab.Navigator
      screenOptions={({ route }) => ({
        headerShown: false,
        tabBarActiveTintColor: '#339af0',
        tabBarInactiveTintColor: '#868e96',
        tabBarStyle: {
          borderTopColor: '#dee2e6',
        },
        tabBarIcon: ({ color, size }) => {
          let iconName = 'home';
          if (route.name === 'Leads') {
            iconName = 'view-list';
          }
          return <Icon name={iconName} size={size} color={color} />;
        },
      })}
    >
      <Tab.Screen name="Home" component={BrokerHomeScreen} />
      <Tab.Screen
        name="Leads"
        component={PipelineStack}
        options={{ headerShown: false }}
      />
    </Tab.Navigator>
  );
};

export default MainTabs;


