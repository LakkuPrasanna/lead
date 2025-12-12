import React, { useMemo, useCallback, useRef, useState, useContext, useEffect } from 'react';
import { View, Text, StyleSheet, ScrollView, TouchableOpacity, ActivityIndicator, Animated, Modal } from 'react-native';
import { Card, Button } from 'react-native-paper';
import { useNavigation, useFocusEffect } from '@react-navigation/native';
import Icon from 'react-native-vector-icons/MaterialCommunityIcons';
import LinearGradient from 'react-native-linear-gradient';
import axios from 'axios';

import useOpportunities from '../../hooks/useOpportunities';
import useDashboard from '../../hooks/useDashboard';
import { AuthContext } from '../../context/AuthContext';
import { API_PIPELINE_GET } from '../../utils/config';

const BrokerHomeScreen = () => {
  const navigation = useNavigation();
  const { userInfo } = useContext(AuthContext);
  const { opportunities, fetchOpportunities } = useOpportunities();
  const { dashboardData, loading: dashboardLoading, error: dashboardError, refetch: refetchDashboard } = useDashboard();
  
  const isInitialMount = useRef(true);
  
  // Modal state
  const [modalVisible, setModalVisible] = useState(false);
  const [modalType, setModalType] = useState(null);
  const [modalData, setModalData] = useState([]);
  const [modalLoading, setModalLoading] = useState(false);

  useFocusEffect(
    useCallback(() => {
      if (isInitialMount.current) {
        isInitialMount.current = false;
        return;
      }
      refetchDashboard();
      fetchOpportunities();
    }, [refetchDashboard, fetchOpportunities])
  );

  const recentLeads = useMemo(() => opportunities.slice(0, 5), [opportunities]);

  const overviewMetrics = useMemo(() => {
    if (!dashboardData) {
      return [
        { 
          key: 'newLeads', 
          label: 'New Leads', 
          count: 0, 
          icon: 'account-plus', 
          gradient: ['#667eea', '#764ba2'],
          trend: null
        },
        { 
          key: 'followUps', 
          label: 'Follow-ups', 
          count: 0, 
          icon: 'phone-in-talk', 
          gradient: ['#f093fb', '#f5576c'],
          trend: null
        },
      ];
    }

    return [
      { 
        key: 'newLeads', 
        label: 'New Leads', 
        count: dashboardData.new_leads || 0, 
        icon: 'account-plus', 
        gradient: ['#667eea', '#764ba2'],
        trend: '+12%'
      },
      { 
        key: 'followUps', 
        label: 'Follow-ups', 
        count: dashboardData.follow_ups || 0, 
        icon: 'phone-in-talk', 
        gradient: ['#f093fb', '#f5576c'],
        trend: '+8%'
      },
    ];
  }, [dashboardData]);

  const [leadsDataMap, setLeadsDataMap] = useState(new Map());

  // Format date and time from datetime string
  const formatDateTime = (dateTimeString) => {
    if (!dateTimeString) return { date: 'N/A', time: 'N/A' };
    try {
      const date = new Date(dateTimeString);
      if (isNaN(date.getTime())) return { date: 'N/A', time: 'N/A' };
      
      const dateStr = date.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
      const timeStr = date.toLocaleTimeString('en-GB', { hour: '2-digit', minute: '2-digit' });
      return { date: dateStr, time: timeStr };
    } catch {
      return { date: 'N/A', time: 'N/A' };
    }
  };

  // Fetch leads data to get Date field for tasks
  useEffect(() => {
    const fetchLeadsForTasks = async () => {
      try {
        const url = `${API_PIPELINE_GET}?Search=null&page=1&page_size=200`;
        const response = await axios.get(url, {
          timeout: 30000,
          headers: { 'Content-Type': 'application/json' },
        });
        const rawResults = Array.isArray(response.data) ? response.data : response.data.results || [];
        const map = new Map();
        rawResults.forEach(lead => {
          const leadId = lead.Lead_Id || lead.Lead_OPP_Id || lead.id;
          if (leadId) {
            map.set(leadId.toString(), lead);
          }
        });
        setLeadsDataMap(map);
      } catch (err) {
        console.log('Could not fetch leads for tasks Date field:', err);
      }
    };

    if (dashboardData?.todays_tasks?.length > 0) {
      fetchLeadsForTasks();
    }
  }, [dashboardData?.todays_tasks]);

  const todaysTasks = useMemo(() => {
    if (!dashboardData || !dashboardData.todays_tasks) {
      return [];
    }
    return dashboardData.todays_tasks.map(task => {
      // Check if this is a bank visit
      const isBankVisit = task.title === 'Bank Visit' || task.icon === 'bank';
      
      // Get lead details from leadsDataMap
      let leadDetails = null;
      let dateTimeDisplay = task.time || 'N/A';
      let leadName = 'Unknown Lead';
      let leadId = 'N/A';
      
      if (isBankVisit) {
        // Handle bank visits - use bank_name instead of customer_name
        leadName = task.bank_name || 'Bank Visit';
        leadId = null; // Bank visits don't have lead_id
      } else {
        // Handle regular follow-up visits
        leadName = task.customer_name || 'Unknown Lead';
        leadId = task.lead_id || 'N/A';
        
        if (task.lead_id) {
          const lead = leadsDataMap.get(task.lead_id.toString());
          if (lead) {
            leadDetails = lead;
            leadName = lead.Customer_Name || lead.Lead_Name || leadName;
            leadId = lead.Lead_OPP_Id || lead.Lead_Id || leadId;
            
            // Get Date field for follow-up time
            if (lead.Date) {
              const dateTime = formatDateTime(lead.Date);
              if (dateTime.date !== 'N/A' && dateTime.time !== 'N/A') {
                dateTimeDisplay = `${dateTime.date} ${dateTime.time}`;
              } else if (dateTime.time !== 'N/A') {
                dateTimeDisplay = dateTime.time;
              }
            }
          }
        }
      }
      
      return {
        id: task.id,
        title: task.title,
        time: dateTimeDisplay,
        icon: task.icon,
        lead_id: leadId,
        customer_name: leadName,
        remarks: task.remarks,
        priority: task.priority || 'medium',
        leadDetails: leadDetails,
        isBankVisit: isBankVisit, // Flag to identify bank visits
      };
    });
  }, [dashboardData, leadsDataMap]);

  const getPriorityColor = (priority) => {
    switch(priority) {
      case 'high': return '#EF4444';
      case 'medium': return '#F59E0B';
      case 'low': return '#10B981';
      default: return '#6B7280';
    }
  };

  const getStatusColor = (status) => {
    switch(status?.toLowerCase()) {
      case 'new': return { bg: '#EEF2FF', dot: '#667eea', text: '#667eea' };
      case 'in progress': return { bg: '#FEF3C7', dot: '#F59E0B', text: '#D97706' };
      case 'qualified': return { bg: '#D1FAE5', dot: '#10B981', text: '#059669' };
      case 'closed': return { bg: '#F3F4F6', dot: '#6B7280', text: '#6B7280' };
      default: return { bg: '#EEF2FF', dot: '#667eea', text: '#667eea' };
    }
  };

  // Fetch new leads for today
  const fetchNewLeads = useCallback(async () => {
    setModalLoading(true);
    try {
      const today = new Date().toISOString().split('T')[0];
      const url = `${API_PIPELINE_GET}?Search=null&page=1&page_size=200`;
      
      const response = await axios.get(url, {
        timeout: 30000,
        headers: { 'Content-Type': 'application/json' },
      });

      const rawResults = Array.isArray(response.data) ? response.data : response.data.results || [];
      
      const todayLeads = rawResults.filter(lead => {
        if (lead.Status !== 'new') {
          return false;
        }
        
        const leadDate = lead.Lead_Date || lead.Date;
        if (!leadDate) return false;
        
        let leadDateStr = '';
        if (typeof leadDate === 'string') {
          leadDateStr = leadDate.split('T')[0].split(' ')[0];
          if (leadDateStr.includes(' ')) {
            leadDateStr = leadDateStr.split(' ')[0];
          }
        } else if (leadDate instanceof Date) {
          leadDateStr = leadDate.toISOString().split('T')[0];
        } else {
          return false;
        }
        
        return leadDateStr === today;
      });

      const formattedLeads = todayLeads.map(lead => ({
        id: lead.Lead_OPP_Id || lead.Lead_Id || lead.id,
        name: lead.Customer_Name || lead.Lead_Name || 'Unnamed',
        contact: lead.Contact_Phone || lead.Lead_contact || 'N/A',
        loan_type: lead.loan_type || 'N/A',
        amount: lead.Expecting_Amount || lead.Expecting_amount || 'N/A',
        status: lead.Status || 'Lead',
        date: lead.Lead_Date || lead.Date,
      }));

      setModalData(formattedLeads);
    } catch (error) {
      console.error('Error fetching new leads:', error);
      setModalData([]);
    } finally {
      setModalLoading(false);
    }
  }, [dashboardData]);

  // Fetch follow-ups for today
  const fetchFollowUps = useCallback(async () => {
    setModalLoading(true);
    try {
      const followUps = dashboardData?.todays_tasks || [];
      
      let leadsMap = new Map();
      try {
        const url = `${API_PIPELINE_GET}?Search=null&page=1&page_size=200`;
        const response = await axios.get(url, {
          timeout: 30000,
          headers: { 'Content-Type': 'application/json' },
        });
        const rawResults = Array.isArray(response.data) ? response.data : response.data.results || [];
        rawResults.forEach(lead => {
          const leadId = lead.Lead_Id || lead.Lead_OPP_Id || lead.id;
          if (leadId && lead.Date) {
            leadsMap.set(leadId.toString(), lead);
          }
        });
      } catch (err) {
        console.log('Could not fetch leads for Date field:', err);
      }
      
      const formattedFollowUps = followUps
        .filter(task => task.title === 'Follow-up Visit' || task.icon === 'calendar-clock')
        .map(task => {
          let dateTime = { date: 'N/A', time: task.time || 'N/A' };
          
          if (task.lead_id) {
            const lead = leadsMap.get(task.lead_id.toString());
            if (lead && lead.Date) {
              dateTime = formatDateTime(lead.Date);
            }
          }
          
          if (dateTime.date === 'N/A' && dateTime.time === 'N/A') {
            if (task.date) {
              dateTime = formatDateTime(task.date);
            } else if (task.next_visit_date) {
              const dateTimeStr = task.next_visit_date + ' ' + (task.time || '10:00 AM');
              dateTime = formatDateTime(dateTimeStr);
            } else if (task.time) {
              const today = new Date();
              const todayStr = today.toLocaleDateString('en-GB', { day: 'numeric', month: 'short', year: 'numeric' });
              dateTime = { date: todayStr, time: task.time };
            }
          }
          
          return {
            id: task.id,
            lead_id: task.lead_id,
            customer_name: task.customer_name || 'Unnamed',
            date: dateTime.date,
            time: dateTime.time,
            dateTime: dateTime.date !== 'N/A' && dateTime.time !== 'N/A' ? `${dateTime.date} ${dateTime.time}` : (task.time || 'N/A'),
            remarks: task.remarks || '',
            title: task.title || 'Follow-up Visit',
          };
        });

      setModalData(formattedFollowUps);
    } catch (error) {
      console.error('Error fetching follow-ups:', error);
      setModalData([]);
    } finally {
      setModalLoading(false);
    }
  }, [dashboardData]);

  // Handle card click
  const handleCardPress = useCallback((cardType) => {
    setModalType(cardType);
    setModalVisible(true);
    
    if (cardType === 'newLeads') {
      fetchNewLeads();
    } else if (cardType === 'followUps') {
      fetchFollowUps();
    }
  }, [fetchNewLeads, fetchFollowUps]);

  // Handle task click - navigate to lead details
  const handleTaskPress = useCallback((task) => {
    if (task.leadDetails) {
      navigation.navigate('OpportunityInfo', { opportunity: task.leadDetails });
    } else if (task.lead_id) {
      const lead = opportunities.find(
        opp => opp.Lead_OPP_Id?.toString() === task.lead_id?.toString() || 
               opp.Lead_Id?.toString() === task.lead_id?.toString()
      );
      if (lead) {
        navigation.navigate('OpportunityInfo', { opportunity: lead });
      }
    }
  }, [navigation, opportunities]);

  const OverviewCard = ({ item }) => {
    const statusColors = getStatusColor(item.key);
    
    return (
      <TouchableOpacity 
        style={styles.overviewCardWrapper} 
        activeOpacity={0.8}
        onPress={() => handleCardPress(item.key)}
      >
        <LinearGradient
          colors={item.gradient}
          start={{ x: 0, y: 0 }}
          end={{ x: 1, y: 1 }}
          style={styles.overviewCard}
        >
          <View style={styles.decorativeCircle} />
          
          <View style={styles.overviewHeader}>
            <View style={styles.overviewIconContainer}>
              <Icon name={item.icon} size={24} color="#fff" />
            </View>
            {item.trend && (
              <View style={styles.trendBadge}>
                <Icon name="trending-up" size={12} color="#fff" />
                <Text style={styles.trendText}>{item.trend}</Text>
              </View>
            )}
          </View>

          <View style={styles.overviewBody}>
            <Text style={styles.overviewCount}>{item.count}</Text>
            <Text style={styles.overviewLabel}>{item.label}</Text>
          </View>

          <View style={styles.accentLine} />
        </LinearGradient>
      </TouchableOpacity>
    );
  };

  const TaskItem = ({ item, isLast }) => (
    <TouchableOpacity 
      style={[styles.taskItem, isLast && styles.lastTaskItem]}
      activeOpacity={0.7}
      onPress={() => handleTaskPress(item)}
    >
      <View style={styles.taskLeft}>
        <View style={[styles.taskIconCircle, { borderColor: getPriorityColor(item.priority) }]}>
          <Icon name={item.icon} size={20} color="#667eea" />
        </View>
        <View style={styles.taskContent}>
          <View style={styles.taskHeader}>
            <View style={styles.taskTitleRow}>
              <Text style={styles.taskTitle} numberOfLines={1}>
                {item.customer_name}
              </Text>
              {!item.isBankVisit && item.lead_id && item.lead_id !== 'N/A' && (
                <Text style={styles.taskLeadId} numberOfLines={1}>
                  {item.lead_id}
                </Text>
              )}
              {item.priority && (
                <View style={[styles.priorityDot, { backgroundColor: getPriorityColor(item.priority) }]} />
              )}
            </View>
            <Text style={styles.taskSubtitle}>{item.title}</Text>
          </View>
          
          <View style={styles.taskDetailsRow}>
            <View style={styles.taskDetailItem}>
              <Icon name="clock-outline" size={14} color="#9CA3AF" />
              <Text style={styles.taskDetailText} numberOfLines={1}>{item.time}</Text>
            </View>
          </View>
        </View>
      </View>
      <TouchableOpacity style={styles.taskActionButton}>
        <Icon name="chevron-right" size={20} color="#9CA3AF" />
      </TouchableOpacity>
    </TouchableOpacity>
  );

  const RecentLeadItem = ({ item, isLast }) => {
    const statusColors = getStatusColor(item.Status);
    
    return (
      <TouchableOpacity
        style={[styles.recentLeadItem, isLast && styles.lastRecentLeadItem]}
        onPress={() => navigation.navigate('OpportunityInfo', { opportunity: item })}
        activeOpacity={0.7}
      >
        <View style={styles.leadLeft}>
          <View style={[styles.leadIconCircle, { backgroundColor: statusColors.bg }]}>
            <Icon name="account" size={22} color={statusColors.dot} />
          </View>
          <View style={styles.recentLeadContent}>
            <Text style={styles.recentLeadName} numberOfLines={1}>
              {item.Customer_Name || 'Unnamed Company'}
            </Text>
            <View style={styles.leadMetaRow}>
              <Text style={styles.recentLeadId}>{item.Lead_OPP_Id}</Text>
              {item.source && (
                <>
                  <View style={styles.metaDivider} />
                  <Icon name="source-branch" size={12} color="#9CA3AF" />
                  <Text style={styles.leadSource}>{item.source}</Text>
                </>
              )}
            </View>
          </View>
        </View>
        <View style={[styles.statusPill, { backgroundColor: statusColors.bg }]}>
          <View style={[styles.statusDot, { backgroundColor: statusColors.dot }]} />
          <Text style={[styles.statusText, { color: statusColors.text }]}>
            {item.Status || 'New'}
          </Text>
        </View>
      </TouchableOpacity>
    );
  };

  return (
    <View style={styles.container}>
      <ScrollView 
        style={styles.scrollView} 
        contentContainerStyle={styles.contentContainer}
        showsVerticalScrollIndicator={false}
      >
        {/* Enhanced Header */}
        <View style={styles.header}>
          <View>
            <Text style={styles.greeting}>Welcome Back 👋</Text>
            <Text style={styles.screenTitle}>Dashboard</Text>
          </View>
          <TouchableOpacity style={styles.notificationButton} activeOpacity={0.7}>
            <Icon name="bell-outline" size={24} color="#1F2937" />
            <View style={styles.notificationBadge}>
              <Text style={styles.notificationBadgeText}>3</Text>
            </View>
          </TouchableOpacity>
        </View>

        {/* Today's Overview with gradient cards */}
        <View style={styles.sectionHeaderRow}>
          <Text style={styles.sectionTitle}>Today's Overview</Text>
          <TouchableOpacity>
            <Icon name="chart-line" size={20} color="#667eea" />
          </TouchableOpacity>
        </View>
        
        <View style={styles.overviewGrid}>
          {overviewMetrics.map((item) => (
            <OverviewCard key={item.key} item={item} />
          ))}
        </View>

        {/* Today's Tasks with enhanced design */}
        <View style={styles.sectionHeaderRow}>
          <View style={styles.sectionTitleRow}>
            <Text style={styles.sectionTitle}>Today's Tasks</Text>
            <View style={styles.countBadge}>
              <Text style={styles.countBadgeText}>{todaysTasks.length}</Text>
            </View>
          </View>
          <TouchableOpacity>
            <Text style={styles.seeAllText}>See All</Text>
          </TouchableOpacity>
        </View>

        <Card style={styles.sectionCard}>
          <Card.Content style={styles.cardContent}>
            {dashboardLoading ? (
              <View style={styles.loadingContainer}>
                <ActivityIndicator size="large" color="#667eea" />
                <Text style={styles.loadingText}>Loading tasks...</Text>
              </View>
            ) : todaysTasks.length === 0 ? (
              <View style={styles.emptyState}>
                <View style={styles.emptyIconCircle}>
                  <Icon name="calendar-check" size={40} color="#667eea" />
                </View>
                <Text style={styles.emptyTitle}>All Clear!</Text>
                <Text style={styles.emptyText}>No tasks scheduled for today</Text>
              </View>
            ) : (
              todaysTasks.map((item, index) => (
                <TaskItem key={item.id} item={item} isLast={index === todaysTasks.length - 1} />
              ))
            )}
          </Card.Content>
        </Card>

        {/* Recent Leads with enhanced styling */}
        <View style={styles.sectionHeaderRow}>
          <View style={styles.sectionTitleRow}>
            <Text style={styles.sectionTitle}>Recent Leads</Text>
            <View style={styles.countBadge}>
              <Text style={styles.countBadgeText}>{recentLeads.length}</Text>
            </View>
          </View>
          <TouchableOpacity onPress={() => navigation.navigate('Pipeline')}>
            <Text style={styles.seeAllText}>View All</Text>
          </TouchableOpacity>
        </View>

        <Card style={styles.sectionCard}>
          <Card.Content style={styles.cardContent}>
            {recentLeads.length === 0 ? (
              <View style={styles.emptyState}>
                <View style={styles.emptyIconCircle}>
                  <Icon name="account-group" size={40} color="#667eea" />
                </View>
                <Text style={styles.emptyTitle}>No Leads Yet</Text>
                <Text style={styles.emptyText}>Start adding leads to track your pipeline</Text>
                <Button
                  mode="contained"
                  onPress={() => navigation.navigate('AddLeadOpportunity', { status: 'new' })}
                  style={styles.emptyButton}
                  buttonColor="#667eea"
                  icon="plus"
                >
                  Add Your First Lead
                </Button>
              </View>
            ) : (
              recentLeads.map((item, index) => (
                <RecentLeadItem
                  key={item.Lead_OPP_Id}
                  item={item}
                  isLast={index === recentLeads.length - 1}
                />
              ))
            )}
          </Card.Content>
        </Card>

        {/* Bottom spacing */}
        <View style={styles.bottomSpacer} />
      </ScrollView>

      {/* Modal for New Leads and Follow-ups */}
      <Modal
        visible={modalVisible}
        transparent={true}
        animationType="fade"
        onRequestClose={() => setModalVisible(false)}
      >
        <View style={styles.modalOverlay}>
          <View style={styles.modalContainer}>
            {/* Modal Header */}
            <View style={styles.modalHeader}>
              <View style={styles.modalHeaderLeft}>
                <Icon 
                  name={modalType === 'newLeads' ? 'account-plus' : 'phone-in-talk'} 
                  size={24} 
                  color="#667eea" 
                />
                <Text style={styles.modalTitle}>
                  {modalType === 'newLeads' ? 'New Leads' : 'Follow-ups'}
                </Text>
              </View>
              <TouchableOpacity 
                onPress={() => setModalVisible(false)}
                style={styles.modalCloseButton}
              >
                <Icon name="close" size={24} color="#6B7280" />
              </TouchableOpacity>
            </View>

            {/* Modal Content */}
            <ScrollView style={styles.modalContent} showsVerticalScrollIndicator={false}>
              {modalLoading ? (
                <View style={styles.modalLoadingContainer}>
                  <ActivityIndicator size="large" color="#667eea" />
                  <Text style={styles.modalLoadingText}>Loading...</Text>
                </View>
              ) : modalData.length === 0 ? (
                <View style={styles.modalEmptyState}>
                  <View style={styles.modalEmptyIconCircle}>
                    <Icon 
                      name={modalType === 'newLeads' ? 'account-off' : 'calendar-remove'} 
                      size={48} 
                      color="#9CA3AF" 
                    />
                  </View>
                  <Text style={styles.modalEmptyText}>
                    No {modalType === 'newLeads' ? 'new leads' : 'follow-ups'} found for today
                  </Text>
                </View>
              ) : (
                modalData.map((item, index) => (
                  <TouchableOpacity
                    key={item.id || index}
                    style={[
                      styles.modalItem,
                      index === modalData.length - 1 && styles.modalItemLast
                    ]}
                    onPress={() => {
                      if (item.lead_id || item.id) {
                        const leadId = item.lead_id || item.id;
                        const lead = opportunities.find(
                          opp => opp.Lead_OPP_Id === leadId || opp.Lead_Id === leadId
                        );
                        if (lead) {
                          navigation.navigate('OpportunityInfo', { opportunity: lead });
                        }
                        setModalVisible(false);
                      }
                    }}
                  >
                    {modalType === 'newLeads' ? (
                      <>
                        <View style={styles.modalItemLeft}>
                          <View style={styles.modalItemIcon}>
                            <Icon name="account" size={20} color="#667eea" />
                          </View>
                          <View style={styles.modalItemContent}>
                            <Text style={styles.modalItemTitle} numberOfLines={1}>
                              {item.name}
                            </Text>
                            <View style={styles.modalItemMeta}>
                              <Icon name="phone" size={12} color="#9CA3AF" />
                              <Text style={styles.modalItemMetaText}>{item.contact}</Text>
                              {item.id && (
                                <>
                                  <View style={styles.metaDivider} />
                                  <Icon name="tag-outline" size={12} color="#9CA3AF" />
                                  <Text style={styles.modalItemMetaText}>ID: {item.id}</Text>
                                </>
                              )}
                            </View>
                            {item.loan_type && item.loan_type !== 'N/A' && (
                              <View style={styles.modalItemMeta}>
                                <Icon name="cash" size={12} color="#9CA3AF" />
                                <Text style={styles.modalItemMetaText}>Loan: {item.loan_type}</Text>
                              </View>
                            )}
                            {item.amount && item.amount !== 'N/A' && (
                              <Text style={styles.modalItemAmount}>
                                Amount: ₹{parseFloat(item.amount).toLocaleString('en-IN')}
                              </Text>
                            )}
                          </View>
                        </View>
                      </>
                    ) : (
                      <>
                        <View style={styles.modalItemLeft}>
                          <View style={[styles.modalItemIcon, { backgroundColor: '#FEF3C7' }]}>
                            <Icon name="calendar-clock" size={20} color="#F59E0B" />
                          </View>
                          <View style={styles.modalItemContent}>
                            <Text style={styles.modalItemTitle} numberOfLines={1}>
                              {item.customer_name}
                            </Text>
                            <View style={styles.modalItemMeta}>
                              <Icon name="calendar-clock" size={12} color="#9CA3AF" />
                              <Text style={styles.modalItemMetaText}>
                                {item.dateTime || (item.date && item.time ? `${item.date} ${item.time}` : item.time || 'N/A')}
                              </Text>
                              {item.lead_id && (
                                <>
                                  <View style={styles.metaDivider} />
                                  <Text style={styles.modalItemMetaText}>ID: {item.lead_id}</Text>
                                </>
                              )}
                            </View>
                            {item.remarks && (
                              <Text style={styles.modalItemRemarks} numberOfLines={2}>
                                {item.remarks}
                              </Text>
                            )}
                          </View>
                        </View>
                        <Icon name="chevron-right" size={20} color="#9CA3AF" />
                      </>
                    )}
                  </TouchableOpacity>
                ))
              )}
            </ScrollView>
          </View>
        </View>
      </Modal>
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
    backgroundColor: '#F8F9FC',
  },
  scrollView: {
    flex: 1,
  },
  contentContainer: {
    padding: 20,
    paddingTop: 40,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'flex-start',
    marginBottom: 28,
  },
  greeting: {
    fontSize: 14,
    color: '#6B7280',
    fontWeight: '500',
    marginBottom: 4,
  },
  screenTitle: {
    fontSize: 32,
    fontWeight: '800',
    color: '#111827',
    letterSpacing: -0.5,
  },
  notificationButton: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: '#fff',
    justifyContent: 'center',
    alignItems: 'center',
    elevation: 3,
    shadowColor: '#667eea',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.1,
    shadowRadius: 8,
  },
  notificationBadge: {
    position: 'absolute',
    top: 6,
    right: 6,
    backgroundColor: '#EF4444',
    borderRadius: 10,
    minWidth: 20,
    height: 20,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 6,
    borderWidth: 2,
    borderColor: '#fff',
  },
  notificationBadgeText: {
    color: '#fff',
    fontSize: 11,
    fontWeight: '700',
  },
  sectionHeaderRow: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
    marginTop: 8,
  },
  sectionTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#111827',
  },
  countBadge: {
    backgroundColor: '#EEF2FF',
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 12,
    minWidth: 24,
    alignItems: 'center',
  },
  countBadgeText: {
    fontSize: 12,
    fontWeight: '700',
    color: '#667eea',
  },
  seeAllText: {
    fontSize: 14,
    color: '#667eea',
    fontWeight: '600',
  },
  overviewGrid: {
    flexDirection: 'row',
    gap: 12,
    marginBottom: 24,
  },
  overviewCardWrapper: {
    flex: 1,
  },
  overviewCard: {
    borderRadius: 20,
    padding: 20,
    minHeight: 160,
    position: 'relative',
    overflow: 'hidden',
    elevation: 4,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.15,
    shadowRadius: 12,
  },
  decorativeCircle: {
    position: 'absolute',
    top: -30,
    right: -30,
    width: 120,
    height: 120,
    borderRadius: 60,
    backgroundColor: 'rgba(255, 255, 255, 0.1)',
  },
  overviewHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 16,
  },
  overviewIconContainer: {
    width: 48,
    height: 48,
    borderRadius: 24,
    backgroundColor: 'rgba(255, 255, 255, 0.3)',
    justifyContent: 'center',
    alignItems: 'center',
  },
  trendBadge: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: 'rgba(255, 255, 255, 0.25)',
    paddingHorizontal: 8,
    paddingVertical: 4,
    borderRadius: 12,
    gap: 4,
  },
  trendText: {
    fontSize: 11,
    fontWeight: '700',
    color: '#fff',
  },
  overviewBody: {
    marginTop: 8,
  },
  overviewCount: {
    fontSize: 36,
    fontWeight: '900',
    color: '#fff',
    marginBottom: 4,
    letterSpacing: -1,
  },
  overviewLabel: {
    fontSize: 13,
    color: '#fff',
    fontWeight: '600',
    opacity: 0.9,
  },
  accentLine: {
    position: 'absolute',
    bottom: 0,
    left: 0,
    right: 0,
    height: 4,
    backgroundColor: 'rgba(255, 255, 255, 0.3)',
  },
  sectionCard: {
    borderRadius: 20,
    elevation: 2,
    backgroundColor: '#fff',
    marginBottom: 20,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
  },
  cardContent: {
    padding: 0,
  },
  taskItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: 16,
    paddingHorizontal: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  lastTaskItem: {
    borderBottomWidth: 0,
  },
  taskLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  taskIconCircle: {
    width: 44,
    height: 44,
    borderRadius: 22,
    backgroundColor: '#F8F9FC',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 14,
    borderWidth: 2,
  },
  taskContent: {
    flex: 1,
  },
  taskHeader: {
    marginBottom: 8,
  },
  taskTitleRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 6,
    marginBottom: 4,
  },
  taskTitle: {
    fontSize: 16,
    fontWeight: '700',
    color: '#111827',
    flexShrink: 1,
  },
  taskLeadId: {
    fontSize: 13,
    fontWeight: '600',
    color: '#667eea',
    flexShrink: 0,
  },
  taskSubtitle: {
    fontSize: 13,
    fontWeight: '500',
    color: '#6B7280',
    marginBottom: 4,
  },
  priorityDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    flexShrink: 0,
  },
  taskDetailsRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
    flexWrap: 'wrap',
  },
  taskDetailItem: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    flexShrink: 1,
  },
  taskDetailText: {
    fontSize: 12,
    color: '#9CA3AF',
    fontWeight: '500',
    flexShrink: 1,
  },
  metaDivider: {
    width: 3,
    height: 3,
    borderRadius: 1.5,
    backgroundColor: '#D1D5DB',
    marginHorizontal: 6,
  },
  taskActionButton: {
    width: 32,
    height: 32,
    borderRadius: 16,
    backgroundColor: '#F8F9FC',
    justifyContent: 'center',
    alignItems: 'center',
  },
  recentLeadItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: 16,
    paddingHorizontal: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  lastRecentLeadItem: {
    borderBottomWidth: 0,
  },
  leadLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  leadIconCircle: {
    width: 48,
    height: 48,
    borderRadius: 24,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 14,
  },
  recentLeadContent: {
    flex: 1,
  },
  recentLeadName: {
    fontSize: 16,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 4,
  },
  leadMetaRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
  },
  recentLeadId: {
    fontSize: 13,
    color: '#6B7280',
    fontWeight: '500',
  },
  leadSource: {
    fontSize: 12,
    color: '#9CA3AF',
  },
  statusPill: {
    flexDirection: 'row',
    alignItems: 'center',
    borderRadius: 16,
    paddingHorizontal: 12,
    paddingVertical: 6,
    marginLeft: 8,
  },
  statusDot: {
    width: 6,
    height: 6,
    borderRadius: 3,
    marginRight: 6,
  },
  statusText: {
    fontSize: 12,
    fontWeight: '600',
  },
  emptyState: {
    alignItems: 'center',
    paddingVertical: 48,
    paddingHorizontal: 24,
  },
  emptyIconCircle: {
    width: 80,
    height: 80,
    borderRadius: 40,
    backgroundColor: '#EEF2FF',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 16,
  },
  emptyTitle: {
    fontSize: 18,
    fontWeight: '700',
    color: '#111827',
    marginBottom: 8,
  },
  emptyText: {
    fontSize: 14,
    color: '#6B7280',
    textAlign: 'center',
    marginBottom: 20,
    lineHeight: 20,
  },
  emptyButton: {
    marginTop: 8,
    borderRadius: 12,
  },
  loadingContainer: {
    alignItems: 'center',
    paddingVertical: 48,
  },
  loadingText: {
    fontSize: 14,
    color: '#6B7280',
    marginTop: 16,
    fontWeight: '500',
  },
  bottomSpacer: {
    height: 20,
  },
  // Modal Styles
  modalOverlay: {
    flex: 1,
    backgroundColor: 'rgba(0, 0, 0, 0.5)',
    justifyContent: 'center',
    alignItems: 'center',
    padding: 20,
  },
  modalContainer: {
    backgroundColor: '#fff',
    borderRadius: 24,
    width: '100%',
    maxWidth: 500,
    maxHeight: '80%',
    paddingBottom: 20,
    elevation: 8,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 4 },
    shadowOpacity: 0.3,
    shadowRadius: 12,
  },
  modalHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  modalHeaderLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 12,
  },
  modalTitle: {
    fontSize: 20,
    fontWeight: '700',
    color: '#111827',
  },
  modalCloseButton: {
    width: 36,
    height: 36,
    borderRadius: 18,
    backgroundColor: '#F3F4F6',
    justifyContent: 'center',
    alignItems: 'center',
  },
  modalContent: {
    maxHeight: '100%',
    paddingHorizontal: 20,
  },
  modalLoadingContainer: {
    alignItems: 'center',
    paddingVertical: 60,
  },
  modalLoadingText: {
    fontSize: 14,
    color: '#6B7280',
    marginTop: 16,
    fontWeight: '500',
  },
  modalEmptyState: {
    alignItems: 'center',
    paddingVertical: 60,
    paddingHorizontal: 20,
  },
  modalEmptyIconCircle: {
    width: 100,
    height: 100,
    borderRadius: 50,
    backgroundColor: '#F3F4F6',
    justifyContent: 'center',
    alignItems: 'center',
    marginBottom: 20,
  },
  modalEmptyText: {
    fontSize: 15,
    color: '#6B7280',
    textAlign: 'center',
    fontWeight: '500',
  },
  modalItem: {
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'space-between',
    paddingVertical: 16,
    borderBottomWidth: 1,
    borderBottomColor: '#F3F4F6',
  },
  modalItemLast: {
    borderBottomWidth: 0,
  },
  modalItemLeft: {
    flexDirection: 'row',
    alignItems: 'center',
    flex: 1,
  },
  modalItemIcon: {
    width: 40,
    height: 40,
    borderRadius: 20,
    backgroundColor: '#EEF2FF',
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  modalItemContent: {
    flex: 1,
  },
  modalItemTitle: {
    fontSize: 16,
    fontWeight: '600',
    color: '#111827',
    marginBottom: 6,
  },
  modalItemMeta: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 4,
    marginBottom: 4,
  },
  modalItemMetaText: {
    fontSize: 13,
    color: '#6B7280',
    fontWeight: '500',
  },
  modalItemAmount: {
    fontSize: 12,
    color: '#667eea',
    fontWeight: '600',
    marginTop: 4,
  },
  modalItemRemarks: {
    fontSize: 12,
    color: '#9CA3AF',
    marginTop: 4,
    fontStyle: 'italic',
  },
  modalItemRight: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  modalItemId: {
    fontSize: 12,
    color: '#9CA3AF',
    fontWeight: '500',
  },
});

export default BrokerHomeScreen;