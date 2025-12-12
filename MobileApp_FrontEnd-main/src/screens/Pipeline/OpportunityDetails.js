import React, { useContext, useEffect, useState } from 'react';
import { View, Text, ScrollView, StyleSheet, TouchableOpacity, ActivityIndicator } from 'react-native';
import { Divider } from 'react-native-paper';
import { useRoute } from '@react-navigation/native';
import { format, isToday, isYesterday, parseISO } from 'date-fns';
import useOpportunityDetails from '../../hooks/useOpportunityDetails';
import axios from 'axios';
import { AuthContext } from '../../context/AuthContext';
import { API_GET_DISCUSSION_END_DATA } from '../../utils/config';
import LocationSection from './LocationSection';
import LeadInfoSection from './LeadInfoSection';

const formatDate = (dateString) => {
    if (!dateString) return null;
    const date = parseISO(dateString);
    if (isToday(date)) {
        return 'Today';
    } else if (isYesterday(date)) {
        return 'Yesterday';
    } else {
        return format(date, 'yyyy-MM-dd');
    }
};

const groupRemarksByDate = (remarks) => {
    const grouped = remarks.reduce((acc, remark) => {
        const date = formatDate(remark.TimeStamp);
        if (!date) return acc;
        if (!acc[date]) {
            acc[date] = [];
        }
        acc[date].push({
            empName: remark.Updated_Emp_Name || 'Unknown',
            remarks: remark.Remarks || 'No remarks available',
            timestamp: remark.TimeStamp || null,
        });
        return acc;
    }, {});

    const sortedDates = Object.keys(grouped).sort((a, b) => {
        if (a === 'Today') return -1;
        if (b === 'Today') return 1;
        if (a === 'Yesterday') return -1;
        if (b === 'Yesterday') return 1;
        return new Date(b) - new Date(a);
    });

    return sortedDates.reduce((acc, date) => {
        acc[date] = grouped[date].sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp))
        return acc;
    }, {});
};

const OpportunityDetails = () => {
    const route = useRoute();
    const opportunity = route.params?.opportunity || {};
    const { opportunityDetails, loading, error, fetchOpportunityDetails } = useOpportunityDetails(opportunity?.Lead_OPP_Id);
    const { remarks = [], manual_remarks = [], lead_opportunity, Latest_Assign } = opportunityDetails || {};
    const { userInfo } = useContext(AuthContext);

    const [data, setData] = useState([]);
    const [drawerVisible, setDrawerVisible] = useState(false);
    const [selectedId, setSelectedId] = useState(null);
    const [menuData, setMenuData] = useState([]);
    const [loadingData, setLoadingData] = useState(false);

    useEffect(() => {
        if (opportunity.Lead_OPP_Id) {
            fetchOpportunityDetails(opportunity.Lead_OPP_Id);
        }
    }, [opportunity.Lead_OPP_Id]);

    const groupedRemarks = groupRemarksByDate(remarks);
    const manualRemarks = groupRemarksByDate(manual_remarks);

    const handleViewAmounts = (id) => {
        setSelectedId(id);
        setDrawerVisible(true);
    };

    const formatRemarkText = (text) => {
        if (!text) return text;

        const pattern = /V\d{4}(?:-\d{2}-\d{6}-\d{4})?/g;
        const matches = text.match(pattern);

        if (!matches) return text;

        const highestId = matches.sort().reverse()[0];

        return text.split(highestId).reduce((acc, part, index) => {
            if (index === 0) return [part];
            return [
                ...acc,
                <Text
                    key={index}
                    style={styles.linkText}
                    onPress={() => handleViewAmounts(highestId)}
                >
                    {highestId}
                </Text>,
                part,
            ];
        }, []);
    };

    const getData = async () => {
        try {
            setLoadingData(true);
            const response = await axios.get(`${API_GET_DISCUSSION_END_DATA}?Lead_Id=${opportunity?.Lead_OPP_Id}&Emp_No=${userInfo?.emp_id}`);
            const fetchedData = response?.data?.Discussion_End_Not_Lead || [];
            setData(fetchedData);
            setMenuData(response?.data);
        } catch (err) {
            console.error('Error fetching data:', err);
        } finally {
            setLoadingData(false);
        }
    };

    useEffect(() => {
        if (userInfo && opportunity?.Lead_OPP_Id) {
            getData();
        }
    }, [userInfo, lead_opportunity?.Lead_OPP_Id, opportunity?.Lead_OPP_Id]);

    if (loading) {
        return (
            <View style={styles.loadingContainer}>
                <ActivityIndicator size="large" color="#6366f1" />
                <Text style={styles.loadingText}>Loading opportunity details...</Text>
            </View>
        );
    }

    if (error) {
        return (
            <View style={styles.errorContainer}>
                <Text style={styles.errorIcon}>⚠️</Text>
                <Text style={styles.errorText}>Failed to load opportunity details</Text>
                <TouchableOpacity 
                    style={styles.retryButton}
                    onPress={() => fetchOpportunityDetails(opportunity?.Lead_OPP_Id)}
                >
                    <Text style={styles.retryButtonText}>Retry</Text>
                </TouchableOpacity>
            </View>
        );
    }

    return (
        <ScrollView 
            style={styles.container}
            showsVerticalScrollIndicator={false}
        >
            {/* Header Card */}
            <View style={styles.headerCard}>
                <View style={styles.headerTop}>
                    <View style={styles.leadIdBadge}>
                        <Text style={styles.leadIdText}>
                            {opportunity?.Lead_OPP_Id || 'N/A'}
                        </Text>
                    </View>
                    {lead_opportunity?.Status && (
                        <View style={[
                            styles.statusBadge,
                            { backgroundColor: getStatusColor(lead_opportunity.Status) }
                        ]}>
                            <View style={styles.statusDot} />
                            <Text style={styles.statusText}>
                                {lead_opportunity.Status}
                            </Text>
                        </View>
                    )}
                </View>

                <Text style={styles.title} numberOfLines={2}>
                    {lead_opportunity?.Lead_Name || 'Lead Details'}
                </Text>

                {lead_opportunity?.Lead_Phone && (
                    <TouchableOpacity 
                        style={styles.phoneContainer}
                        activeOpacity={0.7}
                    >
                        <View style={styles.phoneIconContainer}>
                            <Text style={styles.phoneIcon}>📞</Text>
                        </View>
                        <Text style={styles.phoneText}>
                            {lead_opportunity.Lead_Phone}
                        </Text>
                    </TouchableOpacity>
                )}

                {lead_opportunity?.Lead_Email && (
                    <View style={styles.emailContainer}>
                        <View style={styles.emailIconContainer}>
                            <Text style={styles.emailIcon}>✉️</Text>
                        </View>
                        <Text style={styles.emailText} numberOfLines={1}>
                            {lead_opportunity.Lead_Email}
                        </Text>
                    </View>
                )}
            </View>

            {/* Location Section Card */}
            <View style={styles.sectionCard}>
                <View style={styles.sectionHeader}>
                    <Text style={styles.sectionIcon}>📍</Text>
                    <Text style={styles.sectionTitle}>Location & Actions</Text>
                </View>
                <LocationSection
                    lead_opportunity={lead_opportunity}
                    userInfo={userInfo}
                    getData={getData}
                    data={data}
                    menuData={menuData}
                />
            </View>

            {/* Lead Info Section Card */}
            <View style={styles.sectionCard}>
                <View style={styles.sectionHeader}>
                    <Text style={styles.sectionIcon}>📋</Text>
                    <Text style={styles.sectionTitle}>Lead Information</Text>
                </View>
                <LeadInfoSection
                    lead_opportunity={lead_opportunity}
                    Latest_Assign={Latest_Assign}
                    opportunityDetails={opportunityDetails}
                    groupedRemarks={groupedRemarks}
                    manualRemarks={manualRemarks}
                    formatRemarkText={formatRemarkText}
                />
            </View>

            {/* Bottom Spacing */}
            <View style={styles.bottomSpacer} />
        </ScrollView>
    );
};

const getStatusColor = (status) => {
    const statusColors = {
        'inprogress': '#fbbf24',
        'completed': '#10b981',
        'pending': '#f59e0b',
        'won': '#059669',
        'lost': '#ef4444',
        'cancelled': '#6b7280',
    };
    return statusColors[status?.toLowerCase()] || '#9ca3af';
};

const styles = StyleSheet.create({
    container: {
        flex: 1,
        backgroundColor: '#f8fafc',
    },
    loadingContainer: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        backgroundColor: '#f8fafc',
    },
    loadingText: {
        marginTop: 16,
        fontSize: 16,
        color: '#6b7280',
        fontWeight: '500',
    },
    errorContainer: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        backgroundColor: '#f8fafc',
        padding: 20,
    },
    errorIcon: {
        fontSize: 48,
        marginBottom: 16,
    },
    errorText: {
        fontSize: 16,
        color: '#ef4444',
        fontWeight: '600',
        marginBottom: 20,
        textAlign: 'center',
    },
    retryButton: {
        backgroundColor: '#6366f1',
        paddingHorizontal: 24,
        paddingVertical: 12,
        borderRadius: 8,
    },
    retryButtonText: {
        color: '#ffffff',
        fontSize: 16,
        fontWeight: '600',
    },
    headerCard: {
        margin: 16,
        marginTop: 8,
        padding: 20,
        backgroundColor: '#ffffff',
        borderRadius: 16,
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.08,
        shadowRadius: 8,
        elevation: 4,
    },
    headerTop: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        alignItems: 'center',
        marginBottom: 12,
    },
    leadIdBadge: {
        backgroundColor: '#e0e7ff',
        paddingHorizontal: 12,
        paddingVertical: 6,
        borderRadius: 20,
    },
    leadIdText: {
        fontSize: 12,
        fontWeight: '600',
        color: '#6366f1',
        letterSpacing: 0.5,
    },
    statusBadge: {
        flexDirection: 'row',
        alignItems: 'center',
        paddingHorizontal: 12,
        paddingVertical: 6,
        borderRadius: 20,
    },
    statusDot: {
        width: 6,
        height: 6,
        borderRadius: 3,
        backgroundColor: '#ffffff',
        marginRight: 6,
    },
    statusText: {
        fontSize: 11,
        fontWeight: '600',
        color: '#ffffff',
        textTransform: 'capitalize',
    },
    title: {
        fontSize: 24,
        fontWeight: 'bold',
        color: '#111827',
        marginBottom: 12,
        lineHeight: 32,
    },
    phoneContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        marginTop: 8,
        backgroundColor: '#f3f4f6',
        padding: 12,
        borderRadius: 12,
    },
    phoneIconContainer: {
        width: 36,
        height: 36,
        borderRadius: 18,
        backgroundColor: '#dbeafe',
        justifyContent: 'center',
        alignItems: 'center',
        marginRight: 12,
    },
    phoneIcon: {
        fontSize: 18,
    },
    phoneText: {
        fontSize: 16,
        color: '#1f2937',
        fontWeight: '600',
    },
    emailContainer: {
        flexDirection: 'row',
        alignItems: 'center',
        marginTop: 8,
        backgroundColor: '#f3f4f6',
        padding: 12,
        borderRadius: 12,
    },
    emailIconContainer: {
        width: 36,
        height: 36,
        borderRadius: 18,
        backgroundColor: '#fef3c7',
        justifyContent: 'center',
        alignItems: 'center',
        marginRight: 12,
    },
    emailIcon: {
        fontSize: 18,
    },
    emailText: {
        flex: 1,
        fontSize: 14,
        color: '#4b5563',
        fontWeight: '500',
    },
    sectionCard: {
        marginHorizontal: 16,
        marginBottom: 16,
        padding: 16,
        backgroundColor: '#ffffff',
        borderRadius: 16,
        shadowColor: '#000',
        shadowOffset: { width: 0, height: 2 },
        shadowOpacity: 0.08,
        shadowRadius: 8,
        elevation: 4,
    },
    sectionHeader: {
        flexDirection: 'row',
        alignItems: 'center',
        marginBottom: 16,
        paddingBottom: 12,
        borderBottomWidth: 1,
        borderBottomColor: '#f3f4f6',
    },
    sectionIcon: {
        fontSize: 20,
        marginRight: 8,
    },
    sectionTitle: {
        fontSize: 16,
        fontWeight: '700',
        color: '#111827',
    },
    linkText: {
        color: '#6366f1',
        textDecorationLine: 'underline',
        fontWeight: '600',
    },
    bottomSpacer: {
        height: 20,
    },
});

export default OpportunityDetails;