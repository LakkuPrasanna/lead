from datetime import date,datetime
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.db.models import Max
from django.db.models import Q
from django.utils.timezone import now
from django.utils import timezone
from datetime import datetime
from datetime import date,datetime,timedelta
from clientapp.models import permissions_on_the_methods,office_details_emp,Leaves_Form,EmployeeAuth
from tanishqapp.models import (StockEntry,Coins,Master_Counter_Name,Master_Counter_Category,Ticket_For_Stock,Audit_Info,Audit_Assign_Details,
                               Master_Audit,Mj_Sales_Form,Master_Of_Mj_Sales,Address_Details,MJ_Customer_Purple_Feedback,MJ_Customer_Purple,
                               Pending_Payments,Pending_Payments_Feedback,Sales_Report,Maturity_Payments,Daily_Stock_Upload,
                               Daily_Stock_Task,Daily_Stock_Task_Entry,Master_Counter,Best_Deal,Best_Deal_Upload)
from tanishqapp.serializers import ( StockEntrySerializer,CoinEntrySerializer,Master_Counter_CategorySerializer,Master_Counter_NameSerializer,
                                    Ticket_For_StockSerializer,Audit_Info_Serializer,Audit_Assign_Details_Serializer,Master_Audit_Serializer,
                                    Master_Of_Mj_Sales_Serializer,Mj_Sales_Form_View_Serializer,Mj_Sales_Form_View_Serializer,
                                    MJ_Customer_Purple_Serializer,Pending_Payments_Feedback_Serializer,Pending_Payments_Serializer,
                                    Sales_Report_Serializer,Maturity_Payments_Serializer,Daily_Stock_Upload_Serializer,
                                    Daily_Stock_Task_Entry_Serializer,Best_Deal_Serializer,Best_Deal_Upload_Serializer )
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Q
from rest_framework.pagination import PageNumberPagination
import math
from django.utils.dateparse import parse_date
from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from tanishqapp.utils import ( import_customer_excel,import_payment_pending_excel,import_update_tran_purple,import_daily_stock_upload,
                              update_daily_stock_upload,import_best_deal_upload)
from collections import OrderedDict
from dateutil.relativedelta import relativedelta

class CustomPagination(PageNumberPagination):
    page_size_query_param = 'page_size' 
    max_page_size = 100 
    def get_paginated_response(self, data):
        page_size = self.get_page_size(self.request)
        total_records = self.page.paginator.count
        total_pages = math.ceil(total_records / page_size) if page_size else 0

        # print(f"Total Records: {total_records}, Page Size: {page_size}, Calculated Total Pages: {total_pages}")

        return Response({
            'count': total_records,
            'total_pages': total_pages,
            'next': self.get_next_link(),
            'previous': self.get_previous_link(),
            'results': data
        })
        

# Create your views here.
@api_view(['POST','GET','PATCH'])
def Stock_Entry_View(request):
    if request.method == 'POST':
        emp_no = request.data.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Stock Entry", Submit=True).exists():
            data = request.data
            
            if 'Timestamp' not in data:
                data['Timestamp'] = datetime.now().strftime('%H:%M:%S') 
            # if 'Date' not in data:
            #     data['Date'] = datetime.now().strftime('%Y-%m-%d') 
            
            emp_no_in_data = data.get('Emp_No')
            
            if not permissions_on_the_methods.objects.filter(
                    Emp_No=emp_no_in_data, Screen_Name="MJ Stock Mod", View=True
                ).exists():
                    if emp_no_in_data:
                        existing_entry = StockEntry.objects.filter(
                            Emp_No=emp_no_in_data, 
                            Date=data['Date'],
                            Category=data['Category']
                        ).filter(
                            Q(Emp_Request__isnull=True) | Q(Emp_Request="Rejected")
                        ).exists()
                        if existing_entry:
                            return Response({"error": "An entry for this employee and date already exists. Please raise a ticket."}, 
                                        status=status.HTTP_409_CONFLICT)
            
            serializer = StockEntrySerializer(data=data)
            
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({})

    elif request.method == 'GET':
        day = request.query_params.get('Day')
        date = request.query_params.get('Date')
        emp_nos = request.query_params.get('Emp_Nos')  
        emp_no = request.query_params.get('Emp_No')
        counter_name = request.query_params.get('Counter_Name')
        when = request.query_params.get('When')

        if emp_no and date:
            try:
                has_permission = permissions_on_the_methods.objects.filter(
                    Emp_No=emp_no, Screen_Name="MJ Stock Mod", View=True
                ).exists()

                if has_permission:
                    # If the employee has permission, fetch data without filtering by emp_no
                    latest_stock_ids = (
                        StockEntry.objects.filter(Date=date,Counter_Name=counter_name,When=when)
                        .values('Category')
                        .annotate(latest_id=Max('id'))
                        .values_list('latest_id', flat=True)
                    )

                    latest_coin_ids = (
                        Coins.objects.filter(Date=date,Counter_Name=counter_name,When=when)
                        .values('Category')
                        .annotate(latest_id=Max('id'))
                        .values_list('latest_id', flat=True)
                    )
                else:
                    # If no permission, filter by emp_no as well
                    latest_stock_ids = (
                        StockEntry.objects.filter(Emp_No=emp_no, Date=date,When=when)
                        .values('Category')
                        .annotate(latest_id=Max('id'))
                        .values_list('latest_id', flat=True)
                    )

                    latest_coin_ids = (
                        Coins.objects.filter(Emp_No=emp_no, Date=date,When=when)
                        .values('Category')
                        .annotate(latest_id=Max('id'))
                        .values_list('latest_id', flat=True)
                    )
                    
                stock_entries = StockEntry.objects.filter(id__in=latest_stock_ids)
                coin_entries = Coins.objects.filter(id__in=latest_coin_ids)

                if stock_entries.exists() or coin_entries.exists():
                    # Serialize stock and coin entries
                    stock_serializer = StockEntrySerializer(stock_entries, many=True)
                    coin_serializer = CoinEntrySerializer(coin_entries, many=True)

                    # Return both stock and coin data in the response
                    return Response({
                        "StockEntries": stock_serializer.data,
                        "CoinsEntries": coin_serializer.data
                    }, status=status.HTTP_200_OK)
                else:
                    # return Response({"error": "No matching entries found."}, status=status.HTTP_404_NOT_FOUND)
                    return Response([])

            except Exception as e:
                return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        if date and day:
            try:
                latest_stock_entries = StockEntry.objects.filter(Date=date, When=day).values('Category','Counter_Name').annotate(latest_id=Max('id'))

                stock_entries = []
                for entry in latest_stock_entries:
                    stock_entry = StockEntry.objects.get(id=entry['latest_id'])
                    stock_entries.append(stock_entry)

                # Get the latest entries from the Coins table
                latest_coins_entries = Coins.objects.filter(Date=date, When=day).values('Category').annotate(latest_id=Max('id'))

                coins_entries = []
                for entry in latest_coins_entries:
                    coin_entry = Coins.objects.get(id=entry['latest_id'])
                    coins_entries.append(coin_entry)

                # Serialize both sets of data
                stock_serializer = StockEntrySerializer(stock_entries, many=True)
                coins_serializer = CoinEntrySerializer(coins_entries, many=True)

                # Combine the data into one response
                return Response({
                    "StockEntries": stock_serializer.data,
                    "CoinsEntries": coins_serializer.data
                }, status=status.HTTP_200_OK)

            except (Coins.DoesNotExist, StockEntry.DoesNotExist):
                return Response({"error": "No eligible records found for the given date and day."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"error": "Date and Day parameters are required."}, status=status.HTTP_400_BAD_REQUEST)
                         
    elif request.method == 'PATCH':
        emp_no=request.query_params.get('Emp_No')
        date=request.query_params.get('Date')
        day=request.query_params.get('Day')  
        category=request.query_params.get('Category')  

        if emp_no and date and day:
            patched_values = request.data 
            try:
                stock_entry = StockEntry.objects.filter(
                    Emp_No=emp_no,
                    Date=date,
                    When=day,
                    Category=category
                ).latest('id')
            except StockEntry.DoesNotExist:
                return Response({"error": "No eligible record found to create a new entry."}, status=status.HTTP_404_NOT_FOUND)
            
            if stock_entry.Head_Status is not None:
                return Response({"error": "Cannot patch record as it is already approved by the head."}, status=status.HTTP_400_BAD_REQUEST)

            new_data = {field.name: getattr(stock_entry, field.name) for field in StockEntry._meta.fields}

            new_data.pop('id')
            new_data.update(patched_values)

            # Assign new timestamp for the new record
            new_data['Timestamp'] = now().time()
            new_data['patched'] = 'patched'

            # Create the new record
            new_stock_entry = StockEntry.objects.create(**new_data)
            new_stock_entry_data = {
                field.name: getattr(new_stock_entry, field.name) for field in StockEntry._meta.fields
            }
            

            return Response(
                new_stock_entry_data,
                status=status.HTTP_201_CREATED
            )
        if date and day:
            try:
                # Query the Coins table for the latest entries
                latest_coins_entries = Coins.objects.filter(
                    Date=date,
                    When=day
                ).order_by('Emp_No', '-id')

                # Query the Stock_Entry table for the latest entries
                latest_stock_entries = StockEntry.objects.filter(
                    Date=date,
                    When=day
                ).order_by('Emp_No', '-id')

                # Use dictionaries to store the latest entry per employee for both tables
                latest_employee_entries = {}

                # Processing latest entries from Coins model
                for entry in latest_coins_entries:
                    if entry.Emp_No and entry.Category not in latest_employee_entries:
                        latest_employee_entries[entry.Emp_No] = entry
                        latest_employee_entries[entry.Category] = entry  # Store the latest entry per Category

                # Processing latest entries from Stock_Entry model
                for entry in latest_stock_entries:
                    if entry.Emp_No and entry.Category not in latest_employee_entries:
                        latest_employee_entries[entry.Emp_No] = entry
                        latest_employee_entries[entry.Category] = entry  # Store the latest entry per Category

                # Now update the Head_Status for each of the latest employee entries
                for entry in latest_employee_entries.values():
                    entry.Head_Status = 'Verified'
                    entry.save()

                return Response({"success": "Head_Status updated for all latest employees."}, status=status.HTTP_200_OK)

            except (Coins.DoesNotExist, StockEntry.DoesNotExist):
                return Response({"error": "No eligible records found to update Head_Status."}, status=status.HTTP_404_NOT_FOUND)

        else:
            return Response({"error": "Date and Day parameters are required."}, status=status.HTTP_400_BAD_REQUEST)
            


@api_view(['GET'])
def Get_Master_Categories(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        counter_name = request.query_params.get('Counter_Name')
        
        if not emp_no:
            return Response(
                {"error": "Emp_No query parameter is required."},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if not counter_name:
                master_counter_name = Master_Counter_Name.objects.filter(Emp_No=emp_no).latest('id')
                counter_name = master_counter_name.Counter_Name
            elif counter_name and not permissions_on_the_methods.objects.filter(Emp_No=emp_no,Screen_Name="MJ Stock Mod", View=True).exists():

                return Response({"error": "You don't have permission to access this data."}, status=status.HTTP_403_FORBIDDEN)

            master_counter_category = Master_Counter_Category.objects.get(Counter_Name=counter_name)
            categories = master_counter_category.Category  # List of categories

            response_data = {
                "Emp_No": emp_no,
                "Counter_Name": counter_name,
                "Category": categories
            }

            if "Coin" in categories:
                try:
                    coin_category = Master_Counter_Category.objects.get(Counter_Name="Coin")
                    response_data["Coin"] = coin_category.Category 
                except Master_Counter_Category.DoesNotExist:
                    response_data["Coin"] = "Coin Counter not found"

            return Response(response_data, status=status.HTTP_200_OK)

        except Master_Counter_Name.DoesNotExist:
            return Response(
                {"error": f"No Counter_Name found for Emp_No {emp_no}."},
                status=status.HTTP_404_NOT_FOUND
            )
        except Master_Counter_Category.DoesNotExist:
            return Response(
                {"error": f"No Category found for Counter_Name {counter_name}."},
                status=status.HTTP_404_NOT_FOUND
            )


@api_view((['POST','GET','PATCH']))
def Master_Counter_Category_View(request):
    if request.method == 'POST':
        emp_no=request.query_params.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Tanishq Stock Matser", Submit=True).exists():
            serializer = Master_Counter_CategorySerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)
    elif request.method == 'GET':
        emp_no=request.query_params.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Tanishq Stock Matser", View=True).exists():
            master_counter_categories = Master_Counter_Category.objects.all()
            serializer = Master_Counter_CategorySerializer(master_counter_categories, many=True)
            return Response(serializer.data)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)
    elif request.method == 'PATCH':
        emp_no=request.query_params.get('Emp_No')
        id = request.query_params.get('ID')
        if not id:
            return Response({'error': 'ID parameter is required'}, status=status.HTTP_400_BAD_REQUEST)
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Tanishq Stock Matser", update=True).exists():
            try:
                category = Master_Counter_Category.objects.get(id=id)
            except Master_Counter_Category.DoesNotExist:
                return Response({'error': f'Master_Counter_Category with ID {id} not found'}, status=status.HTTP_404_NOT_FOUND)

            serializer = Master_Counter_CategorySerializer(category, data=request.data, partial=True)

            if serializer.is_valid():
                serializer.save()  # Save the changes
                return Response(serializer.data, status=status.HTTP_200_OK)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)


@api_view((['POST','GET','PATCH']))
def Master_Counter_Name_View(request):
    if request.method == 'POST':
        emp_no=request.query_params.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Tanishq Stock Matser", Submit=True).exists():
            data = request.data
            if 'Date' not in data:
                data['Date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
 
            serializer = Master_Counter_NameSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)
    elif request.method == 'GET':
        emp_no=request.query_params.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Tanishq Stock Matser", View=True).exists():
            master_counter_categories = Master_Counter_Name.objects.all()
            serializer = Master_Counter_NameSerializer(master_counter_categories, many=True)
            return Response(serializer.data)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)
@api_view(['GET'])
def get_employees_mj(request):
    if request.method == 'GET':
        data_info=office_details_emp.objects.filter(Division='Tanishq').exclude(Employee_Status='In Active').values('Emp_No','Emp_Name')
        return Response(list(data_info))


@api_view(['POST','PATCH','GET'])
def Ticket_For_Stock_View(request):
    if request.method == 'POST':
        emp_no=request.query_params.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Stock Entry", Submit=True).exists():
            data = request.data
            
            if 'Timestamp' not in data:
                data['Timestamp'] = datetime.now().strftime('%H:%M:%S') 
            if 'Date' not in data:
                data['Date'] = datetime.now().strftime('%Y-%m-%d') 
            
            serializer = Ticket_For_StockSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)
    elif request.method == 'PATCH':
        ticket_id = request.query_params.get('Ticket_ID')
        emp_nos = request.query_params.get('Emp_Nos')
        
        if permissions_on_the_methods.objects.filter(
            Emp_No=emp_nos, Screen_Name="Entry Approval", update=True
        ).exists():
            try:
                stock_entry = Ticket_For_Stock.objects.get(Ticket_ID=ticket_id)
            except Ticket_For_Stock.DoesNotExist:
                return Response({"error": "No stock entry found for the given Ticket_ID"}, 
                                status=status.HTTP_404_NOT_FOUND)
            
            # Update the entry using the provided data
            serializer = Ticket_For_StockSerializer(stock_entry, data=request.data, partial=True)
            
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN)
    
    elif request.method=='GET':
        emp_no=request.query_params.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Entry Approval", View=True).exists():
            stock_entries = Ticket_For_Stock.objects.all()
            serializer = Ticket_For_StockSerializer(stock_entries, many=True)
            return Response(serializer.data)
        else:
            return Response({"error": "Unauthorized access "}, status=status.HTTP_403_FORBIDDEN)


@api_view(['POST','GET','PATCH'])
def Coin_Entry_View(request):
    if request.method == 'POST':
        emp_no = request.data.get('Emp_No')
        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Stock Entry", Submit=True).exists():
            data = request.data
            
            if 'Timestamp' not in data:
                data['Timestamp'] = datetime.now().strftime('%H:%M:%S') 
            if 'Date' not in data:
                data['Date'] = datetime.now().strftime('%Y-%m-%d') 
            
            emp_no_in_data = data.get('Emp_No')
            if emp_no_in_data:
                existing_entry = Coins.objects.filter(
                    Emp_No=emp_no_in_data, 
                    Date=data['Date'],
                    Category=data['Category']
                ).filter(
                    Q(Emp_Request__isnull=True) | Q(Emp_Request="Rejected")
                ).exists()
                if existing_entry:
                    return Response({"error": "An entry for this employee and date already exists. Please raise a ticket."}, 
                                status=status.HTTP_409_CONFLICT)
            
            serializer = CoinEntrySerializer(data=data)
            
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN)

    elif request.method == 'GET':
        date = request.query_params.get('Date')  
        emp_no = request.query_params.get('Emp_No')
        if emp_no and date:
            try:
                latest_ids = (
                    Coins.objects.filter(Emp_No=emp_no, Date=date)
                    .values('Category')
                    .annotate(latest_id=Max('id'))
                    .values_list('latest_id', flat=True)
                )

                latest_entries = Coins.objects.filter(id__in=latest_ids)

                if latest_entries.exists():
                    serializer = CoinEntrySerializer(latest_entries, many=True)
                    return Response(serializer.data, status=status.HTTP_200_OK)
                else:
                    return Response({})
            
            except Exception as e:
                return Response({"error": f"An error occurred: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    elif request.method == 'PATCH':
        emp_no=request.query_params.get('Emp_No')
        date=request.query_params.get('Date')
        day=request.query_params.get('Day')  
        category=request.query_params.get('Category')  

        if emp_no and date and day and category :
            patched_values = request.data 
            try:
                stock_entry = Coins.objects.filter(
                    Emp_No=emp_no,
                    Date=date,
                    When=day,
                    Category=category
                ).latest('id')
            except Coins.DoesNotExist:
                return Response({"error": "No eligible record found to create a new entry."}, status=status.HTTP_404_NOT_FOUND)
            
            if stock_entry.Head_Status is not None:
                return Response({"error": "Cannot patch record as it is already approved by the head."}, status=status.HTTP_400_BAD_REQUEST)

            new_data = {field.name: getattr(stock_entry, field.name) for field in Coins._meta.fields}

            new_data.pop('id')
            new_data.update(patched_values)

            # Assign new timestamp for the new record
            new_data['Timestamp'] = now().time()
            new_data['patched'] = 'patched'

            # Create the new record
            new_stock_entry = Coins.objects.create(**new_data)
            new_stock_entry_data = {
                field.name: getattr(new_stock_entry, field.name) for field in Coins._meta.fields
            }
            

            return Response(
                new_stock_entry_data,
                status=status.HTTP_201_CREATED
            )
        
@api_view(['GET'])
def get_Counter_Names(request):
    if request.method == 'GET':
        counter_names = Master_Counter_Category.objects.exclude(Counter_Name='Coin').values_list('Counter_Name', flat=True)
        return Response({"Counter_Name":list(counter_names)})


@api_view(['GET'])
def Get_Master_Audit(request):
    if request.method == 'GET':
        data=Master_Audit.objects.all()
        serializer=Master_Audit_Serializer(data,many=True)
        return Response(serializer.data)

import random


class RandomPicker:
    def __init__(self, queryset, key_field):
        """Initialize with a queryset and the key field to retrieve."""
        self.key_field = key_field
        self.original_list = list(queryset.values_list(self.key_field, flat=True))
        self.remaining_list = self.original_list.copy()
        random.shuffle(self.remaining_list)  # Initial shuffle

    def get_next(self):
        """Return the next item without repetition until all are used, then reshuffle."""
        if not self.remaining_list:
            self.remaining_list = self.original_list.copy()
            random.shuffle(self.remaining_list)  # Reshuffle when exhausted
        
        return self.remaining_list.pop()  # Pick one item

# Lazy initialization to avoid database queries at import time
_employee_picker = None
_counter_picker = None

def _get_employee_picker():
    """Lazy initialization of employee_picker."""
    global _employee_picker
    if _employee_picker is None:
        _employee_picker = RandomPicker(
            EmployeeAuth.objects.filter(division="Tanishq", designation__icontains='RSO').exclude(Emp_Status="In Active"),
            "emp_id"
        )
    return _employee_picker

def _get_counter_picker():
    """Lazy initialization of counter_picker."""
    global _counter_picker
    if _counter_picker is None:
        _counter_picker = RandomPicker(
            Master_Counter_Category.objects.exclude(Counter_Name="Coin"),
            "Counter_Name"
        )
    return _counter_picker

# Usage
def get_assign_to(audit_date):
    """
    Get the next available employee in sequence who is not on leave for the given audit_date.
    Also, return the list of employees skipped due to leave.
    """
    skipped_employees = []  # Store employees who are on leave
    employee_picker = _get_employee_picker()

    for _ in range(len(employee_picker.original_list)):  # Prevent infinite loop
        assign_to = employee_picker.get_next()
        
        # Check if the employee is on leave for the given date
        if Leaves_Form.objects.filter(
            Emp_No=assign_to,
            From_Date__lte=audit_date,  
            To_Date__gte=audit_date   
        ).exists():
            skipped_employees.append(assign_to)  # Track skipped employees
        else:
            return assign_to, skipped_employees  # Return first available employee and skipped ones

    return None, skipped_employees  # If all employees are on leave

def get_random_counter():
    """Get a random counter ensuring fair distribution."""
    counter_picker = _get_counter_picker()
    return counter_picker.get_next()

from django.db.models import BooleanField, Case, When
@api_view(['POST','GET','PATCH'])
def Audit_Assign_Details_View(request):
    if request.method == 'POST':
        emp_no = request.query_params.get('Emp_No')

        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="MJ Audit Data", Submit=True).exists():
            data = request.data.copy()
            
            # Get Audit Date from request body
            audit_date = data.get('Audit_Date')
            if not audit_date:
                return Response({"message": "Audit date is required."}, status=status.HTTP_400_BAD_REQUEST)
            
            # Convert string date to a proper date object
            try:
                audit_date = datetime.strptime(audit_date, "%Y-%m-%d").date()
            except ValueError:
                return Response({"message": "Invalid date format. Use YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)

            # Get next available employee and list of skipped employees
            assign_to, skipped_employees = get_assign_to(audit_date)
            
            if assign_to:
                data['Assign_To'] = assign_to
            else:
                return Response({
                    "message": "No eligible employees available on the given date (all on leave).",
                    "Skipped_Employees": skipped_employees
                }, status=status.HTTP_400_BAD_REQUEST)

            counter_name = get_random_counter()
            if counter_name:
                data['Counter_Name'] = counter_name
            else:
                return Response({"message": "No counter categories found"}, status=status.HTTP_400_BAD_REQUEST)

            if 'Audit_Time' not in data or not data['Audit_Time']:
                data['Audit_Time'] = datetime.now().strftime('%H:%M:%S')
            if 'Postpone' not in data or not data['Postpone']:
                data['Postpone'] = 'No'
            if 'Postpone_Date' not in data or not data['Postpone_Date']:
                data['Postpone_Date'] = data.get('Audit_Date')

            serializer = Audit_Assign_Details_Serializer(data=data)  # Use modified data

            if serializer.is_valid():
                serializer.save()
                return Response({
                    "data": serializer.data,
                    "Skipped_Employees": skipped_employees  # Include skipped employees in response
                }, status=status.HTTP_201_CREATED)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({"message": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        emp_no=request.query_params.get('Emp_No')
        emp_nos=request.query_params.get('Emp_Nos')
        if emp_no:
            # Fetch all audits with their statuses
            all_audits = {
                audit.Audit_Date: audit
                for audit in Audit_Info.objects.all()
            }

            # Fetch postponed audit dates assigned to the employee
            postponed_audits = Audit_Assign_Details.objects.filter(
                Assign_To=emp_no,
                Postpone__isnull=False
            ).values('Assign_To', 'Postpone_Date','Counter_Name')

            missing_audits = []

            for entry in postponed_audits:
                postponed_date = entry['Postpone_Date']
                assign_to = entry['Assign_To']
                counter_name = entry['Counter_Name']
                
                # Check if the postponed date exists in Audit_Info
                if postponed_date in all_audits:
                    audit_data = all_audits[postponed_date]

                    # If Auditer_Status is NOT NULL, skip this date (don't add to Missing_Audits)
                    if audit_data.Auditer_Status is not None:
                        continue

                    # If audit exists and status is NULL, include full details
                    missing_audits.append({
                        "Audit_Date": postponed_date,
                        "Assign_To": assign_to,
                        "Counter_Name" : counter_name,
                        "Audit_Info": {
                            "Audit_Date": audit_data.Audit_Date,
                            "Audit_ID": audit_data.Audit_ID,
                            "Auditer_Name": audit_data.Auditer_Name,
                            "Auditer_No": audit_data.Auditer_No,
                            "Issues": audit_data.Issues,
                            "Auditer_Status": audit_data.Auditer_Status
                        }
                    })
                else:
                    # If Audit_Date not in Audit_Info, return only the date
                    missing_audits.append({"Audit_Date": postponed_date, "Assign_To": assign_to,"Counter_Name" : counter_name})

            return Response({"Missing_Audits": missing_audits} if missing_audits else {})
               
        else:
            if permissions_on_the_methods.objects.filter(Emp_No=emp_nos, Screen_Name="MJ Audit Data", View=True).exists():
                data=Audit_Assign_Details.objects.all()
                serializer=Audit_Assign_Details_Serializer(data,many=True)
                return Response(serializer.data)
            else:
                return Response({"message":"Unauthorized access"},status=status.HTTP_403_FORBIDDEN)
    if request.method == 'PATCH':
        emp_no = request.query_params.get('Emp_No')
        audit_id = request.query_params.get('Audit_ID')

        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="MJ Audit Assign", update=True).exists():
            try:
                data = Audit_Assign_Details.objects.get(Audit_ID=audit_id)
            except Audit_Assign_Details.DoesNotExist:
                return Response({"message": "Audit record not found"}, status=status.HTTP_404_NOT_FOUND)

            previous_assign_to = data.Assign_To
            previous_counter_name = data.Counter_Name

            serializer = Audit_Assign_Details_Serializer(data, data=request.data, partial=True)

            if serializer.is_valid():
                modified_data = {}

                # Capture previous values if changed
                if 'Assign_To' in request.data and request.data['Assign_To'] != previous_assign_to:
                    modified_data['Assign_To'] = previous_assign_to
                
                if 'Counter_Name' in request.data and request.data['Counter_Name'] != previous_counter_name:
                    modified_data['Counter_Name'] = previous_counter_name

                if modified_data:
                    modified_data['Timeline'] = datetime.now().strftime('%H:%M:%S')
                    modified_data['Date'] = datetime.now().date().isoformat()

                    # Store the modified data directly without a timestamp key
                    serializer.validated_data['Modified'] =(modified_data)

                # Set Audit_Time if missing
                if 'Audit_Time' not in request.data or not request.data['Audit_Time']:
                    serializer.validated_data['Audit_Time'] = datetime.now().strftime('%H:%M:%S')

                # Handle Postpone logic
                if request.data.get('Postpone') == 'No':
                    serializer.validated_data['Postpone_Date'] = data.Audit_Date

                serializer.save()
                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({"message": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN)
            
@api_view(['POST','GET','PATCH'])
def Get_Audit_Assign_Details(request):
    if request.method == 'POST':
        emp_no = request.query_params.get('Emp_No')

        if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="MJ Audit", Submit=True).exists():
            # Extract Auditer_No and Audit_Date from request data
            auditer_no = request.data.get('Auditer_No')
            audit_date = request.data.get('Audit_Date')

            # Fetch the Audit_ID from audit_assign_details based on Auditer_No and Audit_Date
            audit_assignment = Audit_Assign_Details.objects.filter(Assign_To=auditer_no, Postpone_Date=audit_date).first()
            
            if audit_assignment:
                audit_id = audit_assignment.Audit_ID  # Assuming Audit_ID is a field in audit_assign_details
                counter_name = audit_assignment.Counter_Name  # Assuming Audit_ID is a field in audit_assign_details

                # Include Audit_ID in the request data
                updated_data = request.data.copy()
                updated_data['Audit_ID'] = audit_id
                updated_data['Counter_Name'] = audit_id
                updated_data['Counter_Name'] = counter_name

                if 'Timeline' not in updated_data or not updated_data['Timeline']:
                    updated_data['Timeline'] = datetime.now().strftime('%H:%M:%S')

                serializer = Audit_Info_Serializer(data=updated_data)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_201_CREATED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            
            return Response({"message": "Audit assignment not found"}, status=status.HTTP_404_NOT_FOUND)
        
        return Response({"message": "Unauthorized access"}, status=status.HTTP_403_FORBIDDEN)
    
    if request.method == 'GET':
        emp_no=request.query_params.get('Emp_No')
        emp_nos=request.query_params.get('Emp_Nos')
        if emp_no:
            if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="MJ Audit", View=True).exists():
                if emp_no:
                    data=Audit_Info.objects.filter(Auditer_No=emp_no)
                    serializer=Audit_Info_Serializer(data,many=True)
                    return Response(serializer.data)
                else:
                    return Response({"message":"Emp_No is required"},status=status.HTTP_403_FORBIDDEN)
            else:
                return Response({"message":"Unauthorized access"},status=status.HTTP_403_FORBIDDEN)
        else:
            if permissions_on_the_methods.objects.filter(Emp_No=emp_nos, Screen_Name="MJ Audit Data", View=True).exists():
                data=Audit_Info.objects.all()
                serializer=Audit_Info_Serializer(data,many=True)
                return Response(serializer.data)
            else:
                return Response({"message":"Unauthorized access"},status=status.HTTP_403_FORBIDDEN)
            
    if request.method == 'PATCH':
        emp_nos=request.query_params.get('Emp_Nos')       
        emp_no=request.query_params.get('Emp_No')
        audit_id=request.query_params.get('Audit_ID')
        if emp_no:
            if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="MJ Audit", update=True).exists():
                data=Audit_Info.objects.get(Audit_ID=audit_id)
                serializer=Audit_Info_Serializer(data,data=request.data,partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"message":"Unauthorized access"},status=status.HTTP_403_FORBIDDEN)
        else:
            if permissions_on_the_methods.objects.filter(Emp_No=emp_nos, Screen_Name="MJ Audit Data", update=True).exists():
                data=Audit_Info.objects.get(Audit_ID=audit_id)
                serializer=Audit_Info_Serializer(data,data=request.data,partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({"message":"fghj access"},status=status.HTTP_403_FORBIDDEN)

@api_view(['GET'])
def Stock_summary_view(request):
    if request.method == 'GET':
        today = date.today()

        # Get query parameters
        query_date1 = request.query_params.get('Date', str(today))
        query_date2 = request.query_params.get('Date2', None)
        query_when1 = request.query_params.getlist('When')  # Supports multiple When values
        query_when2 = request.query_params.getlist('When2')  # Supports multiple When2 values

        try:
            all_categories_data = Master_Counter_Category.objects.filter().exclude(Counter_Name='Coin')

            all_categories = []
            for category_data in all_categories_data:
                category_list = category_data.Category  
                if isinstance(category_list, list):
                    all_categories.extend(category_list)  

            all_categories = list(set(all_categories))

            # Define function to fetch stock data for a specific date and a list of When values
            def get_stock_data(date, whens):
                date_results = {}

                for when in whens:
                    stock_filter = {'Date': date, 'When': when}
                    
                    # Get the latest stock entries for the specified date and when
                    latest_entries = (
                        StockEntry.objects.filter(**stock_filter)
                        .values('Category','Counter_Name')  
                        .annotate(latest_id=Max('id')) 
                    )

                    latest_ids = [entry['latest_id'] for entry in latest_entries]
                    stock_entries = StockEntry.objects.filter(id__in=latest_ids)

                    # Initialize totals for each category
                    category_totals = {category: {
                        "Gold_Plain": 0,
                        "Gold_Studded": 0,
                        "Platinum_Plain": 0,
                        "Platinum_Studded": 0,
                        "Plain_Jewellery_With_Stones": 0,
                        "Studded_Color_Stones": 0,
                        "MIA_Studded": 0,
                        "MIA_Plain": 0,
                        "CZ_Jewellery": 0,
                        "MIA_Color_Stones": 0,
                    } for category in all_categories}

                    # Populate totals based on stock entries
                    for entry in stock_entries:
                        category = entry.Category
                        if category in category_totals:
                            category_totals[category]["Gold_Plain"] += entry.Gold_Plain or 0
                            category_totals[category]["Gold_Studded"] += entry.Gold_Studded or 0
                            category_totals[category]["Platinum_Plain"] += entry.Platinum_Plain or 0
                            category_totals[category]["Platinum_Studded"] += entry.Platinum_Studded or 0
                            category_totals[category]["Plain_Jewellery_With_Stones"] += entry.Plain_Jewellery_With_Stones or 0
                            category_totals[category]["Studded_Color_Stones"] += entry.Studded_Color_Stones or 0
                            category_totals[category]["MIA_Studded"] += entry.MIA_Studded or 0
                            category_totals[category]["MIA_Plain"] += entry.MIA_Plain or 0
                            category_totals[category]["CZ_Jewellery"] += entry.CZ_Jewellery or 0
                            category_totals[category]["MIA_Color_Stones"] += entry.MIA_Color_Stones or 0

                    # Store results for this specific "when"
                    date_results[when] = category_totals

                return date_results

            # Fetch data for Date1 and its multiple When values
            response_data = {}
            if query_date1:
                response_data[query_date1] = get_stock_data(query_date1, query_when1)

            # Fetch data for Date2 (if provided) and its multiple When values
            if query_date2:
                if query_date2 not in response_data:
                    response_data[query_date2] = get_stock_data(query_date2, query_when2)
                else:
                    # Merge results if Date1 and Date2 are the same
                    date2_data = get_stock_data(query_date2, query_when2)
                    for when, data in date2_data.items():
                        response_data[query_date2][when] = data

            # Fetch all available dates with their "When" values
            available_dates = (
                StockEntry.objects.values('Date')
                .distinct()
                .order_by('Date')
            )

            date_when = {}
            for date_entry in available_dates:
                date_value = date_entry['Date']
                distinct_when = StockEntry.objects.filter(Date=date_value).values('When').distinct()
                date_when[str(date_value)] = [entry['When'] for entry in distinct_when]

            return Response({
                "data": response_data,
                "date_when": date_when
            })

        except ObjectDoesNotExist:
            return Response({"detail": "No stock entry found for the specified date(s) and when(s)."}, status=404)

@api_view(['GET'])
def Coins_summary_view(request):
    if request.method == 'GET':
        today = date.today()

        # Get query parameters
        query_date1 = request.query_params.get('Date', str(today))
        query_date2 = request.query_params.get('Date2', None)
        query_when1 = request.query_params.getlist('When')  # Supports multiple When values
        query_when2 = request.query_params.getlist('When2')  # Supports multiple When2 values

        try:
            all_categories_data = Master_Counter_Category.objects.filter(Counter_Name='Coin')

            all_categories = []
            for category_data in all_categories_data:
                category_list = category_data.Category  
                if isinstance(category_list, list):
                    all_categories.extend(category_list)  

            all_categories = list(set(all_categories))

            # Define function to fetch stock data for a specific date and a list of When values
            def get_coins_data(date, whens):
                date_results = {}

                for when in whens:
                    coins_filter = {'Date': date, 'When': when}
                    
                    # Get the latest coins entries for the specified date and when
                    latest_entries = (
                        Coins.objects.filter(**coins_filter)
                        .values('Category')  
                        .annotate(latest_id=Max('id')) 
                    )

                    latest_ids = [entry['latest_id'] for entry in latest_entries]
                    coins_entries = Coins.objects.filter(id__in=latest_ids)

                    # Initialize totals for each category
                    category_totals = {category: {
                        "One_gms": 0,
                        "Two_gms": 0,
                        "Four_gms": 0,
                        "Five_gms": 0,
                        "Eight_gms": 0,
                        "Ten_gms": 0,
                        "Twenty_Five_gms": 0,
                        "Twenty_gms": 0,
                        "Fifty_gms": 0,
                        "Hunder_gms": 0,
                    } for category in all_categories}

                    # Populate totals based on coins entries
                    for entry in coins_entries:
                        category = entry.Category
                        if category in category_totals:
                            category_totals[category]["One_gms"] = entry.One_gms or 0
                            category_totals[category]["Two_gms"] = entry.Two_gms or 0
                            category_totals[category]["Four_gms"] = entry.Four_gms or 0
                            category_totals[category]["Five_gms"] = entry.Five_gms or 0
                            category_totals[category]["Eight_gms"] = entry.Eight_gms or 0
                            category_totals[category]["Ten_gms"] = entry.Ten_gms or 0
                            category_totals[category]["Twenty_Five_gms"] = entry.Twenty_Five_gms or 0
                            category_totals[category]["Twenty_gms"] = entry.Twenty_gms or 0
                            category_totals[category]["Fifty_gms"] = entry.Fifty_gms or 0
                            category_totals[category]["Hunder_gms"] = entry.Hunder_gms or 0

                    # Store results for this specific "when"
                    date_results[when] = category_totals

                return date_results

            # Fetch data for Date1 and its multiple When values
            response_data = {}
            if query_date1:
                response_data[query_date1] = get_coins_data(query_date1, query_when1)

            # Fetch data for Date2 (if provided) and its multiple When values
            if query_date2:
                if query_date2 not in response_data:
                    response_data[query_date2] = get_coins_data(query_date2, query_when2)
                else:
                    # Merge results if Date1 and Date2 are the same
                    date2_data = get_coins_data(query_date2, query_when2)
                    for when, data in date2_data.items():
                        response_data[query_date2][when] = data

            # Fetch all available dates with their "When" values
            available_dates = (
                Coins.objects.values('Date')
                .distinct()
                .order_by('Date')
            )

            date_when = {}
            for date_entry in available_dates:
                date_value = date_entry['Date']
                distinct_when = Coins.objects.filter(Date=date_value).values('When').distinct()
                date_when[str(date_value)] = [entry['When'] for entry in distinct_when]

            return Response({
                "data": response_data,
                "date_when": date_when
            })

        except ObjectDoesNotExist:
            return Response({"detail": "No Coins entry found for the specified date(s) and when(s)."}, status=404)
        
@api_view(['POST','GET','PATCH'])
def Mj_Sales_Form_View(request):
    if request.method=="POST":
        try:
            data = request.data.copy()
            if 'Timeline' not in data or not data['Timeline']:
                data['Timeline'] = datetime.now().strftime('%H:%M:%S')
            serializer = Mj_Sales_Form_View_Serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except ValueError as ve:
            return Response({"error": str(ve)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": f"Internal Server Error: {str(e)}"}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'GET':
        
        sale_id=request.query_params.get('Sale_ID')
        emp_no=request.query_params.get('Emp_No')
        status_view=request.query_params.get('Status')
        if sale_id and emp_no:
            info = Mj_Sales_Form.objects.filter(Sale_ID=sale_id,Emp_No=emp_no)
            data = Mj_Sales_Form_View_Serializer(info, many=True).data

            # Remove null values from each dictionary in the response
            cleaned_data = [
                {key: value for key, value in entry.items() if value is not None}
                for entry in data
            ]

            return Response(cleaned_data, status=status.HTTP_200_OK)
        elif status_view and emp_no:
            info=Mj_Sales_Form.objects.filter(Emp_No=emp_no,Completed_Status__isnull=True).values('Sale_ID','Emp_No','Emp_Name','Section1_Date','Section3_Customer_Name','Completed_Status')
            return Response(list(info), status=status.HTTP_200_OK)
        elif emp_no:
            info=Mj_Sales_Form.objects.filter(Emp_No=emp_no).values(
                'Sale_ID','Emp_No','Emp_Name','Section1_Date',
                'Section3_Customer_Name','Completed_Status'
            ).order_by('-id')
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(list(info), request)
            return paginator.get_paginated_response(paginated_queryset)
        
        else:
            start_date = request.query_params.get('Start_Date')
            end_date = request.query_params.get('End_Date')
            search = request.query_params.get('Search', '').strip()

            filters = Q(Completed_Status='Completed')

            if start_date:
                filters &= Q(Section1_Date__gte=parse_date(start_date))
            if end_date:
                filters &= Q(Section1_Date__lte=parse_date(end_date))

            if search:
                filters &= (
                    Q(Sale_ID__icontains=search) |
                    Q(Emp_No__icontains=search) |
                    Q(Emp_Name__icontains=search) |
                    Q(Section3_Customer_Name__icontains=search)
                )

            info = Mj_Sales_Form.objects.filter(filters).values(
                'Sale_ID', 'Emp_No', 'Emp_Name', 'Section1_Date',
                'Section3_Customer_Name', 'Completed_Status'
            ).order_by('-id')

            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(list(info), request)
            return paginator.get_paginated_response(paginated_queryset)
        # elif emp_no:
        #     info=Mj_Sales_Form.objects.filter(Emp_No=emp_no).exclude(Completed_Status="Completed").values('Sale_ID','Emp_No','Emp_Name','Section1_Date','Section3_Customer_Name','Completed_Status')
        #     return Response(list(info), status=status.HTTP_200_OK)
        
    elif request.method =='PATCH':
        emp_no=request.query_params.get('Emp_No')
        sale_id=request.query_params.get('Sale_ID')
        if emp_no and sale_id:
            data=Mj_Sales_Form.objects.get(Emp_No=emp_no,Sale_ID=sale_id)
            serializer=Mj_Sales_Form_View_Serializer(data,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error':'Emp_No and Sale_ID is required'})


from collections import defaultdict

@api_view(['GET'])
def get_master_mj_sales(request):
    if request.method == 'GET':
        master_mj_sales = Master_Of_Mj_Sales.objects.all()
        serializer = Master_Of_Mj_Sales_Serializer(master_mj_sales, many=True)

        column_wise_data = defaultdict(list)
        for record in serializer.data:
            for key, value in record.items():
                if key != "id" and value is not None:  
                    column_wise_data[key].append(value)

        return Response(column_wise_data)





@api_view(['GET'])
def get_address(request):
    search_term = request.GET.get('search', '')  # Get the search term

    if not search_term:
        return Response({"error": "Please provide a 'search' parameter."}, status=400)

    # Construct a Q object to search across all fields
    query = Q(Area_Name__icontains=search_term) | Q(PIN_Code__icontains=search_term) | Q(District__icontains=search_term) | \
            Q(State_Name__icontains=search_term) | Q(Latitude__icontains=search_term) | Q(Longitude__icontains=search_term) | \
            Q(City__icontains=search_term)

    # Perform the search
    matching_addresses = Address_Details.objects.filter(query)

    if matching_addresses.exists():
        return Response([
            {
                "Area_Name": obj.Area_Name,
                "PIN_Code": obj.PIN_Code,
                "District": obj.District,
                "State_Name": obj.State_Name,
                "Latitude": obj.Latitude,
                "Longitude": obj.Longitude,
                "City": obj.City
            }
            for obj in matching_addresses
        ])

    return Response({"message": "No address found matching the search criteria."}, status=404)


@api_view(["GET"])
def get_stock_entries(request):
    query_date = request.GET.get("Date", date.today().strftime("%Y-%m-%d"))
    query_when = request.GET.get("When")

    master_data = Master_Counter_Category.objects.exclude(Counter_Name='Coin')
    expected_counters = {
        obj.Counter_Name: set(obj.Category)  
        for obj in master_data
    }

    stock_query = StockEntry.objects.filter(Date=query_date).values_list("Counter_Name", "When", "Category")
    if query_when:
        stock_query = stock_query.filter(When=query_when)

    stock_data = defaultdict(set)
    for counter_name, when, category in stock_query:
        stock_data[(counter_name, when)].add(category)

    missing_entries = defaultdict(lambda: {"Category": set()})

    for counter, categories in expected_counters.items():
        shifts_to_check = [query_when] if query_when else ["Morning", "Night"]

        for shift in shifts_to_check:
            existing_categories = stock_data.get((counter, shift), set())
    
            for category in categories - existing_categories:
                if counter == "Fingerring Counter" and category == "Coin":
                    coin_exists = Coins.objects.filter(Date=query_date, When=shift).exists()
                    if coin_exists:
                        continue  

                entry = missing_entries.setdefault(
                    (counter, shift),
                    {"Counter_Name": counter, "Missing_When": shift, "Category": set()}
                )
                entry["Category"].add(category)

    formatted_response = [
        {**value, "Category": list(value["Category"])}
        for value in missing_entries.values()
    ]

    return Response({"missing_entries": formatted_response})

from rest_framework.pagination import PageNumberPagination
import math, re

class CustomPagination(PageNumberPagination):
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data, batch_date=None):
        page_size = self.get_page_size(self.request)
        total_records = self.page.paginator.count
        total_pages = math.ceil(total_records / page_size) if page_size else 0

        response_data = {
            'count': total_records,
            'total_pages': total_pages,
        }

        if batch_date is not None:
            response_data['batch_date'] = batch_date
        response_data['results'] = data

        return Response(response_data, status=status.HTTP_200_OK)



@api_view(['POST', 'GET'])
def mj_customer_purple(request):
    if request.method == 'POST' and 'file' in request.FILES:
        uploaded_file = request.FILES['file']
        if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
            try:
                # Save uploaded file temporarily
                file_name = f"temp_customer_import_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{uploaded_file.name}"
                file_path = default_storage.save(file_name, ContentFile(uploaded_file.read()))
                full_file_path = default_storage.path(file_path)
                
                # Use utility function for import
                result = import_customer_excel(full_file_path, batch_size=1000)
                
                # Clean up temporary file
                if default_storage.exists(file_path):
                    default_storage.delete(file_path)
                
                if result['success']:
                    if result['error_count'] > 0:
                        message = f"Excel file imported with {result['success_count']} successful records and {result['error_count']} errors"
                    else:
                        message = f"Excel file imported successfully with {result['success_count']} records"
                    return Response({'message': message})
                else:
                    return Response({'error': result.get('error', 'Import failed')}, status=status.HTTP_400_BAD_REQUEST)
                    
            except Exception as e:
                # Clean up file if it exists
                try:
                    if 'file_path' in locals() and default_storage.exists(file_path):
                        default_storage.delete(file_path)
                except:
                    pass
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
    
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        search_query = request.query_params.get('search')  # <-- Added search param

        try:
            # Get the most recent Uploaded_Date (timezone-aware)
            latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
            if not latest_row:
                return Response({'message': 'No customer data found'}, status=status.HTTP_404_NOT_FOUND)
            
            latest_date = latest_row.Uploaded_Date.date()
            print(f"Latest date: {latest_date}")
            
            # Base queryset for that date
            last_batch = MJ_Customer_Purple.objects.filter(
                Uploaded_Date__gte=datetime.combine(latest_date, datetime.min.time()),
                Uploaded_Date__lte=datetime.combine(latest_date, datetime.max.time())
            ).order_by('id')

            # Filter by employee number
            if emp_no:
                last_batch = last_batch.filter(RSO_No=emp_no)
                print(f"Filtered by Emp_No={emp_no}. Count: {last_batch.count()}")

            # Apply search filters
            if search_query:
                last_batch = last_batch.filter(
                    Q(Encircle_Id__icontains=search_query) |
                    Q(Customer_Name__icontains=search_query) |
                    Q(Mobile_No__icontains=search_query) |
                    Q(RSO_Name__icontains=search_query) |
                    Q(RSO_No__icontains=search_query)
                )

            if not last_batch.exists():
                return Response({
                    'message': 'No records found for the specified criteria',
                    'latest_date': latest_date,
                    'emp_no': emp_no,
                    'search': search_query
                }, status=status.HTTP_404_NOT_FOUND)

            # Paginate
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(last_batch, request)
            serializer = MJ_Customer_Purple_Serializer(paginated_queryset, many=True)
            
            return paginator.get_paginated_response(serializer.data, latest_date)

        except Exception as e:
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # if request.method == 'GET':
    #     emp_no = request.query_params.get('Emp_No')
        
    #     try:
    #         # Get the most recent Uploaded_Date (timezone-aware)
    #         latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
    #         if not latest_row:
    #             return Response({'message': 'No customer data found'}, status=status.HTTP_404_NOT_FOUND)
            
    #         latest_date = latest_row.Uploaded_Date.date()
    #         print(f"Latest date: {latest_date}")
            
    #         # Get records uploaded on that date (timezone-safe comparison)
    #         last_batch = MJ_Customer_Purple.objects.filter(
    #             Uploaded_Date__gte=datetime.combine(latest_date, datetime.min.time()),
    #             Uploaded_Date__lte=datetime.combine(latest_date, datetime.max.time())
    #         ).order_by('id')

    #         if emp_no:
    #             last_batch = last_batch.filter(RSO_No=emp_no)
    #             print(f"Filtered by Emp_No={emp_no}. Count: {last_batch.count()}")
            
    #         if not last_batch.exists():
    #             return Response({
    #                 'message': 'No records found for the specified criteria',
    #                 'latest_date': latest_date,
    #                 'emp_no': emp_no
    #             }, status=status.HTTP_404_NOT_FOUND)
            
    #         # Directly paginate the queryset instead of converting to list
    #         paginator = CustomPagination()
    #         paginated_queryset = paginator.paginate_queryset(last_batch, request)
    #         serializer = MJ_Customer_Purple_Serializer(paginated_queryset, many=True)
            
    #         return paginator.get_paginated_response(serializer.data, latest_date)
            
    #     except Exception as e:
    #         print(f"Error: {str(e)}", exc_info=True)
    #         return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

    
import json
from datetime import timedelta
from django.utils import timezone
@api_view(['GET', 'POST','PATCH'])
def purple_cust_feedback(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')

        if not emp_no:
            return Response({'error': 'Emp_No is required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            today = timezone.localtime(timezone.now()).date()

            feedback_today = MJ_Customer_Purple_Feedback.objects.filter(
                Updated_Date__date=today
            ).values_list('Encircle_Id', flat=True)

            latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
            if not latest_row:
                return Response({'message': 'No customer data found'}, status=status.HTTP_404_NOT_FOUND)

            latest_date = latest_row.Uploaded_Date.date()
            from django.utils.timezone import make_aware

            start_datetime = make_aware(datetime.combine(latest_date, time.min))
            end_datetime = make_aware(datetime.combine(latest_date, time.max))

            last_batch = MJ_Customer_Purple.objects.filter(
                Uploaded_Date__range=(start_datetime, end_datetime)
            ).order_by('id')

            if permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="MJ Follow-up Entry", All_View=True).exists():
                customers = last_batch.all().exclude(
                    Encircle_Id__in=feedback_today
                )
            else:
                customers = last_batch.filter(
                    RSO_No=emp_no
                ).exclude(
                    Encircle_Id__in=feedback_today
                )

            filtered_customers = []

            for cust in customers:
                match_found = False
                matched_fields = set()

                for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
                    date_field = getattr(cust, field_name)
                    if date_field:
                        try:
                            adjusted_date = date_field.replace(year=today.year)
                        except ValueError:
                            adjusted_date = date_field.replace(year=today.year, day=28)

                        delta_days = abs((adjusted_date - today).days)
                        if delta_days <= 21:
                            matched_fields.add(field_name)
                            match_found = True

                if match_found:
                    future_followup_exists = MJ_Customer_Purple_Feedback.objects.filter(
                        Encircle_Id=cust.Encircle_Id,
                        Next_Follow_Up__gt=today
                    ).exists()

                    if future_followup_exists:
                        continue

                    update_dict = {}
                    try:
                        update_dict = json.loads(cust.Update) if isinstance(cust.Update, str) else (cust.Update or {})
                    except Exception as e:
                        print(f"⚠️ Failed to parse Update field for Encircle_ID {cust.Encircle_Id}: {e}")

                    year_str = str(today.year)
                    existing_events = set()

                    if year_str in update_dict:
                        for record in update_dict[year_str]:
                            if isinstance(record, dict):
                                events = [e.strip() for e in record.get("events", "").split(",") if e.strip()]
                                existing_events.update(events)

                    if matched_fields.issubset(existing_events):
                        continue

                    filtered_customers.append(cust)


            encircle_ids = [c.Encircle_Id for c in filtered_customers]

            all_feedbacks = MJ_Customer_Purple_Feedback.objects.filter(
                RSO_No=emp_no,
                Encircle_Id__in=encircle_ids,
            ).values('Encircle_Id', 'Updated_Date', 'Remarks')

            remarks_map = defaultdict(list)
            for fb in all_feedbacks:
                remark = fb.get('Remarks')
                updated_date = fb.get('Updated_Date')
                if remark and updated_date:
                    formatted_date = updated_date.strftime("%Y-%m-%d")
                    remarks_map[fb['Encircle_Id']].append(f"{formatted_date}: {remark}")

            customer_data = []

            for c in filtered_customers:
                data = {
                    'Store_Code': c.Store_Code,
                    'Encircle_Id': c.Encircle_Id,
                    'Customer_Name': c.Customer_Name,
                    'Mobile_No': c.Mobile_No,
                    'RSO_No': c.RSO_No,
                    'RSO_Name': c.RSO_Name,
                    'Deep_Purple': c.Deep_Purple,
                    'LTV': c.LTV,
                    'Birthday': c.Birthday,
                    'Anniversary': c.Anniversary,
                    'Spouse_Birthday': c.Spouse_Birthday,
                    'Base': c.Base,
                    'Status': c.Status,
                    'Update': c.Update,
                    'Transacted_Value': c.Transacted_Value,
                    'Remarks': " | ".join(remarks_map.get(c.Encircle_Id, []))
                }
                customer_data.append(data)

            return Response({
                'customers': customer_data,
                'total_count': len(customer_data),
                'date': today
            }, status=status.HTTP_200_OK)
        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    # if request.method == 'GET':
    #     emp_no = request.query_params.get('Emp_No')
    #     # print(f"🔍 Received Emp_No: {emp_no}")

    #     if not emp_no:
    #         # print("Emp_No is missing in request")
    #         return Response({'error': 'Emp_No is required'}, status=status.HTTP_400_BAD_REQUEST)

    #     try:
    #         today = timezone.localtime(timezone.now()).date()
    #         # print(f"Today's date (server timezone): {today}")

    #         # Get Encircle IDs that already have feedback today
    #         feedback_today = MJ_Customer_Purple_Feedback.objects.filter(
    #             RSO_No=emp_no,
    #             Updated_Date__date=today
    #         ).values_list('Encircle_Id', flat=True)
    #         # print(f"Feedback already submitted today (Encircle_IDs): {list(feedback_today)}")

    #         # Get latest uploaded row
    #         latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
    #         if not latest_row:
    #             # print(" No data found in MJ_Customer_Purple")
    #             return Response({'message': 'No customer data found'}, status=status.HTTP_404_NOT_FOUND)

    #         latest_date = latest_row.Uploaded_Date.date()
    #         # print(f"Latest uploaded date: {latest_date}")

    #         # Optional: Check datetime range filtering
    #         from django.utils.timezone import make_aware
    #         from datetime import datetime, time

    #         start_datetime = make_aware(datetime.combine(latest_date, time.min))
    #         end_datetime = make_aware(datetime.combine(latest_date, time.max))
    #         # print(f"Date range: {start_datetime} to {end_datetime}")

    #         # Records uploaded on the latest upload date
    #         last_batch = MJ_Customer_Purple.objects.filter(
    #             Uploaded_Date__range=(start_datetime, end_datetime)
    #         ).order_by('id')
    #         # print(f"Total records in last batch: {last_batch.count()}")

    #         # Filter by Emp_No and exclude those with feedback already
    #         customers = last_batch.filter(
    #             RSO_No=emp_no
    #         ).exclude(
    #             Encircle_Id__in=feedback_today
    #         )
    #         # print(f"Customers matching Emp_No and not yet given feedback: {customers.count()}")

    #         filtered_customers = []

    #         for cust in customers:
    #             match_found = False
    #             matched_fields = set()

    #             for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
    #                 date_field = getattr(cust, field_name)
    #                 if date_field:
    #                     try:
    #                         adjusted_date = date_field.replace(year=today.year)
    #                     except ValueError:
    #                         adjusted_date = date_field.replace(year=today.year, day=28)

    #                     delta_days = abs((adjusted_date - today).days)
    #                     if delta_days <= 21:
    #                         matched_fields.add(field_name)
    #                         match_found = True

    #             if match_found:
    #                 future_followup_exists = MJ_Customer_Purple_Feedback.objects.filter(
    #                     Encircle_Id=cust.Encircle_Id,
    #                     RSO_No=emp_no,
    #                     Next_Follow_Up__gt=today
    #                 ).exists()

    #                 if future_followup_exists:
    #                     continue  # Skip this customer

    #                 update_dict = {}
    #                 try:
    #                     update_dict = json.loads(cust.Update) if isinstance(cust.Update, str) else (cust.Update or {})
    #                 except Exception as e:
    #                     print(f"⚠️ Failed to parse Update field for Encircle_ID {cust.Encircle_Id}: {e}")

    #                 year_str = str(today.year)
    #                 existing_events = set()

    #                 if year_str in update_dict:
    #                     for record in update_dict[year_str]:
    #                         if isinstance(record, dict):
    #                             events = [e.strip() for e in record.get("events", "").split(",") if e.strip()]
    #                             existing_events.update(events)

    #                 if matched_fields.issubset(existing_events):
    #                     continue

    #                 filtered_customers.append(cust)

    #         # print(f"Total filtered customers: {len(filtered_customers)}")

    #         # Prepare response data
    #         customer_data = [
    #             {
    #                 'Store_Code': c.Store_Code,
    #                 'Encircle_Id': c.Encircle_Id,
    #                 'Customer_Name': c.Customer_Name,
    #                 'Mobile_No': c.Mobile_No,
    #                 'RSO_No': c.RSO_No,
    #                 'RSO_Name': c.RSO_Name,
    #                 'Deep_Purple': c.Deep_Purple,
    #                 'LTV': c.LTV,
    #                 'Birthday': c.Birthday,
    #                 'Anniversary': c.Anniversary,
    #                 'Spouse_Birthday': c.Spouse_Birthday,
    #                 'Base': c.Base,
    #                 'Status': c.Status,
    #                 'Update': c.Update,
    #                 'Transacted_Value': c.Transacted_Value
    #             }
    #             for c in filtered_customers
    #         ]

    #         return Response({
    #             'customers': customer_data,
    #             'total_count': len(customer_data),
    #             'date': today
    #         }, status=status.HTTP_200_OK)

    #     except Exception as e:
    #         import traceback
    #         # print(f"Exception occurred: {e}")
    #         traceback.print_exc()
    #         return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    
    
    elif request.method == 'PATCH':
        encircle_id = request.query_params.get('Encircle_Id')
        if not encircle_id:
            return Response({"error": "Encircle_Id is required."}, status=status.HTTP_400_BAD_REQUEST)

        try:
            customer = MJ_Customer_Purple.objects.get(Encircle_Id=encircle_id)
        except MJ_Customer_Purple.DoesNotExist:
            return Response({"error": "Customer not found."}, status=status.HTTP_404_NOT_FOUND)

        current_data = customer.Update or {}
        new_data = request.data.get('Update')

        if not isinstance(new_data, dict):
            return Response({"error": "'Update' must be a dictionary."}, status=status.HTTP_400_BAD_REQUEST)

        for year, new_entry in new_data.items():
            if not isinstance(new_entry, dict):
                return Response({"error": f"Update for year {year} must be a dictionary."}, status=status.HTTP_400_BAD_REQUEST)

            # Ensure current_data[year] is a list
            if year not in current_data or not isinstance(current_data.get(year), list):
                current_data[year] = []

            # Append the new entry
            current_data[year].append(new_entry)

        customer.Update = current_data
        customer.save()

        return Response({"message": "Update appended successfully."}, status=status.HTTP_200_OK)
    
    elif request.method == 'POST':
        try:
            data = request.data
            
            # Required fields validation
            required_fields = ['Store_Code', 'Encircle_Id', 'Customer_Name', 'Mobile_No', 'RSO_No', 'Event', 'Remarks']
            for field in required_fields:
                if not data.get(field):
                    return Response({'error': f'{field} is required'}, status=status.HTTP_400_BAD_REQUEST)
            
            # Get RSO_Name from RSO_No
            rso_name = ''
            try:
                rso = EmployeeAuth.objects.filter(emp_id=data.get('RSO_No')).first()
                if rso:
                    rso_name = rso.name
            except:
                pass
            
            # Determine Event_Date based on Event type
            event_date = None
            if data.get('Event'):
                # Get the original customer data to find the event date
                try:
                    customer = MJ_Customer_Purple.objects.filter(
                        Encircle_Id=data.get('Encircle_Id'),
                        Mobile_No=data.get('Mobile_No')
                    ).first()
                    
                    if customer:
                        event_type = data.get('Event').lower()
                        if 'birthday' in event_type:
                            event_date = customer.Birthday
                        elif 'anniversary' in event_type:
                            event_date = customer.Anniversary
                        elif 'spouse' in event_type:
                            event_date = customer.Spouse_Birthday
                except:
                    pass
            
            # Create feedback record
            MJ_Customer_Purple_Feedback.objects.create(
                Store_Code=data.get('Store_Code'),
                Encircle_Id=data.get('Encircle_Id'),
                Customer_Name=data.get('Customer_Name'),
                Mobile_No=data.get('Mobile_No'),
                RSO_No=data.get('RSO_No'),
                RSO_Name=rso_name,
                Event=data.get('Event'),
                Event_Date=event_date,
                Remarks=data.get('Remarks'),
                Next_Follow_Up=data.get('Next_Follow_Up'),
                Feedback_Rso_No=data.get('Feedback_Rso_No')
                # Updated_Date=datetime.now()
            )
            
            return Response({
                'message': 'Customer feedback submitted successfully',
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            return Response({
                'error': f'Failed to submit feedback: {str(e)}'
            }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['POST','GET','PATCH'])
def Pending_Payments_View(request):
    if request.method == 'POST':
        if 'file' in request.FILES:
            uploaded_file = request.FILES['file']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_payment_pending_excel(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
    # if request.method == 'POST':
    #     try:
    #         data = request.data.copy()
    #         if 'Created_At' not in data:
    #             data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    #         serializer = Pending_Payments_Serializer(data=data)
    #         if serializer.is_valid():
    #             serializer.save()
    #             return Response(serializer.data, status=status.HTTP_201_CREATED)
    #         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    #     except Exception as e:
    #         return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'PATCH':
        uniq_id = request.data.get('Uniq_Id')
        installment_dates = request.data.get('Installment_Dates')
        status_value = request.data.get('Status')
        on_value = request.data.get('On')
        created_by = request.data.get('Created_By')
        created_at = request.data.get('Created_At')

        if not all([uniq_id, installment_dates, status_value, on_value,created_by,created_at]):
            return Response({"error": "All fields are required."}, status=status.HTTP_400_BAD_REQUEST)

        # Filter AMC records that match both Uniq_Id and include Installment_Dates
        matching_pending_payments = Pending_Payments.objects.filter(
            Uniq_Id=uniq_id,
            Installment_Dates__contains=[installment_dates]
        )

        if not matching_pending_payments.exists():
            return Response({"error": "No matching Pending Payments found with given serial and Installment Dates."}, status=status.HTTP_404_NOT_FOUND)

        updated_count = 0

        for pending_payments in matching_pending_payments:
            current_data = pending_payments.Installment_Dates_Update or []

            if not isinstance(current_data, list):
                current_data = []

            updated = False
            for entry in current_data:
                if installment_dates in entry:
                    entry[installment_dates] = {"Status": status_value, "On": on_value, "Created_By":created_by ,"Created_At":created_at}
                    updated = True
                    break

            if not updated:
                current_data.append({installment_dates: {"Status": status_value, "On": on_value, "Created_By":created_by ,"Created_At":created_at}})

            pending_payments.Installment_Dates_Update = current_data
            pending_payments.save()
            updated_count += 1

        return Response({
            "message": f"Record updated successfully in {updated_count} Pending Payment(s)."
        }, status=status.HTTP_200_OK)
    
    elif request.method == 'GET':
        completed_ids = set()
        if request.query_params.get("completed", "").lower() == "true":
            today = datetime.today().date()
            type_of_scheme = request.query_params.get("Type_OF_Scheme", '').strip()
            rso_no = request.query_params.get("Rso_No", '').strip()

            all_customers = Pending_Payments.objects.filter(Type_OF_Scheme__icontains=type_of_scheme)
            

            if rso_no:
                all_customers = all_customers.filter(RSO_No=rso_no)
            
            # ✅ EXCLUDE matured accounts
            matured_accounts = set(
                Maturity_Payments.objects.values_list("GHS_Account_No", flat=True)
            )
            all_customers = all_customers.exclude(GHS_Account_No__in=matured_accounts)


            result_customers = []
            for customer in all_customers:
                installment_dates = customer.Installment_Dates or []
                updates = customer.Installment_Dates_Update or []

                # Paid installments
                paid_dates = set()
                for entry in updates:
                    paid_dates.update(entry.keys())

                # Pending count
                pending_count = sum(1 for date_str in installment_dates if date_str not in paid_dates)

                # 10-month check
                ten_months_date = None
                is_crossed = False
                if customer.Date_Of_Enrolment:
                    try:
                        ten_months_date = customer.Date_Of_Enrolment + relativedelta(months=10)
                        is_crossed = ten_months_date <= today
                    except:
                        pass

                # ✅ Either condition met: append
                if is_crossed or pending_count == 0:
                    completed_ids.add(customer.Uniq_Id)  # ✅ Add this line
                    result_customers.append({
                        "Customer_Name": customer.Customer_Name,
                        "Type_OF_Scheme": customer.Type_OF_Scheme,
                        "Date_Of_Enrolment": customer.Date_Of_Enrolment,
                        "Ten_Months_Date": ten_months_date,
                        "RSO_No": customer.RSO_No,
                        "RSO_Name": customer.RSO_Name,
                        "GHS_Account_No": customer.GHS_Account_No,
                        "Installment_Amount": customer.Installment_Amount,
                        "Location_Short_Name": customer.Location_Short_Name,
                        "Contact_No": customer.Contact_No,
                        "Uniq_Id": customer.Uniq_Id,
                        "Pending_Installments_Count": pending_count,
                    })
            request.completed_ids = completed_ids  #  Store for reuse

            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(result_customers, request)
            return Response({
                "count": paginator.page.paginator.count,
                "total_pages": paginator.page.paginator.num_pages,
                "results": paginated_queryset
            })
    
        # 2️ ✅ Continue with the rest of the GET logic (rso_no, uniq_id, etc.)
        rso_no=request.query_params.get("Rso_No")
        uniq_id=request.query_params.get("Uniq_Id")
        type_of_scheme=request.query_params.get("Type_OF_Scheme")

        if rso_no:
            # all_customers = Pending_Payments.objects.filter(RSO_No=rso_no)
            today = timezone.now().date()
            ten_months_ago = today - relativedelta(months=10)
            type_of_scheme = type_of_scheme.strip()
            all_customers = Pending_Payments.objects.filter(RSO_No=rso_no,Type_OF_Scheme__icontains=type_of_scheme).exclude(Date_Of_Enrolment__lt=ten_months_ago)
            today = datetime.today().date()
            result_customers = []
            matured_accounts = set(Maturity_Payments.objects.values_list("GHS_Account_No", flat=True))
            all_customers = all_customers.exclude(GHS_Account_No__in=matured_accounts)

            for customer in all_customers:
                installment_dates = customer.Installment_Dates or []
                updates = customer.Installment_Dates_Update or []

                paid_dates = set()
                for entry in updates:
                    paid_dates.update(entry.keys())

                should_add = False
                for date_str in installment_dates:
                    try:
                        due_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                    except ValueError:
                        continue
                    if due_date - timedelta(days=7) <= today and date_str not in paid_dates:
                        should_add = True
                        break

                if not should_add:
                    continue

                follow_up_date = None
                try:
                    feedback = Pending_Payments_Feedback.objects.filter(GHS_Account_No=customer.GHS_Account_No).latest('id')
                    if feedback.Next_Follow_up_Date:
                        follow_up_date = feedback.Next_Follow_up_Date
                except Pending_Payments_Feedback.DoesNotExist:
                    pass

                result_customers.append((customer, follow_up_date))

            # Extract search query
            search_query = request.GET.get('search', '').strip().lower()
            filtered_customers = []

            for c, follow_up_date in result_customers:
                installment_dates = c.Installment_Dates or []
                updates = c.Installment_Dates_Update or []
                paid_dates = set()
                for u in updates:
                    paid_dates.update(u.keys())

                # Count of pending installments
                pending_count = sum(1 for date_str in installment_dates if date_str not in paid_dates)

                # Determine next unpaid installment date
                unpaid_sorted = sorted(
                    [datetime.strptime(d, "%Y-%m-%d").date() for d in installment_dates if d not in paid_dates],
                    key=lambda x: x
                )
                next_installment_date = unpaid_sorted[0].strftime("%Y-%m-%d") if unpaid_sorted else None

                # Apply search filter
                if (
                    search_query in c.Customer_Name.lower()
                    or search_query in c.GHS_Account_No.lower()
                    or search_query in c.Contact_No.lower()
                ):
                    filtered_customers.append({
                        "Customer_Name": c.Customer_Name,
                        "Type_OF_Scheme": c.Type_OF_Scheme,
                        "Date_Of_Enrolment": c.Date_Of_Enrolment,
                        "RSO_No": c.RSO_No,
                        "RSO_Name": c.RSO_Name,
                        "GHS_Account_No": c.GHS_Account_No,
                        "Installment_Amount": c.Installment_Amount,
                        "Location_Short_Name": c.Location_Short_Name,
                        "Contact_No": c.Contact_No,
                        "Uniq_Id": c.Uniq_Id,
                        "Pending_Installments_Count": pending_count,
                        "Next_Installment_Date": next_installment_date,
                        "Follow_Up_Date": follow_up_date
                    })

            filtered_customers.sort(
                key=lambda x: x["Follow_Up_Date"] if x["Follow_Up_Date"] and x["Follow_Up_Date"] > today else datetime.min.date()
            )

            all_next_dates = list(OrderedDict.fromkeys(
                customer["Next_Installment_Date"] for customer in filtered_customers if customer["Next_Installment_Date"]
            ))

            filter_dates_param = request.GET.get('Next_Installment_Date', '')
            filter_dates_set = set(filter_dates_param.split(',')) if filter_dates_param else set()
            filter_dates_set = {d.strip() for d in filter_dates_set if d.strip()}
            if filter_dates_set:
                filtered_customers = [
                    customer for customer in filtered_customers
                    if customer["Next_Installment_Date"] in filter_dates_set
                ]

            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(filtered_customers, request)
            response_data = {
                "count": paginator.page.paginator.count,
                "total_pages": paginator.page.paginator.num_pages,
                "Next_Installment_Date": all_next_dates,
                "results": paginated_queryset
            }

            return Response(response_data)
        elif uniq_id:
            pending_payments = Pending_Payments.objects.filter(Uniq_Id=uniq_id).values(
                'Customer_Name', 'Type_OF_Scheme', 'Uniq_Id',
                'Installment_Dates', 'Date_Of_Enrolment', 'Installment_Dates_Update',
                'RSO_No', 'GHS_Account_No'
            )

            # Step 1: Fetch ALL feedback entries for the Uniq_Id
            feedback_qs = Pending_Payments_Feedback.objects.filter(Uniq_Id=uniq_id)

            # Step 2: Group feedback by Installment_Date
            feedback_dict = defaultdict(list)
            for fb in feedback_qs:
                feedback_dict[fb.Installment_Date].append({
                    "Call_Date": fb.Call_Date,
                    "Remarks": fb.Remarks,
                    "Created_At": fb.Created_At
                })

            grouped_data = {}

            for qs in pending_payments:
                serial = qs["Uniq_Id"]
                completed = qs.get("Installment_Dates_Update") or []
                completed_dict = {}

                if isinstance(completed, list):
                    for item in completed:
                        if isinstance(item, dict):
                            completed_dict.update(item)

                # Step 3: Build installment info with all remarks
                pending_payments_info = {}
                for installment_date in qs.get("Installment_Dates", []):
                    status_data = completed_dict.get(installment_date, {})
                    remarks_list = feedback_dict.get(installment_date, [])

                    pending_payments_info[installment_date] = {
                        "Status": status_data.get("Status", "Pending"),
                        "On": status_data.get("On"),
                        "Created_By": status_data.get("Created_By"),
                        "Created_At": status_data.get("Created_At"),
                        "Remarks": remarks_list  # <-- All feedback entries for this date
                    }

                pending_payments_data = {
                    "Customer_Name": qs["Customer_Name"],
                    "Type_OF_Scheme": qs["Type_OF_Scheme"],
                    "Uniq_Id": serial,
                    "Date_Of_Enrolment": qs["Date_Of_Enrolment"],
                    "RSO_No": qs["RSO_No"],
                    "GHS_Account_No": qs["GHS_Account_No"],
                    "Installment_Dates": pending_payments_info,
                }

                if serial not in grouped_data:
                    grouped_data[serial] = []

                grouped_data[serial].append(pending_payments_data)
            return Response(grouped_data.get(uniq_id, []))
        else:
            # all_customers = Pending_Payments.objects.all()
            today = timezone.now().date()
            ten_months_ago = today - relativedelta(months=10)
            type_of_scheme = type_of_scheme.strip()
            all_customers = Pending_Payments.objects.filter(Type_OF_Scheme__icontains=type_of_scheme).exclude(Date_Of_Enrolment__lt=ten_months_ago)
            search_query = request.GET.get('search', '').strip().lower()
            matured_accounts = set(Maturity_Payments.objects.values_list("GHS_Account_No", flat=True))
            all_customers = all_customers.exclude(GHS_Account_No__in=matured_accounts)
            
            # if type_of_scheme:
            #     all_customers = all_customers.filter(Type_OF_Scheme__icontains=type_of_scheme)
            result_customers = []

            for customer in all_customers:
                installment_dates = customer.Installment_Dates or []
                updates = customer.Installment_Dates_Update or []

                # Flatten all paid installment dates from updates
                paid_dates = set()
                for entry in updates:
                    paid_dates.update(entry.keys())
                

                # Count how many installments are not yet paid
                pending_count = sum(1 for date_str in installment_dates if date_str not in paid_dates)
                unpaid_sorted = sorted(
                    [datetime.strptime(d, "%Y-%m-%d").date() for d in installment_dates if d not in paid_dates],
                    key=lambda x: x
                )
                next_installment_date = unpaid_sorted[0].strftime("%Y-%m-%d") if unpaid_sorted else None
                if (
                    search_query in customer.Customer_Name.lower()
                    or search_query in customer.GHS_Account_No.lower()
                    or search_query in customer.Contact_No.lower()
                ):

                    result_customers.append({
                        "Customer_Name": customer.Customer_Name,
                        "Type_OF_Scheme": customer.Type_OF_Scheme,
                        "Date_Of_Enrolment": customer.Date_Of_Enrolment,
                        "RSO_No": customer.RSO_No,
                        "RSO_Name": customer.RSO_Name,
                        "GHS_Account_No": customer.GHS_Account_No,
                        "Installment_Amount": customer.Installment_Amount,
                        "Location_Short_Name": customer.Location_Short_Name,
                        "Contact_No": customer.Contact_No,
                        "Uniq_Id": customer.Uniq_Id,
                        "Pending_Installments_Count": pending_count,
                        "Next_Installment_Date": next_installment_date
                    })
            all_next_dates = list(OrderedDict.fromkeys(
                customer["Next_Installment_Date"] for customer in result_customers if customer["Next_Installment_Date"]
            ))
            filter_dates_param = request.GET.get('Next_Installment_Date', '')
            filter_dates_set = set(filter_dates_param.split(',')) if filter_dates_param else set()
            filter_dates_set = {d.strip() for d in filter_dates_set if d.strip()}
            if filter_dates_set:
                filtered_customers = [
                    customer for customer in filtered_customers
                    if customer["Next_Installment_Date"] in filter_dates_set
                ]

            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(result_customers, request)
            response_data = {
                "count": paginator.page.paginator.count,
                "total_pages": paginator.page.paginator.num_pages,
                "Next_Installment_Date": all_next_dates,
                "results": paginated_queryset
            }

            return Response(response_data)




@api_view(['POST','GET'])
def Pending_Payments_Feedback_View(request):
    if request.method == 'POST':
        try:
            data = request.data.copy()
            if 'Created_At' not in data:
                data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            serializer = Pending_Payments_Feedback_Serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        date_str = request.query_params.get('Date')

        feedbacks = Pending_Payments_Feedback.objects.filter(
            Call_Date=date_str
        ).exclude(Remarks__isnull=True).exclude(Remarks__exact='')

        if emp_no:
            feedbacks = feedbacks.filter(RSO_No=emp_no)

        grouped_data = defaultdict(list)
        customer_meta = {}

        for fb in feedbacks:
            try:
                customer = Pending_Payments.objects.get(
                    GHS_Account_No=fb.GHS_Account_No,
                    RSO_No=fb.RSO_No
                )
                customer_data = Pending_Payments_Serializer(customer).data

                # Remove unnecessary fields
                customer_data.pop('Installment_Dates', None)
                customer_data.pop('Installment_Dates_Update', None)
            except Pending_Payments.DoesNotExist:
                continue

            # Group key: Installment_Date + Call_Date
            group_key = (str(fb.Installment_Date), str(fb.Call_Date))

            # Append remark + created_at
            grouped_data[group_key].append({
                "text": fb.Remarks,
                "created_at": fb.Created_At  # formatted string
            })

            # Store customer details once
            if group_key not in customer_meta:
                customer_info = customer_data.copy()
                customer_info["Installment_Date"] = fb.Installment_Date
                customer_info["Call_Date"] = fb.Call_Date
                customer_meta[group_key] = customer_info

        # Build final list
        customers_list = []
        for key, meta in customer_meta.items():
            meta["Remarks"] = grouped_data[key]
            customers_list.append(meta)

        return Response({
            "customers": customers_list,
            "total_count": len(customers_list),
            "date": date_str
        })

@api_view(['POST'])
def Payment_Pending_import(request):
    if request.method == 'POST':
        if 'file' in request.FILES:
            uploaded_file = request.FILES['file']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_payment_pending_excel(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)


from datetime import datetime, time
from django.utils.timezone import localdate
@api_view(['GET'])
def purple_cust_feedback_view(request):
    emp_no = request.query_params.get('Emp_No')
    date_str = request.query_params.get('Date')
    try:
        filter_date = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else localdate()
    except ValueError:
        return Response({"error": "Invalid date format. Use YYYY-MM-DD."}, status=400)

    
    start_datetime = datetime.combine(filter_date, time.min)
    end_datetime = datetime.combine(filter_date, time.max)

    feedbacks = MJ_Customer_Purple_Feedback.objects.filter(
        Updated_Date__range=(start_datetime, end_datetime)
    ).exclude(Remarks__isnull=True).exclude(Remarks__exact='')


    if emp_no:
        feedbacks = feedbacks.filter(Q(RSO_No=emp_no) | Q(Feedback_Rso_No=emp_no))

    customers_list = []

    for fb in feedbacks:
        try:
            if fb.RSO_No == emp_no or fb.Feedback_Rso_No == emp_no:
                customer = MJ_Customer_Purple.objects.get(
                    Encircle_Id__iexact=fb.Encircle_Id,
                    RSO_No__iexact=fb.RSO_No
                )
            customer_data = MJ_Customer_Purple_Serializer(customer).data
        except MJ_Customer_Purple.DoesNotExist:
            continue

        customer_data['Remarks'] = fb.Remarks
        customer_data['Event'] = fb.Event
        customer_data['Event_Date'] = fb.Event_Date
        customer_data['Updated_Date'] = fb.Updated_Date
        customer_data['Feedback_Rso_No'] = fb.Feedback_Rso_No

        customers_list.append(customer_data)


    return Response({
        "customers": customers_list,
        "total_count": len(customers_list),
        "date": str(filter_date)
    })


# @api_view(['GET'])
# def To_Do_List_Purple(request):   
#     if request.method == 'GET':
#         emp_no = request.query_params.get('Emp_No')

#         if not emp_no:
#             return Response({'error': 'Emp_No is required'}, status=status.HTTP_400_BAD_REQUEST)

#         try:
#             today = timezone.localtime(timezone.now()).date()

#             feedback_today = MJ_Customer_Purple_Feedback.objects.filter(
#                 RSO_No=emp_no,
#                 Updated_Date__date=today
#             ).values_list('Encircle_Id', flat=True)

#             latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
#             if not latest_row:
#                 return Response({'message': 'No customer data found'}, status=status.HTTP_404_NOT_FOUND)

#             latest_date = latest_row.Uploaded_Date.date()

#             from django.utils.timezone import make_aware
#             from datetime import datetime, time

#             start_datetime = make_aware(datetime.combine(latest_date, time.min))
#             end_datetime = make_aware(datetime.combine(latest_date, time.max))

#             last_batch = MJ_Customer_Purple.objects.filter(
#                 Uploaded_Date__range=(start_datetime, end_datetime)
#             ).order_by('id')

#             customers = last_batch.filter(
#                 RSO_No=emp_no
#             ).exclude(
#                 Encircle_Id__in=feedback_today
#             )

#             filtered_customers = []

#             for cust in customers:
#                 match_found = False
#                 matched_fields = set()
#                 matched_events = []

#                 today_matched_fields = set() 
#                 purchase_done_for_today_match = [] 

#                 for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
#                     date_field = getattr(cust, field_name)
#                     if date_field:
#                         try:
#                             adjusted_date = date_field.replace(year=today.year)
#                         except ValueError:
#                             adjusted_date = date_field.replace(year=today.year, day=28)

#                         delta_days = (adjusted_date - today).days

#                         if delta_days in [-20, -15, -7, 7, 15, 20]:
#                             matched_fields.add(field_name)
#                             matched_events.append({
#                                 'field': field_name,
#                                 'days': delta_days,
#                                 'direction': 'after_event' if delta_days < 0 else 'before_event'
#                             })
#                             match_found = True

#                         if delta_days == 0:
#                             today_matched_fields.add(field_name)
#                             matched_fields.add(field_name)
#                             matched_events.append({
#                                 'field': field_name,
#                                 'days': 0,
#                                 'direction': 'today'
#                             })
#                             match_found = True
#                         if delta_days == 0:
#                             today_matched_fields.add(field_name)

#                 update_dict = {}
#                 try:
#                     update_dict = json.loads(cust.Update) if isinstance(cust.Update, str) else (cust.Update or {})
#                 except Exception as e:
#                     print(f"⚠️ Failed to parse Update field for Encircle_ID {cust.Encircle_Id}: {e}")

#                 year_str = str(today.year)
#                 existing_events = set()

#                 if year_str in update_dict:
#                     for record in update_dict[year_str]:
#                         if isinstance(record, dict):
#                             events = [e.strip() for e in record.get("events", "").split(",") if e.strip()]
#                             existing_events.update(events)

#                 if matched_fields and not today_matched_fields and matched_fields.issubset(existing_events):
#                     continue

#                 for field in today_matched_fields:
#                     if field in existing_events:
#                         purchase_done_for_today_match.append({
#                             'field': field,
#                             'purchase_done': True,
#                             'Amount': record.get("Amount"),
#                             'Tran_Date': record.get("Tran_Date")
#                         })
#                 has_follow_up_today = False

#                 try:
#                     latest_feedback = MJ_Customer_Purple_Feedback.objects.filter(
#                         RSO_No=emp_no,
#                         Encircle_Id=cust.Encircle_Id
#                     ).exclude(Next_Follow_Up__isnull=True).latest('id')
#                 except MJ_Customer_Purple_Feedback.DoesNotExist:
#                     latest_feedback = None

#                 if latest_feedback:
#                     if latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up == today:
#                         has_follow_up_today = True

#                 if not match_found and not has_follow_up_today:
#                     continue

#                 if matched_fields and not today_matched_fields and not has_follow_up_today:
#                     if latest_feedback and latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up > today:
#                         continue
#                 matched_events.append({
#                         'field': 'Follow_Up'
#                     })

#                 cust.matched_events = matched_events
#                 cust.today_purchase_done = purchase_done_for_today_match
#                 filtered_customers.append(cust)
            
#             customer_data = [
#                 {
#                     'Store_Code': c.Store_Code,
#                     'Encircle_Id': c.Encircle_Id,
#                     'Customer_Name': c.Customer_Name,
#                     'Mobile_No': c.Mobile_No,
#                     'RSO_No': c.RSO_No,
#                     'RSO_Name': c.RSO_Name,
#                     'Deep_Purple': c.Deep_Purple,
#                     'LTV': c.LTV,
#                     'Birthday': c.Birthday,
#                     'Anniversary': c.Anniversary,
#                     'Spouse_Birthday': c.Spouse_Birthday,
#                     'Base': c.Base,
#                     'Status': c.Status,
#                     'Update': c.Update,
#                     'Transacted_Value': c.Transacted_Value,
#                     'Matched_Events': getattr(c, 'matched_events', []),
#                     'Today_Purchase_Done': getattr(c, 'today_purchase_done', [])
#                 }
#                 for c in filtered_customers
#             ]

#             return Response({
#                 'customers': customer_data,
#                 'total_count': len(customer_data),
#                 'date': today
#             }, status=status.HTTP_200_OK)

#         except Exception as e:
#             import traceback
#             traceback.print_exc()
#             return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def To_Do_List_Purple(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')

        try:
            today = timezone.localtime(timezone.now()).date()

            feedback_today_qs = MJ_Customer_Purple_Feedback.objects.filter(
                Updated_Date__date=today
            )
            if emp_no:
                feedback_today_qs = feedback_today_qs.filter(RSO_No=emp_no)

            feedback_today = feedback_today_qs.values_list('Encircle_Id', flat=True)

            latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
            if not latest_row:
                return Response({'message': 'No customer data found'}, status=status.HTTP_404_NOT_FOUND)

            latest_date = latest_row.Uploaded_Date.date()

            from django.utils.timezone import make_aware
            from datetime import datetime, time

            start_datetime = make_aware(datetime.combine(latest_date, time.min))
            end_datetime = make_aware(datetime.combine(latest_date, time.max))

            last_batch = MJ_Customer_Purple.objects.filter(
                Uploaded_Date__range=(start_datetime, end_datetime)
            ).order_by('id')

            # Filter by RSO_No if emp_no is provided
            if emp_no:
                last_batch = last_batch.filter(RSO_No=emp_no)

            customers = last_batch.exclude(
                Encircle_Id__in=feedback_today
            )

            filtered_customers = []

            for cust in customers:
                match_found = False
                matched_fields = set()
                matched_events = []

                today_matched_fields = set()
                purchase_done_for_today_match = []

                for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
                    date_field = getattr(cust, field_name)
                    if date_field:
                        try:
                            adjusted_date = date_field.replace(year=today.year)
                        except ValueError:
                            adjusted_date = date_field.replace(year=today.year, day=28)

                        delta_days = (adjusted_date - today).days

                        if delta_days in [-20, -15, -7, 7, 15, 20]:
                            matched_fields.add(field_name)
                            matched_events.append({
                                'field': field_name,
                                'days': delta_days,
                                'direction': 'after_event' if delta_days < 0 else 'before_event'
                            })
                            match_found = True

                        if delta_days == 0:
                            today_matched_fields.add(field_name)
                            matched_fields.add(field_name)
                            matched_events.append({
                                'field': field_name,
                                'days': 0,
                                'direction': 'today'
                            })
                            match_found = True

                update_dict = {}
                try:
                    update_dict = json.loads(cust.Update) if isinstance(cust.Update, str) else (cust.Update or {})
                except Exception as e:
                    print(f"⚠️ Failed to parse Update field for Encircle_ID {cust.Encircle_Id}: {e}")

                year_str = str(today.year)
                existing_events = set()

                if year_str in update_dict:
                    for record in update_dict[year_str]:
                        if isinstance(record, dict):
                            events = [e.strip() for e in record.get("events", "").split(",") if e.strip()]
                            existing_events.update(events)

                if matched_fields and not today_matched_fields and matched_fields.issubset(existing_events):
                    continue

                for field in today_matched_fields:
                    if field in existing_events:
                        purchase_done_for_today_match.append({
                            'field': field,
                            'purchase_done': True,
                            'Amount': record.get("Amount"),
                            'Tran_Date': record.get("Tran_Date")
                        })

                has_follow_up_today = False

                latest_feedback_qs = MJ_Customer_Purple_Feedback.objects.filter(
                    Encircle_Id=cust.Encircle_Id
                )
                if emp_no:
                    latest_feedback_qs = latest_feedback_qs.filter(RSO_No=emp_no)

                try:
                    latest_feedback = latest_feedback_qs.exclude(Next_Follow_Up__isnull=True).latest('id')
                except MJ_Customer_Purple_Feedback.DoesNotExist:
                    latest_feedback = None

                if latest_feedback:
                    if latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up == today:
                        has_follow_up_today = True

                if not match_found and not has_follow_up_today:
                    continue

                if matched_fields and not today_matched_fields and not has_follow_up_today:
                    if latest_feedback and latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up > today:
                        continue

                if has_follow_up_today and not matched_events:
                    matched_events.append({
                        'field': 'Follow_Up'
                    })

                cust.matched_events = matched_events
                cust.today_purchase_done = purchase_done_for_today_match
                filtered_customers.append(cust)
                
            encircle_ids = [c.Encircle_Id for c in filtered_customers]

            all_feedbacks = MJ_Customer_Purple_Feedback.objects.filter(
                RSO_No=emp_no,
                Encircle_Id__in=encircle_ids,
            ).values('Encircle_Id', 'Updated_Date', 'Remarks')
            
            remarks_map = defaultdict(list)
            for fb in all_feedbacks:
                remark = fb.get('Remarks')
                updated_date = fb.get('Updated_Date')
                if remark and updated_date:
                    formatted_date = updated_date.strftime("%Y-%m-%d")
                    remarks_map[fb['Encircle_Id']].append(f"{formatted_date}: {remark}")

            customer_data = [
                {
                    'Store_Code': c.Store_Code,
                    'Encircle_Id': c.Encircle_Id,
                    'Customer_Name': c.Customer_Name,
                    'Mobile_No': c.Mobile_No,
                    'RSO_No': c.RSO_No,
                    'RSO_Name': c.RSO_Name,
                    'Deep_Purple': c.Deep_Purple,
                    'LTV': c.LTV,
                    'Birthday': c.Birthday,
                    'Anniversary': c.Anniversary,
                    'Spouse_Birthday': c.Spouse_Birthday,
                    'Base': c.Base,
                    'Status': c.Status,
                    'Update': c.Update,
                    'Transacted_Value': c.Transacted_Value,
                    'Matched_Events': getattr(c, 'matched_events', []),
                    'Today_Purchase_Done': getattr(c, 'today_purchase_done', []),
                    'Remarks': " | ".join(remarks_map.get(c.Encircle_Id, []))
                }
                for c in filtered_customers
            ]

            return Response({
                'customers': customer_data,
                'total_count': len(customer_data),
                'date': today
            }, status=status.HTTP_200_OK)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
        
@api_view(['GET'])
def purple_tran_view(request):
    emp_no = request.query_params.get('Emp_No')
    if emp_no:
        records = MJ_Customer_Purple.objects.filter(
            RSO_No=emp_no,
            Update__isnull=False
        ).values('Encircle_Id','Customer_Name','Birthday','Anniversary','Spouse_Birthday','Update')

        return Response(list(records))
    else:
        records = MJ_Customer_Purple.objects.filter(
            Update__isnull=False
        ).values('Encircle_Id','RSO_No','RSO_Name','Customer_Name','Birthday','Anniversary','Spouse_Birthday','Update')

        return Response(list(records))




@api_view(['POST','GET'])
def mj_sales_data(request):
    if request.method == 'POST':
        if 'file' in request.FILES:
            uploaded_file = request.FILES['file']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_update_tran_purple(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'GET':
            date = request.query_params.get('Doc_Date')
            search = request.query_params.get('search', '').strip()

            if date:
                data=Sales_Report.objects.filter(Doc_Date=date)
            else:
                data=Sales_Report.objects.all()
            
            if search:
                data = data.filter(
                    Q(Doc_No__icontains=search) |
                    Q(Product_Category_Description__icontains=search) |
                    Q(CFA_Product_Code__icontains=search) |
                    Q(Hsn_Sac_Code__icontains=search) |
                    Q(Customer_Name__icontains=search) |
                    Q(Loyalty_No__icontains=search) |
                    Q(Occasion_Name__icontains=search) |
                    Q(Rso_Name__icontains=search) |
                    Q(Rso_No__icontains=search)
                )

            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(data, request)
            serializer = Sales_Report_Serializer(paginated_queryset, many=True)
            return paginator.get_paginated_response(serializer.data)


from django.db.models import Count,Sum,Avg,FloatField,When, Value,CharField
@api_view(['GET'])
def Category_Sales_Reports(request):
    if request.method == 'GET':
        month = request.query_params.get('Month')
        years = request.query_params.get('Year')
        transaction_type = request.query_params.get('Transaction_Type')
        rso_no = request.query_params.get('Rso_No')

        qs = Sales_Report.objects.all()

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if transaction_type:
            qs = qs.filter(Transaction_Type=transaction_type)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        product_counts = (
            qs
            .values('CFA_Product_Code_Description')
            .annotate(
                count=Count('id'),
                Total=Sum('Total_Discount_Total_Value')
            )
            .order_by('-count')
        )

        category_counts = (
            qs
            .values('Product_Category_Description')
            .annotate(
                count=Count('id'),
                Total=Sum('Total_Discount_Total_Value')
            )
            .order_by('-count')
        )

        product_counts = [
            {
                **item,
                'Total': round(item['Total'], 2) if item['Total'] is not None else 0
            }
            for item in product_counts
        ]

        category_counts = [
            {
                **item,
                'Total': round(item['Total'], 2) if item['Total'] is not None else 0
            }
            for item in category_counts
        ]

        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        data = {
            'product_counts': product_counts,
            'category_counts': category_counts,
            'employees': list(employees)
        }

        return Response(data)


from django.db.models.functions import ExtractMonth, ExtractYear,Cast

@api_view(['GET'])
def Tot_Sales_Reports(request):
    if request.method == 'GET':
        month = request.query_params.get('Month')
        years = request.query_params.get('Year')
        transaction_type = request.query_params.get('Transaction_Type')
        rso_no = request.query_params.get('Rso_No')

        qs = Sales_Report.objects.all()

        if month:
            month_list = [int(y) for y in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if transaction_type:
            qs = qs.filter(Transaction_Type=transaction_type)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        TOT_Category  = (
            qs
            .values('TOT_Category')
            .annotate(
                count=Count('id'),
                Total=Sum('Total_Discount_Total_Value')
            )
            .order_by('-count')
        )

        TOT_Category = [
            {
                **item,
                'Total': round(item['Total'], 2) if item['Total'] is not None else 0
            }
            for item in TOT_Category
        ]

        # New: Average Gold_Rate per Year & Month
        gold_rate_avg = (
            qs
            .annotate(
                year=ExtractYear('Doc_Date'),
                month=ExtractMonth('Doc_Date'),
                gold_rate_numeric=Cast('Gold_Rate', FloatField())
            )
            .values('year', 'month')
            .annotate(average_gold_rate=Avg('gold_rate_numeric'))
            .order_by('year', 'month')
        )

        gold_rate_avg = [
            {
                'Year': item['year'],
                'Month': item['month'],
                'Average_Gold_Rate': round(item['average_gold_rate'], 2) if item['average_gold_rate'] is not None else 0
            }
            for item in gold_rate_avg
        ]

        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        data = {
            'tot_Category': TOT_Category,
            'gold_rate_average': gold_rate_avg,
            'employees': list(employees)
        }

        return Response(data)

# @api_view(['GET'])
# def Occasion_Name_Sales_Report(request):
#     if request.method == 'GET':
#         results = (
#             Sales_Report.objects
#             .values('Product_Category_Description', 'Occasion_Name')
#             .annotate(total_quantity=Sum('Quantity'))
#         )

#         output = [
#             [row['Product_Category_Description'], row['Occasion_Name'], row['total_quantity']]
#             for row in results
#         ]

#         return Response(output)


# @api_view(['GET'])
# def CFA_Product_Sales_View(request):
#     if request.method == 'GET':
#         queryset = (
#             Sales_Report.objects.annotate(
#                 value_as_float=Cast('Total_Discount_Total_Value', FloatField()),
#             )
#             .annotate(
#                 value_range=Case(
#                     When(value_as_float__lte=30000, then=Value('0-30K')),
#                     When(value_as_float__lte=50000, then=Value('30K-50K')),
#                     When(value_as_float__lte=75000, then=Value('50K-75K')),
#                     When(value_as_float__lte=100000, then=Value('75K-1L')),
#                     When(value_as_float__lte=150000, then=Value('1L-1.5L')),
#                     When(value_as_float__lte=200000, then=Value('1.5L-2L')),
#                     When(value_as_float__lte=500000, then=Value('2L-5L')),
#                     When(value_as_float__lte=1000000, then=Value('5L-10L')),
#                     When(value_as_float__lte=1500000, then=Value('10L-15L')),
#                     default=Value('Others'),  
#                     output_field=CharField(),
#                 )
#             )
#             .values('value_range', 'Product_Category_Description')
#             .annotate(count=Count('id'))
#             .order_by('value_range', 'Product_Category_Description')
#         )

#         # Convert to list of lists
#         result = [
#             [item['value_range'], item['Product_Category_Description'], item['count']]
#             for item in queryset
#         ]

#         return Response(result)


# @api_view(['GET'])
# def Product_Category_Brand_View(request):
#     if request.method == 'GET':
#         queryset = (
#             Sales_Report.objects.annotate(
#                 value_as_float=Cast('Total_Discount_Total_Value', FloatField()),
#             )
#             .annotate(
#                 value_range=Case(
#                     When(value_as_float__lte=30000, then=Value('0-30K')),
#                     When(value_as_float__lte=50000, then=Value('30K-50K')),
#                     When(value_as_float__lte=75000, then=Value('50K-75K')),
#                     When(value_as_float__lte=100000, then=Value('75K-1L')),
#                     When(value_as_float__lte=150000, then=Value('1L-1.5L')),
#                     When(value_as_float__lte=200000, then=Value('1.5L-2L')),
#                     When(value_as_float__lte=500000, then=Value('2L-5L')),
#                     When(value_as_float__lte=1000000, then=Value('5L-10L')),
#                     When(value_as_float__lte=1500000, then=Value('10L-15L')),
#                     default=Value('Others'),  
#                     output_field=CharField(),
#                 )
#             )
#             .values('value_range', 'CFA_Product_Code_Description')
#             .annotate(count=Count('id'))
#             .order_by('value_range', 'CFA_Product_Code_Description')
#         )

#         # Convert to list of lists
#         result = [
#             [item['value_range'], item['CFA_Product_Code_Description'], item['count']]
#             for item in queryset
#         ]

#         return Response(result)


@api_view(['GET'])
def Mj_Sale_Followup_View(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        today = date.today()
        
        data = Mj_Sales_Form.objects.filter(
            Emp_No=emp_no,
            Section37_Next_Followup_Date__isnull=False,
            Section37_Next_Followup_Date__gte=today
        ).values(
            'Emp_No',
            'Emp_Name',
            'Section37_Customer_Comments',
            'Section37_Next_Followup_Date',
            'Sale_ID'
        )
        return Response(list(data))
    
    
@api_view(['GET'])
def Occasion_Name_Sales_Report(request):
    if request.method == 'GET':
        month = request.GET.get('Month')
        years = request.GET.get('Year')
        rso_no = request.GET.get('Rso_No')

        # Base queryset
        qs = Sales_Report.objects.filter(Transaction_Type='CM')

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        results = (
            qs.values('Product_Category_Description', 'Occasion_Name')
            .annotate(total_quantity=Sum('Quantity'))
        )

        output = [
            [row['Product_Category_Description'], row['Occasion_Name'], row['total_quantity']]
            for row in results
        ]

        # Get employees
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        return Response({
            'report': output,
            'employees': list(employees)
        })


@api_view(['GET'])
def Product_Category_Brand_View(request):
    if request.method == 'GET':
        # Get query params
        month = request.GET.get('Month')
        years = request.GET.get('Year')
        rso_no = request.GET.get('Rso_No')

        qs = Sales_Report.objects.filter(Transaction_Type='CM')

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        queryset = (
            qs.annotate(
                value_as_float=Cast('Total_Discount_Total_Value', FloatField()),
            )
            .annotate(
                value_range=Case(
                    When(value_as_float__lte=30000, then=Value('0-30K')),
                    When(value_as_float__lte=50000, then=Value('30K-50K')),
                    When(value_as_float__lte=75000, then=Value('50K-75K')),
                    When(value_as_float__lte=100000, then=Value('75K-1L')),
                    When(value_as_float__lte=150000, then=Value('1L-1.5L')),
                    When(value_as_float__lte=200000, then=Value('1.5L-2L')),
                    When(value_as_float__lte=500000, then=Value('2L-5L')),
                    When(value_as_float__lte=1000000, then=Value('5L-10L')),
                    When(value_as_float__lte=1500000, then=Value('10L-15L')),
                    default=Value('Others'),
                    output_field=CharField(),
                )
            )
            .values('value_range', 'Product_Category_Description')
            .annotate(count=Count('id'))
            .order_by('value_range', 'Product_Category_Description')
        )

        result = [
            [item['value_range'], item['Product_Category_Description'], item['count']]
            for item in queryset
        ]

        # Add employees
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        return Response({
            'report': result,
            'employees': list(employees)
        })

@api_view(['GET'])
def CFA_Product_Sales_View(request):
    if request.method == 'GET':
        month = request.GET.get('Month')
        years = request.GET.get('Year')
        rso_no = request.GET.get('Rso_No')

        qs = Sales_Report.objects.filter(Transaction_Type='CM')

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        queryset = (
            qs.annotate(
                value_as_float=Cast('Total_Discount_Total_Value', FloatField()),
            )
            .annotate(
                value_range=Case(
                    When(value_as_float__lte=30000, then=Value('0-30K')),
                    When(value_as_float__lte=50000, then=Value('30K-50K')),
                    When(value_as_float__lte=75000, then=Value('50K-75K')),
                    When(value_as_float__lte=100000, then=Value('75K-1L')),
                    When(value_as_float__lte=150000, then=Value('1L-1.5L')),
                    When(value_as_float__lte=200000, then=Value('1.5L-2L')),
                    When(value_as_float__lte=500000, then=Value('2L-5L')),
                    When(value_as_float__lte=1000000, then=Value('5L-10L')),
                    When(value_as_float__lte=1500000, then=Value('10L-15L')),
                    default=Value('Others'),
                    output_field=CharField(),
                )
            )
            .values('value_range', 'CFA_Product_Code_Description')
            .annotate(count=Count('id'))
            .order_by('value_range', 'CFA_Product_Code_Description')
        )

        result = [
            [item['value_range'], item['CFA_Product_Code_Description'], item['count']]
            for item in queryset
        ]

        # Add employees
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        return Response({
            'report': result,
            'employees': list(employees)
        })

@api_view(['GET'])
def Purple_And_Installments_All(request):
    if request.method == 'GET':
        rso_no = request.query_params.get('Rso_No')
        status = request.query_params.get('Status')
        type = request.query_params.get('Type')
        search = request.query_params.get('search')
        if type == 'Pending Payment':
            queryset = Pending_Payments.objects.values(
                'Customer_Name', 'Type_OF_Scheme', 'Date_Of_Enrolment',
                'RSO_No', 'RSO_Name', 'GHS_Account_No', 'Installment_Amount',
                'Location_Short_Name', 'Contact_No', 'Uniq_Id'
            )

            matured_accounts = set(Maturity_Payments.objects.values_list("GHS_Account_No", flat=True))
            queryset = queryset.exclude(GHS_Account_No__in=matured_accounts)
            if rso_no:
                queryset = queryset.filter(RSO_No=rso_no)

            if status == 'Completed':
                today = timezone.now().date()
                ten_months_ago = today - relativedelta(months=10)
                queryset = queryset.filter(Date_Of_Enrolment__lt=ten_months_ago)
            if search:
                queryset = queryset.filter(
                    Q(Customer_Name__icontains=search) |
                    Q(RSO_Name__icontains=search) |
                    Q(GHS_Account_No__icontains=search) |
                    Q(Contact_No__icontains=search) 
                )

            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(queryset, request)
            return paginator.get_paginated_response(paginated_queryset)
        elif type == 'Purple':
            rso_no = request.query_params.get('Rso_No')
            if rso_no:
                data_info=MJ_Customer_Purple.objects.filter(RSO_No=rso_no)
                if search:
                    data_info = data_info.filter(
                    Q(Customer_Name__icontains=search) |
                    Q(RSO_Name__icontains=search) |
                    Q(Encircle_Id__icontains=search) 
                )
                paginator = CustomPagination()
                paginated_queryset = paginator.paginate_queryset(data_info, request)
                serializer = MJ_Customer_Purple_Serializer(paginated_queryset, many=True)
                return paginator.get_paginated_response(serializer.data)
            else:
                data_info=MJ_Customer_Purple.objects.all()
                if search:
                    data_info = data_info.filter(
                    Q(Customer_Name__icontains=search) |
                    Q(RSO_Name__icontains=search) |
                    Q(Encircle_Id__icontains=search) 
                )
                paginator = CustomPagination()
                paginated_queryset = paginator.paginate_queryset(data_info, request)
                serializer = MJ_Customer_Purple_Serializer(paginated_queryset, many=True)
                return paginator.get_paginated_response(serializer.data)

@api_view(['GET','POST'])
def Maturity_Data_View(request):
    if request.method == 'GET':
        rso_no = request.query_params.get('Rso_No')
        payment_type = request.query_params.get('Type')
        search = request.query_params.get('search')

        filters = {}
        if payment_type in ['Purchase', 'Refund']:
            filters['Payment'] = payment_type

        if rso_no:
            filters['RSO_No'] = rso_no

        queryset = Maturity_Payments.objects.filter(**filters)

        if search:
            queryset = queryset.filter(
                Q(Customer_Name__icontains=search) |
                Q(RSO_Name__icontains=search) |
                Q(GHS_Account_No__icontains=search)
            )

        # Apply pagination
        paginator = CustomPagination()
        paginated_queryset = paginator.paginate_queryset(queryset, request)
        serializer = Maturity_Payments_Serializer(paginated_queryset, many=True)
        
        
        return paginator.get_paginated_response(serializer.data)
    
    # if request.method =='GET':
    #     rso_no=request.query_params.get('Rso_No')
    #     if rso_no:
    #         data=Maturity_Payments.objects.filter(Rso_No=rso_no)
    #         serializer=Maturity_Payments_Serializer(data,many=True)
    #         return Response(serializer.data)
    #     else:
    #         data=Maturity_Payments.objects.all()
    #         serializer=Maturity_Payments_Serializer(data,many=True)
    #         return Response(serializer.data)
     
        
    elif request.method == 'POST':
        try:
            data = request.data.copy()
            if 'Created_At' not in data:
                data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            serializer = Maturity_Payments_Serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['GET'])
def Purple_Payments_Reports(request):
    date_str = request.GET.get('Date')
    rso_no = request.GET.get('Rso_No')

    if not date_str:
        return Response({'error': 'Please provide date'}, status=400)

    try:
        target_date = datetime.strptime(date_str, '%Y-%m-%d').date()
    except ValueError:
        return Response({'error': 'Invalid date format. Use YYYY-MM-DD.'}, status=400)

    # === PURPLE PAYMENTS LOGIC ===
    def get_purple_payments_report(date_obj, rso_no):
        start_datetime = datetime.combine(date_obj, datetime.min.time())
        end_datetime = datetime.combine(date_obj, datetime.max.time())

        customers_qs = MJ_Customer_Purple.objects.all()
        if rso_no:
            customers_qs = customers_qs.filter(RSO_No=rso_no)

        window_start = date_obj - timedelta(days=21)
        window_end = date_obj + timedelta(days=21)

        rso_nos = customers_qs.values_list('RSO_No', flat=True).distinct()

        final_result = []

        for rso in rso_nos:
            rso_customers = customers_qs.filter(RSO_No=rso)
            matched_customers = []

            for cust in rso_customers:
                matched_events = []
                for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
                    event_date = getattr(cust, field_name)
                    if event_date:
                        try:
                            event_date_this_year = event_date.replace(year=date_obj.year)
                            if window_start <= event_date_this_year <= window_end:
                                matched_events.append(field_name)
                        except ValueError:
                            continue

                if not matched_events:
                    continue

                # Skip if future follow-up exists
                if MJ_Customer_Purple_Feedback.objects.filter(
                    Encircle_Id=cust.Encircle_Id,
                    Next_Follow_Up__gt=date_obj
                ).exists():
                    continue

                # Check for purchased events
                should_exclude = False
                if cust.Update:
                    try:
                        update_json = (
                            json.loads(cust.Update)
                            if isinstance(cust.Update, str)
                            else cust.Update
                        )
                        year_records = update_json.get(str(date_obj.year), [])

                        for record in year_records:
                            purchased_events_raw = record.get('events')
                            if purchased_events_raw:
                                purchased_events = [
                                    e.strip() for e in purchased_events_raw.split(',')
                                ]
                                if any(pe in matched_events for pe in purchased_events):
                                    should_exclude = True
                                    break
                    except (ValueError, json.JSONDecodeError, TypeError):
                        pass

                if should_exclude:
                    continue

                matched_customers.append({
                    'Encircle_Id': cust.Encircle_Id,
                    # 'RSO_Name': cust.RSO_Name,
                    'Customer_Name': cust.Customer_Name,
                    'Events': matched_events
                })

            # Feedbacks for matched customers
            encircle_ids = [c['Encircle_Id'] for c in matched_customers]
            feedbacks_qs = MJ_Customer_Purple_Feedback.objects.filter(
                Updated_Date__range=(start_datetime, end_datetime),
                Encircle_Id__in=encircle_ids,
                RSO_No=rso
            )

            feedback_details = []
            for fb in feedbacks_qs:
                cust_info = next((c for c in matched_customers if c['Encircle_Id'] == fb.Encircle_Id), None)
                if cust_info:
                    feedback_details.append({
                        'Encircle_Id': fb.Encircle_Id,
                        # 'RSO_Name': fb.RSO_Name,
                        'Customer_Name': fb.Customer_Name,
                        'Remarks': fb.Remarks,
                        'Events': cust_info['Events']
                    })

            final_result.append({
                'Rso_No': rso,
                'Rso_Name': cust.RSO_Name,
                'customer_count': len(matched_customers),
                'feedback_count': len(feedback_details),
                'customer_details': matched_customers,
                'feedback_details': feedback_details
            })

        return final_result

    # === PENDING PAYMENTS LOGIC ===
    def get_pending_payments_report(date_obj, rso_no):
        today = date.today()
        end_date = date_obj + timedelta(days=7)

        queryset = Pending_Payments.objects.all()
        if rso_no:
            queryset = queryset.filter(RSO_No=rso_no)

        response_list = []

        rsos = [rso_no] if rso_no else queryset.values_list('RSO_No', flat=True).distinct()

        for rso in rsos:
            rso_customers = queryset.filter(RSO_No=rso)

            matched_customers = []
            feedback_details = []
            unique_feedback_count = 0

            for payment in rso_customers:
                if not payment.Installment_Dates:
                    continue

                paid_dates = set()
                if payment.Installment_Dates_Update:
                    for update_entry in payment.Installment_Dates_Update:
                        for date_key, update_detail in update_entry.items():
                            status = update_detail.get('Status', '').lower()
                            if status in ['complete', 'paid']:
                                paid_dates.add(date_key)

                for inst_date_str in payment.Installment_Dates:
                    try:
                        inst_date = datetime.strptime(inst_date_str, '%Y-%m-%d').date()
                    except ValueError:
                        continue

                    if inst_date <= end_date:
                        if inst_date_str in paid_dates:
                            continue

                        # Exclude if future follow-up exists
                        future_followup = Pending_Payments_Feedback.objects.filter(
                            GHS_Account_No=payment.GHS_Account_No,
                            Next_Follow_up_Date__gt=today
                        ).exists()

                        if future_followup:
                            break

                        matched_customers.append({
                            # "RSO_No": payment.RSO_No,
                            # "RSO_Name": payment.RSO_Name,
                            "GHS_Account_No": payment.GHS_Account_No,
                            "Installment_Date": inst_date.strftime('%Y-%m-%d'),
                            "Type_OF_Scheme": payment.Type_OF_Scheme,
                            "Customer_Name": payment.Customer_Name,
                        })

                        feedbacks = Pending_Payments_Feedback.objects.filter(
                            GHS_Account_No=payment.GHS_Account_No,
                            Call_Date=date_obj
                        )

                        for fb in feedbacks:
                            feedback_details.append({
                                "GHS_Account_No": fb.GHS_Account_No,
                                # "RSO_No": fb.RSO_No,
                                "Customer_Name": fb.Customer_Name,
                                "Remarks": fb.Remarks,
                                "Installment_Date": fb.Installment_Date,
                                "Call_Date": fb.Call_Date.strftime('%Y-%m-%d') if fb.Call_Date else None,
                                "Next_Follow_up_Date": fb.Next_Follow_up_Date.strftime('%Y-%m-%d') if fb.Next_Follow_up_Date else None,
                            })

                        unique_feedback_count += feedbacks.count()
                        break

            response_list.append({
                "Rso_No": rso,
                "Rso_Name": payment.RSO_Name,
                "customer_count": len(matched_customers),
                "feedback_count": unique_feedback_count,
                "customer_details": matched_customers,
                "feedback_details": feedback_details
            })

        return response_list

    return Response({
        "date": target_date,
        "purple_payments": get_purple_payments_report(target_date, rso_no),
        "pending_payments": get_pending_payments_report(target_date, rso_no)
    })


@api_view(['GET'])
def Category_Vs_SubCategory(request):
    if request.method == 'GET':
        month = request.GET.get('Month')
        years = request.GET.get('Year')
        rso_no = request.GET.get('Rso_No')

        # Base queryset
        qs = Sales_Report.objects.filter(Transaction_Type='CM')

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        results = (
            qs.values('Product_Category_Description', 'CFA_Product_Code_Description')
            .annotate(total_quantity=Sum('Quantity'))
        )

        output = [
            [ row['CFA_Product_Code_Description'],row['Product_Category_Description'],row['total_quantity']]
            for row in results
        ]

        # Get employees
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        return Response({
            'report': output,
            'employees': list(employees)
        })

@api_view(['GET'])
def RSO_Vs_SubCategory(request):
    if request.method == 'GET':
        month = request.GET.get('Month')
        years = request.GET.get('Year')
        rso_no = request.GET.get('Rso_No')

        # Base queryset
        qs = Sales_Report.objects.filter(Transaction_Type='CM')

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        results = (
            qs.values('Product_Category_Description', 'Rso_Name')
            .annotate(total_quantity=Sum('Quantity'))
        )

        output = [
            [ row['Rso_Name'],row['Product_Category_Description'],row['total_quantity']]
            for row in results
        ]

        # Get employees
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')
        categorys = Sales_Report.objects.all().values_list('Product_Category_Description', flat=True).distinct()

        return Response({
            'report': output,
            'employees': list(employees),
            'sub_categorys': categorys
        })

@api_view(['GET'])
def RSO_Vs_Category(request):
    if request.method == 'GET':
        month = request.GET.get('Month')
        years = request.GET.get('Year')
        rso_no = request.GET.get('Rso_No')

        # Base queryset
        qs = Sales_Report.objects.filter(Transaction_Type='CM')

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        results = (
            qs.values('CFA_Product_Code_Description', 'Rso_Name')
            .annotate(total_quantity=Sum('Quantity'))
        )

        output = [
            [ row['Rso_Name'],row['CFA_Product_Code_Description'],row['total_quantity']]
            for row in results
        ]

        # Get employees
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')
        categorys = Sales_Report.objects.all().values_list('CFA_Product_Code_Description', flat=True).distinct()

        return Response({
            'report': output,
            'employees': list(employees),
            'categorys': categorys
        })

@api_view(['POST','GET','PATCH'])
def Daily_Stock_Upload_View(request):
    if request.method == 'POST':
        if 'file' in request.FILES:
            uploaded_file = request.FILES['file']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_daily_stock_upload(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'GET':
        date = request.query_params.get('Date')
        search = request.query_params.get('Search')
        excel = request.query_params.get('Excel', '').lower() == 'true'  # convert string to boolean

        info = Daily_Stock_Upload.objects.all()

        if excel:
            serializer = Daily_Stock_Upload_Serializer(info, many=True)
            return Response(serializer.data)

        if date:
            info = info.filter(Uploaded_Date__contains=date)
        
        if search:
            info = info.filter(
                Q(Item_Code__icontains=search) |
                Q(Product_Category_Description__icontains=search) |
                Q(Product_Group_Description__icontains=search) |
                Q(Counter_Name__icontains=search)
            )

        paginator = CustomPagination()
        paginated_queryset = paginator.paginate_queryset(info, request)
        serializer = Daily_Stock_Upload_Serializer(paginated_queryset, many=True)
        return paginator.get_paginated_response(serializer.data)
    elif request.method == 'PATCH':
        data = request.data

        if isinstance(data, list):
            updated_records = []
            for entry in data:
                item_code = entry.get("Item_Code")
                lot_number = entry.get("LOT_Number")
                new_status = entry.get("Status")
                document_no = entry.get("Document_No")
                date_val = entry.get("Date")
                branch = entry.get("Branch")

                if not item_code or not lot_number:
                    continue  # skip invalid entries

                items = Daily_Stock_Upload.objects.filter(Item_Code=item_code, LOT_Number=lot_number)
                if items.exists():
                    update_fields = {}
                    if new_status is not None:
                        update_fields["Status"] = new_status
                    if document_no is not None:
                        update_fields["Document_No"] = document_no
                    if date_val is not None:
                        update_fields["Date"] = date_val
                    if branch is not None:
                        update_fields["Branch"] = branch

                    if update_fields:  # update only if there are fields to update
                        items.update(**update_fields)

                    updated_records.extend(items)

            serializer = Daily_Stock_Upload_Serializer(updated_records, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        else:
            item_code = data.get("Item_Code")
            lot_number = data.get("LOT_Number")
            new_status = data.get("Status")
            document_no = data.get("Document_No")
            date_val = data.get("Date")

            if not item_code or not lot_number:
                return Response({"error": "Item_Code and LOT_Number are required"},
                                status=status.HTTP_400_BAD_REQUEST)

            items = Daily_Stock_Upload.objects.filter(Item_Code=item_code, LOT_Number=lot_number)
            if not items.exists():
                return Response({"error": "No matching records found"},
                                status=status.HTTP_404_NOT_FOUND)

            update_fields = {}
            if new_status is not None:
                update_fields["Status"] = new_status
            if document_no is not None:
                update_fields["Document_No"] = document_no
            if date_val is not None:
                update_fields["Date"] = date_val

            if update_fields:
                items.update(**update_fields)

            serializer = Daily_Stock_Upload_Serializer(items, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
    
    # elif request.method == 'GET':
    #     data=Daily_Stock_Upload.objects.all()
    #     serializer=Daily_Stock_Upload_Serializer(data,many=True)
    #     return Response(serializer.data)
    

@api_view(['GET'])
def Customer_Commets_Reports(request):
    if request.method == 'GET':
        month = request.query_params.get('Month')
        years = request.query_params.get('Year')
        transaction_type = request.query_params.get('Transaction_Type')
        rso_no = request.query_params.get('Rso_No')

        qs = Sales_Report.objects.all()

        if month:
            month_list = [int(m) for m in month.split(',')]
            qs = qs.filter(Doc_Date__month__in=month_list)

        if years:
            year_list = [int(y) for y in years.split(',')]
            qs = qs.filter(Doc_Date__year__in=year_list)

        if transaction_type:
            qs = qs.filter(Transaction_Type=transaction_type)

        if rso_no:
            rso_no_list = [r.strip() for r in rso_no.split(',')]
            qs = qs.filter(Rso_No__in=rso_no_list)

        category_counts = (
            qs.values('Product_Category_Description')
            .annotate(
                count=Count('id'),
                Total=Sum('Total_Discount_Total_Value')
            )
            .order_by('-count')
        )

        category_counts = [
            {
                **item,
                'Total': round(item['Total'], 2) if item['Total'] is not None else 0
            }
            for item in category_counts
        ]

        queryset = (
            qs.annotate(
                value_as_float=Cast('Total_Discount_Total_Value', FloatField()),
            )
            .annotate(
                value_range=Case(
                    When(value_as_float__lte=30000, then=Value('0-30K')),
                    When(value_as_float__lte=50000, then=Value('30K-50K')),
                    When(value_as_float__lte=75000, then=Value('50K-75K')),
                    When(value_as_float__lte=100000, then=Value('75K-1L')),
                    When(value_as_float__lte=500000, then=Value('2L-5L')),
                    default=Value('Others'),
                    output_field=CharField(),
                )
            )
            .values('value_range', 'Product_Category_Description')
            .annotate(count=Count('id'))
            .order_by('Product_Category_Description', 'value_range')
        )

        price_order = ['0-30K', '30K-50K', '50K-75K', '75K-1L', '2L-5L']

        grouped_result = defaultdict(list)
        for item in queryset:
            grouped_result[item['Product_Category_Description']].append({
                "Price_Brand": item['value_range'],
                "Count": item['count']
            })

        result = [
            {
                "item": category,
                "Data": sorted(
                    data,
                    key=lambda x: price_order.index(x['Price_Brand']) if x['Price_Brand'] in price_order else len(price_order)
                )
            }
            for category, data in grouped_result.items()
        ]
        employees = EmployeeAuth.objects.filter(
            division='Tanishq',
            designation__icontains='RSO'
        ).values('emp_id', 'name').exclude(Emp_Status='In Active')

        data = {
            'category_counts': category_counts,
            'sub_category': result,
            'employees': list(employees)
        }

        return Response(data)

from datetime import date
@api_view(['GET','POST','PATCH'])
def Daily_Audit_View(request):
    if request.method == 'GET':
        emp_no=request.query_params.get('Emp_No')
        task_id=request.query_params.get('Task_Id')
        if task_id and emp_no:
            tasks = Daily_Stock_Task.objects.filter(
                Task_Id=task_id,
                Rso_No=emp_no
            ).values('Task_Id', 'Counter_Name', 'Item_Code','LOT_Number','Product_Category_Description','Product_Group_Description')

            result = defaultdict(lambda: {"Task_Id": "", "Counter_Name": "", "Items": []})

            for task in tasks:
                task_id_val = task['Task_Id']
                counter_name = task['Counter_Name']
                item_code = task['Item_Code']
                lot_number = task['LOT_Number']
                product_group_description = task['Product_Group_Description']
                product_category_description = task['Product_Category_Description']

                entry = Daily_Stock_Task_Entry.objects.filter(Task_Id=task_id_val, Item_Code=item_code,LOT_Number=lot_number).first()

                item_data = {
                    "Item_Code": item_code,
                    "Quantity": entry.Quantity if entry else "",
                    "Remarks": entry.Remarks if entry else "",
                    "Unit_Weight": entry.Unit_Weight if entry else "",
                    "Status": entry.Status if entry else "",
                    "LOT_Number": lot_number,
                    "Product_Category_Description": product_category_description,
                    "Product_Group_Description": product_group_description,
                    "Attachment": entry.Attachment.url if entry and entry.Attachment and entry.Attachment.name else "",
                }

                result[task_id_val]["Task_Id"] = task_id_val
                result[task_id_val]["Counter_Name"] = counter_name
                result[task_id_val]["Items"].append(item_data)

            return Response(list(result.values()))
        if emp_no:
            data = Daily_Stock_Task.objects.filter(
                Rso_No=emp_no,
                Date=date.today()
            ).values('Task_Id', 'Counter_Name', 'Date').distinct()
            return Response(list(data))

    if request.method == 'POST':
        try:
            data = request.data.copy()
            if 'Created_At' not in data:
                data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            serializer = Daily_Stock_Task_Entry_Serializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
    if request.method == 'PATCH':
        item_code =request.data.get('Item_Code')
        lot_number = request.data.get('LOT_Number')
        task_id = request.data.get('Task_Id')

        if item_code and task_id:
            try:
                entry = Daily_Stock_Task_Entry.objects.get(
                    Item_Code=item_code,
                    LOT_Number=lot_number,
                    Task_Id=task_id
                )

                new_quantity = request.data.get('Quantity')
                new_unit_weight = request.data.get('Unit_Weight')
                new_attachment = request.FILES.get('Attachment')  
                new_remarks = request.data.get('Remarks')
                if new_remarks:
                    if isinstance(new_remarks, str):
                        try:
                            new_remarks = json.loads(new_remarks)
                        except json.JSONDecodeError:
                            return Response({"error": "Invalid JSON for Remarks"}, status=400)
                    entry.Remarks = new_remarks

                timeline_entry = {
                    "timestamp": timezone.now().isoformat(),
                    "pq": entry.Quantity,
                    "puw": entry.Unit_Weight,
                    "nq": new_quantity if new_quantity is not None else entry.Quantity,
                    "nuw": new_unit_weight if new_unit_weight is not None else entry.Unit_Weight,
                    "nr": new_remarks if new_remarks is not None else entry.Remarks,
                    "nua": new_attachment.name if new_attachment else (entry.Attachment.name if entry.Attachment else None)
                }

                if not entry.Timeline:
                    entry.Timeline = []

                entry.Timeline.append(timeline_entry)

                if new_quantity is not None:
                    entry.Quantity = new_quantity
                if new_unit_weight is not None:
                    entry.Unit_Weight = new_unit_weight
                if new_attachment:
                    entry.Attachment = new_attachment
                if new_remarks is not None:
                    entry.Remarks = new_remarks

                entry.save()

                return Response({
                    "message": "Entry updated successfully",
                    "timeline": entry.Timeline
                })

            except Daily_Stock_Task_Entry.DoesNotExist:
                return Response({"error": "Entry not found"}, status=404)
        else:
            tasks = Daily_Stock_Task_Entry.objects.filter(Task_Id=task_id)

            if not tasks.exists():
                return Response({'error': 'Task not found'}, status=status.HTTP_404_NOT_FOUND)

            data = {
                'Status': request.data.get('Status'),  
                'Status_Timeline': timezone.now()      
            }

            tasks.update(**data)

            serializer = Daily_Stock_Task_Entry_Serializer(tasks, many=True)
            return Response({'message': 'Status updated successfully', 'tasks': serializer.data}, status=status.HTTP_200_OK)
        


from django.db.models import Count, Subquery, OuterRef,Exists,DateField
@api_view(['GET'])
def get_daily_stock(request):
    date = request.query_params.get('Date')
    task_id = request.query_params.get('Task_Id')
    
    if date:
        completed_count_subquery = Daily_Stock_Task_Entry.objects.filter(
            Task_Id=OuterRef('Task_Id')
        ).values('Task_Id').annotate(
            completed_count=Count('id')
        ).values('completed_count')

        not_verified_exists = Daily_Stock_Task_Entry.objects.filter(
            Task_Id=OuterRef('Task_Id')
        ).exclude(Status="Verified")

        data = (
            Daily_Stock_Task.objects.filter(Date=date)
            .values('Task_Id', 'Counter_Name', 'Rso_Name', 'Rso_No')
            .annotate(
                task_count=Count('Task_Id'),
                completed_count=Subquery(completed_count_subquery),
                Status=Case(
                    When(~Exists(not_verified_exists), then=Value("Verified")),
                    default=Value("Pending"),   # or "Partially Verified"
                    output_field=CharField(),
                )
            )
            .distinct()
        )
        
        return Response(list(data))
    elif task_id:
        entries = Daily_Stock_Task_Entry.objects.filter(Task_Id=task_id).values(
            'Task_Id', 'Item_Code', 'Quantity', 'Remarks', 'Unit_Weight', 'Status','Attachment','LOT_Number'
        )

        result = defaultdict(lambda: {"Task_Id": "", "Counter_Name": "", "Items": []})

        for entry in entries:
            task_id_val = entry['Task_Id']
            item_code = entry['Item_Code']
            lot_number = entry['LOT_Number']

            task = Daily_Stock_Task.objects.filter(Task_Id=task_id_val, Item_Code=item_code,LOT_Number=lot_number).latest('id')
            if not task:
                continue  

            counter_name = task.Counter_Name

            upload = Daily_Stock_Upload.objects.filter(Item_Code=item_code).latest('id')
            upload_quantity = upload.Quantity if upload else 0  
            upload_weight = upload.Unit_Weight if upload else 0  

            item_data = {
                "Item_Code": item_code,
                "Quantity": entry['Quantity'],
                "Acutal_Quantity": upload_quantity, 
                "Remarks": entry['Remarks'],
                "Unit_Weight": entry['Unit_Weight'],
                "Acutal_Unit_Weight": upload_weight, 
                "Status": entry['Status'],
                "Attachment": entry['Attachment'],
                
            }

            result[task_id_val]["Task_Id"] = task_id_val
            result[task_id_val]["Counter_Name"] = counter_name
            result[task_id_val]["Items"].append(item_data)

        return Response(list(result.values()))


from django.db.models import Sum, Count, F
@api_view(['GET'])
def Sales_Events_Reports(request):
    month = request.query_params.get('Month')
    year = request.query_params.get('Year')
    rso_no = request.query_params.get('Rso_No')

    qs = Sales_Report.objects.all().exclude(Transaction_Type='GRN')

    if month:
        month_list = [int(m) for m in month.split(',')]
        qs = qs.filter(Doc_Date__month__in=month_list)

    if year:
        year_list = [int(y) for y in year.split(',')]
        qs = qs.filter(Doc_Date__year__in=year_list)

    if rso_no:
        rso_no_list = [r.strip() for r in rso_no.split(',')]
        qs = qs.filter(Rso_No__in=rso_no_list)

    queryset = (
        qs.values("Occasion_Name", year=F("Doc_Date__year"), month=F("Doc_Date__month"))
        .annotate(
            Count=Count("id"),
            Total_Amount=Sum("Total_Invoice_Value")   # 👈 adjust field if needed
        )
        .order_by("year", "month", "Occasion_Name")
    )

    grouped_result = defaultdict(lambda: defaultdict(list))
    for item in queryset:
        total = item["Total_Amount"] or 0
        total_2dp = round(total, 2)
        grouped_result[(item["year"], item["month"])]["Year"] = item["year"]
        grouped_result[(item["year"], item["month"])]["Month"] = item["month"]
        grouped_result[(item["year"], item["month"])]["Occasions"].append({
            "Occasion": item["Occasion_Name"],
            "Count": item["Count"],
            "Total_Amount": total_2dp
        })

    result = list(grouped_result.values())

    employees = EmployeeAuth.objects.filter(
        division="Tanishq",
        designation__icontains="RSO"
    ).values("emp_id", "name").exclude(Emp_Status="In Active")

    data = {
        "events": result,
        "employees": list(employees)
    }

    return Response(data)


@api_view(['GET', 'PATCH'])
def Missing_Counter_Name(request):
    if request.method == 'GET':
        data = Daily_Stock_Upload.objects.filter(
            Counter_Name__isnull=True
        ).values('Item_Code', 'Product_Category_Description', 'Product_Group_Description','Uploaded_Date')
        return Response(list(data))
    
    elif request.method == 'PATCH':
        item_code = request.query_params.get('Item_Code')
        uploaded_date = request.query_params.get('Uploaded_Date')
        new_counter_name = request.data.get('Counter_Name')
        
        if not item_code or not new_counter_name or not uploaded_date:
            return Response(
                {'error': 'Both Item_Code & Uploaded_Date (query param) and Counter_Name (body) are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            item = Daily_Stock_Upload.objects.get(Item_Code=item_code,Counter_Name__isnull=True,Uploaded_Date=uploaded_date)
            item.Counter_Name = new_counter_name
            item.save()
            
            master_counter = Master_Counter.objects.create(
                Counter_Name=new_counter_name,
                Product_Category_Description=item.Product_Category_Description,
                Product_Group_Description=item.Product_Group_Description
            )
            
            return Response({
                'success': f'Counter_Name updated for Item_Code {item_code}',
                'master_counter_id': master_counter.id
            }, status=status.HTTP_200_OK)
        
        except Daily_Stock_Upload.DoesNotExist:
            return Response(
                {'error': f'Item with Item_Code {item_code} does not exist'},
                status=status.HTTP_404_NOT_FOUND
            )
        
        except Exception as e:                                                                                              
            return Response(
                {'error': f'Unexpected error: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

@api_view(['GET'])
def Difference_In_Daily_Stock(request):
    start_date = request.query_params.get('Start_Date')
    end_date = request.query_params.get('End_Date')
    refresh = request.query_params.get('Refresh', 'False').lower() == 'true'

    if refresh and not start_date and not end_date:
        today_sales = Sales_Report.objects.values_list("Item_Code", "Lot_Number", "Doc_No", "Doc_Date")
        sales_set = set(today_sales)

        updated_count = 0
        if sales_set:
            status_conditions = [
                When(Item_Code=item_code, LOT_Number=lot_number, then=Value("Sold"))
                for item_code, lot_number, doc_no, date in sales_set
            ]
            doc_no_conditions = [
                When(Item_Code=item_code, LOT_Number=lot_number, then=Value(doc_no))
                for item_code, lot_number, doc_no, date in sales_set
            ]
            date_conditions = [
                When(Item_Code=item_code, LOT_Number=lot_number, then=Value(date))
                for item_code, lot_number, doc_no, date in sales_set
            ]

            updated_count = Daily_Stock_Upload.objects.update(
                Status=Case(*status_conditions, default=F("Status"), output_field=CharField()),
                Document_No=Case(*doc_no_conditions, default=F("Document_No"), output_field=CharField()),
                Date=Case(*date_conditions, default=F("Date"), output_field=DateField())
            )

        return Response({
            "message": "Stock statuses refreshed successfully.",
            "updated_records": updated_count
        })

    if start_date and end_date:

        start_stocks = (
            Daily_Stock_Upload.objects.filter(Uploaded_Date__contains=start_date)
            .values("Item_Code", "LOT_Number", "Product_Category_Description", "Product_Group_Description")
            .annotate(
                record_count=Count("id"),
                total_qty=Sum("Quantity")
            )
        )
        start_dict = {
            (row["Item_Code"], row["LOT_Number"]): {
                "count": row["record_count"],
                "qty": row["total_qty"],
                "Product_Category_Description": row["Product_Category_Description"],
                "Product_Group_Description": row["Product_Group_Description"]
            }
            for row in start_stocks
        }

        end_stocks = (
            Daily_Stock_Upload.objects.filter(Uploaded_Date__contains=end_date)
            .values("Item_Code", "LOT_Number", "Product_Category_Description", "Product_Group_Description")
            .annotate(
                record_count=Count("id"),
                total_qty=Sum("Quantity")
            )
        )
        if not end_stocks.exists():
            return Response(
                {"error": f"No data found for end date {end_date}"},
                status=400
            )
        end_dict = {
            (row["Item_Code"], row["LOT_Number"]): {
                "count": row["record_count"],
                "qty": row["total_qty"],
                "Product_Category_Description": row["Product_Category_Description"],
                "Product_Group_Description": row["Product_Group_Description"]
            }
            for row in end_stocks
        }

        start_total_records = sum(v["count"] for v in start_dict.values())
        end_total_records = sum(v["count"] for v in end_dict.values())

        sales_report_items = {
            (row["Item_Code"], row["Lot_Number"]): {
                "Doc_No": row["Doc_No"],
                "Doc_Date": row["Doc_Date"]
            }
            for row in Sales_Report.objects.values("Item_Code", "Lot_Number", "Doc_No", "Doc_Date")
        }


        all_stock_status = {
            (row["Item_Code"], row["LOT_Number"]): {
                "Status": row["Status"],
                "Document_No": row["Document_No"],
                "Date": row["Date"],
                "Branch": row["Branch"]
            }
            for row in Daily_Stock_Upload.objects.values("Item_Code", "LOT_Number", "Status", "Document_No", "Date","Branch")
        }

        sale_items = []
        for item in start_dict.keys():
            if item not in end_dict:
                if item in sales_report_items:
                    status = "Sold"
                    document_no = sales_report_items[item]["Doc_No"]
                    date = sales_report_items[item]["Doc_Date"]
                    branch = ""
                else:
                    stock_info = all_stock_status.get(item, {})
                    status = stock_info.get("Status", "")
                    document_no = stock_info.get("Document_No", "")
                    date = stock_info.get("Date", "")
                    branch = stock_info.get("Branch", "")

                sale_items.append({
                    "Item_Code": item[0],
                    "LOT_Number": item[1],
                    "Product_Category_Description": start_dict[item]["Product_Category_Description"],
                    "Product_Group_Description": start_dict[item]["Product_Group_Description"],
                    "Status": status,
                    "Document_No": document_no,
                    "Date": date,
                    "Branch": branch
                })


        new_items = [
            {
                "Item_Code": item[0],
                "LOT_Number": item[1],
                "Product_Category_Description": end_dict[item]["Product_Category_Description"],
                "Product_Group_Description": end_dict[item]["Product_Group_Description"]
            }
            for item in end_dict.keys() if item not in start_dict
        ]

        qty_diff_items = []
        for key in start_dict.keys() & end_dict.keys():
            diff = end_dict[key]["qty"] - start_dict[key]["qty"]
            if diff != 0:
                qty_diff_items.append({
                    "Item_Code": key[0],
                    "LOT_Number": key[1],
                    "Start_Qty": start_dict[key]["qty"],
                    "End_Qty": end_dict[key]["qty"],
                    "Difference": abs(diff),
                    "Status": "New" if diff > 0 else "Sold"
                })

        result = {
            "Start_Date": start_date,
            "Start_Total_Records": start_total_records,
            "End_Date": end_date,
            "End_Total_Records": end_total_records,
            "Out": {
                "Count": len(sale_items),
                "Details": sale_items,
            },
            "New": {
                "Count": len(new_items),
                "Details": new_items,
            },
            "Coins_Quantity_Difference": {
                "Count": len(qty_diff_items),
                "Details": qty_diff_items,
            }
        }

        return Response(result)
    
    
@api_view(['GET'])
def purple_cust_feedback_count(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        month = request.query_params.get('Month')
        year = request.query_params.get('Year')

        if not month or not year:
            return Response({'error': 'Month and Year are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            month = int(month)
            year = int(year)
            start_date = date(year, month, 1)
            current_year = start_date.year

            date_list = [(start_date + timedelta(days=i)).replace(year=2000) for i in range(-21, 22)]
            month_day_list = [(d.month, d.day) for d in date_list]
            q_filter = Q()
            for m, d in month_day_list:
                q_filter |= Q(Birthday__month=m, Birthday__day=d)
                q_filter |= Q(Anniversary__month=m, Anniversary__day=d)
                q_filter |= Q(Spouse_Birthday__month=m, Spouse_Birthday__day=d)

            result = []

            employees = [emp_no] if emp_no else MJ_Customer_Purple.objects.values_list('RSO_No', flat=True).distinct()

            for emp in employees:
                customers = MJ_Customer_Purple.objects.filter(RSO_No=emp).filter(q_filter)
                total_count = customers.count()
                serialized_customers = MJ_Customer_Purple_Serializer(customers, many=True).data

                purchase_count = 0
                purchase_data_list = []

                for cust in customers:
                    cust_purchases = []
                    if cust.Update:
                        updates = cust.Update
                        if isinstance(updates, str):
                            updates = json.loads(updates)
                        year_entries = updates.get(str(current_year), [])
                        for entry in year_entries:
                            events = entry.get("events", "")
                            if any(e in events for e in ["Birthday", "Anniversary", "Spouse_Birthday"]):
                                cust_purchases.append(entry)
                    if cust_purchases:
                        purchase_count += 1
                        purchase_data_list.append({
                            "customer_id": cust.id,
                            "Encircle_Id": getattr(cust, "Encircle_Id", ""),
                            "Mobile_No": getattr(cust, "Mobile_No", ""),
                            "purchases": cust_purchases
                        })

                result.append({
                    "Emp_No": emp,
                    "total_count": total_count,
                    "total_customers": serialized_customers,
                    "purchase_count": purchase_count,
                    "purchase_data": purchase_data_list
                })

            return Response(result, status=status.HTTP_200_OK)

        except Exception as e:
            import traceback
            traceback.print_exc()
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['POST'])
def Daily_Stock_Update(request):
    if request.method == 'POST':
        if 'file' in request.FILES:
            uploaded_file = request.FILES['file']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = update_daily_stock_upload(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def Count_Daily_Stock_Entry(request):
    start_date = request.query_params.get('Start_Date')
    end_date = request.query_params.get('End_Date')

    if not start_date or not end_date:
        return Response({"error": "Start_Date and End_Date are required."}, status=400)

    try:
        # Query with all grouping levels
        queryset = (
            Daily_Stock_Upload.objects
            .filter(Date__range=[start_date, end_date])
            .exclude(Status__isnull=True)
            .values("Status", "Product_Category_Description", "Product_Group_Description")
            .annotate(count=Count("id"))
            .order_by("Status", "Product_Category_Description", "Product_Group_Description")
        )

        result = {}      
        for row in queryset:  
            status = row["Status"]
            category = row["Product_Category_Description"]
            group = row["Product_Group_Description"]

            if status not in result:
                result[status] = {
                    "Status": status,
                    "count": 0,
                    "Details": {}
                }

            result[status]["count"] += row["count"]

            if category not in result[status]["Details"]:
                result[status]["Details"][category] = {
                    "Product_Category_Description": category,
                    "count": 0,
                    "Details": {}
                }

            result[status]["Details"][category]["count"] += row["count"]

            if group not in result[status]["Details"][category]["Details"]:
                result[status]["Details"][category]["Details"][group] = {
                    "Product_Group_Description": group,
                    "count": 0
                }

            result[status]["Details"][category]["Details"][group]["count"] += row["count"]

        final_output = list(result.values())
        for status_data in final_output:
            status_data["Details"] = list(status_data["Details"].values())
            for cat in status_data["Details"]:
                cat["Details"] = list(cat["Details"].values())

    except Exception as e:
        return Response({"error": str(e)}, status=500)

    return Response(final_output)


@api_view(['GET','POST','PATCH'])
def Best_Deal_View(request):
    if request.method == 'POST':
        try:
            if 'file' in request.FILES:
                best_deal_id = request.POST.get('Best_Deal_ID')
                if not best_deal_id:
                    return Response({'error': 'Best_Deal_ID is required'}, status=status.HTTP_400_BAD_REQUEST)

                uploaded_file = request.FILES['file']
                if not (uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx')):
                    return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)

                created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                success, message = import_best_deal_upload(uploaded_file, best_deal_id, created_at)

                if success:
                    return Response({'message': message}, status=status.HTTP_201_CREATED)
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)

            else:
                data = request.data.copy()
                if 'Create_At' not in data:
                    data['Create_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                serializer = Best_Deal_Serializer(data=data)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_201_CREATED)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        except Exception as e:
            return Response({"message": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'GET':
        best_deal_id=request.query_params.get("Best_Deal_ID")
        if best_deal_id:
            data_info=Best_Deal_Upload.objects.filter(Best_Deal_ID=best_deal_id)
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(data_info, request)
            serializer = Best_Deal_Upload_Serializer(paginated_queryset, many=True)
            return paginator.get_paginated_response(serializer.data)
        else:
            deals = Best_Deal.objects.all()
            deal_ids = deals.values_list('Best_Deal_ID', flat=True)

            upload_counts = (
                Best_Deal_Upload.objects
                .filter(Best_Deal_ID__in=deal_ids)
                .values('Best_Deal_ID')
                .annotate(
                    plain_count=Count('id', filter=Q(Cluster='Plain')),
                    stud_count=Count('id', filter=Q(Cluster='Stud')) 
                )
            )

            upload_map = {
                item['Best_Deal_ID']: {
                    'plain_count': item['plain_count'],
                    'stud_count': item['stud_count']
                }
                for item in upload_counts
            }

            serializer = Best_Deal_Serializer(deals, many=True)
            response_data = serializer.data

            for item in response_data:
                best_deal_id = item['Best_Deal_ID']
                if best_deal_id in upload_map:
                    item['Data'] = "Uploaded"
                    item['Plain_Count'] = upload_map[best_deal_id]['plain_count']
                    item['Stud_Count'] = upload_map[best_deal_id]['stud_count']
                else:
                    item['Data'] = "Not Uploaded"
                    item['Plain_Count'] = 0
                    item['Stud_Count'] = 0

            return Response(response_data)
    elif request.method == 'PATCH':
        best_deal_id = request.query_params.get("Best_Deal_ID")
        try:
            project_info = Best_Deal.objects.get(Best_Deal_ID=best_deal_id)
            serializer = Best_Deal_Serializer(project_info, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

from decimal import Decimal
import math
from django.db.models import Q, Sum

# @api_view(['GET'])
# def Incentive_Reached_View(request):
#     best_deal_id = request.query_params.get('Best_Deal_ID')
#     branch = request.query_params.get('BTQ')  
#     if not best_deal_id:
#         deals = Best_Deal.objects.all()
#         response_list = []

#         for deal in deals:
#             all_sales_qs = Sales_Report.objects.filter(
#                 Doc_Date__range=[deal.Start_Date, deal.End_Date]
#             ).exclude(Transaction_Type='GRN')

#             total_invoice_value = all_sales_qs.aggregate(
#                 total=Sum('Total_Invoice_Value')
#             )['total'] or 0
#             total_invoice_value = Decimal(str(total_invoice_value))

#             deal_summary = {
#                 "Best_Deal_ID": deal.Best_Deal_ID,
#                 "Best_Deal_Name": deal.Best_Deal_Name,
#                 "Start_Date": deal.Start_Date,
#                 "End_Date": deal.End_Date,
#                 "Store_Target": float(deal.Store_Target or 0),
#                 "Total_Invoice_Value": float(round(total_invoice_value, 2))
#             }

#             response_list.append(deal_summary)

#         return Response(response_list, status=200)


#     try:
#         deal = Best_Deal.objects.get(Best_Deal_ID=best_deal_id)

#         all_sales_qs = Sales_Report.objects.filter(
#             Doc_Date__range=[deal.Start_Date, deal.End_Date]
#         ).exclude(Transaction_Type='GRN')

#         def get_deal_items(btq=None):
#             qs = Best_Deal_Upload.objects.filter(Best_Deal_ID=best_deal_id)
#             if btq:
#                 qs = qs.filter(BTQ=btq)
#             return list(qs.values('variant', 'lot_no'))

#         def resolve_best_deal_qs(branch_sales, deal_items):
#             variants = []
#             strict_q = Q()
#             for it in deal_items:
#                 v = it.get('variant')
#                 l = it.get('lot_no')
#                 if not v:
#                     continue
#                 variants.append(v)
#                 if l:
#                     strict_q |= Q(Item_Code=v, Lot_Number=l)
#                 else:
#                     strict_q |= Q(Item_Code=v)

#             if not variants:
#                 return Sales_Report.objects.none(), Decimal(0)

#             strict_qs = branch_sales.filter(strict_q)
#             strict_total = strict_qs.aggregate(total=Sum('Total_Invoice_Value'))['total'] or Decimal(0)

#             if strict_total:
#                 return strict_qs, Decimal(strict_total)

#             relaxed_qs = branch_sales.filter(Item_Code__in=variants)
#             relaxed_total = relaxed_qs.aggregate(total=Sum('Total_Invoice_Value'))['total'] or Decimal(0)
#             return relaxed_qs, Decimal(relaxed_total)

#         if branch:
#             branch_sales = all_sales_qs.filter(Location_Code=branch)
#             total_invoice_value = branch_sales.aggregate(total=Sum('Total_Invoice_Value'))['total'] or Decimal(0)

#             deal_items = get_deal_items(branch)
#             if deal_items:
#                 best_deal_qs, total_best_deal_amount = resolve_best_deal_qs(branch_sales, deal_items)

#                 studded_total_ucp = best_deal_qs.filter(
#                     CFA_Product_Code_Description__icontains="Studded"
#                 ).aggregate(total_ucp=Sum('Total_UCP'))['total_ucp'] or Decimal(0)

#                 plain_total_ucp = best_deal_qs.filter(
#                     CFA_Product_Code_Description__icontains="Plain"
#                 ).aggregate(total_ucp=Sum('Total_UCP'))['total_ucp'] or Decimal(0)

#                 studded_incentive = int(Decimal(studded_total_ucp) // Decimal(100000)) * 1800
#                 plain_incentive = int(Decimal(plain_total_ucp) // Decimal(100000)) * 1000
#                 total_incentive = studded_incentive + plain_incentive

#                 invoice_by_login = branch_sales.values('Login_ID').annotate(total=Sum('Total_Invoice_Value'))
#                 best_deal_by_login = best_deal_qs.values('Login_ID').annotate(total=Sum('Total_Invoice_Value'))
#                 best_deal_map = {row["Login_ID"]: row["total"] for row in best_deal_by_login}

#                 studded_qs = best_deal_qs.filter(
#                     CFA_Product_Code_Description__icontains="Studded"
#                 ).values("Login_ID", "Item_Code", "Lot_Number").annotate(total_ucp=Sum("Total_UCP"))

#                 plain_qs = best_deal_qs.filter(
#                     CFA_Product_Code_Description__icontains="Plain"
#                 ).values("Login_ID", "Item_Code", "Lot_Number").annotate(total_ucp=Sum("Total_UCP"))

#                 studded_map, studded_total_map = {}, {}
#                 for row in studded_qs:
#                     studded_map.setdefault(row["Login_ID"], []).append({
#                         "Item_Code": row["Item_Code"],
#                         "Lot_No": row["Lot_Number"],
#                         "Total_UCP": float(round(row["total_ucp"] or 0, 2))
#                     })
#                     studded_total_map[row["Login_ID"]] = studded_total_map.get(row["Login_ID"], 0) + (row["total_ucp"] or 0)

#                 plain_map, plain_total_map = {}, {}
#                 for row in plain_qs:
#                     plain_map.setdefault(row["Login_ID"], []).append({
#                         "Item_Code": row["Item_Code"],
#                         "Lot_No": row["Lot_Number"],
#                         "Total_UCP": float(round(row["total_ucp"] or 0, 2))
#                     })
#                     plain_total_map[row["Login_ID"]] = plain_total_map.get(row["Login_ID"], 0) + (row["total_ucp"] or 0)

#                 best_deal_by_rso = []
#                 for row in invoice_by_login:
#                     login_id = row["Login_ID"]
#                     if not login_id:
#                         continue

#                     studded_total = studded_total_map.get(login_id, 0)
#                     plain_total = plain_total_map.get(login_id, 0)
#                     studded_incentive_rso = int(Decimal(studded_total) // Decimal(100000)) * 1800
#                     plain_incentive_rso = int(Decimal(plain_total) // Decimal(100000)) * 1000
#                     total_incentive_rso = studded_incentive_rso + plain_incentive_rso

#                     best_deal_by_rso.append({
#                         "Login_ID": login_id,
#                         "Total_Invoice_Value": float(round(row["total"] or 0, 2)),
#                         "Total_Best_Deal_Amount": float(round(best_deal_map.get(login_id, 0) or 0, 2)),
#                         "Studded_Total_UCP": float(round(studded_total or 0, 2)),
#                         "Plain_Total_UCP": float(round(plain_total or 0, 2)),
#                         "Studded_Incentive": studded_incentive_rso,
#                         "Plain_Incentive": plain_incentive_rso,
#                         "Total_Incentive": total_incentive_rso,
#                         "Studded_Items": studded_map.get(login_id, []),
#                         "Plain_Items": plain_map.get(login_id, []),
#                     })
#             else:
#                 total_best_deal_amount = 0
#                 total_incentive = studded_incentive = plain_incentive = 0
#                 best_deal_by_rso = []
#                 studded_total_ucp = plain_total_ucp = Decimal(0)

#             return Response({
#                 "Best_Deal_ID": best_deal_id,
#                 "Start_Date": deal.Start_Date,
#                 "End_Date": deal.End_Date,
#                 "Best_Deal_Name": deal.Best_Deal_Name,
#                 "Store_Target": deal.Store_Target,
#                 "BTQ": branch,
#                 "Total_Invoice_Value": float(round(total_invoice_value or 0, 2)),
#                 "Total_Best_Deal_Amount": float(round(total_best_deal_amount or 0, 2)),
#                 "Studded_Total_UCP": float(round(studded_total_ucp or 0, 2)),
#                 "Plain_Total_UCP": float(round(plain_total_ucp or 0, 2)),
#                 "Studded_Incentive": studded_incentive,
#                 "Plain_Incentive": plain_incentive,
#                 "Total_Incentive": total_incentive,
#                 "Best_Deal_By_Rso": best_deal_by_rso
#             })

#         else:
#             branches = all_sales_qs.values('Location_Code').annotate(total=Sum('Total_Invoice_Value'))
#             response_data = {
#                 "Best_Deal_ID": best_deal_id,
#                 "Start_Date": deal.Start_Date,
#                 "End_Date": deal.End_Date,
#                 "Best_Deal_Name": deal.Best_Deal_Name,
#                 "Store_Target": deal.Store_Target
#             }

#             for b in branches:
#                 loc = b['Location_Code']
#                 total_invoice_value = b['total'] or Decimal(0)

#                 branch_sales = all_sales_qs.filter(Location_Code=loc)
#                 deal_items = get_deal_items(loc)

#                 if deal_items:
#                     best_deal_qs, total_best_deal_amount = resolve_best_deal_qs(branch_sales, deal_items)

#                     studded_by_login = best_deal_qs.filter(
#                         CFA_Product_Code_Description__icontains="Studded"
#                     ).values("Login_ID").annotate(total_ucp=Sum("Total_UCP"))

#                     plain_by_login = best_deal_qs.filter(
#                         CFA_Product_Code_Description__icontains="Plain"
#                     ).values("Login_ID").annotate(total_ucp=Sum("Total_UCP"))

#                     studded_incentive = 0
#                     studded_total_ucp = Decimal(0)
#                     for row in studded_by_login:
#                         login = row.get('Login_ID')
#                         ucp = Decimal(str(row.get('total_ucp') or 0))
#                         studded_total_ucp += ucp
#                         if not login:
#                             continue
#                         studded_incentive += int(ucp // Decimal(100000)) * 1800

#                     plain_incentive = 0
#                     plain_total_ucp = Decimal(0)
#                     for row in plain_by_login:
#                         login = row.get('Login_ID')
#                         ucp = Decimal(str(row.get('total_ucp') or 0))
#                         plain_total_ucp += ucp
#                         if not login:
#                             continue
#                         plain_incentive += int(ucp // Decimal(100000)) * 1000

#                     total_incentive = studded_incentive + plain_incentive

#                 else:
#                     total_best_deal_amount = Decimal(0)
#                     studded_total_ucp = plain_total_ucp = Decimal(0)
#                     studded_incentive = plain_incentive = total_incentive = 0

#                 response_data[loc] = {
#                     "Total_Invoice_Value": float(round(total_invoice_value or 0, 2)),
#                     "Total_Best_Deal_Amount": float(round(total_best_deal_amount or 0, 2)),
#                     "Studded_Total_UCP": float(round(studded_total_ucp or 0, 2)),
#                     "Plain_Total_UCP": float(round(plain_total_ucp or 0, 2)),
#                     "Studded_Incentive": studded_incentive,
#                     "Plain_Incentive": plain_incentive,
#                     "Total_Incentive": total_incentive
#                 }

#             return Response(response_data)

#     except Best_Deal.DoesNotExist:
#         return Response({"error": "Best_Deal_ID not found"}, status=404)

@api_view(['GET'])
def Incentive_Reached_View(request):
    best_deal_id = request.query_params.get('Best_Deal_ID')
    branch = request.query_params.get('BTQ')  
    if not best_deal_id:
        deals = Best_Deal.objects.all()
        response_list = []

        for deal in deals:
            all_sales_qs = Sales_Report.objects.filter(
                Doc_Date__range=[deal.Start_Date, deal.End_Date]
            ).exclude(Transaction_Type='GRN')

            total_invoice_value = all_sales_qs.aggregate(
                total=Sum('Total_Invoice_Value')
            )['total'] or 0
            total_invoice_value = Decimal(str(total_invoice_value))

            deal_summary = {
                "Best_Deal_ID": deal.Best_Deal_ID,
                "Best_Deal_Name": deal.Best_Deal_Name,
                "Start_Date": deal.Start_Date,
                "End_Date": deal.End_Date,
                "Store_Target": float(deal.Store_Target or 0),
                "Total_Invoice_Value": float(round(total_invoice_value, 2))
            }

            response_list.append(deal_summary)

        return Response(response_list, status=200)


    try:
        deal = Best_Deal.objects.get(Best_Deal_ID=best_deal_id)

        all_sales_qs = Sales_Report.objects.filter(
            Doc_Date__range=[deal.Start_Date, deal.End_Date]
        ).exclude(Transaction_Type='GRN')

        def get_deal_items(btq=None):
            qs = Best_Deal_Upload.objects.filter(Best_Deal_ID=best_deal_id)
            if btq:
                qs = qs.filter(BTQ=btq)
            return list(qs.values('variant', 'lot_no'))

        def resolve_best_deal_qs(branch_sales, deal_items):
            variants = []
            strict_q = Q()
            for it in deal_items:
                v = it.get('variant')
                l = it.get('lot_no')
                if not v:
                    continue
                variants.append(v)
                if l:
                    strict_q |= Q(Item_Code=v, Lot_Number=l)
                else:
                    strict_q |= Q(Item_Code=v)

            if not variants:
                return Sales_Report.objects.none(), Decimal(0)

            strict_qs = branch_sales.filter(strict_q)
            strict_total = strict_qs.aggregate(total=Sum('Total_Invoice_Value'))['total'] or Decimal(0)

            if strict_total:
                return strict_qs, Decimal(strict_total)

            relaxed_qs = branch_sales.filter(Item_Code__in=variants)
            relaxed_total = relaxed_qs.aggregate(total=Sum('Total_Invoice_Value'))['total'] or Decimal(0)
            return relaxed_qs, Decimal(relaxed_total)

        if branch:
            branch_sales = all_sales_qs.filter(Location_Code=branch)
            total_invoice_value = branch_sales.aggregate(total=Sum('Total_Invoice_Value'))['total'] or Decimal(0)

            deal_items = get_deal_items(branch)
            if deal_items:
                best_deal_qs, total_best_deal_amount = resolve_best_deal_qs(branch_sales, deal_items)

                studded_total_ucp = best_deal_qs.filter(
                    CFA_Product_Code_Description__icontains="Studded"
                ).aggregate(total_ucp=Sum('Total_UCP'))['total_ucp'] or Decimal(0)

                plain_total_ucp = best_deal_qs.filter(
                    CFA_Product_Code_Description__icontains="Plain"
                ).aggregate(total_ucp=Sum('Total_UCP'))['total_ucp'] or Decimal(0)

                studded_incentive = int(Decimal(studded_total_ucp) // Decimal(100000)) * 1800
                plain_incentive = int(Decimal(plain_total_ucp) // Decimal(100000)) * 1000
                total_incentive = studded_incentive + plain_incentive

                invoice_by_login = branch_sales.values('Rso_No', 'Rso_Name').annotate(total=Sum('Total_Invoice_Value'))
                best_deal_by_login = best_deal_qs.values('Rso_No').annotate(total=Sum('Total_Invoice_Value'))
                best_deal_map = {row["Rso_No"]: row["total"] for row in best_deal_by_login}

                studded_qs = best_deal_qs.filter(
                    CFA_Product_Code_Description__icontains="Studded"
                ).values("Rso_No", "Item_Code", "Lot_Number").annotate(total_ucp=Sum("Total_UCP"))

                plain_qs = best_deal_qs.filter(
                    CFA_Product_Code_Description__icontains="Plain"
                ).values("Rso_No", "Item_Code", "Lot_Number").annotate(total_ucp=Sum("Total_UCP"))

                studded_map, studded_total_map = {}, {}
                for row in studded_qs:
                    studded_map.setdefault(row["Rso_No"], []).append({
                        "Item_Code": row["Item_Code"],
                        "Lot_No": row["Lot_Number"],
                        "Total_UCP": float(round(row["total_ucp"] or 0, 2))
                    })
                    studded_total_map[row["Rso_No"]] = studded_total_map.get(row["Rso_No"], 0) + (row["total_ucp"] or 0)

                plain_map, plain_total_map = {}, {}
                for row in plain_qs:
                    plain_map.setdefault(row["Rso_No"], []).append({
                        "Item_Code": row["Item_Code"],
                        "Lot_No": row["Lot_Number"],
                        "Total_UCP": float(round(row["total_ucp"] or 0, 2))
                    })
                    plain_total_map[row["Rso_No"]] = plain_total_map.get(row["Rso_No"], 0) + (row["total_ucp"] or 0)

                best_deal_by_rso = []
                for row in invoice_by_login:
                    login_id = row["Rso_No"]
                    rso_Name = row.get("Rso_Name") or ""
                    if not login_id:
                        continue

                    studded_total = studded_total_map.get(login_id, 0)
                    plain_total = plain_total_map.get(login_id, 0)
                    # Only include if RSO has Best Deal items
                    if studded_total == 0 and plain_total == 0:
                        continue
                    studded_incentive_rso = int(Decimal(studded_total) // Decimal(100000)) * 1800
                    plain_incentive_rso = int(Decimal(plain_total) // Decimal(100000)) * 1000
                    total_incentive_rso = studded_incentive_rso + plain_incentive_rso
                   

                    best_deal_by_rso.append({
                        "Rso_No": login_id,
                        "Rso_Name" : row.get("Rso_Name") or "",
                        "Total_Invoice_Value": float(round(row["total"] or 0, 2)),
                        "Total_Best_Deal_Amount": float(round(best_deal_map.get(login_id, 0) or 0, 2)),
                        "Studded_Total_UCP": float(round(studded_total or 0, 2)),
                        "Plain_Total_UCP": float(round(plain_total or 0, 2)),
                        "Studded_Incentive": studded_incentive_rso,
                        "Plain_Incentive": plain_incentive_rso,
                        "Total_Incentive": total_incentive_rso,
                        "Studded_Items": studded_map.get(login_id, []),
                        "Plain_Items": plain_map.get(login_id, []),
                    })
            else:
                total_best_deal_amount = 0
                total_incentive = studded_incentive = plain_incentive = 0
                best_deal_by_rso = []
                studded_total_ucp = plain_total_ucp = Decimal(0)

            return Response({
                "Best_Deal_ID": best_deal_id,
                "Start_Date": deal.Start_Date,
                "End_Date": deal.End_Date,
                "Best_Deal_Name": deal.Best_Deal_Name,
                "Store_Target": deal.Store_Target,
                "BTQ": branch,
                "Total_Invoice_Value": float(round(total_invoice_value or 0, 2)),
                "Total_Best_Deal_Amount": float(round(total_best_deal_amount or 0, 2)),
                "Studded_Total_UCP": float(round(studded_total_ucp or 0, 2)),
                "Plain_Total_UCP": float(round(plain_total_ucp or 0, 2)),
                "Studded_Incentive": studded_incentive,
                "Plain_Incentive": plain_incentive,
                "Total_Incentive": total_incentive,
                "Best_Deal_By_Rso": best_deal_by_rso
            })

        else:
            branches = all_sales_qs.values('Location_Code').annotate(total=Sum('Total_Invoice_Value'))
            response_data = {
                "Best_Deal_ID": best_deal_id,
                "Start_Date": deal.Start_Date,
                "End_Date": deal.End_Date,
                "Best_Deal_Name": deal.Best_Deal_Name,
                "Store_Target": deal.Store_Target
            }

            for b in branches:
                loc = b['Location_Code']
                total_invoice_value = b['total'] or Decimal(0)

                branch_sales = all_sales_qs.filter(Location_Code=loc)
                deal_items = get_deal_items(loc)

                if deal_items:
                    best_deal_qs, total_best_deal_amount = resolve_best_deal_qs(branch_sales, deal_items)

                    studded_by_login = best_deal_qs.filter(
                        CFA_Product_Code_Description__icontains="Studded"
                    ).values("Login_ID").annotate(total_ucp=Sum("Total_UCP"))

                    plain_by_login = best_deal_qs.filter(
                        CFA_Product_Code_Description__icontains="Plain"
                    ).values("Login_ID").annotate(total_ucp=Sum("Total_UCP"))

                    studded_incentive = 0
                    studded_total_ucp = Decimal(0)
                    for row in studded_by_login:
                        login = row.get('Login_ID')
                        ucp = Decimal(str(row.get('total_ucp') or 0))
                        studded_total_ucp += ucp
                        if not login:
                            continue
                        studded_incentive += int(ucp // Decimal(100000)) * 1800

                    plain_incentive = 0
                    plain_total_ucp = Decimal(0)
                    for row in plain_by_login:
                        login = row.get('Login_ID')
                        ucp = Decimal(str(row.get('total_ucp') or 0))
                        plain_total_ucp += ucp
                        if not login:
                            continue
                        plain_incentive += int(ucp // Decimal(100000)) * 1000

                    total_incentive = studded_incentive + plain_incentive

                else:
                    total_best_deal_amount = Decimal(0)
                    studded_total_ucp = plain_total_ucp = Decimal(0)
                    studded_incentive = plain_incentive = total_incentive = 0

                response_data[loc] = {
                    "Total_Invoice_Value": float(round(total_invoice_value or 0, 2)),
                    "Total_Best_Deal_Amount": float(round(total_best_deal_amount or 0, 2)),
                    "Studded_Total_UCP": float(round(studded_total_ucp or 0, 2)),
                    "Plain_Total_UCP": float(round(plain_total_ucp or 0, 2)),
                    "Studded_Incentive": studded_incentive,
                    "Plain_Incentive": plain_incentive,
                    "Total_Incentive": total_incentive
                }

            return Response(response_data)

    except Best_Deal.DoesNotExist:
        return Response({"error": "Best_Deal_ID not found"}, status=404)

