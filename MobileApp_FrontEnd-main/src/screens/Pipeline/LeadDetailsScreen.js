import React from 'react';
import { View, Text, ScrollView, StyleSheet, TouchableOpacity, ActivityIndicator } from 'react-native';
import { Card, Button } from 'react-native-paper';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons';
import { useRoute, useNavigation, useFocusEffect } from '@react-navigation/native';
import { format, parseISO } from 'date-fns';
import useLeadBanks from '../../hooks/useLeadBanks';

const LeadDetailsScreen = () => {
  const route = useRoute();
  const navigation = useNavigation();
  const leadData = route.params?.leadData || {};
  
  // Get Lead ID from multiple possible field names
  const leadId = leadData.Lead_Id || leadData.Lead_OPP_Id || leadData.id?.toString() || '';
  
  // Fetch banks for this lead
  const { banks, loading: banksLoading, refetch: refetchBanks } = useLeadBanks(leadId);
  
  // Refetch banks when screen comes into focus (e.g., after adding a bank)
  useFocusEffect(
    React.useCallback(() => {
      if (leadId) {
        refetchBanks();
      }
      // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [leadId])
  );

  const formatDate = (dateString) => {
    if (!dateString) return 'N/A';
    try {
      const date = parseISO(dateString);
      return format(date, 'dd MMM yyyy');
    } catch {
      return dateString;
    }
  };

  const formatDateTime = (dateTimeString) => {
    if (!dateTimeString) return 'N/A';
    try {
      const date = parseISO(dateTimeString);
      const dateStr = format(date, 'dd MMM yyyy');
      const timeStr = format(date, 'HH:mm');
      return `${dateStr}, ${timeStr}`;
    } catch {
      // If parseISO fails, try regular Date parsing
      try {
        const date = new Date(dateTimeString);
        if (isNaN(date.getTime())) return dateTimeString;
        const dateStr = date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
        const timeStr = date.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
        return `${dateStr}, ${timeStr}`;
      } catch {
        return dateTimeString;
      }
    }
  };

  const formatAmount = (amount) => {
    if (!amount) return '0';
    return parseFloat(amount).toLocaleString('en-IN');
  };

  return (
    <ScrollView style={styles.container} contentContainerStyle={styles.contentContainer}>
      {/* Lead Info Card */}
      <Card style={styles.leadInfoCard}>
        <Card.Content>
          <View style={styles.cardHeader}>
            <View style={styles.leadHeaderContent}>
              <Text style={styles.leadTitle}>
                Lead: {leadData.Lead_Name || 'N/A'} ({leadData.Lead_Id || 'N/A'})
              </Text>
              <View style={styles.contactRow}>
                <Icon name="phone" size={18} color="#339af0" />
                <Text style={styles.contactText}>{leadData.Lead_contact || 'N/A'}</Text>
              </View>
            </View>
            <TouchableOpacity
              style={styles.editButton}
              onPress={() => navigation.navigate('EditLeadStatus', { leadData })}
            >
              <Icon name="pencil" size={24} color="#339af0" />
            </TouchableOpacity>
          </View>

          <View style={styles.divider} />

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Loan Type:</Text>
            <Text style={styles.infoValue}>{leadData.loan_type || 'N/A'}</Text>
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Expected Amount:</Text>
            <Text style={styles.infoValue}>₹{formatAmount(leadData.Expecting_Amount)}</Text>
          </View>

          <View style={styles.infoRow}>
            <Text style={styles.infoLabel}>Created On:</Text>
            <Text style={styles.infoValue}>{formatDate(leadData.created_at)}</Text>
          </View>

          {leadData.Date && (
            <View style={styles.infoRow}>
              <Text style={styles.infoLabel}>Status Updated:</Text>
              <Text style={styles.infoValue}>{formatDateTime(leadData.Date)}</Text>
            </View>
          )}

          {leadData.Lead_Address && (
            <View style={styles.infoRow}>
              <Text style={styles.infoLabel}>Address:</Text>
              <Text style={styles.infoValue}>{leadData.Lead_Address}</Text>
            </View>
          )}

          {leadData.cibil && (
            <View style={styles.infoRow}>
              <Text style={styles.infoLabel}>CIBIL:</Text>
              <Text style={styles.infoValue}>{leadData.cibil}</Text>
            </View>
          )}

          {leadData.Source_of_Lead && (
            <View style={styles.infoRow}>
              <Text style={styles.infoLabel}>Source:</Text>
              <Text style={styles.infoValue}>{leadData.Source_of_Lead}</Text>
            </View>
          )}
        </Card.Content>
      </Card>

      {/* Banks Card */}
      <Card style={styles.banksCard}>
        <Card.Content>
          <View style={styles.banksHeader}>
            <View style={styles.banksHeaderLeft}>
              <Icon name="bank" size={24} color="#339af0" />
              <Text style={styles.banksTitle}>Assigned Banks</Text>
            </View>
            <Text style={styles.banksCount}>({banks.length})</Text>
          </View>

          {banksLoading ? (
            <View style={styles.loadingContainer}>
              <ActivityIndicator size="small" color="#339af0" />
              <Text style={styles.loadingText}>Loading banks...</Text>
            </View>
          ) : banks.length === 0 ? (
            <View style={styles.emptyBanksContainer}>
              <Icon name="bank-outline" size={48} color="#D1D5DB" />
              <Text style={styles.emptyBanksText}>No banks assigned yet</Text>
            </View>
          ) : (
            <View style={styles.banksList}>
              {banks.map((bank, index) => (
                <View key={bank.id || bank.unquid_Id || index} style={[styles.bankItem, index < banks.length - 1 && styles.bankItemBorder]}>
                  <View style={styles.bankItemHeader}>
                    <View style={styles.bankItemLeft}>
                      <Icon name="bank" size={20} color="#339af0" />
                      <Text style={styles.bankName}>{bank.Bank_Name || 'N/A'}</Text>
                    </View>
                    <View style={styles.bankActions}>
                      {bank.unquid_Id && (
                        <Text style={styles.bankId}>{bank.unquid_Id}</Text>
                      )}
                      <TouchableOpacity
                        style={styles.bankEditButton}
                        onPress={() =>
                          navigation.navigate('AddBank', { leadData, bankData: bank, isEdit: true })
                        }
                      >
                        <Icon name="pencil" size={18} color="#339af0" />
                      </TouchableOpacity>
                    </View>
                  </View>
                  
                  <View style={styles.bankDetails}>
                    {bank.Contact && (
                      <View style={styles.bankDetailRow}>
                        <Icon name="phone" size={16} color="#868e96" />
                        <Text style={styles.bankDetailText}>{bank.Contact}</Text>
                      </View>
                    )}
                    {bank.Lead_Eligibilty && (
                      <View style={styles.bankDetailRow}>
                        <Icon name="check-circle" size={16} color={bank.Lead_Eligibilty.toLowerCase() === 'yes' ? '#51cf66' : '#ff6b6b'} />
                        <Text style={[styles.bankDetailText, styles.eligibilityText]}>
                          Eligibility: {bank.Lead_Eligibilty}
                        </Text>
                      </View>
                    )}
                    {bank.given_date && (
                      <View style={styles.bankDetailRow}>
                        <Icon name="calendar" size={16} color="#868e96" />
                        <Text style={styles.bankDetailText}>
                          Date: {formatDate(bank.given_date)}
                        </Text>
                      </View>
                    )}
                    {bank.created_at && (
                      <View style={styles.bankDetailRow}>
                        <Icon name="clock-outline" size={16} color="#868e96" />
                        <Text style={styles.bankDetailText}>
                          Added: {formatDate(bank.created_at)}
                        </Text>
                      </View>
                    )}
                  </View>
                </View>
              ))}
            </View>
          )}
        </Card.Content>
      </Card>

      {/* Add Bank Button */}
      <Button
        mode="contained"
        onPress={() => navigation.navigate('AddBank', { leadData })}
        style={styles.addBankButton}
        contentStyle={styles.buttonContent}
        icon={() => <Icon name="bank-plus" size={20} color="#fff" />}
      >
        + Add Bank
      </Button>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  contentContainer: {
    padding: 16,
    paddingBottom: 32,
  },
  leadInfoCard: {
    marginBottom: 16,
    elevation: 3,
    borderRadius: 12,
    backgroundColor: '#fff',
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 12,
  },
  leadHeaderContent: {
    flex: 1,
    marginRight: 12,
  },
  leadTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#212529',
    marginBottom: 8,
  },
  contactRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginTop: 4,
  },
  contactText: {
    fontSize: 16,
    color: '#495057',
    marginLeft: 8,
  },
  editButton: {
    padding: 8,
    borderRadius: 8,
    backgroundColor: '#e7f5ff',
  },
  divider: {
    height: 1,
    backgroundColor: '#e9ecef',
    marginVertical: 12,
  },
  infoRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 12,
    paddingVertical: 4,
  },
  infoLabel: {
    fontSize: 14,
    color: '#868e96',
    fontWeight: '500',
    flex: 1,
  },
  infoValue: {
    fontSize: 14,
    color: '#212529',
    fontWeight: '600',
    flex: 1,
    textAlign: 'right',
  },
  banksCard: {
    marginBottom: 16,
    elevation: 3,
    borderRadius: 12,
    backgroundColor: '#fff',
  },
  banksHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  banksHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
  },
  banksTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#212529',
    marginLeft: 8,
  },
  banksCount: {
    fontSize: 14,
    color: '#868e96',
    fontWeight: '600',
  },
  loadingContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'center',
    paddingVertical: 24,
  },
  loadingText: {
    marginLeft: 8,
    fontSize: 14,
    color: '#868e96',
  },
  emptyBanksContainer: {
    alignItems: 'center',
    paddingVertical: 32,
  },
  emptyBanksText: {
    marginTop: 12,
    fontSize: 14,
    color: '#868e96',
  },
  banksList: {
    marginTop: 8,
  },
  bankItem: {
    paddingVertical: 12,
  },
  bankItemBorder: {
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef',
    marginBottom: 8,
    paddingBottom: 12,
  },
  bankItemHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  bankActions: {
    flexDirection: 'row',
    alignItems: 'center',
    marginLeft: 8,
  },
  bankItemLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  bankName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#212529',
    marginLeft: 8,
  },
  bankId: {
    fontSize: 12,
    color: '#868e96',
    backgroundColor: '#f1f3f5',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 4,
  },
  bankEditButton: {
    marginLeft: 8,
    padding: 6,
    borderRadius: 6,
    backgroundColor: '#e7f5ff',
  },
  bankDetails: {
    marginLeft: 28,
  },
  bankDetailRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 6,
  },
  bankDetailText: {
    fontSize: 14,
    color: '#495057',
    marginLeft: 8,
  },
  eligibilityText: {
    fontWeight: '500',
  },
  addBankButton: {
    marginTop: 8,
    borderRadius: 8,
    backgroundColor: '#339af0',
    elevation: 2,
  },
  buttonContent: {
    paddingVertical: 8,
  },
});

export default LeadDetailsScreen;

