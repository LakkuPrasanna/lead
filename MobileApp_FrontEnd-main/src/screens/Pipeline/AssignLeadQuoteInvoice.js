import React, { useContext, useEffect, useState } from 'react';
import { View, ScrollView, Text, StyleSheet, Alert, TouchableOpacity, SafeAreaView } from 'react-native';
import { Checkbox, Searchbar, ActivityIndicator, Divider, Chip } from 'react-native-paper';
import axios from 'axios';
import {
    API_GET_LEAD_DATA,
    API_SEARCH_ALL_IN_LEADS_ASSIGN,
    API_UPDATE_LEAD_OPPORTUNITY
} from '../../utils/config';
import { useNavigation, useRoute } from '@react-navigation/native';
import { AuthContext } from '../../context/AuthContext';
import Icon from 'react-native-vector-icons/MaterialIcons';

const AssignLeadQuoteInvoiceScreen = () => {
    const navigation = useNavigation();
    const route = useRoute();
    const { Lead_OPP_Id, type } = route.params || {};
    const { userInfo } = useContext(AuthContext);
    const [quoteData, setQuoteData] = useState([]);
    const [lsoData, setLsoData] = useState([]);
    const [invoiceData, setInvoiceData] = useState([]);
    const [assignedVisitInfo, setAssignedVisitInfo] = useState(null);
    const [selectedQuote, setSelectedQuote] = useState([]);
    const [selectedLso, setSelectedLso] = useState([]);
    const [selectedInvoice, setSelectedInvoice] = useState([]);
    const [loading, setLoading] = useState(false);
    const [searchText, setSearchText] = useState('');
    const [activeTab, setActiveTab] = useState('Quotes');
    const [originalQuoteData, setOriginalQuoteData] = useState([]);
    const [originalLsoData, setOriginalLsoData] = useState([]);
    const [originalInvoiceData, setOriginalInvoiceData] = useState([]);

    useEffect(() => {
        if (Array.isArray(assignedVisitInfo?.Lead_Quotation)) {
            setSelectedQuote(assignedVisitInfo.Lead_Quotation);
        } else {
            setSelectedQuote([]);
        }
    }, [assignedVisitInfo]);

    useEffect(() => {
        if (Array.isArray(assignedVisitInfo?.Lead_Lso)) {
            setSelectedLso(assignedVisitInfo.Lead_Lso);
        } else {
            setSelectedLso([]);
        }
    }, [assignedVisitInfo]);

    useEffect(() => {
        if (Array.isArray(assignedVisitInfo?.Lead_Invoice)) {
            setSelectedInvoice(assignedVisitInfo.Lead_Invoice);
        } else {
            setSelectedInvoice([]);
        }
    }, [assignedVisitInfo]);

    const assignedVisitData = async () => {
        try {
            const response = await axios.get(`${API_GET_LEAD_DATA}?Lead_ID=${Lead_OPP_Id}&Emp_No=${userInfo?.emp_id}`);
            setAssignedVisitInfo(response?.data?.Lead_Data);
        } catch (error) {
            console.error('Error fetching assigned visit data:', error);
        }
    };

    const getSearchQuoteData = async () => {
        setLoading(true);
        try {
            const response = await axios.get(`${API_SEARCH_ALL_IN_LEADS_ASSIGN}?Search=null&Company_Name=${assignedVisitInfo?.Customer_Name || ''}&Division=${userInfo?.division || ''}`);
            const quotes = response.data?.Quotations || [];
            setQuoteData(quotes);
            setOriginalQuoteData(quotes);
        } catch (err) {
            console.error('Error fetching quote data:', err);
        } finally {
            setLoading(false);
        }
    };

    const getSearchLsoData = async () => {
        try {
            if (selectedQuote.length === 0) {
                setLsoData([]);
                setOriginalLsoData([]);
                return;
            }
            const response = await axios.get(`${API_SEARCH_ALL_IN_LEADS_ASSIGN}?Search=null&Document_No=${selectedQuote.join(',')}`);
            const lsos = response.data?.LSOs || [];
            setLsoData(lsos);
            setOriginalLsoData(lsos);
        } catch (err) {
            console.log(err);
        }
    };

    const getSearchInvoiceData = async () => {
        try {
            if (selectedLso.length === 0) {
                setInvoiceData([]);
                setOriginalInvoiceData([]);
                return;
            }
            const response = await axios.get(`${API_SEARCH_ALL_IN_LEADS_ASSIGN}?Search=null&Lso_Number=${selectedLso.join(',')}`);
            const invoices = response.data?.Invoices || [];
            setInvoiceData(invoices);
            setOriginalInvoiceData(invoices);
        } catch (err) {
            console.log(err);
        }
    };

    useEffect(() => {
        getSearchLsoData();
    }, [selectedQuote]);

    useEffect(() => {
        getSearchInvoiceData();
    }, [selectedLso]);

    const getRequestBody = () => {
        const requestBody = {
            Updated_Emp_Name: userInfo?.name,
            Updated_Emp_No: userInfo?.emp_id,
            Lead_Quotation: selectedQuote,
            Lead_Lso: selectedLso,
            Lead_Invoice: selectedInvoice,
        };
        return requestBody;
    };

    const handleUpdateLeadOpportunity = async () => {
        const requestBody = getRequestBody();
        try {
            setLoading(true);
            const response = await axios.patch(
                `${API_UPDATE_LEAD_OPPORTUNITY}?Lead_Id=${Lead_OPP_Id}`,
                requestBody
            );
            if (response.status === 200) {
                Alert.alert('Success', 'Lead opportunity updated successfully', [
                    { text: 'OK', onPress: () => navigation.goBack() }
                ]);
            }
        } catch (error) {
            Alert.alert('Error', 'Failed to update lead opportunity');
            console.error('Error updating lead opportunity:', error);
        } finally {
            setLoading(false);
        }
    };

    useEffect(() => {
        if (userInfo && Lead_OPP_Id) {
            assignedVisitData();
        }
    }, [type, userInfo, Lead_OPP_Id]);

    useEffect(() => {
        if (assignedVisitInfo && userInfo) {
            getSearchQuoteData();
        }
    }, [assignedVisitInfo, userInfo]);

    const handleQuoteChange = (value) => {
        setSelectedQuote(value);
    };

    const handleLsoChange = (value) => {
        setSelectedLso(value);
    };

    const handleInvoicesChange = (value) => {
        setSelectedInvoice(value);
    };

    const handleSearch = (value, dataType) => {
        setSearchText(value);
        switch (dataType) {
            case "Quotes":
                if (value === '') {
                    setQuoteData(originalQuoteData);
                } else {
                    setQuoteData(originalQuoteData.filter(item => 
                        item.Document_No?.includes(value) || item.Customer_Name?.includes(value)
                    ));
                }
                break;
            case "Lsos":
                if (value === '') {
                    setLsoData(originalLsoData);
                } else {
                    setLsoData(originalLsoData.filter(item => 
                        item.Lso_Number?.includes(value) || item.Customer_Name?.includes(value)
                    ));
                }
                break;
            case "Invoices":
                if (value === '') {
                    setInvoiceData(originalInvoiceData);
                } else {
                    setInvoiceData(originalInvoiceData.filter(item => 
                        item.Invoice_Number?.includes(value) || item.Customer_Name?.includes(value)
                    ));
                }
                break;
            default:
                break;
        }
    };

    const renderTabContent = () => {
        switch (activeTab) {
            case 'Quotes':
                return renderDropdown("Quotes", quoteData, handleQuoteChange, selectedQuote);
            case 'Lsos':
                return renderDropdown("Lsos", lsoData, handleLsoChange, selectedLso);
            case 'Invoices':
                return renderDropdown("Invoices", invoiceData, handleInvoicesChange, selectedInvoice);
            default:
                return null;
        }
    };

    const renderDropdown = (dataType, data, handleChange, selectedValues) => {
        let rowKey;
        switch (dataType) {
            case "Quotes":
                rowKey = "Document_No";
                break;
            case "Lsos":
                rowKey = "Lso_Number";
                break;
            case "Invoices":
                rowKey = "Invoice_Number";
                break;
            default:
                rowKey = "id";
        }

        return (
            <View style={styles.dropdownContainer}>
                <Searchbar
                    placeholder={`Search ${dataType}`}
                    onChangeText={(value) => handleSearch(value, dataType)}
                    value={searchText}
                    style={styles.searchBar}
                    inputStyle={styles.searchInput}
                />
                <ScrollView style={styles.scrollContainer}>
                    {loading && dataType === 'Quotes' ? (
                        <View style={styles.emptyState}>
                            <ActivityIndicator size="large" color="#6200ee" />
                        </View>
                    ) : data.length === 0 ? (
                        <View style={styles.emptyState}>
                            <Icon name="search-off" size={40} color="#888" />
                            <Text style={styles.emptyText}>No {dataType} found</Text>
                        </View>
                    ) : (
                        data.map((item) => (
                            <TouchableOpacity
                                key={item[rowKey]}
                                onPress={() => {
                                    const newSelectedValues = selectedValues.includes(item[rowKey])
                                        ? selectedValues.filter((value) => value !== item[rowKey])
                                        : [...selectedValues, item[rowKey]];
                                    handleChange(newSelectedValues);
                                }}
                                style={styles.listItem}
                            >
                                <View style={styles.listItemContent}>
                                    <Checkbox
                                        status={selectedValues.includes(item[rowKey]) ? 'checked' : 'unchecked'}
                                        color="#6200ee"
                                    />
                                    <View style={styles.itemDetails}>
                                        <Text style={styles.itemTitle}>{item.Customer_Name || 'N/A'}</Text>
                                        <Text style={styles.itemSubtitle}>{item[rowKey] || 'N/A'}</Text>
                                        <Text style={styles.itemLocation}>{item.Customer_City || 'N/A'}</Text>
                                    </View>
                                </View>
                                <Divider style={styles.divider} />
                            </TouchableOpacity>
                        ))
                    )}
                </ScrollView>
            </View>
        );
    };

    const renderSelectedChips = () => {
        return (
            <View style={styles.chipContainer}>
                {selectedQuote.length > 0 && (
                    <Chip
                        icon="file-document"
                        onPress={() => setActiveTab('Quotes')}
                        style={styles.chip}
                    >
                        {selectedQuote.length} Quote{selectedQuote.length !== 1 ? 's' : ''}
                    </Chip>
                )}
                {selectedLso.length > 0 && (
                    <Chip
                        icon="file-document-outline"
                        onPress={() => setActiveTab('Lsos')}
                        style={styles.chip}
                    >
                        {selectedLso.length} LSO{selectedLso.length !== 1 ? 's' : ''}
                    </Chip>
                )}
                {selectedInvoice.length > 0 && (
                    <Chip
                        icon="receipt"
                        onPress={() => setActiveTab('Invoices')}
                        style={styles.chip}
                    >
                        {selectedInvoice.length} Invoice{selectedInvoice.length !== 1 ? 's' : ''}
                    </Chip>
                )}
            </View>
        );
    };

    return (
        <SafeAreaView style={styles.safeArea}>
            <View style={styles.container}>
                {renderSelectedChips()}
                <View style={styles.tabContainer}>
                    <TouchableOpacity
                        style={[styles.tab, activeTab === 'Quotes' && styles.activeTab]}
                        onPress={() => setActiveTab('Quotes')}
                    >
                        <Text style={[styles.tabText, activeTab === 'Quotes' && styles.activeTabText]}>Quotes</Text>
                    </TouchableOpacity>
                    <TouchableOpacity
                        style={[styles.tab, activeTab === 'Lsos' && styles.activeTab]}
                        onPress={() => setActiveTab('Lsos')}
                    >
                        <Text style={[styles.tabText, activeTab === 'Lsos' && styles.activeTabText]}>LSOs</Text>
                    </TouchableOpacity>
                    <TouchableOpacity
                        style={[styles.tab, activeTab === 'Invoices' && styles.activeTab]}
                        onPress={() => setActiveTab('Invoices')}
                    >
                        <Text style={[styles.tabText, activeTab === 'Invoices' && styles.activeTabText]}>Invoices</Text>
                    </TouchableOpacity>
                </View>

                {renderTabContent()}

                <View style={styles.footer}>
                    <TouchableOpacity
                        style={[styles.button, styles.cancelButton]}
                        onPress={() => navigation.goBack()}
                    >
                        <Text style={[styles.buttonLabel, styles.cancelButtonLabel]}>Cancel</Text>
                    </TouchableOpacity>
                    <TouchableOpacity
                        style={[styles.button, styles.saveButton]}
                        onPress={handleUpdateLeadOpportunity}
                        disabled={loading}
                    >
                        {loading ? (
                            <ActivityIndicator color="#fff" />
                        ) : (
                            <Text style={[styles.buttonLabel, styles.saveButtonLabel]}>Save Changes</Text>
                        )}
                    </TouchableOpacity>
                </View>
            </View>
        </SafeAreaView>
    );
};

const styles = StyleSheet.create({
    safeArea: {
        flex: 1,
        backgroundColor: '#fff',
    },
    container: {
        flex: 1,
        backgroundColor: '#fff',
    },
    tabContainer: {
        flexDirection: 'row',
        borderBottomWidth: 1,
        borderBottomColor: '#e0e0e0',
    },
    tab: {
        flex: 1,
        paddingVertical: 16,
        alignItems: 'center',
    },
    activeTab: {
        borderBottomWidth: 2,
        borderBottomColor: '#6200ee',
    },
    tabText: {
        color: '#666',
        fontWeight: '500',
    },
    activeTabText: {
        color: '#6200ee',
        fontWeight: '600',
    },
    dropdownContainer: {
        flex: 1,
    },
    searchBar: {
        margin: 16,
        borderRadius: 8,
        elevation: 0,
        backgroundColor: '#f5f5f5',
    },
    searchInput: {
        fontSize: 14,
    },
    scrollContainer: {
        flex: 1,
        paddingHorizontal: 16,
    },
    listItem: {
        paddingVertical: 12,
    },
    listItemContent: {
        flexDirection: 'row',
        alignItems: 'center',
    },
    itemDetails: {
        marginLeft: 12,
        flex: 1,
    },
    itemTitle: {
        fontSize: 16,
        fontWeight: '500',
        color: '#333',
    },
    itemSubtitle: {
        fontSize: 14,
        color: '#666',
    },
    itemLocation: {
        fontSize: 12,
        color: '#888',
        marginTop: 2,
    },
    divider: {
        marginTop: 12,
        height: 1,
        backgroundColor: '#eee',
    },
    emptyState: {
        flex: 1,
        justifyContent: 'center',
        alignItems: 'center',
        padding: 40,
    },
    emptyText: {
        marginTop: 16,
        color: '#888',
        fontSize: 16,
    },
    footer: {
        flexDirection: 'row',
        justifyContent: 'space-between',
        padding: 16,
        borderTopWidth: 1,
        borderTopColor: '#e0e0e0',
        backgroundColor: '#fff',
    },
    button: {
        borderRadius: 8,
        paddingVertical: 12,
        paddingHorizontal: 24,
        alignItems: 'center',
        justifyContent: 'center',
        flex: 1,
        marginHorizontal: 8,
    },
    cancelButton: {
        backgroundColor: '#f5f5f5',
        borderWidth: 1,
        borderColor: '#e0e0e0',
    },
    saveButton: {
        backgroundColor: '#6200ee',
    },
    buttonLabel: {
        fontSize: 16,
        fontWeight: '500',
    },
    cancelButtonLabel: {
        color: '#333',
    },
    saveButtonLabel: {
        color: '#fff',
    },
    chipContainer: {
        flexDirection: 'row',
        flexWrap: 'wrap',
        padding: 16,
        paddingBottom: 8,
    },
    chip: {
        margin: 4,
        backgroundColor: '#e0e0e0',
    },
});

export default AssignLeadQuoteInvoiceScreen;
