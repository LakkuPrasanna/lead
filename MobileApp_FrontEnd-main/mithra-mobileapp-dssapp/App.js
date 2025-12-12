// import React, { useContext } from 'react';
// import { NavigationContainer } from '@react-navigation/native';
// import { createNativeStackNavigator } from '@react-navigation/native-stack';
// import LoginScreen from './src/screens/LoginScreen'
// import { AuthContext, AuthProvider } from './src/context/AuthContext';
// import SalesServiceProvider from './src/context/SalesServiceProvider';
// import 'react-native-get-random-values';
// import Toast from 'react-native-toast-message';
// import { Provider as PaperProvider } from 'react-native-paper';
// import MainHomeScreen from './src/screens/MainHomeScreen';
// import HRMDrawer from './src/navigation/HRMDrawer';
// import CRMStack from './src/navigation/CRMStack';
// import ERPStack from './src/navigation/ERPStack';


// const Stack = createNativeStackNavigator();

// function AppNavigator() {
//   const { userToken } = useContext(AuthContext);

//   return (
//     <NavigationContainer>
//       <Stack.Navigator>
//         {userToken ? (
//           <>
//             <Stack.Screen name="MainHome" component={MainHomeScreen} options={{ headerShown: false }} />
//             <Stack.Screen name="HRMDrawer" component={HRMDrawer} options={{ headerShown: false }} />
//             <Stack.Screen name="CRMDrawer" component={CRMStack} options={{ headerShown: false }} />
//             <Stack.Screen name="ERP" component={ERPStack} options={{ headerShown: false }} />
//           </>
//         ) : (
//           <Stack.Screen name="Login" options={{ headerShown: false }}>
//             {(props) => <LoginScreen {...props} />}
//           </Stack.Screen>
//         )}
//       </Stack.Navigator>
//     </NavigationContainer>
//   );
// }

// export default function App() {

//   return (
//     <PaperProvider>
//       <AuthProvider>
//         <SalesServiceProvider>
//           <AppNavigator />
//           <Toast ref={(ref) => Toast.setRef(ref)} />
//         </SalesServiceProvider>
//       </AuthProvider>
//     </PaperProvider>

//   );
// }



// import React, { useContext, useEffect, useRef } from 'react';
// import { NavigationContainer } from '@react-navigation/native';
// import { createNativeStackNavigator } from '@react-navigation/native-stack';
// import LoginScreen from './src/screens/LoginScreen';
// import { AuthContext, AuthProvider } from './src/context/AuthContext';
// import SalesServiceProvider from './src/context/SalesServiceProvider';
// import 'react-native-get-random-values';
// import Toast from 'react-native-toast-message';
// import { Provider as PaperProvider } from 'react-native-paper';
// import MainHomeScreen from './src/screens/MainHomeScreen';
// import HRMDrawer from './src/navigation/HRMDrawer';
// import CRMStack from './src/navigation/CRMStack';
// import ERPStack from './src/navigation/ERPStack';
// import * as Notifications from 'expo-notifications';
// import { LocationProvider } from './src/context/LocationContext';

// const Stack = createNativeStackNavigator();

// function AppNavigator() {
//   const { userToken, expoPushToken } = useContext(AuthContext);
//   const navigationRef = useRef();
//   const notificationListener = useRef();
//   const responseListener = useRef();

//   useEffect(() => {
//     // Handle notification taps when app is in background or closed
//     responseListener.current = Notifications.addNotificationResponseReceivedListener(response => {
//       const data = response.notification.request.content.data;
//       console.log('Notification tapped:', data);

//       // Navigate to specific screen based on notification data
//       if (data?.screen) {
//         navigationRef.current?.navigate(data.screen, data.params);
//       }
//     });

//     // Handle notifications received while app is in foreground
//     notificationListener.current = Notifications.addNotificationReceivedListener(notification => {
//       console.log('Notification received:', notification);
//     });

//     return () => {
//       Notifications.removeNotificationSubscription(notificationListener.current);
//       Notifications.removeNotificationSubscription(responseListener.current);
//     };
//   }, []);

//   return (
//     <NavigationContainer ref={navigationRef}>
//       <Stack.Navigator>
//         {userToken ? (
//           <>
//             <Stack.Screen name="MainHome" component={MainHomeScreen} options={{ headerShown: false }} />
//             <Stack.Screen name="HRMDrawer" component={HRMDrawer} options={{ headerShown: false }} />
//             <Stack.Screen name="CRMDrawer" component={CRMStack} options={{ headerShown: false }} />
//             <Stack.Screen name="ERP" component={ERPStack} options={{ headerShown: false }} />
//           </>
//         ) : (
//           <Stack.Screen name="Login" options={{ headerShown: false }}>
//             {(props) => <LoginScreen {...props} />}
//           </Stack.Screen>
//         )}
//       </Stack.Navigator>
//     </NavigationContainer>
//   );
// }

// export default function App() {
//   return (
//     <PaperProvider>
//       <AuthProvider>
//         <LocationProvider>
//           <SalesServiceProvider>
//             <AppNavigator />
//             <Toast ref={(ref) => Toast.setRef(ref)} />
//           </SalesServiceProvider>
//         </LocationProvider>
//       </AuthProvider>
//     </PaperProvider>
//   );
// }



import React, { useContext, useEffect, useRef } from 'react';
import { NavigationContainer } from '@react-navigation/native';
import { createNativeStackNavigator } from '@react-navigation/native-stack';
import LoginScreen from './src/screens/LoginScreen';
import { AuthContext, AuthProvider } from './src/context/AuthContext';
import SalesServiceProvider from './src/context/SalesServiceProvider';
import 'react-native-get-random-values';
import Toast from 'react-native-toast-message';
import { Provider as PaperProvider } from 'react-native-paper';
import MainHomeScreen from './src/screens/MainHomeScreen';
import HRMDrawer from './src/navigation/HRMDrawer';
import CRMStack from './src/navigation/CRMStack';
import ERPStack from './src/navigation/ERPStack';
import * as Notifications from 'expo-notifications';
import { LocationProvider } from './src/context/LocationContext';

const Stack = createNativeStackNavigator();

function AppNavigator() {
  const { userToken } = useContext(AuthContext);
  const navigationRef = useRef();
  const notificationListener = useRef();
  const responseListener = useRef();

  useEffect(() => {
    // Handle notification taps when app is in background or closed
    responseListener.current = Notifications.addNotificationResponseReceivedListener(response => {
      const data = response.notification.request.content.data;
      console.log('Notification tapped:', data);

      // Navigate to specific screen based on notification data
      if (data?.screen) {
        // Check if we need to navigate to a specific stack first
        if (data.stack) {
          // Navigate to the stack then to the screen
          navigationRef.current?.navigate(data.stack, { 
            screen: data.screen,
            params: data.params 
          });
        } else {
          // Directly navigate to the screen
          navigationRef.current?.navigate(data.screen, data.params);
        }
      }
    });

    // Handle notifications received while app is in foreground
    notificationListener.current = Notifications.addNotificationReceivedListener(notification => {
      console.log('Notification received:', notification);
    });

    return () => {
      Notifications.removeNotificationSubscription(notificationListener.current);
      Notifications.removeNotificationSubscription(responseListener.current);
    };
  }, []);

  return (
    <NavigationContainer ref={navigationRef}>
      <Stack.Navigator>
        {userToken ? (
          <>
            <Stack.Screen name="MainHome" component={MainHomeScreen} options={{ headerShown: false }} />
            <Stack.Screen name="HRM" component={HRMDrawer} options={{ headerShown: false }} />
            <Stack.Screen name="CRM" component={CRMStack} options={{ headerShown: false }} />
            <Stack.Screen name="ERP" component={ERPStack} options={{ headerShown: false }} />
          </>
        ) : (
          <Stack.Screen name="Login" options={{ headerShown: false }}>
            {(props) => <LoginScreen {...props} />}
          </Stack.Screen>
        )}
      </Stack.Navigator>
    </NavigationContainer>
  );
}

export default function App() {
  return (
    <PaperProvider>
      <AuthProvider>
        <LocationProvider>
          <SalesServiceProvider>
            <AppNavigator />
            <Toast ref={(ref) => Toast.setRef(ref)} />
          </SalesServiceProvider>
        </LocationProvider>
      </AuthProvider>
    </PaperProvider>
  );
}