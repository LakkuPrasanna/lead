from rest_framework.decorators import api_view
from rest_framework import status
from rest_framework.response import Response
from datetime import date,datetime
from django.utils.timezone import now
from django.db.models import Count
from showroomapp.models import (Appointment_Booking,Service_Types,Master_Cars,Job_Card,Feedback,Employees,Master_Custmer,Test_Drive_Details,
                                Service_Info,Service_Calls_Info)
from showroomapp.serializers import (Appointment_Booking_Serializer,Service_Types_Serializer,Master_Cars_Serializer,Job_Card_Serializer,Feedback_Serializer,Employees_Serializer,Master_Custmer_Serializer,
                                     Test_Drive_Serializer,Service_Calls_Info_Serializer,Service_Info_Serializer)


@api_view(['GET','PATCH','POST'])
def Appointment_Booking_View(request):
    if request.method=='POST':
        data = request.data.copy()
        if 'Created_At' not in data or not data['Created_At']:
            data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Appointment_Booking_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method=='GET':
        data = Appointment_Booking.objects.filter().exclude(Status='Postponed') # Get the latest record in a queryset
        serializer = Appointment_Booking_Serializer(data, many=True)  # Keep many=True
        return Response(serializer.data)
    elif request.method=='PATCH':
        try:
            # Fetch the original appointment
            appointment = Appointment_Booking.objects.filter(Appointment_ID=request.data.get("Appointment_ID")).latest('id')
        except Appointment_Booking.DoesNotExist:
            return Response({"error": "Appointment not found"}, status=status.HTTP_404_NOT_FOUND)

        serializer = Appointment_Booking_Serializer(appointment, data=request.data, partial=True)

        if serializer.is_valid():
            if request.data.get("Status") == "Postponed":
                # Mark the existing appointment as postponed
                appointment.Status = "Postponed"
                appointment.save()

                # Create a new appointment with updated fields
                new_appointment_data = serializer.validated_data.copy()
                new_appointment_data["Status"] = "Pending"  # Or default status for new appointments
                new_appointment_data["Created_At"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

                # Ensure new appointment gets a unique identifier
                new_appointment_data.pop("Appointment_ID", None)  # Remove old ID if necessary
                new_appointment = Appointment_Booking.objects.create(**new_appointment_data)
                
                new_serializer = Appointment_Booking_Serializer(new_appointment)
                return Response(new_serializer.data, status=status.HTTP_201_CREATED)
            else:
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET','PATCH','POST'])
def Service_Types_View(request):
    if request.method=='POST':
        serializer = Service_Types_Serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method=='GET':
        data=Service_Types.objects.all()
        serializer=Service_Types_Serializer(data,many=True)
        return Response(serializer.data)
    elif request.method=='PATCH':
        try:
            appointment = Service_Types.objects.get(id=request.data.get("id"))
        except Service_Types.DoesNotExist:
            return Response({"error": "Appointment not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = Service_Types_Serializer(appointment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET','PATCH','POST'])
def Master_Cars_View(request):
    if request.method=='POST':
        serializer = Master_Cars_Serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method=='GET':
        data=Master_Cars.objects.all()
        serializer=Master_Cars_Serializer(data,many=True)
        return Response(serializer.data)
    elif request.method=='PATCH':
        try:
            appointment = Master_Cars.objects.get(id=request.data.get("id"))
        except Master_Cars.DoesNotExist:
            return Response({"error": "Appointment not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = Master_Cars_Serializer(appointment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','POST','PATCH'])
def get_employees(request):
    if request.method=='POST':
        serializer = Employees_Serializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
    elif request.method == 'GET':
        employees = Employees.objects.all()
        serializer = Employees_Serializer(employees, many=True)
        return Response(serializer.data)
    elif request.method=='PATCH':
        try:
            appointment = Employees.objects.get(id=request.query_params.get("ID"))
        except Employees.DoesNotExist:
            return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = Employees_Serializer(appointment, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
@api_view(['GET','POST'])
def Get_Master_Custmer(request):
    if request.method=='POST':
        data = request.data.copy()
        if 'Created_At' not in data or not data['Created_At']:
            data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Master_Custmer_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'GET':
        employees = Master_Custmer.objects.all()
        serializer = Master_Custmer_Serializer(employees, many=True)
        return Response(serializer.data)


@api_view(['GET','PATCH','POST'])
def Job_Card_View(request):
    if request.method=='POST':
        data = request.data.copy()
        if 'Created_At' not in data or not data['Created_At']:
            data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Job_Card_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method=='GET':
        data=Job_Card.objects.all()
        serializer=Job_Card_Serializer(data,many=True)
        return Response(serializer.data)
    elif request.method == 'PATCH':
        job_card_no=request.data.get("Job_Card_No")
        if job_card_no:
            data=Job_Card.objects.get(Job_Card_No=job_card_no)
            serializer=Job_Card_Serializer(data,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error":"Job Card Number is required"},status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
def get_job_card_list(request):
    if request.method == 'GET':
        job_cards = Job_Card.objects.filter(Status='Completed').values('Job_Card_No', 'Customer_Name', 'Customer_Mobile')

        excluded_job_cards = Feedback.objects.values('Job_Card_No').annotate(count=Count('Job_Card_No')).filter(count__gte=3).values_list('Job_Card_No', flat=True)

        job_cards = job_cards.exclude(Job_Card_No__in=excluded_job_cards)

        return Response(list(job_cards))
    
@api_view(['POST','GET','PATCH'])
def Feedback_View(request):
    if request.method=='POST':
        data = request.data.copy()
        if 'Created_At' not in data or not data['Created_At']:
            data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Feedback_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method=='GET':
        data=Feedback.objects.all()
        serializer=Feedback_Serializer(data,many=True)
        return Response(serializer.data)
    elif request.method == 'PATCH':
        job_card_no=request.data.get("Job_Card_No")
        if job_card_no:
            data=Feedback.objects.get(Job_Card_No=job_card_no)
            serializer=Feedback_Serializer(data,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error":"Job Card Number is required"},status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST','GET','PATCH'])
def Test_Drive_Details_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        if 'Created_At' not in data or not data['Created_At']:
            data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Test_Drive_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method=='GET':
        data=Test_Drive_Details.objects.all()
        serializer=Test_Drive_Serializer(data,many=True)
        return Response(serializer.data)
    elif request.method == 'PATCH':
        job_card_no=request.data.get("Job_Card_No")
        if job_card_no:
            data=Test_Drive_Details.objects.get(Job_Card_No=job_card_no)
            serializer=Test_Drive_Serializer(data,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error":"Job Card Number is required"},status=status.HTTP_400_BAD_REQUEST)

from django.utils.dateparse import parse_date
from datetime import datetime, timedelta

@api_view(['POST','GET','PATCH'])
def Service_Calls_Info_View(request):
    if request.method == 'POST':
        data = request.data.copy()

        # Ensure Created_At is set to current datetime if not provided
        if 'Created_At' not in data or not data['Created_At']:
            data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if 'Expected_Service_Date' not in data or not data['Expected_Service_Date']:
            data['Expected_Service_Date'] = datetime.now().strftime('%Y-%m-%d')

        # Fetch last service record for this car
        last_service = Service_Calls_Info.objects.filter(Car_Registration=data.get("Car_Registration")).order_by('-Created_At').first()

        # # Get currently entered value
        if data.get("Cm_Updated_Service_Kms"):
            present_kms = int(data["Cm_Updated_Service_Kms"].replace('k', '000'))
        else:
            present_kms = 0 

        def convert_kms(value):
            """Convert a string like '65k' to 65000, or return integer if already numeric."""
            if isinstance(value, (int, float)):  # If already a number, return as integer
                return int(value)
            elif isinstance(value, str) and value.endswith('k'):  # Convert '6k' to 6000
                try:
                    return int(value.replace('k', '000'))
                except ValueError:
                    return None
            else:
                try:
                    return int(value)  # Convert directly if possible
                except ValueError:
                    return None

        if last_service:
            prev_expected_service_date = last_service.Completed_Service_Date
            if not prev_expected_service_date:
                prev_expected_service_date=last_service.Expected_Service_Date
            prev_expected_service_kms = last_service.Completed_Service_Date_Kms
        else:
            prev_expected_service_date = None
            prev_expected_service_kms = None

        # Convert Expected_Service_Date to a date object
        service_date = parse_date(data.get('Expected_Service_Date')) if isinstance(data.get('Expected_Service_Date'), str) else data.get('Expected_Service_Date')
        if service_date and prev_expected_service_date:
            days_since_last_service = (service_date - prev_expected_service_date).days
        else:
            days_since_last_service = 0

        if data.get("Cm_Updated_Service_Kms"):
            kms_value = data["Cm_Updated_Service_Kms"]
            
            if isinstance(kms_value, (int, float)):  # If already a number, use it as is
                current_kms = int(kms_value)
            elif isinstance(kms_value, str) and kms_value.endswith('k'):  # Convert "6k" to 6000
                current_kms = int(kms_value.replace('k', '000'))
            else:  # Handle unexpected cases
                try:
                    current_kms = int(kms_value)  # Attempt to convert directly
                except ValueError:
                    current_kms = None

        if current_kms and days_since_last_service > 0:
            avg_kms_per_day = (current_kms - convert_kms(last_service.Completed_Service_Date_Kms 
                   if last_service.Completed_Service_Date_Kms else last_service.Cm_Updated_Service_Kms)) / days_since_last_service
            print("avg_kms_per_day",avg_kms_per_day)

            next_kms = last_service.get_next_service_kms(current_kms) if last_service else None
            if next_kms:
                data["Auto_Updated_Service_Kms"] = str(next_kms)

                remaining_kms = next_kms
                days_to_next_service = (remaining_kms - present_kms) / avg_kms_per_day
                print("remaining_kms",remaining_kms)
                print("present_kms",present_kms)
                print("days_to_next_service",days_to_next_service)
                data["Auto_Updated_Service_Date"] = (service_date + timedelta(days=round(days_to_next_service))).strftime('%Y-%m-%d')

        serializer = Service_Calls_Info_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method=='GET':
        data=Service_Calls_Info.objects.all()
        serializer=Service_Calls_Info_Serializer(data,many=True)
        return Response(serializer.data)
    elif request.method == 'PATCH':
        call_id=request.query_params.get('Call_ID')
        if call_id:
            try:
                call = Service_Calls_Info.objects.get(Call_ID=call_id)
            except Service_Calls_Info.DoesNotExist:
                return Response({"detail": "Call not found."}, status=status.HTTP_404_NOT_FOUND)
            serializer = Service_Calls_Info_Serializer(call, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data)
            return Response
        else:
            return Response({"detail": "Call ID not provided."}, status=status.HTTP_400_BAD_REQUEST)
        
        
# @api_view(['POST','GET'])
# def Service_Calls_Info_View(request):
#     if request.method == 'POST':
#         data = request.data.copy()

#         # Ensure Created_At is set to current datetime if not provided
#         if 'Created_At' not in data or not data['Created_At']:
#             data['Created_At'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
#         if 'Expected_Service_Date' not in data or not data['Expected_Service_Date']:
#             data['Expected_Service_Date'] = datetime.now().strftime('%Y-%m-%d')

#         # Fetch last service record for this car
#         last_service = Service_Calls_Info.objects.filter(Car_Registration=data.get("Car_Registration")).order_by('-Created_At').first()

#         # Get currently entered value
#         if data.get("Cm_Updated_Service_Kms"):
#             present_kms = int(data["Cm_Updated_Service_Kms"].replace('k', '000'))
#         else:
#             present_kms = 0 


#         if last_service:
#             prev_expected_service_date = last_service.Completed_Service_Date
#             prev_expected_service_kms = last_service.Completed_Service_Date_Kms
#         else:
#             prev_expected_service_date = None
#             prev_expected_service_kms = None

#         # Convert Expected_Service_Date to a date object
#         service_date = parse_date(data.get('Expected_Service_Date')) if isinstance(data.get('Expected_Service_Date'), str) else data.get('Expected_Service_Date')

#         if service_date and prev_expected_service_date:
#             days_since_last_service = (service_date - prev_expected_service_date).days
#         else:
#             days_since_last_service = 0

#         # Convert KMs to integer (e.g., "6k" -> 6000)
#         if data.get("Cm_Updated_Service_Kms"):
#             current_kms = int(data["Cm_Updated_Service_Kms"].replace('k', '000'))
#         else:
#             current_kms = None

#         if current_kms and days_since_last_service > 0:
#             avg_kms_per_day = current_kms / days_since_last_service
#             print(avg_kms_per_day)

#             next_kms = last_service.get_next_service_kms(current_kms) if last_service else None
#             if next_kms:
#                 data["Auto_Updated_Service_Kms"] = str(next_kms)

#                 remaining_kms = next_kms
#                 days_to_next_service = (remaining_kms - present_kms) / avg_kms_per_day
#                 print(remaining_kms)
#                 print(present_kms)
#                 print(days_to_next_service)
#                 data["Auto_Updated_Service_Date"] = (service_date + timedelta(days=round(days_to_next_service))).strftime('%Y-%m-%d')

#         serializer = Service_Calls_Info_Serializer(data=data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#     elif request.method=='GET':
#         data=Service_Calls_Info.objects.all()
#         serializer=Service_Calls_Info_Serializer(data,many=True)
#         return Response(serializer.data)

@api_view(['GET'])
def Service_Info_View(request):
    if request.method == 'GET':
        data=Service_Info.objects.all()
        serializer=Service_Info_Serializer(data,many=True)
        return Response(serializer.data)
