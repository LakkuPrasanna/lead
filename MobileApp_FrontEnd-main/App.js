import React from 'react';
import { StatusBar } from 'react-native';
import { NavigationContainer } from '@react-navigation/native';
import { Provider as PaperProvider } from 'react-native-paper';

import { AuthProvider } from './src/context/AuthContext';
import SalesServiceProvider from './src/context/SalesServiceProvider';
import { LocationProvider } from './src/context/LocationContext';
import PipelineStack from './src/navigation/PipelineStack';
import MainTabs from './src/navigation/MainTabs';

function App() {
  return (
    <AuthProvider>
      <SalesServiceProvider>
        <LocationProvider>
          <PaperProvider>
            <NavigationContainer>
              <StatusBar barStyle="dark-content" />
              <MainTabs />
            </NavigationContainer>
          </PaperProvider>
        </LocationProvider>
      </SalesServiceProvider>
    </AuthProvider>
  );
}

export default App;


