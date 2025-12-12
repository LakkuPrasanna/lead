import React, { useCallback, useState } from 'react';
import {
  ActivityIndicator,
  Dimensions,
  FlatList,
  RefreshControl,
  ScrollView,
  StyleSheet,
  Switch,
  Text,
  TouchableOpacity,
  View,
} from 'react-native';
import { DataTable, Searchbar } from 'react-native-paper';
import { useFocusEffect, useNavigation } from '@react-navigation/native';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons';

import useOpportunities from '../../hooks/useOpportunities';

const { width } = Dimensions.get('window');

const Pipeline = () => {
  const navigation = useNavigation();
  const {
    opportunities,
    loading,
    error,
    fetchOpportunities,
    count,
    totalPages,
  } = useOpportunities();

  const [searchQuery, setSearchQuery] = useState('');
  const [isCardView, setIsCardView] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [page, setPage] = useState(1);
  const [pageSize] = useState(10);

  useFocusEffect(
    useCallback(() => {
      fetchData(1);
    }, []),
  );

  const fetchData = async (pageNum = 1) => {
    setRefreshing(true);
    await fetchOpportunities(searchQuery, pageNum, pageSize);
    setPage(pageNum);
    setRefreshing(false);
  };

  const handleSearch = query => {
    setSearchQuery(query);
    fetchData(1);
  };

  const getPriorityColor = priority => {
    switch (priority) {
      case 'Cold':
        return '#4dabf7';
      case 'Warm':
        return '#ffd43b';
      case 'Hot':
        return '#ff6b6b';
      default:
        return '#adb5bd';
    }
  };

  const getStatusColor = status => {
    if (!status) return '#adb5bd';
    
    const normalizedStatus = typeof status === 'string' ? status.trim() : '';
    
    const colors = {
      Lead: '#339af0',
      lead: '#339af0',
      Opportunity: '#ffd43b',
      opportunity: '#ffd43b',
      Prospect: '#ff922b',
      prospect: '#ff922b',
      'Won To Quote': '#51cf66',
      'won to quote': '#51cf66',
      Lost: '#ff6b6b',
      lost: '#ff6b6b',
      'In Progress': '#ff922b',
      'in progress': '#ff922b',
      'in_progress': '#ff922b',
    };
    return colors[normalizedStatus] || colors[normalizedStatus.charAt(0).toUpperCase() + normalizedStatus.slice(1).toLowerCase()] || '#adb5bd';
  };

  const getPriorityIcon = priority => {
    switch (priority) {
      case 'Cold':
        return 'snowflake';
      case 'Warm':
        return 'fire';
      case 'Hot':
        return 'fire-alert';
      default:
        return 'thermometer';
    }
  };

  const formatNextVisitDate = (dateTimeString) => {
    if (!dateTimeString) return '';
    try {
      let date = new Date(dateTimeString);
      if (isNaN(date.getTime())) return '';
      
      const hasTime = dateTimeString.includes('T') || dateTimeString.includes(' ') || /:\d{2}/.test(dateTimeString);
      
      if (!hasTime) {
        const dateParts = dateTimeString.split('T')[0].split('-');
        if (dateParts.length === 3) {
          date = new Date(parseInt(dateParts[0]), parseInt(dateParts[1]) - 1, parseInt(dateParts[2]));
        }
      }
      
      const today = new Date();
      const tomorrow = new Date(today);
      tomorrow.setDate(tomorrow.getDate() + 1);
      
      const dateYear = date.getFullYear();
      const dateMonth = date.getMonth();
      const dateDay = date.getDate();
      const dateStr = `${dateYear}-${String(dateMonth + 1).padStart(2, '0')}-${String(dateDay).padStart(2, '0')}`;
      
      const todayYear = today.getFullYear();
      const todayMonth = today.getMonth();
      const todayDay = today.getDate();
      const todayStr = `${todayYear}-${String(todayMonth + 1).padStart(2, '0')}-${String(todayDay).padStart(2, '0')}`;
      
      const tomorrowYear = tomorrow.getFullYear();
      const tomorrowMonth = tomorrow.getMonth();
      const tomorrowDay = tomorrow.getDate();
      const tomorrowStr = `${tomorrowYear}-${String(tomorrowMonth + 1).padStart(2, '0')}-${String(tomorrowDay).padStart(2, '0')}`;
      
      const day = date.getDate();
      const month = date.toLocaleString('default', { month: 'short' });
      const year = date.getFullYear();
      
      const hours = date.getHours();
      const minutes = date.getMinutes();
      const ampm = hours >= 12 ? 'PM' : 'AM';
      const displayHours = hours % 12 || 12;
      const timeStr = `${displayHours}:${String(minutes).padStart(2, '0')} ${ampm}`;
      
      let dateDisplay = '';
      if (dateStr === todayStr) {
        dateDisplay = `Today, ${day} ${month} ${year}`;
      } else if (dateStr === tomorrowStr) {
        dateDisplay = `Tomorrow, ${day} ${month} ${year}`;
      } else {
        dateDisplay = `${day} ${month} ${year}`;
      }
      
      return `${dateDisplay}, ${timeStr}`;
    } catch {
      return dateTimeString;
    }
  };

  const formatDateTime = (dateTimeString) => {
    if (!dateTimeString) return '';
    try {
      const date = new Date(dateTimeString);
      if (isNaN(date.getTime())) return '';
      
      const today = new Date();
      const dateStr = date.toISOString().split('T')[0];
      const todayStr = today.toISOString().split('T')[0];
      const isToday = dateStr === todayStr;
      
      const formattedDateStr = date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
      
      return isToday ? `Today (${formattedDateStr})` : formattedDateStr;
    } catch {
      return dateTimeString;
    }
  };

  const handlePriorityChange = opp => {
    navigation.navigate('PriorityStatusScreen', {
      leadId: opp?.Lead_OPP_Id,
      Priority_Status: opp?.Priority_Status,
    });
  };

  const handleStatusChange = opp => {
    navigation.navigate('StatusScreen', {
      leadId: opp?.Lead_OPP_Id,
      Status: opp?.Status,
    });
  };

  const renderTableItem = ({ item }) => (
    <DataTable.Row style={styles.row}>
      <DataTable.Cell style={[styles.cell, { width: 120 }]}>
        <TouchableOpacity
          onPress={() => {
            if (item.Lead_Id || item.id) {
              navigation.navigate('LeadDetails', { leadData: item });
            } else {
              navigation.navigate('OpportunityInfo', { opportunity: item });
            }
          }}
        >
          <Text style={{ color: '#228be6', fontWeight: '600' }}>
            {item.Lead_OPP_Id || item.Lead_Id || item.id}
          </Text>
        </TouchableOpacity>
      </DataTable.Cell>
      <DataTable.Cell style={[styles.cell, { width: 200 }]}>
        <Text style={styles.cellText} numberOfLines={1} ellipsizeMode="tail">
          {item.Customer_Name}
        </Text>
      </DataTable.Cell>
      <DataTable.Cell style={[styles.cell, { width: 150 }]}>
        <View style={{ flexDirection: 'row', alignItems: 'center' }}>
          <Icon
            name="phone"
            size={16}
            color="#495057"
            style={{ marginRight: 8 }}
          />
          <Text style={styles.cellText}>
            {item.Contact_Phone || 'N/A'}
          </Text>
        </View>
      </DataTable.Cell>
      <DataTable.Cell style={[styles.cell, { width: 150 }]}>
        {item.Priority_Status ? (
          <TouchableOpacity
            onPress={() => handlePriorityChange(item)}
            style={[
              styles.priorityBadge,
              {
                backgroundColor: `${getPriorityColor(item.Priority_Status)}20`,
              },
            ]}
          >
            <Icon
              name={getPriorityIcon(item.Priority_Status)}
              size={16}
              color={getPriorityColor(item.Priority_Status)}
              style={{ marginRight: 4 }}
            />
            <Text
              style={{
                color: getPriorityColor(item.Priority_Status),
                fontWeight: '600',
              }}
            >
              {item.Priority_Status}
            </Text>
          </TouchableOpacity>
        ) : (
          <Text style={styles.cellText}>-</Text>
        )}
      </DataTable.Cell>
      <DataTable.Cell style={[styles.cell, { width: 150 }]}>
        {item.Status ? (
          <TouchableOpacity
            onPress={() => handleStatusChange(item)}
            style={[
              styles.statusBadge,
              { backgroundColor: `${getStatusColor(item.Status)}20` },
            ]}
          >
            <View
              style={{
                backgroundColor: getStatusColor(item.Status),
                height: 12,
                width: 12,
                borderRadius: 6,
                marginRight: 8,
              }}
            />
            <Text
              style={{ color: getStatusColor(item.Status), fontWeight: '600' }}
            >
              {item.Status}
            </Text>
          </TouchableOpacity>
        ) : (
          <Text style={styles.cellText}>-</Text>
        )}
      </DataTable.Cell>
    </DataTable.Row>
  );

  const renderCardItem = ({ item }) => {
    const statusColor = getStatusColor(item.Status);
    const statusBgColor = `${statusColor}20`;
    
    const handleCardPress = () => {
      if (item.Lead_Id || item.id) {
        navigation.navigate('LeadDetails', { leadData: item });
      } else {
        navigation.navigate('OpportunityInfo', { opportunity: item });
      }
    };
    
    return (
      <TouchableOpacity
        style={styles.card}
        onPress={handleCardPress}
        activeOpacity={0.7}
      >
        <View pointerEvents="box-none">
          {/* Header Section */}
          <View style={styles.cardHeader}>
            <View style={styles.leadIdBadge}>
              <Text style={styles.leadIdText}>{item.Lead_OPP_Id}</Text>
            </View>
            {item.Status && (
              <View style={[styles.priorityDot, { backgroundColor: statusColor }]} />
            )}
          </View>

          {/* Name Section */}
          <Text style={styles.cardTitle} numberOfLines={1} pointerEvents="none">
            {item.Customer_Name}
          </Text>

          {/* Phone Section */}
          <View style={styles.phoneRow}>
            <Text style={styles.phoneIcon} pointerEvents="none">📞</Text>
            <Text style={styles.phoneText} pointerEvents="none">
              {item.Contact_Phone || 'N/A'}
            </Text>
          </View>

          {/* Status Badge */}
          {item.Status && (
            <View style={styles.statusBadgeContainer}>
              <View style={[styles.statusBadge, { backgroundColor: statusBgColor }]}>
                <View style={[styles.statusDotSmall, { backgroundColor: statusColor }]} />
                <Text style={[styles.statusText, { color: statusColor }]} pointerEvents="none">
                  {item.Status}
                </Text>
              </View>
            </View>
          )}

          {/* Date Section */}
          <View style={styles.dateSection}>
            {item.Date && (
              <View style={styles.dateItem}>
                <View style={styles.dateIconBoxGreen}>
                  <Text style={styles.dateEmoji} pointerEvents="none">✓</Text>
                </View>
                <View style={styles.dateContent}>
                  <Text style={styles.dateLabel} pointerEvents="none">Created at</Text>
                  <Text style={styles.dateValue} numberOfLines={1} pointerEvents="none">
                    {formatDateTime(item.Date)}
                  </Text>
                </View>
              </View>
            )}
            
            {item.Next_Visit_Date && (() => {
              try {
                const nextVisitDate = new Date(item.Next_Visit_Date);
                const today = new Date();
                const nextVisitDateStr = nextVisitDate.toISOString().split('T')[0];
                const todayStr = today.toISOString().split('T')[0];
                const isToday = nextVisitDateStr === todayStr;
                
                if (isToday) return null;
              } catch {
                // If date parsing fails, show it anyway
              }
              
              return (
                <View style={styles.dateItem}>
                  <View style={styles.dateIconBoxBlue}>
                    <Text style={styles.dateEmoji} pointerEvents="none">📅</Text>
                  </View>
                  <View style={styles.dateContent}>
                    <Text style={styles.dateLabel} pointerEvents="none">Next visit date</Text>
                    <Text style={styles.dateValueBlue} numberOfLines={1} pointerEvents="none">
                      {formatNextVisitDate(item.Next_Visit_Date)}
                    </Text>
                  </View>
                </View>
              );
            })()}
          </View>
        </View>
      </TouchableOpacity>
    );
  };

  const renderFooter = () => {
    if (loading && page > 1) {
      return (
        <View style={styles.footer}>
          <ActivityIndicator size="small" color="#4dabf7" />
        </View>
      );
    }
    return null;
  };

  const handleLoadMore = () => {
    if (!loading && page < totalPages) {
      fetchData(page + 1);
    }
  };

  return (
    <View style={styles.container}>
      <View style={styles.headerContainer}>
        <Searchbar
          placeholder="Search opportunities..."
          onChangeText={handleSearch}
          value={searchQuery}
          style={styles.searchBar}
          inputStyle={styles.searchInput}
          iconColor="#495057"
          placeholderTextColor="#868e96"
        />

        <View style={styles.viewToggle}>
          <Text style={styles.toggleText}>Card View</Text>
          <Switch
            value={isCardView}
            onValueChange={() => setIsCardView(!isCardView)}
            thumbColor={isCardView ? '#4dabf7' : '#f8f9fa'}
            trackColor={{ false: '#adb5bd', true: '#4dabf755' }}
          />
        </View>
      </View>

      <View style={styles.buttonContainer}>
        <TouchableOpacity
          style={[styles.addButton, { backgroundColor: '#339af0' }]}
          onPress={() =>
            navigation.navigate('AddLeadOpportunity', { status: 'new' })
          }
        >
          <Icon name="plus" size={20} color="white" />
          <Text style={styles.addButtonText}>Add Lead</Text>
        </TouchableOpacity>

        <TouchableOpacity
          style={[styles.addButton, { backgroundColor: '#ff922b' }]}
          onPress={() =>
            navigation.navigate('AddLeadOpportunity', { status: 'Opportunity' })
          }
        >
          <Icon name="plus" size={20} color="white" />
          <Text style={styles.addButtonText}>Add Opportunity</Text>
        </TouchableOpacity>
      </View>

      {loading && page === 1 ? (
        <View style={styles.loadingContainer}>
          <ActivityIndicator size="large" color="#4dabf7" />
        </View>
      ) : error ? (
        <View style={styles.errorContainer}>
          <Text style={styles.errorText}>{error}</Text>
          <TouchableOpacity
            onPress={() => fetchData(1)}
            style={styles.retryButton}
          >
            <Text style={styles.retryButtonText}>Retry</Text>
          </TouchableOpacity>
        </View>
      ) : isCardView ? (
        <FlatList
          data={opportunities}
          renderItem={renderCardItem}
          keyExtractor={item => (item.Lead_OPP_Id || item.id || String(Math.random()))}
          contentContainerStyle={styles.cardList}
          refreshControl={
            <RefreshControl
              refreshing={refreshing}
              onRefresh={() => fetchData(1)}
              colors={['#4dabf7']}
              tintColor="#4dabf7"
            />
          }
          onEndReached={handleLoadMore}
          onEndReachedThreshold={0.5}
          ListFooterComponent={renderFooter}
          numColumns={width > 500 ? 2 : 1}
          key={width > 500 ? 'two-column' : 'one-column'}
          ListEmptyComponent={
            <View style={styles.emptyContainer}>
              <Text style={styles.emptyIcon}>📭</Text>
              <Text style={styles.emptyText}>No opportunities found</Text>
            </View>
          }
        />
      ) : (
        <ScrollView horizontal>
          <View>
            <DataTable>
              <DataTable.Header style={styles.tableHeader}>
                <DataTable.Title style={[styles.headerCell, { width: 120 }]}>
                  <Text style={styles.headerText}>Lead ID</Text>
                </DataTable.Title>
                <DataTable.Title style={[styles.headerCell, { width: 200 }]}>
                  <Text style={styles.headerText}>Customer</Text>
                </DataTable.Title>
                <DataTable.Title style={[styles.headerCell, { width: 150 }]}>
                  <Text style={styles.headerText}>Contact</Text>
                </DataTable.Title>
                <DataTable.Title style={[styles.headerCell, { width: 150 }]}>
                  <Text style={styles.headerText}>Priority</Text>
                </DataTable.Title>
                <DataTable.Title style={[styles.headerCell, { width: 150 }]}>
                  <Text style={styles.headerText}>Status</Text>
                </DataTable.Title>
              </DataTable.Header>
            </DataTable>
            <FlatList
              data={opportunities}
              renderItem={renderTableItem}
              keyExtractor={item => (item.Lead_OPP_Id || item.id || String(Math.random()))}
              refreshControl={
                <RefreshControl
                  refreshing={refreshing}
                  onRefresh={() => fetchData(1)}
                  colors={['#4dabf7']}
                  tintColor="#4dabf7"
                />
              }
              onEndReached={handleLoadMore}
              onEndReachedThreshold={0.5}
              ListFooterComponent={renderFooter}
              ListEmptyComponent={
                <View style={styles.emptyContainer}>
                  <Text style={styles.emptyText}>No opportunities found</Text>
                </View>
              }
            />
          </View>
        </ScrollView>
      )}

      <View style={styles.paginationInfo}>
        <Text style={styles.paginationText}>
          Showing {opportunities.length} of {count} opportunities (Page {page} of{' '}
          {totalPages})
        </Text>
      </View>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#f8fafc',
  },
  headerContainer: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 16,
    paddingHorizontal: 16,
    paddingTop: 16,
  },
  searchBar: {
    flex: 1,
    marginRight: 12,
    backgroundColor: 'white',
    elevation: 2,
    borderRadius: 12,
  },
  searchInput: {
    color: '#212529',
  },
  viewToggle: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'white',
    paddingVertical: 8,
    paddingHorizontal: 12,
    borderRadius: 12,
    elevation: 2,
  },
  toggleText: {
    marginRight: 8,
    color: '#495057',
    fontWeight: '500',
    fontSize: 14,
  },
  buttonContainer: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 16,
    paddingHorizontal: 16,
    gap: 12,
  },
  addButton: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 12,
    paddingHorizontal: 16,
    borderRadius: 12,
    elevation: 2,
    flex: 1,
    justifyContent: 'center',
  },
  addButtonText: {
    fontSize: 15,
    fontWeight: '600',
    color: 'white',
    marginLeft: 8,
  },
  tableHeader: {
    backgroundColor: '#343a40',
    borderTopLeftRadius: 8,
    borderTopRightRadius: 8,
  },
  headerCell: {
    justifyContent: 'center',
    padding: 12,
  },
  headerText: {
    color: 'white',
    fontWeight: '600',
  },
  row: {
    backgroundColor: 'white',
    borderBottomWidth: 1,
    borderBottomColor: '#e9ecef',
  },
  cell: {
    justifyContent: 'center',
    padding: 12,
  },
  cellText: {
    color: '#495057',
    fontSize: 14,
  },
  priorityBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 4,
    paddingHorizontal: 8,
    borderRadius: 12,
  },
  cardList: {
    paddingHorizontal: 16,
    paddingBottom: 16,
  },
  card: {
    marginBottom: 12,
    borderRadius: 16,
    backgroundColor: '#ffffff',
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.08,
    shadowRadius: 8,
    elevation: 3,
  },
  cardHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 8,
  },
  leadIdBadge: {
    backgroundColor: '#e0e7ff',
    paddingHorizontal: 12,
    paddingVertical: 6,
    borderRadius: 20,
  },
  leadIdText: {
    fontSize: 13,
    fontWeight: '600',
    color: '#4f46e5',
    letterSpacing: 0.3,
  },
  priorityDot: {
    width: 10,
    height: 10,
    borderRadius: 5,
  },
  cardTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#0f172a',
    marginBottom: 8,
  },
  phoneRow: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 12,
  },
  phoneIcon: {
    fontSize: 14,
    marginRight: 6,
  },
  phoneText: {
    color: '#475569',
    fontSize: 15,
    fontWeight: '500',
  },
  statusBadgeContainer: {
    marginBottom: 12,
  },
  statusBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    alignSelf: 'flex-start',
    paddingVertical: 6,
    paddingHorizontal: 10,
    borderRadius: 16,
  },
  statusDotSmall: {
    width: 6,
    height: 6,
    borderRadius: 3,
    marginRight: 6,
  },
  statusText: {
    fontSize: 12,
    fontWeight: '600',
    textTransform: 'capitalize',
  },
  dateSection: {
    gap: 8,
  },
  dateItem: {
    flexDirection: 'row',
    alignItems: 'flex-start',
  },
  dateIconBoxGreen: {
    width: 32,
    height: 32,
    borderRadius: 8,
    backgroundColor: '#dcfce7',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 10,
  },
  dateIconBoxBlue: {
    width: 32,
    height: 32,
    borderRadius: 8,
    backgroundColor: '#dbeafe',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 10,
  },
  dateEmoji: {
    fontSize: 14,
  },
  dateContent: {
    flex: 1,
    justifyContent: 'center',
  },
  dateLabel: {
    fontSize: 11,
    fontWeight: '500',
    color: '#64748b',
    marginBottom: 2,
  },
  dateValue: {
    fontSize: 13,
    fontWeight: '600',
    color: '#059669',
  },
  dateValueBlue: {
    fontSize: 13,
    fontWeight: '600',
    color: '#2563eb',
  },
  footer: {
    paddingVertical: 12,
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  errorContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    padding: 16,
  },
  errorText: {
    color: '#e03131',
    marginBottom: 12,
    textAlign: 'center',
    fontSize: 16,
  },
  retryButton: {
    paddingHorizontal: 20,
    paddingVertical: 10,
    borderRadius: 8,
    backgroundColor: '#4dabf7',
  },
  retryButtonText: {
    color: '#fff',
    fontWeight: '600',
    fontSize: 15,
  },
  emptyContainer: {
    padding: 60,
    alignItems: 'center',
  },
  emptyIcon: {
    fontSize: 48,
    marginBottom: 12,
  },
  emptyText: {
    color: '#868e96',
    fontSize: 16,
  },
  paginationInfo: {
    paddingVertical: 12,
    alignItems: 'center',
    backgroundColor: '#f8fafc',
  },
  paginationText: {
    color: '#94a3b8',
    fontSize: 13,
  },
});

export default Pipeline;