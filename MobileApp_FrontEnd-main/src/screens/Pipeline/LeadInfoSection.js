import React from 'react';
import { useNavigation } from '@react-navigation/native';
import { View, Text, ScrollView, StyleSheet } from 'react-native';
import { Button } from 'react-native-paper';

const LeadInfoSection = ({ lead_opportunity, Latest_Assign, opportunityDetails, groupedRemarks, manualRemarks, formatRemarkText }) => {
    const navigation = useNavigation();

    const handleViewAll = () => {
        navigation.navigate('StatusUpdateSection', {
            groupedRemarks,
            formatRemarkText
        });
    };

    const handleViewRemarksAll = () => {
        navigation.navigate('ALLRemarksSection', { manualRemarks });
    };

    const sortedNextVisit = opportunityDetails?.next_visit
        ? [...opportunityDetails.next_visit].sort(
            (a, b) => new Date(b.Next_Visit_Date) - new Date(a.Next_Visit_Date)
        )
        : [];

    const handleNextVisitDatesViewAll = () => {
        navigation.navigate('NextVisitDates', { sortedNextVisit });
    };

    return (
        <ScrollView style={styles.container}>
            <View>
                <Button
                    mode="outlined"
                    style={styles.button}
                    onPress={() => navigation.navigate('AssignEmployee', {
                        leadId: lead_opportunity?.Lead_OPP_Id,
                    })}>
                    Assign Employee
                </Button>
                <Button mode="outlined" style={styles.button}
                    onPress={() => navigation.navigate('AssignLeadQuoteInvoice', {
                        Lead_OPP_Id: lead_opportunity?.Lead_OPP_Id,
                    })}>
                    Assign (Quotes, LSOs, Invoices)
                </Button>
                <Button mode="outlined" style={styles.button}
                    onPress={() => navigation.navigate('NextVisitDateUpdate', {
                        Lead_OPP_Id: lead_opportunity?.Lead_OPP_Id,
                    })}>
                 Update Next Visit Date
                </Button>
            </View>
            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Opportunity Details</Text>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>ID:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Lead_OPP_Id || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Description:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Description || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Division:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Division || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Lead Date:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Lead_Date || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Opportunity Date:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Opportunity_Date || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Project:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Project || 'N/A'}</Text>
                </View>
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Next Visit Dates</Text>
                {sortedNextVisit.length > 0 ? (
                    <>
                        {sortedNextVisit.slice(0, 2).map((visit, index) => (
                            <View key={index}>
                                <View style={styles.detailRow}>
                                    <Text style={styles.detailLabel}>Date:</Text>
                                    <Text style={styles.detailValue}>{visit?.Next_Visit_Date || 'N/A'}</Text>
                                </View>
                                <View style={styles.detailRow}>
                                    <Text style={styles.detailLabel}>Remarks:</Text>
                                    <Text style={styles.detailValue}>{visit?.Remarks || 'N/A'}</Text>
                                </View>
                                {index < sortedNextVisit.length - 1 && index < 1 && <View style={styles.divider} />}
                            </View>
                        ))}
                        <Text style={styles.viewAllText} onPress={handleNextVisitDatesViewAll}>View All</Text>
                    </>
                ) : (
                    <Text style={styles.emptyText}>No next visit date available.</Text>
                )}
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Status Information</Text>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Product Status:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Product_Status || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Remarks:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Remarks || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Status:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Status || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Type:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Type || 'N/A'}</Text>
                </View>
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Customer Information</Text>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Customer Name:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Customer_Name || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Customer Address:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Customer_Address || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Customer Segment:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Customer_segment || 'N/A'}</Text>
                </View>
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Contact Information</Text>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Contact Person:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Contact_Person || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Contact Phone:</Text>
                    <Text style={styles.detailValue}>{lead_opportunity?.Contact_Phone || 'N/A'}</Text>
                </View>
            </View>

            <View style={styles.section}>
                <Text style={styles.subTitle}>Recently Assigned to:</Text>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Name:</Text>
                    <Text style={styles.detailValue}>{Latest_Assign?.Assign_Emp_Name || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Remarks:</Text>
                    <Text style={styles.detailValue}>{Latest_Assign?.Remarks || 'N/A'}</Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Updated On:</Text>
                    <Text style={styles.detailValue}>
                        {Latest_Assign?.TimeStamp ? new Date(Latest_Assign.TimeStamp).toLocaleString() : 'N/A'}
                    </Text>
                </View>
                {lead_opportunity?.To_Whom && lead_opportunity?.To_Whom.length > 1 && (
                    <>
                        <Text style={styles.subTitle}>Lost:</Text>
                        <View style={styles.detailRow}>
                            <Text style={styles.detailLabel}>To Whom:</Text>
                            <Text style={styles.detailValue}>{lead_opportunity?.To_Whom || 'N/A'}</Text>
                        </View>
                    </>
                )}
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Assign Quotes</Text>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Selected Quotes:</Text>
                    <Text style={styles.detailValue}>
                        {opportunityDetails?.lead_opportunity?.Lead_Quotation?.join(', ') || "None selected"}
                    </Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Selected LSOs:</Text>
                    <Text style={styles.detailValue}>
                        {opportunityDetails?.lead_opportunity?.Lead_Lso?.join(', ') || "None selected"}
                    </Text>
                </View>
                <View style={styles.detailRow}>
                    <Text style={styles.detailLabel}>Selected Invoices:</Text>
                    <Text style={styles.detailValue}>
                        {opportunityDetails?.lead_opportunity?.Lead_Invoice?.join(', ') || "None selected"}
                    </Text>
                </View>
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Status Update</Text>
                {!groupedRemarks || Object.entries(groupedRemarks).length === 0 ? (
                    <Text style={styles.noDataText}>No remarks available.</Text>
                ) : (
                    Object.entries(groupedRemarks).slice(0, 1).map(([date, remarks], index) => (
                        <View key={index} style={styles.remarkGroup}>
                            <Text style={styles.remarkDate}>{date}</Text>
                            {remarks.slice(0, 1).map((remark, remarkIndex) => (
                                <View key={remarkIndex} style={styles.remarkItem}>
                                    <Text style={styles.remarkName}>{remark?.empName}</Text>
                                    <Text style={styles.remarkText}>
                                        {formatRemarkText ? formatRemarkText(remark.remarks) : remark.remarks} -{' '}
                                        <Text style={styles.remarkTime}>
                                            {remark?.timestamp ? new Date(remark.timestamp).toLocaleTimeString() : ''}
                                        </Text>
                                    </Text>
                                </View>
                            ))}
                        </View>
                    ))
                )}
                <Text style={styles.viewAllText} onPress={handleViewAll}>View All</Text>
            </View>

            <View style={styles.section}>
                <Text style={styles.sectionTitle}>Remarks</Text>
                {!manualRemarks || Object.entries(manualRemarks).length === 0 ? (
                    <Text style={styles.noDataText}>No remarks available.</Text>
                ) : (
                    Object.entries(manualRemarks).slice(0, 1).map(([date, remarks], index) => (
                        <View key={index} style={styles.remarkGroup}>
                            <Text style={styles.remarkDate}>{date}</Text>
                            {remarks.slice(0, 1).map((remark, remarkIndex) => (
                                <View key={remarkIndex} style={styles.remarkItem}>
                                    <Text style={styles.remarkName}>{remark?.empName}</Text>
                                    <Text style={styles.remarkText}>
                                        {remark.remarks} -{' '}
                                        <Text style={styles.remarkTime}>
                                            {remark?.timestamp ? new Date(remark.timestamp).toLocaleTimeString() : ''}
                                        </Text>
                                    </Text>
                                </View>
                            ))}
                        </View>
                    ))
                )}
                <Text style={styles.viewAllText} onPress={handleViewRemarksAll}>View All</Text>
            </View>
        </ScrollView>
    );
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        padding: 1,
    },
    section: {
        marginBottom: 24,
        backgroundColor: '#ffffff',
        borderRadius: 8,
        padding: 16,
        elevation: 2,
    },
    sectionTitle: {
        fontSize: 18,
        fontWeight: 'bold',
        marginBottom: 16,
        color: '#6200ee',
    },
    detailRow: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        marginBottom: 8,
    },
    detailLabel: {
        fontSize: 14,
        color: '#757575',
    },
    detailValue: {
        fontSize: 14,
        color: '#212121',
    },
    button: {
        marginBottom: 16,
    },
    subTitle: {
        fontSize: 16,
        fontWeight: 'bold',
        marginTop: 16,
        marginBottom: 8,
        color: '#212121',
    },
    noDataText: {
        fontSize: 14,
        color: '#757575',
        textAlign: 'center',
    },
    remarkGroup: {
        marginBottom: 16,
    },
    remarkDate: {
        fontSize: 14,
        fontWeight: 'bold',
        backgroundColor: '#e3f2fd',
        padding: 8,
        borderRadius: 4,
        marginBottom: 8,
    },
    remarkItem: {
        marginBottom: 8,
    },
    remarkName: {
        fontSize: 14,
        fontWeight: 'bold',
        color: '#212121',
    },
    remarkText: {
        fontSize: 14,
        color: '#757575',
    },
    remarkTime: {
        fontSize: 12,
        color: '#9e9e9e',
    },
    divider: {
        height: 1,
        backgroundColor: '#e0e0e0',
        marginVertical: 8,
    },
    viewAllText: {
        fontSize: 16,
        color: '#007bff',
        fontWeight: 'bold',
        textDecorationLine: 'underline',
        padding: 5,
    },
    emptyText: {
        fontSize: 14,
        color: '#757575',
        textAlign: 'center',
    },
});

export default LeadInfoSection;

