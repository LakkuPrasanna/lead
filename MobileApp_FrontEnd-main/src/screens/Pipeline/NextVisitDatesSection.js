import React from 'react';
import { View, Text, StyleSheet, FlatList, StatusBar } from 'react-native';
import { Card, useTheme } from 'react-native-paper';

const NextVisitDatesSection = ({ route }) => {
  const { sortedNextVisit } = route.params || {};
  const { colors } = useTheme();

  return (
    <View style={[styles.container, { backgroundColor: colors.background }]}>
      <StatusBar barStyle="dark-content" backgroundColor="#f8f9fa" />
      
      <View style={[styles.header, { backgroundColor: colors.primary }]}>
        <Text style={styles.headerTitle}>Upcoming Visits</Text>
      </View>

      {sortedNextVisit && sortedNextVisit.length > 0 ? (
        <FlatList
          data={sortedNextVisit}
          keyExtractor={(item, index) => `${index}-${item.Next_Visit_Date}`}
          contentContainerStyle={styles.listContainer}
          renderItem={({ item }) => (
            <Card style={[styles.card, { backgroundColor: colors.surface }]}>
              <Card.Content style={styles.cardContent}>
                <View style={styles.dateBadge}>
                  <Text style={styles.dateDay}>
                    {item.Next_Visit_Date ? new Date(item.Next_Visit_Date).getDate() : ''}
                  </Text>
                  <Text style={styles.dateMonth}>
                    {item.Next_Visit_Date ? new Date(item.Next_Visit_Date).toLocaleString('default', { month: 'short' }).toUpperCase() : ''}
                  </Text>
                </View>
                
                <View style={styles.details}>
                  <Text style={[styles.dateFull, { color: colors.text }]}>
                    {item.Next_Visit_Date ? new Date(item.Next_Visit_Date).toLocaleDateString('en-US', { weekday: 'short', month: 'short', day: 'numeric' }) : ''}
                  </Text>
                  {item?.Remarks && (
                    <Text 
                      style={[styles.remarks, { color: colors.text }]}
                      numberOfLines={2}
                      ellipsizeMode="tail"
                    >
                      {item.Remarks}
                    </Text>
                  )}
                </View>
              </Card.Content>
            </Card>
          )}
          ListFooterComponent={<View style={{ height: 16 }} />}
        />
      ) : (
        <View style={styles.emptyContainer}>
          <Text style={[styles.emptyText, { color: colors.text }]}>No upcoming visits</Text>
          <Text style={[styles.emptySubtext, { color: colors.text }]}>Add a new visit to see it here</Text>
        </View>
      )}
    </View>
  );
};

const styles = StyleSheet.create({
  container: {
    flex: 1,
  },
  header: {
    paddingVertical: 16,
    paddingHorizontal: 16,
    alignItems: 'center',
    justifyContent: 'center',
    elevation: 2,
  },
  headerTitle: {
    fontSize: 20,
    fontWeight: '600',
    color: 'white',
  },
  listContainer: {
    paddingHorizontal: 12,
    paddingTop: 16,
  },
  card: {
    marginBottom: 12,
    borderRadius: 10,
    backgroundColor: '#FFFFFF',
    elevation: 1,
  },
  cardContent: {
    flexDirection: 'row',
    paddingVertical: 12,
    paddingHorizontal: 16,
  },
  dateBadge: {
    width: 50,
    height: 50,
    borderRadius: 8,
    backgroundColor: '#E3F2FD',
    alignItems: 'center',
    justifyContent: 'center',
    marginRight: 16,
  },
  dateDay: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#1976D2',
  },
  dateMonth: {
    fontSize: 12,
    fontWeight: '600',
    color: '#1976D2',
    marginTop: -4,
  },
  details: {
    flex: 1,
    justifyContent: 'center',
  },
  dateFull: {
    fontSize: 15,
    fontWeight: '500',
    marginBottom: 4,
  },
  remarks: {
    fontSize: 13,
    opacity: 0.8,
    lineHeight: 18,
  },
  emptyContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    paddingHorizontal: 40,
  },
  emptyText: {
    fontSize: 16,
    fontWeight: '500',
    textAlign: 'center',
    marginBottom: 8,
  },
  emptySubtext: {
    fontSize: 14,
    textAlign: 'center',
    opacity: 0.6,
  },
});

export default NextVisitDatesSection;

