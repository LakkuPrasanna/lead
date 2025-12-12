import { useRoute } from '@react-navigation/native';
import React from 'react';
import { View, Text, StyleSheet, ScrollView } from 'react-native';

const StatusUpdateSection = () => {
    const route = useRoute();
    const { groupedRemarks, formatRemarkText } = route.params || {};
    
    return (
        <ScrollView 
            style={styles.container}
            contentContainerStyle={styles.contentContainer}
            showsVerticalScrollIndicator={false}
        >
            <Text style={styles.sectionTitle}>Status Updates</Text>
            
            {!groupedRemarks || Object.entries(groupedRemarks).length === 0 ? (
                <View style={styles.emptyState}>
                    <Text style={styles.noDataText}>No remarks available</Text>
                </View>
            ) : (
                Object.entries(groupedRemarks).map(([date, remarks], index) => (
                    <View key={index} style={styles.remarkGroup}>
                        <View style={styles.dateContainer}>
                            <Text style={styles.remarkDate}>{date}</Text>
                        </View>
                        {remarks.map((remark, remarkIndex) => (
                            <View key={remarkIndex} style={styles.remarkItem}>
                                <View style={styles.remarkHeader}>
                                    <Text style={styles.remarkName}>{remark?.empName}</Text>
                                    <Text style={styles.remarkTime}>
                                        {remark?.timestamp ? new Date(remark.timestamp).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) : ''}
                                    </Text>
                                </View>
                                <Text style={styles.remarkText}>
                                    {formatRemarkText ? formatRemarkText(remark.remarks) : remark.remarks}
                                </Text>
                            </View>
                        ))}
                    </View>
                ))
            )}
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#f8f9fa',
    },
    contentContainer: {
        padding: 10,
        paddingBottom: 20,
    },
    sectionTitle: {
        fontSize: 22,
        fontWeight: '700',
        color: '#2c3e50',
        marginBottom: 24,
    },
    emptyState: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        paddingVertical: 40,
    },
    noDataText: {
        fontSize: 16,
        color: '#95a5a6',
        textAlign: 'center',
    },
    remarkGroup: {
        marginBottom: 28,
    },
    dateContainer: {
        backgroundColor: '#e8f4f8',
        paddingVertical: 6,
        paddingHorizontal: 12,
        borderRadius: 12,
        alignSelf: 'flex-start',
        marginBottom: 12,
    },
    remarkDate: {
        fontSize: 14,
        fontWeight: '600',
        color: '#3498db',
    },
    remarkItem: {
        backgroundColor: '#ffffff',
        borderRadius: 12,
        padding: 16,
        marginBottom: 12,
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 1 },
        shadowOpacity: 0.1,
        shadowRadius: 3,
        elevation: 2,
    },
    remarkHeader: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 8,
    },
    remarkName: {
        fontSize: 15,
        fontWeight: '600',
        color: '#2c3e50',
    },
    remarkTime: {
        fontSize: 13,
        color: '#7f8c8d',
    },
    remarkText: {
        fontSize: 14,
        color: '#34495e',
        lineHeight: 20,
    },
});

export default StatusUpdateSection;

