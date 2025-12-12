import React from 'react';
import { View, StyleSheet, TouchableOpacity } from 'react-native';
import { useNavigation, useRoute } from '@react-navigation/native';
import { DataTable, Card, Text } from 'react-native-paper';

const MenuVisitScreen = () => {
    const route = useRoute();
    const navigation = useNavigation();
    const { menuData, leadId } = route.params;

    const data = menuData?.Discussion_Complete || [];

    const handleFollowUp = (visitId) => {
        // Note: SalesForm screen doesn't exist in this app, so we'll just show an alert
        // You can implement this later if needed
        console.log('Follow up for visit:', visitId);
    };

    return (
        <View style={styles.container}>
            <Card style={styles.headerCard}>
                <Card.Content>
                    <Text style={styles.title}>Menu Visit</Text>
                    <Text style={styles.subtitle}>Lead ID: {leadId}</Text>
                </Card.Content>
            </Card>

            <DataTable style={styles.table}>
                <DataTable.Header>
                    <DataTable.Title style={styles.cell}>Visit ID</DataTable.Title>
                    <DataTable.Title style={styles.cell}>Follow Up</DataTable.Title>
                 </DataTable.Header>

                {data.map((item, index) => (
                    <DataTable.Row key={index}>
                        <DataTable.Cell style={styles.cell}>
                            <Text numberOfLines={1} style={styles.visitIdText}>
                                {item?.visit}
                            </Text>
                        </DataTable.Cell>
                        <DataTable.Cell style={styles.cell}>
                            <TouchableOpacity
                                onPress={() => handleFollowUp(item?.visit)}
                                disabled={!item?.Status}
                                style={[
                                    styles.link,
                                    { opacity: item?.Status ? 1 : 0.5 },
                                ]}
                            >
                                <Text style={[styles.linkText, { fontWeight: item?.Status ? 'bold' : 'normal' }]}>
                                    Follow Up
                                </Text>
                            </TouchableOpacity>
                        </DataTable.Cell>
                    </DataTable.Row>
                ))}
            </DataTable>
        </View>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        padding: 10,
        backgroundColor: '#f5f5f5',
    },
    headerCard: {
        marginBottom: 16,
        padding: 12,
    },
    title: {
        fontSize: 22,
        fontWeight: 'bold',
        marginBottom: 4,
    },
    subtitle: {
        fontSize: 16,
        color: 'gray',
    },
    table: {
        backgroundColor: '#fff',
        borderRadius: 8,
        overflow: 'hidden',
    },
    cell: {
        flex: 1,
    },
    visitIdText: {
        flexShrink: 1,
    },
    link: {
        paddingVertical: 4,
    },
    linkText: {
        color: 'blue',
        textDecorationLine: 'underline',
    },
});

export default MenuVisitScreen;

