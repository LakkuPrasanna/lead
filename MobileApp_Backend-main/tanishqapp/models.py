from django.db import models
from datetime import date,datetime,timedelta
from django.utils.timezone import now

from clientapp.models import office_details_emp,EmployeeAuth,Notifications

class StockEntry(models.Model):
    Category = models.CharField(max_length=255,null=True, blank=True)
    Counter_Name = models.CharField(max_length=255,null=True, blank=True)
    Emp_No = models.CharField(max_length=255,null=True, blank=True)
    Emp_Name = models.CharField(max_length=255,null=True, blank=True)
    When = models.CharField(max_length=255,null=True, blank=True)
    Gold_Plain = models.IntegerField(default=0)
    Gold_Studded = models.IntegerField(default=0)
    Platinum_Plain = models.IntegerField(default=0)
    Platinum_Studded = models.IntegerField(default=0)
    Plain_Jewellery_With_Stones = models.IntegerField(default=0)
    Studded_Color_Stones = models.IntegerField(default=0)
    MIA_Studded = models.IntegerField(default=0)
    MIA_Plain = models.IntegerField(default=0)
    CZ_Jewellery = models.IntegerField(default=0)
    Silver = models.IntegerField(default=0)
    # Gold_Coins = models.IntegerField(default=0)
    MIA_Color_Stones = models.IntegerField(default=0)
    Date = models.DateField(default=date.today)
    Timestamp = models.TimeField(null=True, blank=True)
    Emp_Request = models.CharField(max_length=255,null=True, blank=True)
    Head_Status = models.CharField(max_length=255,null=True, blank=True)
    patched = models.CharField(max_length=255,null=True, blank=True)
    Raised_Request = models.CharField(max_length=255,null=True, blank=True) 
    Request_When = models.CharField(max_length=255,null=True, blank=True)
    def save(self, *args, **kwargs):
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        self.Emp_Name = off_info.Emp_Name
        try:
            if self.Counter_Name is None:
                master_counter_name = Master_Counter_Name.objects.filter(Emp_No=self.Emp_No).latest('id')
                self.Counter_Name = master_counter_name.Counter_Name
        except Master_Counter_Name.DoesNotExist:
            self.Counter_Name = ""
        
        super().save(*args, **kwargs)



class Master_Counter_Name(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Counter_Name = models.CharField(max_length=100,null=True,blank=True)
    From_Date =models.DateField(null=True,blank=True) 
    To_Date = models.DateField(null=True,blank=True) 
    Status = models.CharField(max_length=100,null=True,blank=True)
    Counter_Counter_Incharge = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateTimeField(default=date.today)
    def save(self,*args,**kwargs):
        if self.Emp_No: 
            self.Status='Active'
            Master_Counter_Name.objects.filter(Emp_No=self.Emp_No, Status="Active").update(Status="In Active")
        super().save(*args, **kwargs)



class Master_Counter_Category(models.Model):
    Counter_Name=models.CharField(max_length=100,null=True,blank=True)
    Category=models.JSONField(null=True,blank=True)
    class Meta:
        unique_together = ['Counter_Name']

class Ticket_For_Stock(models.Model):
    Emp_No=models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Reason=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(null=True,blank=True)
    Timestamp=models.TimeField(null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Head_Name=models.CharField(max_length=100,null=True,blank=True)
    Head_No=models.CharField(max_length=100,null=True,blank=True)
    Ticket_ID=models.CharField(max_length=100,null=True,blank=True)
    When=models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        if not self.Ticket_ID:
            year = self.Date.year if self.Date else datetime.now().year
            last_ticket = Ticket_For_Stock.objects.filter(Ticket_ID__startswith=f"stk-{year}-").order_by('-id').first()
            if last_ticket and last_ticket.Ticket_ID:
                last_sequence = int(last_ticket.Ticket_ID.split('-')[-1])
                new_sequence = last_sequence + 1
            else:
                new_sequence = 1
            self.Ticket_ID = f"stk-{year}-{new_sequence:04d}"

        stock_entries = StockEntry.objects.filter(
            Emp_No=self.Emp_No,
            Date=self.Date
        ).order_by('-id')

        for stock_entry in stock_entries:
            stock_entry.Emp_Request = self.Status
            stock_entry.Raised_Request = 'Request'
            stock_entry.Request_When = self.When
            stock_entry.save()
        stock_entrie = Coins.objects.filter(
            Emp_No=self.Emp_No,
            Date=self.Date
        ).order_by('-id')

        for stock_entry in stock_entrie:
            stock_entry.Emp_Request = self.Status
            stock_entry.Request_When = self.When
            stock_entry.Raised_Request = 'Request'
            stock_entry.save()
        off_info=office_details_emp.objects.filter(Designation='Senior RSO').first()
        if off_info:
            self.Head_Name=off_info.Emp_Name
            self.Head_No=off_info.Emp_No
        off_in=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_in:
            self.Emp_Name=off_in.Emp_Name
        super().save(*args, **kwargs)


class Coins(models.Model):
    Emp_No=models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    When=models.CharField(max_length=100,null=True,blank=True)
    Category=models.CharField(max_length=100,null=True,blank=True)
    Counter_Name=models.CharField(max_length=100,null=True,blank=True)
    One_gms=models.CharField(max_length=100,null=True,blank=True)
    Two_gms=models.CharField(max_length=100,null=True,blank=True)
    Four_gms=models.CharField(max_length=100,null=True,blank=True)
    Five_gms=models.CharField(max_length=100,null=True,blank=True)
    Eight_gms=models.CharField(max_length=100,null=True,blank=True)
    Ten_gms=models.CharField(max_length=100,null=True,blank=True)
    Twenty_gms=models.CharField(max_length=100,null=True,blank=True)
    Twenty_Five_gms=models.CharField(max_length=100,null=True,blank=True)
    Fifty_gms=models.CharField(max_length=100,null=True,blank=True)
    Hunder_gms=models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default=date.today)
    Timestamp = models.TimeField(null=True, blank=True)
    Emp_Request = models.CharField(max_length=255,null=True, blank=True)
    Head_Status = models.CharField(max_length=255,null=True, blank=True)
    patched = models.CharField(max_length=255,null=True, blank=True)
    Raised_Request = models.CharField(max_length=255,null=True, blank=True)
    Request_When = models.CharField(max_length=255,null=True, blank=True)
    def save(self, *args, **kwargs):
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        self.Emp_Name = off_info.Emp_Name
        try:
            if self.Counter_Name is None:
                master_counter_name = Master_Counter_Name.objects.filter(Emp_No=self.Emp_No).latest('id')
                self.Counter_Name = master_counter_name.Counter_Name
        except Master_Counter_Name.DoesNotExist:
            self.Counter_Name = ""
        
        super().save(*args, **kwargs)

class Master_Audit(models.Model):
    Names=models.CharField(max_length=100,null=True,blank=True)

class Audit_Assign_Details(models.Model):
    Assign_By=models.CharField(max_length=100,null=True,blank=True)
    Assign_By_Name=models.CharField(max_length=100,null=True,blank=True)
    Assign_To=models.CharField(max_length=100,null=True,blank=True)
    Assign_To_Name=models.CharField(max_length=100,null=True,blank=True)
    Counter_Name=models.CharField(max_length=100,null=True,blank=True)
    Assistant_No=models.CharField(max_length=100,null=True,blank=True)
    Assistant_Name=models.CharField(max_length=100,null=True,blank=True)
    Postpone=models.CharField(max_length=100,null=True,blank=True)
    Postpone_Date=models.DateField(null=True,blank=True)
    Create_Date=models.DateField(default = date.today)
    Audit_Date=models.DateField(null=True,blank=True)
    Audit_Time=models.TimeField(null=True,blank=True)
    Audit_ID=models.CharField(max_length=100,null=True,blank=True)
    Modified=models.CharField(max_length=500,null=True,blank=True)
    def save(self, *args, **kwargs):
        self.Assign_By_Name = office_details_emp.objects.filter(Emp_No=self.Assign_By).first()
        self.Assign_By_Name = self.Assign_By_Name.Emp_Name if self.Assign_By_Name else None

        self.Assign_To_Name = office_details_emp.objects.filter(Emp_No=self.Assign_To).first()
        self.Assign_To_Name = self.Assign_To_Name.Emp_Name if self.Assign_To_Name else None

        self.Assistant_Name = office_details_emp.objects.filter(Emp_No=self.Assistant_No).first()
        self.Assistant_Name = self.Assistant_Name.Emp_Name if self.Assistant_Name else None
        if not self.Audit_ID:
            from django.db.models import Q
            import re

            tickets = Audit_Assign_Details.objects.filter(Audit_ID__startswith='Assign-')

            latest_number = 0
            for ticket in tickets:
                match = re.match(r'Assign-(\d{4})$', ticket.Audit_ID)
                if match:
                    num = int(match.group(1))
                    if num > latest_number:
                        latest_number = num

            next_number = latest_number + 1

            formatted_number = f'{next_number:04}'

            self.Audit_ID = f'Assign-{formatted_number}'
        # if not self.Audit_ID:
            # count=Audit_Assign_Details.objects.count()+1
            # formatted_count = f'{count:04}'
            # self.Ticket_No= f'{"Assign"}-{formatted_count}'
            # count = Audit_Assign_Details.objects.filter(Assign_To=self.Assign_To).count() + 1
            # self.Audit_ID = f"Assign{count}-{self.Assign_To}"

        if self.Postpone is not None:
            Notifications.objects.create(
                            Emp_No=self.Assign_By,
                            Emp_Name=self.Assign_By_Name,
                            Assigned_Emp_No=self.Assign_To,
                            Assigned_Emp_Name=self.Assign_To_Name,
                            Table_Name='Audit_Assign',
                            Date=self.Postpone_Date
                        )
    
        super().save(*args, **kwargs)

import random
import requests

def get_holidays(year):
    url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/IN"
    response = requests.get(url)
    if response.status_code == 200:
        holidays = {date.fromisoformat(holiday["date"]) for holiday in response.json()}
        return holidays
    return set()

HOLIDAYS = get_holidays(date.today().year)

def get_next_working_day(start_date):
    next_date = start_date + timedelta(days=1)  # Start from the next day
    while next_date.weekday() in {5, 6} or next_date in HOLIDAYS:  # Skip weekends & holidays
        next_date += timedelta(days=1)
    return next_date

class Audit_Info(models.Model):
    Audit_Date = models.DateField(null=True, blank=True)
    Auditer_Name = models.CharField(max_length=100, null=True, blank=True)
    Auditer_No = models.CharField(max_length=100, null=True, blank=True)
    Issues = models.JSONField(null=True, blank=True)
    Audit_ID = models.CharField(max_length=100, null=True, blank=True)
    Auditer_Status = models.CharField(max_length=100, null=True, blank=True)
    Status = models.CharField(max_length=100, null=True, blank=True)
    Counter_Name = models.CharField(max_length=100, null=True, blank=True)
    Status_Date = models.DateField(null=True, blank=True)
    Timeline = models.TimeField(null=True, blank=True)
    Remarks = models.CharField(max_length=100, null=True, blank=True)

    def save(self, *args, **kwargs):

        if self.Status == "Verified":
            self.Status_Date= date.today()

            assigned_employees = set(Audit_Assign_Details.objects.values_list('Assign_To', flat=True))
            all_employees = set(EmployeeAuth.objects.filter(division='Tanishq',Emp_Status='Active',designation__icontains='RSO').values_list('emp_id', flat=True))
            unassigned_employees = list(all_employees - assigned_employees)

            if not unassigned_employees:
                unassigned_employees = list(all_employees)  

            new_assign_to = random.choice(unassigned_employees)

            assign_by=EmployeeAuth.objects.filter(designation='Floor Manager').last()
            assigned_counters = set(Audit_Assign_Details.objects.values_list('Counter_Name', flat=True))
            all_counters = set(Master_Counter_Category.objects.exclude(Counter_Name='Coin').values_list('Counter_Name', flat=True))
            unassigned_counters = list(all_counters - assigned_counters)

            if not unassigned_counters:
                unassigned_counters = list(all_counters)  

            new_counter_name = random.choice(unassigned_counters)
            audit_date = get_next_working_day(date.today())
            
            Audit_Assign_Details.objects.create(
                Assign_By=assign_by.emp_id,
                Assign_By_Name=None,
                Assign_To=new_assign_to,
                Assign_To_Name=None,  
                Counter_Name=new_counter_name,
                Create_Date=date.today(),
                Audit_Date=audit_date,
                Audit_Time=None,
                Audit_ID=None
            )

        self.Auditer_Name = office_details_emp.objects.filter(Emp_No=self.Auditer_No).first()
        self.Auditer_Name = self.Auditer_Name.Emp_Name if self.Auditer_Name else None
        if self.Status is not None:
            assign_by=EmployeeAuth.objects.filter(designation='Floor Manager').last()
            Notifications.objects.create(
                                Emp_No=self.Auditer_No,
                                Emp_Name=self.Auditer_Name,
                                Assigned_Emp_No=assign_by.emp_id,
                                Assigned_Emp_Name=assign_by.name,
                                Table_Name='Audit_Info',
                                Date=self.Audit_Date
                            )

        super().save(*args, **kwargs)
        
class Mj_Sales_Form(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Sale_ID=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateField(default = date.today)
    Timeline = models.TimeField(null=True, blank=True)
    Section1_Date=models.DateField(null=True,blank=True)
    Section1_Customer_Type=models.CharField(max_length=100,null=True,blank=True)
    Section2_Regular_Customer=models.TextField(null=True,blank=True)
    Section2_In_Case_Of_Old_Customer=models.CharField(max_length=100,null=True,blank=True)
    Section3_Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Section3_Customer_Contact_No=models.CharField(max_length=100,null=True,blank=True)
    Section3_Customer_State=models.TextField(null=True,blank=True)
    Section3_Customer_Area=models.TextField(null=True,blank=True)
    Section3_Customer_City=models.TextField(null=True,blank=True)
    Section3_District=models.CharField(max_length=100,null=True,blank=True)
    Section3_PinCode=models.CharField(max_length=100,null=True,blank=True)
    Section3_Customer_Occupation=models.CharField(max_length=200,null=True,blank=True)
    Section3_Date_Of_Birth=models.DateField(null=True,blank=True)
    Section3_BTL_Type=models.CharField(max_length=100,null=True,blank=True)
    Section3_Purpose_Of_Purchase=models.CharField(max_length=100,null=True,blank=True)
    Section4_Select_Category=models.CharField(max_length=100,null=True,blank=True)
    Section5_Kundan_Polki=models.CharField(max_length=100,null=True,blank=True)
    Section6_Ultra_Low_Diamond =models.CharField(max_length=100,null=True,blank=True)
    Section7_Studded_UCP =models.CharField(max_length=100,null=True,blank=True)
    Section8_Studded_Colour_Stones =models.CharField(max_length=100,null=True,blank=True)
    Section9_Platinum_Studded =models.CharField(max_length=100,null=True,blank=True)
    Section10_Platinum_Plain =models.CharField(max_length=100,null=True,blank=True)
    Section11_Plain_Jewellery_With_Stones =models.CharField(max_length=100,null=True,blank=True)
    Section12_Open_Polki_With_BOM =models.CharField(max_length=100,null=True,blank=True)
    Section13_MIA_Studded =models.CharField(max_length=100,null=True,blank=True)
    Section14_MIA_Plain =models.CharField(max_length=100,null=True,blank=True)
    Section15_Mangalsutra =models.CharField(max_length=100,null=True,blank=True)
    Section16_MIA_Colour_Stone =models.CharField(max_length=100,null=True,blank=True)
    Section17_High_Value_Studded =models.CharField(max_length=100,null=True,blank=True)
    Section18_Gold_Studded =models.CharField(max_length=100,null=True,blank=True)
    Section19_Gold_Plain_UCP_Jewellery =models.CharField(max_length=100,null=True,blank=True)
    Section20_Gold_Plain =models.CharField(max_length=100,null=True,blank=True)
    Section21_Bi_Metal_Plain =models.CharField(max_length=100,null=True,blank=True)
    Section22_Bi_Metal_Studded =models.CharField(max_length=100,null=True,blank=True)
    Section23_CZ_Jewellery =models.CharField(max_length=100,null=True,blank=True)
    Section24_Glass_Kundan =models.CharField(max_length=100,null=True,blank=True)
    Section25_Bangle_Sizes =models.CharField(max_length=100,null=True,blank=True)
    Section25_Other_Bangle_Sizes =models.TextField(null=True,blank=True)
    Section26_Ring_Sizes =models.CharField(max_length=100,null=True,blank=True)
    Section26_Other_Ring_Sizes=models.TextField(null=True,blank=True)
    Section27_Conversion_Status =models.CharField(max_length=100,null=True,blank=True)
    Section28_Price_Band_Width_NP =models.CharField(max_length=100,null=True,blank=True)
    Section29_Senior_RSO_Name =models.CharField(max_length=100,null=True,blank=True)
    Section30_Senior_RSO_Remarks =models.TextField(null=True,blank=True)
    Section31_Ticket_Size_Value =models.IntegerField(null=True,blank=True)
    Section31_Pieces_Per_Buyer =models.CharField(max_length=100,null=True,blank=True)
    Section31_Weight =models.CharField(max_length=100,null=True,blank=True)
    Section32_Price_Band_Width_In_Progress_Purchased =models.CharField(max_length=100,null=True,blank=True)
    Section33_IF_GEP_Enter_Value =models.CharField(max_length=100,null=True,blank=True)
    Section34_Customer_Order_Booking =models.CharField(max_length=100,null=True,blank=True)
    Section34_GHS_Enrollment=models.CharField(max_length=100,null=True,blank=True)
    Section35_No_GHS_Enrolment_Remarks=models.TextField(null=True,blank=True)
    Section36_If_Yes_For_GHS_Enrolment_Enter_Value =models.CharField(max_length=100,null=True,blank=True)
    Section37_Customer_Comments =models.TextField(null=True,blank=True)
    Any_Specific_Design_Requirement = models.TextField(null=True,blank=True)
    Completed_Status = models.CharField(max_length=100, null=True, blank=True)
    Section37_Next_Followup_Date = models.DateField(null=True, blank=True)
    def save(self, *args, **KWargs):
        emp_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if emp_info:
            self.Emp_Name=emp_info.name
        if not self.Sale_ID:
            count = Mj_Sales_Form.objects.filter(Emp_No=self.Emp_No).count() + 1
            self.Sale_ID = f"Mj{count}-{self.Emp_No}"
        super().save(*args, **KWargs)



class Master_Of_Mj_Sales(models.Model):
    In_Case_Of_Old_Customer=models.CharField(max_length=100,null=True,blank=True)
    BTL_Type=models.CharField(max_length=100,null=True,blank=True)
    Purpose_Of_Purchase=models.CharField(max_length=100,null=True,blank=True)
    Category=models.CharField(max_length=100,null=True,blank=True)
    Kundan_Polki_Products=models.CharField(max_length=100,null=True,blank=True)
    Ultra_Low_Diamond_Products=models.CharField(max_length=100,null=True,blank=True)
    Studded_UCP_Products=models.CharField(max_length=100,null=True,blank=True)
    Studded_Colour_Stones_Products=models.CharField(max_length=100,null=True,blank=True)
    Platinum_Studded_Products=models.CharField(max_length=100,null=True,blank=True)
    Platinum_Plain_Product=models.CharField(max_length=100,null=True,blank=True)
    Plain_Jewellery_with_Stones_Products=models.CharField(max_length=100,null=True,blank=True)
    Open_Polki_with_BOM_Products=models.CharField(max_length=100,null=True,blank=True)
    MIA_Studded_Products=models.CharField(max_length=100,null=True,blank=True)
    MIA_Plain_Products=models.CharField(max_length=100,null=True,blank=True)
    Mangalsutra_Products=models.CharField(max_length=100,null=True,blank=True)
    MIA_Colour_Stone_Products=models.CharField(max_length=100,null=True,blank=True)
    High_Value_Studded_Products=models.CharField(max_length=100,null=True,blank=True)
    Gold_Studded_Products=models.CharField(max_length=100,null=True,blank=True)
    Gold_Plain_UCP_Jewellery_Products=models.CharField(max_length=100,null=True,blank=True)
    Gold_Plain_Products=models.CharField(max_length=100,null=True,blank=True)
    Bi_Metal_Plain_Products=models.CharField(max_length=100,null=True,blank=True)
    Bi_Metal_Studded_Products=models.CharField(max_length=100,null=True,blank=True)
    CZ_Jewellery_Products=models.CharField(max_length=100,null=True,blank=True)
    Glass_Kundan_Products=models.CharField(max_length=100,null=True,blank=True)
    Bangle_Size=models.CharField(max_length=100,null=True,blank=True)
    Ring_Size=models.CharField(max_length=100,null=True,blank=True)
    Conversion_Status=models.CharField(max_length=100,null=True,blank=True)
    Price_Band_Width_Np=models.CharField(max_length=100,null=True,blank=True)
    Price_Band_Width_In_Progress_Purchased=models.CharField(max_length=100,null=True,blank=True)


class Address_Details(models.Model):
    Area_Name=models.CharField(max_length=100,null=True,blank=True)
    PIN_Code=models.CharField(max_length=100,null=True,blank=True)
    District=models.CharField(max_length=100,null=True,blank=True)
    State_Name=models.CharField(max_length=100,null=True,blank=True)
    Latitude=models.CharField(max_length=100,null=True,blank=True)
    Longitude=models.CharField(max_length=100,null=True,blank=True)
    City=models.CharField(max_length=100,null=True,blank=True)


class MJ_Customer_Purple(models.Model):
    Store_Code = models.CharField(max_length=100, null=True, blank=True)
    Encircle_Id = models.CharField(max_length=100, null=True, blank=True)
    Customer_Name = models.CharField(max_length=255, null=True, blank=True)
    Mobile_No = models.CharField(max_length=20, null=True, blank=True)
    RSO_No = models.CharField(max_length=100, null=True, blank=True)
    RSO_Name = models.CharField(max_length=255, null=True, blank=True)
    Deep_Purple = models.CharField(max_length=100, null=True, blank=True)
    LTV = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    Birthday = models.DateField(null=True, blank=True)
    Anniversary = models.DateField(null=True, blank=True)
    Spouse_Birthday = models.DateField(null=True, blank=True)
    Base = models.CharField(max_length=100, null=True, blank=True)
    Status = models.CharField(max_length=100, null=True, blank=True)
    Transacted_Value = models.DecimalField(max_digits=15, decimal_places=2, null=True, blank=True)
    Uploaded_Date = models.DateTimeField(default=datetime.now)
    Update=models.JSONField(null=True,blank=True)


class MJ_Customer_Purple_Feedback(models.Model):
    Store_Code = models.CharField(max_length=100, null=True, blank=True)
    Encircle_Id = models.CharField(max_length=100, null=True, blank=True)
    Customer_Name = models.CharField(max_length=255, null=True, blank=True)
    Mobile_No = models.CharField(max_length=20, null=True, blank=True)
    RSO_No = models.CharField(max_length=100, null=True, blank=True)
    RSO_Name = models.CharField(max_length=255, null=True, blank=True)
    Event = models.CharField(max_length=100, null=True, blank=True)
    Event_Date = models.DateField(null=True, blank=True)
    Updated_Date = models.DateTimeField(default=datetime.now)
    Remarks = models.TextField(null=True, blank=True)
    Next_Follow_Up = models.DateField(null=True, blank=True)
    Feedback_Rso_No = models.CharField(max_length=100, null=True, blank=True)

class Pending_Payments(models.Model):
    RSO_No=models.CharField(max_length=100,null=True,blank=True)
    RSO_Name=models.CharField(max_length=250,null=True,blank=True)
    Customer_Name=models.CharField(max_length=250,null=True,blank=True)
    Type_OF_Scheme=models.CharField(max_length=250,null=True,blank=True)
    Scheme_Description=models.TextField(null=True,blank=True)
    GHS_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Enrolment=models.DateField(null=True,blank=True)
    Installment_Amount=models.CharField(max_length=100,null=True,blank=True)
    BTQ_Code=models.CharField(max_length=50,null=True,blank=True)
    Region=models.CharField(max_length=50,null=True,blank=True)
    Level=models.CharField(max_length=50,null=True,blank=True)
    Location_Short_Name=models.CharField(max_length=100,null=True,blank=True)
    Contact_No=models.CharField(max_length=100,null=True,blank=True)
    Mail_Id=models.CharField(max_length=100,null=True,blank=True)
    Fin_Year=models.CharField(max_length=50,null=True,blank=True)
    Installment_Dates=models.JSONField(null=True,blank=True)
    Installment_Dates_Update=models.JSONField(null=True,blank=True)
    Contract_Days=models.CharField(max_length=50,null=True,blank=True)
    No_Of_Installments=models.CharField(max_length=50,null=True,blank=True)
    Created_At=models.CharField(max_length=100,null=True,blank=True)
    Uniq_Id=models.CharField(max_length=250,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Uniq_Id:
            today = now().strftime('%Y%m%d')
            prefix = f"{self.RSO_No}-{today}-"

            count_today = Pending_Payments.objects.filter(Uniq_Id__startswith=prefix).count() + 1
            self.Uniq_Id = f"{prefix}{str(count_today).zfill(3)}" 
        if self.Date_Of_Enrolment and self.No_Of_Installments:
            try:
                num_installments = int(self.No_Of_Installments)
                if num_installments > 0:
                    interval_days = 30
                    self.Contract_Days = str(interval_days * num_installments)

                    if not self.Installment_Dates:
                        installment_dates = [
                            (self.Date_Of_Enrolment + timedelta(days=i * interval_days)).strftime("%Y-%m-%d")
                            for i in range(num_installments)
                        ]
                        self.Installment_Dates = installment_dates
            except ValueError:
                self.Contract_Days = None
                self.Installment_Dates = None

        super().save(*args, **kwargs)
    
class Pending_Payments_Feedback(models.Model):
    GHS_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Uniq_Id=models.CharField(max_length=250,null=True,blank=True)
    RSO_No=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=250,null=True,blank=True)
    Remarks=models.TextField(null=True,blank=True)
    Installment_Date=models.CharField(max_length=100,null=True,blank=True)
    Call_Date=models.DateField(null=True,blank=True)
    Created_At=models.CharField(max_length=100,null=True,blank=True)
    Next_Follow_up_Date=models.DateField(null=True,blank=True)


class Sales_Report(models.Model):
    Doc_Date=models.DateField(null=True,blank=True)
    Location_Code=models.CharField(max_length=50,null=True,blank=True)
    Btq_Level=models.CharField(max_length=50,null=True,blank=True)
    Brand=models.CharField(max_length=100,null=True,blank=True)
    Region=models.CharField(max_length=100,null=True,blank=True)
    State=models.CharField(max_length=100,null=True,blank=True)
    City=models.CharField(max_length=100,null=True,blank=True)
    Doc_No=models.CharField(max_length=100,null=True,blank=True)
    Fiscal_Year=models.CharField(max_length=100,null=True,blank=True)
    CFA_Product_Code=models.CharField(max_length=100,null=True,blank=True)
    CFA_Product_Code_Description=models.CharField(max_length=250,null=True,blank=True)
    Actual_Wt=models.CharField(max_length=100,null=True,blank=True)
    Measured_Wt=models.CharField(max_length=100,null=True,blank=True)
    WT_DFRNS=models.CharField(max_length=100,null=True,blank=True)
    Gross_Wt=models.CharField(max_length=100,null=True,blank=True)
    Quantity=models.CharField(max_length=100,null=True,blank=True)
    Karatage=models.CharField(max_length=100,null=True,blank=True)
    Complexity_Code=models.CharField(max_length=100,null=True,blank=True)
    Item_Code=models.CharField(max_length=100,null=True,blank=True)
    Lot_Number=models.CharField(max_length=100,null=True,blank=True)
    Item_Description=models.CharField(max_length=250,null=True,blank=True)
    Product_Category_Description=models.CharField(max_length=100,null=True,blank=True)
    Total_Discount_Total_Value=models.CharField(max_length=100,null=True,blank=True)
    Total_UCP=models.CharField(max_length=100,null=True,blank=True)
    Total_Metal_Value=models.CharField(max_length=100,null=True,blank=True)
    Total_Stone_Value=models.CharField(max_length=100,null=True,blank=True)
    Total_Making_Charges=models.CharField(max_length=100,null=True,blank=True)
    Unit_Value=models.CharField(max_length=100,null=True,blank=True)
    Item_Level_Discount1=models.CharField(max_length=100,null=True,blank=True)
    Item_Level_Discount2=models.CharField(max_length=100,null=True,blank=True)
    Item_Level_Discount3=models.CharField(max_length=100,null=True,blank=True)
    Bill_Level_Discount1=models.CharField(max_length=100,null=True,blank=True)
    Bill_Level_Discount2=models.CharField(max_length=100,null=True,blank=True)
    Overall_Total_Discount=models.CharField(max_length=100,null=True,blank=True) #Item level + Bill level   
    Total_Tax=models.CharField(max_length=100,null=True,blank=True) #CGST SGST UTGST IGST   
    Total_Invoice_Value=models.CharField(max_length=100,null=True,blank=True) 
    Is_Foc=models.CharField(max_length=100,null=True,blank=True) 
    Foc_Status=models.CharField(max_length=100,null=True,blank=True) 
    Gold_Rate=models.CharField(max_length=100,null=True,blank=True) 
    Platinum_Rate=models.CharField(max_length=100,null=True,blank=True) 
    Sliver_Rate=models.CharField(max_length=100,null=True,blank=True) 
    Remarks=models.TextField(null=True,blank=True) 
    Customer_No=models.CharField(max_length=100,null=True,blank=True) 
    Customer_Title=models.CharField(max_length=100,null=True,blank=True) 
    Customer_Name=models.CharField(max_length=100,null=True,blank=True) 
    Mobile_No=models.CharField(max_length=100,null=True,blank=True) 
    Loyalty_No=models.CharField(max_length=100,null=True,blank=True) 
    Pan_Card=models.CharField(max_length=100,null=True,blank=True) 
    GST_No=models.CharField(max_length=100,null=True,blank=True) 
    Time_Of_Sale=models.DateTimeField(null=True,blank=True) 
    Hold_Time=models.DateTimeField(null=True,blank=True) 
    Invoke_Time=models.CharField(max_length=100,null=True,blank=True) 
    Hold_Duration=models.CharField(max_length=100,null=True,blank=True) 
    Billing_Duration=models.CharField(max_length=100,null=True,blank=True) 
    Rso_Name=models.CharField(max_length=100,null=True,blank=True) 
    Rso_No=models.CharField(max_length=100,null=True,blank=True) 
    Bin_Code=models.CharField(max_length=100,null=True,blank=True) 
    Bin_Group=models.CharField(max_length=100,null=True,blank=True) 
    Tcs_Collected=models.CharField(max_length=100,null=True,blank=True) 
    Tcs_Percentage=models.CharField(max_length=100,null=True,blank=True) 
    EInvoice=models.CharField(max_length=100,null=True,blank=True) 
    Occasion_Name=models.CharField(max_length=100,null=True,blank=True) 
    Ref_CM_Doc_No=models.CharField(max_length=100,null=True,blank=True) 
    Ref_CM_Doc_Date=models.CharField(max_length=100,null=True,blank=True) 
    Is_Multiple_Times_Invoked=models.CharField(max_length=100,null=True,blank=True) 
    Line_Item_No=models.CharField(max_length=100,null=True,blank=True) 
    Total_Amount_Paid=models.CharField(max_length=100,null=True,blank=True) 
    Transaction_Type=models.CharField(max_length=100,null=True,blank=True) 
    Ref_Doc_Type=models.CharField(max_length=100,null=True,blank=True) 
    Ref_Doc_No=models.CharField(max_length=100,null=True,blank=True) 
    Ref_Doc_FY=models.CharField(max_length=100,null=True,blank=True) 
    Pricing_Type=models.CharField(max_length=100,null=True,blank=True) 
    TOT_Category=models.CharField(max_length=100,null=True,blank=True) 
    GH_Discount=models.CharField(max_length=100,null=True,blank=True) 
    Customer_Birthday=models.CharField(max_length=100,null=True,blank=True) 
    Other_Chargers=models.CharField(max_length=100,null=True,blank=True) 
    Other_Chargers_Tax=models.CharField(max_length=100,null=True,blank=True) 
    Order_Gold_Rate=models.CharField(max_length=100,null=True,blank=True) 
    Hsn_Sac_Code=models.CharField(max_length=100,null=True,blank=True) 
    Location_Name=models.CharField(max_length=250,null=True,blank=True) 
    IGST=models.CharField(max_length=50,null=True,blank=True)  
    CGST=models.CharField(max_length=50,null=True,blank=True) 
    SGST=models.CharField(max_length=50,null=True,blank=True) 
    UTGST=models.CharField(max_length=50,null=True,blank=True) 
    Login_ID=models.CharField(max_length=50,null=True,blank=True) 
    Inwd_To_Sale_Age=models.CharField(max_length=50,null=True,blank=True) 
    Theme_Design=models.CharField(max_length=50,null=True,blank=True) 
    Catchment_Name=models.CharField(max_length=100,null=True,blank=True) 
    Is_Best_Gold_Rate=models.CharField(max_length=100,null=True,blank=True) 
    Is_Frozen_Rate=models.CharField(max_length=100,null=True,blank=True) 
    Form60=models.CharField(max_length=100,null=True,blank=True) 
    Billing_Start_Time=models.CharField(max_length=100,null=True,blank=True) 
    Billing_End_Time=models.CharField(max_length=100,null=True,blank=True)
    RGAGHaccno=models.CharField(max_length=100,null=True,blank=True)
    goldweight=models.CharField(max_length=100,null=True,blank=True)
    

class Maturity_Payments(models.Model):
    RSO_No=models.CharField(max_length=100,null=True,blank=True)
    RSO_Name=models.CharField(max_length=250,null=True,blank=True)
    Customer_Name=models.CharField(max_length=250,null=True,blank=True)
    Type_OF_Scheme=models.CharField(max_length=250,null=True,blank=True)
    GHS_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Enrolment=models.DateField(null=True,blank=True)
    Installment_Amount=models.CharField(max_length=100,null=True,blank=True)
    Total_Paid_Amount=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.CharField(max_length=100,null=True,blank=True)
    Payment=models.CharField(max_length=100,null=True,blank=True) #purchase or refund
    Payment_Amount=models.CharField(max_length=100,null=True,blank=True) #purchase or refund
    Payment_Status=models.CharField(max_length=100,null=True,blank=True)  #our store/other store | money or coins
    Store_Name=models.CharField(max_length=100,null=True,blank=True) 
    Pending_Installments=models.CharField(max_length=100,null=True,blank=True) 
    Created_By=models.CharField(max_length=100,null=True,blank=True) 
    Payment_Date=models.DateField(null=True,blank=True)

class Daily_Stock_Upload(models.Model):
    Location_Code = models.CharField(max_length=100,null=True,blank=True)
    Item_Code = models.CharField(max_length=100,null=True,blank=True)
    LOT_Number = models.CharField(max_length=100,null=True,blank=True)
    Bin_Code = models.CharField(max_length=100,null=True,blank=True)
    Unit_Weight = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.CharField(max_length=100,null=True,blank=True)
    Actual_Quantity = models.CharField(max_length=100,null=True,blank=True)
    Final_Price_Pre_Tax_Value = models.CharField(max_length=100,null=True,blank=True)
    Product_Category = models.CharField(max_length=100,null=True,blank=True)
    Product_Group = models.CharField(max_length=100,null=True,blank=True)
    Complexity_Code = models.CharField(max_length=100,null=True,blank=True)
    Item_Pricing_Type = models.CharField(max_length=100,null=True,blank=True)
    Product_Pricing_Type = models.CharField(max_length=100,null=True,blank=True)
    Item_Type_Code = models.CharField(max_length=100,null=True,blank=True)
    Product_Category_Description = models.CharField(max_length=100,null=True,blank=True)
    Product_Group_Description = models.CharField(max_length=100,null=True,blank=True)
    Counter_Name = models.CharField(max_length=100,null=True,blank=True)
    # Uploaded_Date=models.DateField(null=True,blank=True)
    Status = models.CharField(max_length=100,null=True,blank=True)
    Document_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(null=True,blank=True)
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Uploaded_Date=models.JSONField(null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Counter_Name:
            info=Master_Counter.objects.filter(Product_Category_Description=self.Product_Category_Description,Product_Group_Description=self.Product_Group_Description).first()
            if info:
                self.Counter_Name=info.Counter_Name
            else: 
                self.Counter_Name=None
        super().save(*args, **kwargs)




class Master_Counter(models.Model):
    Counter_Name=models.CharField(max_length=100,null=True,blank=True)
    Product_Category_Description=models.CharField(max_length=100,null=True,blank=True)
    Product_Group_Description=models.CharField(max_length=100,null=True,blank=True)

class Daily_Stock_Task(models.Model):
    Task_Id=models.CharField(max_length=100,null=True,blank=True)
    Counter_Name = models.CharField(max_length=100,null=True,blank=True)
    Item_Code = models.CharField(max_length=100,null=True,blank=True)
    LOT_Number = models.CharField(max_length=100,null=True,blank=True)
    Unit_Weight = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.CharField(max_length=100,null=True,blank=True)
    Actual_Quantity = models.CharField(max_length=100,null=True,blank=True)
    Final_Price_Pre_Tax_Value = models.CharField(max_length=100,null=True,blank=True)
    Product_Category_Description = models.CharField(max_length=100,null=True,blank=True)
    Product_Group_Description = models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.CharField(max_length=100,null=True,blank=True)
    Rso_No=models.CharField(max_length=100,null=True,blank=True)
    Rso_Name=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(null=True,blank=True)
    Uploaded_Date=models.DateField(null=True,blank=True)

    
class Daily_Stock_Task_Entry(models.Model):
    Task_Id=models.CharField(max_length=100,null=True,blank=True)
    Counter_Name = models.CharField(max_length=100,null=True,blank=True)
    Item_Code = models.CharField(max_length=100,null=True,blank=True)
    Rso_No=models.CharField(max_length=100,null=True,blank=True)
    Rso_Name=models.CharField(max_length=100,null=True,blank=True)
    Unit_Weight = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Status_Timeline=models.CharField(max_length=100,null=True,blank=True)
    Timeline=models.JSONField(null=True,blank=True)
    Remarks=models.JSONField(null=True,blank=True)
    Attachment=models.FileField(upload_to='damage/',blank=True,null=True)
    LOT_Number = models.CharField(max_length=100,null=True,blank=True)

class Best_Deal(models.Model):
    Best_Deal_Name=models.CharField(max_length=100,null=True,blank=True)
    Start_Date=models.DateField(null=True,blank=True)
    End_Date=models.DateField(null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Create_By=models.CharField(max_length=100,null=True,blank=True)
    Create_At=models.CharField(max_length=100,null=True,blank=True)
    Store_Target=models.FloatField(null=True,blank=True)
    Best_Deal_ID=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Best_Deal_ID:
            prefix = f"BD"
            count_today = Best_Deal.objects.filter(Best_Deal_ID__startswith=prefix).count() + 1
            self.Best_Deal_ID = f"{prefix}{str(count_today).zfill(3)}"
        super().save(*args, **kwargs)

class Best_Deal_Upload(models.Model):
    org=models.CharField(max_length=100,null=True,blank=True)
    variantlot_no=models.CharField(max_length=100,null=True,blank=True)
    variant=models.CharField(max_length=100,null=True,blank=True)
    lot_no=models.CharField(max_length=100,null=True,blank=True)
    catpb=models.CharField(max_length=100,null=True,blank=True)
    Product=models.CharField(max_length=100,null=True,blank=True)
    Need_State=models.CharField(max_length=100,null=True,blank=True)
    loc=models.CharField(max_length=100,null=True,blank=True)
    BTQ=models.CharField(max_length=100,null=True,blank=True)
    Wt_UCP=models.CharField(max_length=100,null=True,blank=True)
    Cluster=models.CharField(max_length=100,null=True,blank=True)
    Brand=models.CharField(max_length=100,null=True,blank=True)
    Attachement=models.FileField(upload_to='BD/',blank=True,null=True)
    Best_Deal_ID=models.CharField(max_length=100,null=True,blank=True)
    Created_AT=models.CharField(max_length=100,null=True,blank=True)
    Unique_ID=models.CharField(max_length=100,null=True,blank=True)
