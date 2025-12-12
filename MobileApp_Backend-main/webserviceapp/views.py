from django.shortcuts import render

# Create your views here.
from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import datetime
from django.db.models import Q
from webserviceapp.serializers import Issue_Raise_Serializer,IssueDiscussionSerializer
from webserviceapp.models import Issue_Raise,Issue_Discussion
from clientapp.models import office_details_emp
from rest_framework import status


from rest_framework.pagination import PageNumberPagination
import math

class CustomPagination(PageNumberPagination):
    page_size_query_param = 'page_size' 
    max_page_size = 100 
    def get_paginated_response(self, data):
        page_size = self.get_page_size(self.request)
        total_records = self.page.paginator.count
        total_pages = math.ceil(total_records / page_size) if page_size else 0

        return Response({
            'count': total_records,
            'total_pages': total_pages,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })




@api_view(['POST','GET','PATCH'])
def Issue_Raise_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        if 'Issue_Raised_Timeline' not in data:
                data['Issue_Raised_Timeline'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S') 
        serializer = Issue_Raise_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=201)
        return Response(serializer.errors, status=400)
    
    elif request.method == 'GET':
        emp_no=request.query_params.get('Emp_No')
        emp_nos=request.query_params.get('Emp_Nos')
        if emp_no:          
            issue_raise = Issue_Raise.objects.filter(Assign_To=emp_no).order_by('-id')
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(issue_raise, request)
            serializer = Issue_Raise_Serializer(paginated_queryset, many=True)
            return paginator.get_paginated_response(serializer.data)
        elif emp_nos:          
            issue_raise = Issue_Raise.objects.filter(Issue_Raised_By=emp_nos).order_by('-id')
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(issue_raise, request)
            serializer = Issue_Raise_Serializer(paginated_queryset, many=True)
            return paginator.get_paginated_response(serializer.data)
        else:
            issue_raise = Issue_Raise.objects.all().order_by('-id')

            # --- Search Filters ---
            search_query = request.GET.get('Search')
            if search_query:
                issue_raise = issue_raise.filter(
                    Q(Issue_Raised_By__icontains=search_query) |
                    Q(Issue_ID__icontains=search_query) |
                    Q(Assign_To__icontains=search_query) |
                    Q(Assign_To_Name__icontains=search_query) 

                )

            # --- Date Range Filter ---
            start_date = request.GET.get('Start_Date')  # Format: YYYY-MM-DD
            end_date = request.GET.get('End_Date')      # Format: YYYY-MM-DD

            if start_date and end_date:
                try:
                    start = datetime.strptime(start_date, '%Y-%m-%d').date()
                    end = datetime.strptime(end_date, '%Y-%m-%d').date()

                    issue_raise = issue_raise.filter(
                        Issue_Raised_Timeline__range=(start.isoformat(), end.isoformat())
                    )
                except ValueError:
                    pass

            issue_raise = issue_raise.order_by('-id')

            # --- Pagination ---
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(issue_raise, request)
            serializer = Issue_Raise_Serializer(paginated_queryset, many=True)
            return paginator.get_paginated_response(serializer.data)
        
    elif request.method == 'PATCH':
        issue_id = request.query_params.get('Issue_ID')
        issue_raise = Issue_Raise.objects.get(Issue_ID=issue_id)
        serializer = Issue_Raise_Serializer(issue_raise, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=400)
    

@api_view(['GET'])
def get_it_employees_list(request):
    data=office_details_emp.objects.filter(Department='IT').values('Emp_No','Emp_Name').exclude(Employee_Status='In Active').exclude(Rolls='Consultant')
    return Response(data)

@api_view(['GET', 'POST'])
def issue_chat(request):
    """
    Handle all issue chat functionality through a single endpoint
    GET: Get issue list or chat history
    POST: Send a new message
    """
    # POST request to send a new message
    if request.method == 'POST':
        data = request.data.copy()
        
        # Validate required fields
        required_fields = ['Issue_ID', 'From_Emp', 'Message']
        for field in required_fields:
            if field not in data or not data[field]:
                return Response({"error": f"{field} is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        # Get the issue details
        try:
            issue = Issue_Raise.objects.get(Issue_ID=data['Issue_ID'])
        except Issue_Raise.DoesNotExist:
            return Response({"error": "Issue not found"}, status=status.HTTP_404_NOT_FOUND)
        
        # Determine the recipient based on the sender
        if data['From_Emp'] == issue.Assign_By:
            data['To_Emp'] = issue.Assign_To
        elif data['From_Emp'] == issue.Assign_To:
            data['To_Emp'] = issue.Assign_By
        else:
            return Response(
                {"error": "Only the assigner or assignee can send messages for this issue"}, 
                status=status.HTTP_403_FORBIDDEN
            )
        
        # Create the message
        serializer = IssueDiscussionSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    # GET request to retrieve data
    elif request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        issue_id = request.query_params.get('Issue_ID')
        
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        # If Issue_ID is provided, get chat history for that specific issue
        if issue_id:
            try:
                issue = Issue_Raise.objects.get(Issue_ID=issue_id)
            except Issue_Raise.DoesNotExist:
                return Response({"error": "Issue not found"}, status=status.HTTP_404_NOT_FOUND)
            
            # Verify the employee is part of this issue
            if emp_no != issue.Assign_By and emp_no != issue.Assign_To:
                return Response(
                    {"error": "You can only view chats for issues you are assigned to or have assigned"}, 
                    status=status.HTTP_403_FORBIDDEN
                )
            
            # Get all messages for this issue
            messages = Issue_Discussion.objects.filter(Issue_ID=issue_id).order_by('Timestamp')
            
            # Mark messages as read if the employee is the recipient
            unread_messages = messages.filter(To_Emp=emp_no, Read_Status=False)
            for message in unread_messages:
                message.Read_Status = True
                message.save()
            
            # Format the response
            issue_serializer = Issue_Raise_Serializer(issue)
            messages_serializer = IssueDiscussionSerializer(messages, many=True)
            
            # Get employee names for context
            try:
                assign_by_name = office_details_emp.objects.get(Emp_No=issue.Assign_By).Emp_Name if issue.Assign_By else "Not Assigned"
                assign_to_name = office_details_emp.objects.get(Emp_No=issue.Assign_To).Emp_Name if issue.Assign_To else "Not Assigned"
            except office_details_emp.DoesNotExist:
                assign_by_name = "Unknown"
                assign_to_name = "Unknown"
            
            response_data = {
                "issue": issue_serializer.data,
                "assign_by_name": assign_by_name,
                "assign_to_name": assign_to_name,
                "messages": messages_serializer.data,
                "unread_count": messages.filter(To_Emp=emp_no, Read_Status=False).count()
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
        
        # If no Issue_ID, get list of all issues for this employee
        else:
            # Get issues where employee is either Assign_By or Assign_To
            issues = Issue_Raise.objects.filter(
                Q(Assign_By=emp_no) | Q(Assign_To=emp_no)
            ).order_by('-Issue_Raised_Timeline')  # Most recent first
            
            # Prepare response with additional context for each issue
            response_data = []
            
            for issue in issues:
                # Get unread message count for this issue
                unread_count = Issue_Discussion.objects.filter(
                    Issue_ID=issue.Issue_ID,
                    To_Emp=emp_no,
                    Read_Status=False
                ).count()
                
                # Get the last message for this issue
                last_message = Issue_Discussion.objects.filter(
                    Issue_ID=issue.Issue_ID
                ).order_by('-Timestamp').first()
                
                # Determine the other party's name
                other_emp_no = issue.Assign_To if emp_no == issue.Assign_By else issue.Assign_By
                try:
                    other_emp_name = office_details_emp.objects.get(Emp_No=other_emp_no).Emp_Name if other_emp_no else "Not Assigned"
                except office_details_emp.DoesNotExist:
                    other_emp_name = "Unknown"
                
                # Determine if the issue is assigned and accepted
                is_assigned = bool(issue.Assign_To)
                is_accepted = issue.Assign_Status == "Accepted"
                
                issue_data = {
                    "Issue_ID": issue.Issue_ID,
                    "Issue_Title": issue.Issue_Title,
                    "Issue_Status": issue.Issue_Status,
                    "Assign_Status": issue.Assign_Status,
                    "is_assigned": is_assigned,
                    "is_accepted": is_accepted,
                    "other_party": other_emp_name,
                    "unread_count": unread_count,
                    "last_message": IssueDiscussionSerializer(last_message).data if last_message else None,
                    "Deadline": issue.Deadline
                }
                
                response_data.append(issue_data)
            
            return Response(response_data, status=status.HTTP_200_OK)



