from django.db import models
from datetime import date,datetime
import json
from django.utils.timezone import now
# Create your models here.

class Appointment_Booking(models.Model):
    Appointment_Date=models.DateField(null=True,blank=True)
    Appointment_Time=models.CharField(max_length=100,null=True,blank=True)
    Type_Of_Service=models.CharField(max_length=100,null=True,blank=True)
    Time_Of_Service=models.CharField(max_length=100,null=True,blank=True)
    Appointment_Type=models.CharField(max_length=100,null=True,blank=True)
    Appointment_Remarks=models.TextField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile=models.BigIntegerField(null=True,blank=True)
    Customer_Email=models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.TextField(null=True,blank=True)
    Customer_Type=models.CharField(max_length=100,null=True,blank=True)
    Appointment_ID=models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Service_Adviser=models.CharField(max_length=100,null=True,blank=True)
    Car_Details=models.JSONField(null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)
    Kms_Travle=models.CharField(max_length=100,null=True,blank=True)
    Car_Purchare_Date=models.DateField(null=True,blank=True)
    Last_Service_Date=models.DateField(null=True,blank=True)
    Last_Service_Kms=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):

        if not self.Appointment_ID:
            year = self.Appointment_Date.strftime("%Y")  
            count = Appointment_Booking.objects.filter(Appointment_Date__year=year).count() + 1  
            self.Appointment_ID = f"Appoint-{year}-{count}"   
            self.Status = 'Booked'
        if not self.Customer_Type:
            if Master_Custmer.objects.filter(Customer_Mobile=self.Customer_Mobile).exists():
                self.Customer_Type='Existing'
            else:
                self.Customer_Type='New'

        if self.Status =='Confirmed':
            Job_Card.objects.create(
                Appointment_ID=self.Appointment_ID,
                Customer_Name=self.Customer_Name,
                Customer_Mobile=self.Customer_Mobile,
                Customer_Type=self.Customer_Type,
                Customer_Address=self.Customer_Address,
                Car_Details=self.Car_Details,
                Service_Adviser=self.Service_Adviser,
                Type_Of_Service=self.Type_Of_Service,
                Created_At=datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                Kms_Travle=self.Kms_Travle,
                Car_Purchare_Date=self.Car_Purchare_Date,
                Last_Service_Date=self.Last_Service_Date,
                Last_Service_Kms=self.Last_Service_Kms,
            )
            
        if not Master_Custmer.objects.filter(Customer_Mobile=self.Customer_Mobile).exists():
            car_list = json.loads(self.Car_Details) if isinstance(self.Car_Details, str) else self.Car_Details

            for car in car_list:
                Master_Custmer.objects.create(
                    Customer_Name=self.Customer_Name,
                    Customer_Mobile=self.Customer_Mobile,
                    Customer_Address=self.Customer_Address,
                    Customer_Mail_ID=self.Customer_Email,
                    Car_Name=car.get("Name", ""),
                    Car_Model=car.get("ManufactureYear", ""),
                    Car_Type=car.get("Type", ""),
                    Car_Registration=car.get("Registration", ""),
                    Created_At=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )
        
             
        super(Appointment_Booking, self).save(*args, **kwargs)
 

class Job_Card(models.Model):
    Job_Card_No=models.CharField(max_length=100,null=True,blank=True)
    Job_Card_Date=models.DateField(default=date.today)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile=models.BigIntegerField(null=True,blank=True)
    Customer_Type=models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.TextField(null=True,blank=True)
    Car_Details=models.JSONField(null=True,blank=True)
    Service_Adviser=models.CharField(max_length=100,null=True,blank=True)
    Service_Agent=models.CharField(max_length=100,null=True,blank=True)
    Appointment_ID=models.CharField(max_length=100,null=True,blank=True)
    Type_Of_Service=models.CharField(max_length=100,null=True,blank=True)
    Start_Time=models.TimeField(null=True,blank=True)
    End_Time=models.TimeField(null=True,blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)
    Service_Agent_Signature=models.CharField(max_length=100,null=True,blank=True)
    Service_Adviser_Signature=models.CharField(max_length=100,null=True,blank=True)
    Customer_Signature=models.CharField(max_length=100,null=True,blank=True)
    Road_Test_Observations=models.JSONField(null=True,blank=True)
    Advice_To_Customer=models.TextField(null=True,blank=True)
    Work_Done=models.JSONField(null=True,blank=True)
    Electrical_Check=models.JSONField(null=True,blank=True)
    Kms_Travle=models.CharField(max_length=100,null=True,blank=True)
    Car_Purchare_Date=models.DateField(null=True,blank=True)
    Last_Service_Date=models.DateField(null=True,blank=True)
    Last_Service_Kms=models.CharField(max_length=100,null=True,blank=True)
    def save (self, *args, **kwargs):
        if not self.Job_Card_No:
            year = self.Job_Card_Date.strftime("%Y")  
            count = Job_Card.objects.filter(Job_Card_Date__year=year).count() + 1  
            self.Job_Card_No = f"Appoint-{year}-{count}"
        
        if self.Status == 'Completed':
            car_list = json.loads(self.Car_Details) if isinstance(self.Car_Details, str) else self.Car_Details
            for car in car_list:
                Service_Info.objects.create(
                    Customer_Name=self.Customer_Name,
                    Customer_No=self.Customer_Mobile,
                    Service_Type=self.Type_Of_Service,
                    Service_KMS=self.Last_Service_Kms,
                    Kms_Travel=self.Kms_Travle,
                    Car_Purchare_Date=self.Car_Purchare_Date,
                    Last_Service_Date=self.Last_Service_Date,
                    Car_Name=car.get("Name", ""),
                    Car_Model=car.get("ManufactureYear", ""),
                    Car_Type=car.get("Type", ""),
                    Car_Registration=car.get("Registration", ""),
                    Service_Date=datetime.now().strftime('%Y-%m-%d'),
                    Created_At=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                )

            
        super(Job_Card, self).save(*args, **kwargs)


class Feedback(models.Model):
    Feedback_Date=models.DateField(default=date.today)
    Feedback_Type=models.CharField(max_length=100,null=True,blank=True)
    Feedback_Remarks=models.TextField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile=models.BigIntegerField(null=True,blank=True)
    Job_Card_No=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)

class Master_Custmer(models.Model):
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile=models.BigIntegerField(null=True,blank=True)
    Customer_Address=models.TextField(null=True,blank=True)
    Customer_Mail_ID=models.TextField(null=True,blank=True)
    Customer_ID=models.CharField(max_length=100,null=True,blank=True)
    Car_Name=models.CharField(max_length=100,null=True,blank=True)
    Car_Model=models.CharField(max_length=100,null=True,blank=True)
    Car_Type=models.CharField(max_length=100,null=True,blank=True)
    Car_Registration=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Customer_ID:
            self.Customer_ID = f"{'Cust'}-{self.Customer_Mobile}"
        super(Master_Custmer, self).save(*args, **kwargs)



class Test_Drive_Details(models.Model):
    Test_Drive_Date=models.DateField(default=date.today)
    Test_Drive_Time=models.TimeField(null=True,blank=True)
    Test_Drive_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile=models.BigIntegerField(null=True,blank=True)
    Car_Details=models.JSONField(null=True,blank=True)
    Service_Adviser=models.CharField(max_length=100,null=True,blank=True)
    Attachment=models.FileField(upload_to='DL/',null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)

class Employees(models.Model):
    Employee_Name=models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Degisnation=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.BigIntegerField(null=True,blank=True)

class Service_Types(models.Model):
    Service_Type=models.CharField(max_length=100,null=True,blank=True)
    Time_Need=models.CharField(max_length=100,null=True,blank=True)

class Master_Cars(models.Model):
    Car_Name=models.CharField(max_length=100,null=True,blank=True)
    Car_Model=models.CharField(max_length=100,null=True,blank=True)
    Car_Type=models.CharField(max_length=100,null=True,blank=True)
    Car_Image=models.FileField(upload_to='Car_Images/',null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)

from django.utils.dateparse import parse_date
from datetime import timedelta

class Service_Info(models.Model):
    Car_Name = models.CharField(max_length=100, null=True, blank=True)
    Customer_Name = models.CharField(max_length=100, null=True, blank=True)    
    Customer_No = models.CharField(max_length=100, null=True, blank=True)    
    Service_Type = models.CharField(max_length=100, null=True, blank=True)
    Service_KMS = models.CharField(max_length=100, null=True, blank=True)
    Kms_Travel = models.CharField(max_length=100, null=True, blank=True)
    Service_Date = models.CharField(max_length=100, null=True, blank=True)
    Car_Purchare_Date = models.DateField(null=True, blank=True)
    Created_At = models.DateTimeField(null=True, blank=True)
    Car_Model = models.CharField(max_length=100, null=True, blank=True)
    Car_Type = models.CharField(max_length=100, null=True, blank=True)
    Last_Service_Date = models.DateField(null=True, blank=True)
    Expected_Service_Date = models.DateField(null=True, blank=True)
    Expected_Service_Kms = models.CharField(max_length=100, null=True, blank=True)
    Service_Info_Id = models.CharField(max_length=100, null=True, blank=True)
    Car_Registration = models.CharField(max_length=100, null=True, blank=True)
    
    def save(self, *args, **kwargs):
        if not self.Service_Info_Id:
            year = self.Car_Purchare_Date.strftime("%Y") if self.Car_Purchare_Date else "0000"
            count = Service_Info.objects.filter(Car_Purchare_Date__year=year).count() + 1  
            self.Service_Info_Id = f"service-{year}-{count}"

        service_date = parse_date(self.Service_Date) if isinstance(self.Service_Date, str) else self.Service_Date
        last_service_kms = self.Service_KMS if self.Service_KMS else 0
        print("last_service_kms",last_service_kms)

        if service_date and self.Kms_Travel:
            try:
                current_kms = int(self.Kms_Travel.replace('k', '000'))  # Convert "6k" -> 6000
                last_service_reference_date = self.Last_Service_Date if self.Last_Service_Date else self.Car_Purchare_Date
                days_since_last_service = (service_date - last_service_reference_date).days if last_service_reference_date else 0
                print("days_since_last_service",days_since_last_service)
                next_kms = self.get_next_service_kms(current_kms)
                if next_kms:

                    self.Expected_Service_Kms = next_kms 
                    print("next_kms",next_kms)

                if days_since_last_service > 0:
                    avg_kms_per_day = (current_kms-int(last_service_kms)) / days_since_last_service
                    print('avg_kms_per_day',avg_kms_per_day)
                    remaining_kms = next_kms 
                    print('current_kms',current_kms)
                    days_to_next_service = (remaining_kms-int(self.Kms_Travel))/ avg_kms_per_day
                    print('days_to_next_service',days_to_next_service)

                    self.Expected_Service_Date = service_date + timedelta(days=round(days_to_next_service)) 
                    print('timedelta(days=round(days_to_next_service)) ',timedelta(days=round(days_to_next_service)) )
                    print('self.Expected_Service_Date',self.Expected_Service_Date)
            except ValueError:
                pass  

        Service_Calls_Info.objects.create(
            Customer_Name=self.Customer_Name,
            Customer_No=self.Customer_No,
            Service_Type=self.Service_Type,
            Expected_Service_Date=self.Expected_Service_Date,
            Completed_Service_Date=self.Service_Date,
            Completed_Service_Date_Kms=self.Kms_Travel,
            Expected_Service_Kms=self.Expected_Service_Kms,
            Car_Name=self.Car_Name,
            Car_Model=self.Car_Model,
            Car_Type=self.Car_Type,
            Car_Registration=self.Car_Registration,
            Service_Info_Id=self.Service_Info_Id,
            Status='Auto',
            Created_At=datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        )

    # def save(self, *args, **kwargs):
    #     if not self.Service_Info_Id:
    #         year = self.Car_Purchare_Date.strftime("%Y") if self.Car_Purchare_Date else "0000"
    #         count = Service_Info.objects.filter(Car_Purchare_Date__year=year).count() + 1  
    #         self.Service_Info_Id = f"service-{year}-{count}"

    #     # Determine Base Date
    #     service_date = parse_date(self.Service_Date) if isinstance(self.Service_Date, str) else self.Service_Date

    #     if service_date and self.Service_KMS:
    #         try:
    #             current_kms = int(self.Service_KMS.replace('k', '000'))  # Convert "6k" -> 6000
    #             days_since_last_service = (service_date - self.Last_Service_Date).days if self.Last_Service_Date else 0
    #             next_kms = self.get_next_service_kms(current_kms)
    #             if next_kms:

    #                 self.Expected_Service_Kms = next_kms 

    #             if days_since_last_service > 0:
    #                 avg_kms_per_day = current_kms / days_since_last_service
    #                 remaining_kms = next_kms # Remaining kms to next service
    #                 days_to_next_service = remaining_kms / avg_kms_per_day

    #                 self.Expected_Service_Date = service_date + timedelta(days=round(days_to_next_service)) 
    #         except ValueError:
    #             pass  # Handle invalid data gracefully

    #     Service_Calls_Info.objects.create(
    #         Customer_Name=self.Customer_Name,
    #         Customer_No=self.Customer_No,
    #         Service_Type=self.Service_Type,
    #         Expected_Service_Date=self.Expected_Service_Date,
    #         Completed_Service_Date=self.Service_Date,
    #         Completed_Service_Date_Kms=self.Service_KMS,
    #         Expected_Service_Kms=self.Expected_Service_Kms,
    #         Car_Name=self.Car_Name,
    #         Car_Model=self.Car_Model,
    #         Car_Type=self.Car_Type,
    #         Car_Registration=self.Car_Registration,
    #         Service_Info_Id=self.Service_Info_Id,
    #         Status='Auto',
    #         Created_At=datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    #     )

    #     super(Service_Info, self).save(*args, **kwargs)

    def get_next_service_kms(self, current_kms):
        """ Fetch the next milestone from Service_Type_Info based on current service kms. """
        service_intervals = []
        paid_service_intervals = []

        # Fetch all service intervals (Free + Paid)
        free_services = Service_Type_Info.objects.values_list("Free_Service", flat=True)
        paid_services = Service_Type_Info.objects.values_list("Paid_Service", flat=True)

        # Convert and merge intervals
        for kms in free_services:
            if kms:
                service_intervals.append(int(kms.replace('k', '000')))
        for kms in paid_services:
            if kms:
                paid_service_intervals.append(int(kms.replace('k', '000')))
                service_intervals.append(int(kms.replace('k', '000')))

        service_intervals = sorted(set(service_intervals))  
        paid_service_intervals = sorted(set(paid_service_intervals))  

        # Find next service kms
        for kms in service_intervals:
            if kms > current_kms:  
                return kms  

        if paid_service_intervals:
            last_paid_service = paid_service_intervals[-1]
            return last_paid_service + 10000  

        return None  


class Service_Type_Info(models.Model):
    Free_Service=models.CharField(max_length=100,null=True,blank=True)
    Paid_Service=models.CharField(max_length=100,null=True,blank=True)


class Service_Calls_Info(models.Model):
    Customer_Name = models.CharField(max_length=100, null=True, blank=True)
    Customer_No = models.CharField(max_length=100, null=True, blank=True)
    Service_Type = models.CharField(max_length=100, null=True, blank=True)
    Completed_Service_Date = models.DateField(null=True, blank=True)
    Completed_Service_Date_Kms = models.CharField(max_length=100, null=True, blank=True)
    Expected_Service_Date = models.DateField(null=True, blank=True)
    Cm_Updated_Service_Kms = models.CharField(max_length=100, null=True, blank=True)
    Expected_Service_Kms = models.CharField(max_length=100, null=True, blank=True)
    Cm_Updated_Service_Date = models.CharField(max_length=100, null=True, blank=True)
    Car_Model = models.CharField(max_length=100, null=True, blank=True)
    Car_Name = models.CharField(max_length=100, null=True, blank=True)
    Car_Type = models.CharField(max_length=100, null=True, blank=True)
    Car_Registration = models.CharField(max_length=100, null=True, blank=True)
    Status = models.CharField(max_length=100, null=True, blank=True)
    Created_At = models.DateTimeField(null=True, blank=True)
    Service_Info_Id = models.CharField(max_length=100, null=True, blank=True)
    Auto_Updated_Service_Date = models.DateField(null=True, blank=True)
    Auto_Updated_Service_Kms = models.CharField(max_length=100, null=True, blank=True)
    Call_ID = models.CharField(max_length=100, null=True, blank=True)
    Call_Status = models.CharField(max_length=100, null=True, blank=True)
    
    def save(self, *args, **kwargs):
        if not self.Call_ID:
            current_year = now().year  
            current_month = now().strftime('%b')  
            last_call = Service_Calls_Info.objects.filter(
                Call_ID__startswith=f"CF-{current_year}-{current_month}"
            ).order_by('-id').first()

            last_number = int(last_call.Call_ID.split('-')[-1]) if last_call else 0
            self.Call_ID = f"CF-{current_year}-{current_month}-{last_number + 1}"
        super(Service_Calls_Info, self).save(*args, **kwargs)
    
    def get_next_service_kms(self, current_kms):
        """ Fetch the next milestone from Service_Type_Info based on current service kms. """
        service_intervals = []
        paid_service_intervals = []

        # Fetch all service intervals (Free + Paid)
        free_services = Service_Type_Info.objects.values_list("Free_Service", flat=True)
        paid_services = Service_Type_Info.objects.values_list("Paid_Service", flat=True)

        # Convert and merge intervals
        for kms in free_services:
            if kms:
                service_intervals.append(int(kms.replace('k', '000')))
        for kms in paid_services:
            if kms:
                paid_service_intervals.append(int(kms.replace('k', '000')))
                service_intervals.append(int(kms.replace('k', '000')))

        service_intervals = sorted(set(service_intervals))  
        paid_service_intervals = sorted(set(paid_service_intervals))  

        # Find next service kms
        for kms in service_intervals:
            if kms > current_kms:  
                return kms  

        if paid_service_intervals:
            last_paid_service = paid_service_intervals[-1]
            return last_paid_service + 10000  

        return None  