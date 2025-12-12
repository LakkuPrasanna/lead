from django.db import models
from django.db.models import Sum,Avg,Q
from datetime import timedelta
from datetime import date
# Create your models here.
from django.dispatch import receiver
from django.db.models.signals import post_delete,post_save,pre_save
from django.utils import timezone
from datetime import datetime, timedelta
import pytz


class Lead_Opportunity(models.Model):
    Lead_Date = models.DateField(default=date.today)
    Lead_OPP_Id = models.CharField(max_length=100,unique=True, null=True, blank=True)
    Lead_Name = models.CharField(max_length=100, null=True, blank=True)
    Customer_Name = models.CharField(max_length=100, null=True, blank=True)
    Customer_Address = models.CharField(max_length=100, null=True, blank=True)
    Contact_Person = models.CharField(max_length=100, null=True, blank=True)
    Contact_Phone = models.CharField(max_length=100, null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    Division=models.CharField(max_length=100, null=True, blank=True)
    Coustomer_segment=models.CharField(max_length=100, null=True, blank=True)
    Project=models.CharField(max_length=100, null=True, blank=True)
    Type=models.CharField(max_length=100, null=True, blank=True)
    Created_Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Created_Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Product_Status=models.CharField(max_length=100, null=True, blank=True)
    # Opportunity_Status = models.CharField(max_length=100, default='Pending')
    # Opportunity_Remarks = models.CharField(max_length=100, null=True, blank=True)
    Opportunity_Date=models.DateField(default = date.today)
    # Quotation_Status=models.CharField(max_length=100, default='Pending')
    # Quotation_Remarks = models.CharField(max_length=100, null=True, blank=True)
    TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100, null=True, blank=True)
    Status = models.CharField(max_length=100, null=True, blank=True)
    Updated_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Priority_Status=models.CharField(max_length=100,null=True,blank=True)
    Priority_Remark=models.CharField(max_length=100,null=True,blank=True)
    Manual_Remarks=models.CharField(max_length=100, null=True, blank=True)
    Manual_Priority_Remark=models.CharField(max_length=100, null=True, blank=True)
    To_Whom=models.CharField(max_length=100, null=True, blank=True)
    Sales_Visit=models.CharField(max_length=100, null=True, blank=True)
    Lead_Quotation=models.JSONField(null=True,blank=True)
    Lead_Lso=models.JSONField(null=True,blank=True)
    Lead_Invoice=models.JSONField(null=True,blank=True)


    # Sales_Visit_Status=models.CharField(max_length=100, default='Pending')
    # Invoice_Status=models.CharField(max_length=100,default="Pending")
    def save(self,*args,**kwargs):
        if self.pk:
            # Fetch the previous value of Status before updating
            old_instance = Lead_Opportunity.objects.get(pk=self.pk)
            old_status = old_instance.Status




            # If Status has changed, update Remarks accordingly
            if old_status != self.Status:
                if old_status == "Lead" and self.Status == "Opportunity":
                    self.Remarks = "Lead to Opportunity"
                elif old_status == "Lead" and self.Status == "Prospect":                                                                                                            
                    self.Remarks = "Lead to Prospect"
                elif old_status == "Lead" and self.Status == "Won":
                    self.Remarks = "Lead to Won"
                elif old_status == "Lead" and self.Status == "Loss":
                    self.Remarks = "Lead to Loss"
                elif old_status == "Opportunity" and self.Status == "Lead":
                    self.Remarks = "Opportunity to Lead"
                elif old_status == "Opportunity" and self.Status == "Prospect":
                    self.Remarks = "Opportunity to Prospect"
                elif old_status == "Opportunity" and self.Status == "Won":
                    self.Remarks = "Opportunity to Won"
                elif old_status == "Opportunity" and self.Status == "Loss":
                    self.Remarks = "Opportunity to Loss"
                elif old_status == "Prospect" and self.Status == "Lead":
                    self.Remarks = "Prospect to Lead"
                elif old_status == "Prospect" and self.Status == "Opportunity":
                    self.Remarks = "Prospect to Opportunity"
                elif old_status == "Prospect" and self.Status == "Won":
                    self.Remarks = "Prospect to Won"
                elif old_status == "Prospect" and self.Status == "Loss":
                    self.Remarks = "Prospect to Loss"
                elif old_status == "Won" and self.Status == "Lead":
                    self.Remarks = "Won to Lead"
                elif old_status == "Won" and self.Status == "Opportunity":
                    self.Remarks = "Won to Opportunity"
                elif old_status == "Won" and self.Status == "Prospect":
                    self.Remarks = "Won to Prospect"
                elif old_status == "Won" and self.Status == "Loss":
                    self.Remarks = "Won to Loss"
                elif old_status == "Loss" and self.Status == "Lead":
                    self.Remarks = "Loss to Lead"
                elif old_status == "Loss" and self.Status == "Opportunity":
                    self.Remarks = "Loss to Opportunity"
                elif old_status == "Loss" and self.Status == "Prospect":
                    self.Remarks = "Loss to Prospect"
                elif old_status == "Loss" and self.Status == "Won":
                    self.Remarks = "Loss to Won"
            if old_status != self.Status:
                self.TimeStamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.pk:
            old_instance = Lead_Opportunity.objects.get(pk=self.pk)
            old_Priority = old_instance.Priority_Status




            if old_Priority != self.Priority_Status:
                if old_Priority == "Cold" and self.Priority_Status == "Warm":
                    self.Priority_Remark = "Cold to Warm"
                elif old_Priority == "Cold" and self.Priority_Status == "Hot":
                    self.Priority_Remark = "Cold to Hot"
                elif old_Priority == "Warm" and self.Priority_Status == "Cold":
                    self.Priority_Remark = "Warm to Cold"
                elif old_Priority == "Warm" and self.Priority_Status == "Hot":
                    self.Priority_Remark = "Warm to Hot"
                elif old_Priority == "Hot" and self.Priority_Status == "Warm":
                    self.Priority_Remark = "Hot to Warm"
                elif old_Priority == "Hot" and self.Priority_Status == "Cold":
                    self.Priority_Remark = "Hot to Cold"
                elif old_Priority == None and self.Priority_Status == "Cold":
                    self.Priority_Remark = "Priority Changed Cold"
                elif old_Priority == None and self.Priority_Status == "Warm":
                    self.Priority_Remark = "Priority Changed Warm"
                elif old_Priority == None and self.Priority_Status == "Hot":
                    self.Priority_Remark = "Priority Changed Hot"
        if not self.pk:
            last_Lead_opprtunity = Lead_Opportunity.objects.all().order_by('-id').first()
            if last_Lead_opprtunity and last_Lead_opprtunity.Lead_OPP_Id:
                last_Lead_opprtunity_id = int(last_Lead_opprtunity.Lead_OPP_Id.replace('Lead_Opp', ''))
                new_Lead_opprtunity_id = last_Lead_opprtunity_id + 1
            else:
                new_Lead_opprtunity_id = 1
            self.Lead_OPP_Id = f'Lead_Opp{new_Lead_opprtunity_id}'
        super().save(*args,**kwargs)
        
class Updated_Lead_Opportunity(models.Model):
    Lead_Date = models.DateField(default=date.today)
    Lead_OPP_Id = models.CharField(max_length=100, null=True, blank=True)
    Lead_Name = models.CharField(max_length=100, null=True, blank=True)
    Customer_Name = models.CharField(max_length=100, null=True, blank=True)
    Customer_Address = models.CharField(max_length=100, null=True, blank=True)
    Contact_Person = models.CharField(max_length=100, null=True, blank=True)
    Contact_Phone = models.CharField(max_length=100, null=True, blank=True)
    Description = models.TextField(null=True, blank=True)
    Division=models.CharField(max_length=100, null=True, blank=True)
    Coustomer_segment=models.CharField(max_length=100, null=True, blank=True)
    Project=models.CharField(max_length=100, null=True, blank=True)
    Type=models.CharField(max_length=100, null=True, blank=True)
    Created_Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Created_Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Product_Status=models.CharField(max_length=100, null=True, blank=True)
    # Opportunity_Status = models.CharField(max_length=100, default='Pending')
    # Opportunity_Remarks = models.CharField(max_length=100, null=True, blank=True)
    Opportunity_Date=models.DateField(default = date.today)
    # Quotation_Status=models.CharField(max_length=100, default='Pending')
    # Quotation_Remarks = models.CharField(max_length=100, null=True, blank=True)
    TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100, null=True, blank=True)
    Status = models.CharField(max_length=100, null=True, blank=True)
    Updated_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Priority_Status=models.CharField(max_length=100,null=True,blank=True)


@receiver(pre_save, sender=Lead_Opportunity)
def track_status_change(sender, instance, **kwargs):
    if instance.pk:
        # Fetch the old instance from the database
        old_instance = Lead_Opportunity.objects.get(pk=instance.pk)
        # Store the old Status value in the instance for comparison in post_save
        instance._old_status = old_instance.Status
    else:
        instance._old_status = None  # New instance, no previous status








@receiver(post_save, sender=Lead_Opportunity)
def save_updated_data(sender, instance, created, **kwargs):
    # Ensure it's an update and not a creation, and check if the Status changed
    if not created and instance._old_status != instance.Status:
        # Create the record in Updated_Lead_Opportunity when the Status changes
        Updated_Lead_Opportunity.objects.create(
            Lead_Date=instance.Lead_Date,
            Lead_OPP_Id=instance.Lead_OPP_Id,
            Lead_Name=instance.Lead_Name,
            Customer_Name=instance.Customer_Name,
            Customer_Address=instance.Customer_Address,
            Contact_Person=instance.Contact_Person,
            Contact_Phone=instance.Contact_Phone,
            Description=instance.Description,
            Division=instance.Division,
            Coustomer_segment=instance.Coustomer_segment,
            Project=instance.Project,
            Type=instance.Type,
            Created_Emp_Name=instance.Created_Emp_Name,
            Created_Emp_No=instance.Created_Emp_No,
            Product_Status=instance.Product_Status,
            Remarks=instance.Remarks,
            Status=instance.Status,
            Opportunity_Date=instance.Opportunity_Date,
            TimeStamp=instance.TimeStamp,
            Updated_Emp_Name=instance.Updated_Emp_Name,
            Updated_Emp_No=instance.Updated_Emp_No,
            Priority_Status=instance.Priority_Status
        )


class Assign_Opportunity(models.Model):
    Assign_ID=models.CharField(max_length=100,null=True,blank=True)
    Lead_OPP_Id=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Assign_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Assign_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Assign_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Sales_Visit=models.CharField(max_length=100, null=True, blank=True)
    Assign_Date=models.DateField(null=True,blank=True)
    Assign_Status=models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        if not self.pk:
            Last_Assign_Opportunity=Assign_Opportunity.objects.all().order_by('-id').first()
            if Last_Assign_Opportunity and Last_Assign_Opportunity.Assign_ID:
                last_assign_id=int(Last_Assign_Opportunity.Assign_ID.replace('Assigned',''))
                new_assign_id=last_assign_id+1
            else:
                new_assign_id=1
            self.Assign_ID=f'Assigned{new_assign_id}'
        self.TimeStamp= datetime.now(pytz.timezone('Asia/Kolkata'))
        self.Remarks="Assign To"+" "+self.Assign_Emp_Name+" "+self.Assign_Emp_No
        super().save(*args,**kwargs)


class Lead_Opp_Remarks(models.Model):
    Lead_OPP_Id = models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)




    def save(self,*args,**kwargs):
        self.TimeStamp= datetime.now(pytz.timezone('Asia/Kolkata'))
        super().save(*args,**kwargs)
@receiver(pre_save, sender=Lead_Opportunity)
def track_old_manual_remarks(sender, instance, **kwargs):
    if instance.pk:
        # Fetch the old instance from the database
        old_instance = Lead_Opportunity.objects.get(pk=instance.pk)
        # Store the old Manual_Remarks value in the instance for comparison in post_save
        instance._old_manual_remarks = old_instance.Manual_Remarks
    else:
        instance._old_manual_remarks = None  # New instance, no previous remarks




# Create a new Lead_Opp_Remarks record when Manual_Remarks changes
@receiver(post_save, sender=Lead_Opportunity)
def update_lead_opp_remarks(sender, instance, **kwargs):
    # Ensure it's an update (not a new creation) and check if Manual_Remarks changed
    if instance._old_manual_remarks != instance.Manual_Remarks:
        # Only create the record if Manual_Remarks is not None
        if instance.Manual_Remarks:
            Lead_Opp_Remarks.objects.create(
                Lead_OPP_Id=instance.Lead_OPP_Id,
                Updated_Emp_Name=instance.Updated_Emp_Name,
                Updated_Emp_No=instance.Updated_Emp_No,
                Remarks=instance.Manual_Remarks
            )
class Lead_Opp_Priority(models.Model):
    Lead_OPP_Id = models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    Priority = models.CharField(max_length=100,null=True,blank=True)
    Priority_Remark = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        self.TimeStamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        super().save(*args,**kwargs)
@receiver(pre_save, sender=Lead_Opportunity)
def track_old_Priority_Status(sender, instance, **kwargs):
    if instance.pk:
        # Fetch the old instance from the database
        old_instance = Lead_Opportunity.objects.get(pk=instance.pk)
        # Store the old Manual_Remarks value in the instance for comparison in post_save
        instance._old_Priority_remarks = old_instance.Priority_Remark
    else:
        instance._old_Priority_remarks = None  # New instance, no previous remarks




# Create a new Lead_Opp_Remarks record when Manual_Remarks changes
@receiver(post_save, sender=Lead_Opportunity)
def update_lead_Priority_remarks(sender, instance, **kwargs):
    # Ensure it's an update (not a new creation) and check if Manual_Remarks changed
    if instance._old_Priority_remarks != instance.Priority_Remark:
        # Only create the record if Manual_Remarks is not None
        if instance.Priority_Remark:
            Lead_Opp_Priority.objects.create(
            Lead_OPP_Id=instance.Lead_OPP_Id,
            Updated_Emp_Name=instance.Updated_Emp_Name,
            Updated_Emp_No=instance.Updated_Emp_No,
            Priority=instance.Priority_Status,
            Priority_Remark=instance.Priority_Remark,
            Remarks=instance.Manual_Priority_Remark
        )


class Attendance(models.Model):
    Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default = date.today)
    Login_latitude = models.CharField(max_length=100, null=True, blank=True)
    Login_longitude = models.CharField(max_length=100, null=True, blank=True)
    Login_Location = models.CharField(max_length=255, null=True, blank=True)
    Login_image = models.ImageField(upload_to='Login_images/')
    Login_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Logout_latitude = models.CharField(max_length=100, null=True, blank=True)
    Logout_longitude = models.CharField(max_length=100, null=True, blank=True)
    Logout_Location = models.CharField(max_length=255, null=True, blank=True)
    Logout_image = models.ImageField(upload_to='Logout_images/',null=True, blank=True)
    Logout_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if self.Login_image and not self.Login_Timestamp:
            self.Login_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))


        if self.Logout_image and not self.Logout_Timestamp:
            self.Logout_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        super().save(*args, **kwargs)


class Temp_Customer_Billing(models.Model):
    Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Temp_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Address1 = models.CharField(max_length=100,null=True,blank=True)
    City = models.CharField(max_length=100,null=True,blank=True)
    Pin_Code = models.CharField(max_length=100,null=True,blank=True)
    State = models.CharField(max_length=100,null=True,blank=True)
    Business_Type = models.CharField(max_length=100,null=True,blank=True)
    pan_number = models.CharField(max_length=100,null=True,blank=True)
    gst = models.CharField(max_length=100,null=True,blank=True)
    email = models.EmailField(null=True,blank=True)
    Contact_Number = models.CharField(max_length=100,null=True,blank=True)
    Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Country = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Pending")
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Group_Code=models.CharField(max_length=100,blank=True)
    Account = models.CharField(max_length=100,null=True,blank=True)
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Sub_Account = models.CharField(max_length=100,null=True,blank=True)
    Type_Of_Tax_Payer = models.CharField(max_length=100,null=True,blank=True)
    District = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.pk:
            last_entry = Temp_Customer_Billing.objects.order_by('-id').first()
            if last_entry and last_entry.Serial_No:
                last_number = int(last_entry.Serial_No[2:])  
                new_number = last_number + 1
            else:
                new_number = 1  
            self.Serial_No = f'SL{new_number}'
        current_date = date.today()
        current_year = current_date.year
        if current_date.month >= 4:
            fiscal_year = f"{current_year % 100}{(current_year + 1) % 100}"
        else:
            fiscal_year = f"{(current_year - 1) % 100}{current_year % 100}"
        last_code_entry = Temp_Customer_Billing.objects.filter(Temp_Customer_Code__startswith=f"Temp{fiscal_year}").order_by('-Temp_Customer_Code').first()
        if last_code_entry and last_code_entry.Temp_Customer_Code:
            try:
                last_sequence_number = int(last_code_entry.Temp_Customer_Code.split('-')[-1])
                new_sequence_number = last_sequence_number + 1
            except ValueError:
                new_sequence_number = 1
        else:
            new_sequence_number = 1
        self.Temp_Customer_Code = f"Temp{fiscal_year}-{new_sequence_number:04d}"
        super().save(*args, **kwargs)


class Master_Customer_Billing(models.Model):
    Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Address1 = models.CharField(max_length=100,null=True,blank=True)
    City = models.CharField(max_length=100,null=True,blank=True)
    Pin_Code = models.CharField(max_length=100,null=True,blank=True)
    State = models.CharField(max_length=100,null=True,blank=True)
    Business_Type = models.CharField(max_length=100,null=True,blank=True)
    pan_number = models.CharField(max_length=100,null=True,blank=True)
    gst = models.CharField(max_length=100,null=True,blank=True)
    email = models.EmailField(null=True,blank=True)
    Contact_Number = models.CharField(max_length=100,null=True,blank=True)
    Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Country = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Group_Code=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Time_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Updated_Time_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Account = models.CharField(max_length=100,null=True,blank=True)
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Sub_Account = models.CharField(max_length=100,null=True,blank=True)
    Type_Of_Tax_Payer = models.CharField(max_length=100,null=True,blank=True)
    Customer_Alias = models.CharField(max_length=100,null=True,blank=True)
    Segment = models.CharField(max_length=100,null=True,blank=True)
    Tcs_Applicable = models.CharField(max_length=100,null=True,blank=True)
    Balance_Limit = models.FloatField(default=0)
    Credit_Days = models.IntegerField(default=0)
    Group_Name = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    District = models.CharField(max_length=100,null=True,blank=True)
    FAX = models.CharField(max_length=100,null=True,blank=True)
    Contact_Designation1= models.CharField(max_length=100,null=True,blank=True)
    Contact_Number2 = models.CharField(max_length=100,null=True,blank=True)
    Contact_Person2 = models.CharField(max_length=100,null=True,blank=True)
    Contact_Designation2= models.CharField(max_length=100,null=True,blank=True)
    Alpha_2_Code = models.CharField(max_length=100,null=True,blank=True)
    Tin = models.CharField(max_length=100,null=True,blank=True)
    CST_No = models.CharField(max_length=100,null=True,blank=True)
    Excise = models.CharField(max_length=100,null=True,blank=True)
    ECC_Code = models.CharField(max_length=100,null=True,blank=True)
    Service_Tax_Number = models.CharField(max_length=100,null=True,blank=True)
    Customer_Status = models.CharField(max_length=100,null=True,blank=True)
    MICR_Code = models.CharField(max_length=100,null=True,blank=True)
    TAN = models.CharField(max_length=100,null=True,blank=True)
    Bank_Name = models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch_Name = models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_Type1 = models.CharField(max_length=100,null=True,blank=True)
    Account_No = models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code = models.CharField(max_length=100,null=True,blank=True)
    Credit_Lock = models.CharField(max_length=100,null=True,blank=True)
    Type = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
            if not self.pk:
                self.Created_Time_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if self.Updated_Emp_No:
                self.Updated_Time_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            super().save(*args,**kwargs)

    # def save(self,*args,**kwargs):
    #     self.created_Time_Stamp = datetime.now(pytz.timezone('Asia/Kolkata'))
    #     super().save(*args, **kwargs)



class Matching_Customer_Address(models.Model):
    Temp_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)



class Parent_Quotation(models.Model):
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Created_By_Emp_No_Date=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    modified_Date = models.CharField(max_length=100,null=True,blank=True)
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Lso_Convert_Status = models.CharField(max_length=100,default="Pending")
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        from clientapp.models import Master_Branch,Master_Company_Division,office_details_emp
        if self.Document_Date.month >= 4:
            self.Academic_Year = int(f'{self.Document_Date.year % 100}{(self.Document_Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Document_Date.year - 1) % 100}{self.Document_Date.year % 100}')
        if self.Validity_Period:
            self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
        if not self.pk:
            latest_version = Parent_Quotation.objects.filter(Document_No=self.Document_No).order_by('-Version').first()
            if latest_version:
                self.Version = latest_version.Version
            else:
                self.Version = 'v1'
        if self.Division:
            division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
            self.Division_Logo = division_data.Division_Logo
            # off_data = office_details_emp.objects.filter(Division=self.Division).first()
            self.Company_Name = division_data.Company_Name
        Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Company_Name,Division=self.Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        if self.Template_Name != "Notepad":
            if Terms_Data:
                self.Terms_Condition=Terms_Data.Terms_Conditions
        else:
            pass
        # Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Employee_Company,Division=self.Employee_Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        # if self.Template_Name != "Notepad":
        #     if Terms_Data:
        #         self.Terms_Condition=Terms_Data.Terms_Conditions
        if self.pk:
            old = Parent_Quotation.objects.filter(pk=self.pk).first()
            if old:
                if old.modified_by_Emp_No != self.modified_by_Emp_No:
                    self.modified_Date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                if old.Created_By_Emp_No != self.Created_By_Emp_No:
                    self.Created_By_Emp_No_Date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            if self.modified_by_Emp_No:
                self.modified_Date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if self.Created_By_Emp_No:
                self.Created_By_Emp_No_Date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # if self.modified_by_Emp_No:
        #     self.modified_Date=timezone.now()
        # if self.Created_By_Emp_No:
        #     self.Created_By_Emp_No_Date=timezone.now()
        if self.Customer_Code and self.Consignee_Customer_Code is not None:
            self.Lso_Convert_Status="Approved"
        if self.Branch:
            branch_data = Master_Branch.objects.get(Branch_Name=self.Branch)
            self.Branch_GST = branch_data.Branch_GSTIN
            self.Branch_Email = branch_data.Branch_Contact_Email
            self.Branch_Address = branch_data.Branch_Address
            self.Branch_Code = branch_data.Branch
            self.Branch_Region = branch_data.Branch_Region
            self.Branch_State = branch_data.Branch_State_Name
        # if self.Division:
        #     division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
        #     self.Division_Logo = division_data.Division_Logo
        #     # off_data = office_details_emp.objects.filter(Division=self.Division).first()
        #     self.Company_Name = division_data.Company_Name
        super().save(*args,**kwargs)



class Parent_Quotation_History(models.Model):
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Created_By_Emp_No_Date=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    modified_Date = models.CharField(max_length=100,null=True,blank=True)
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Lso_Convert_Status = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)




class Parts_Parent(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Convert_To_Lso=models.CharField(max_length=100,default="No")
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        if not self.pk:
            count = Parts_Parent.objects.filter(Document_No=self.Document_No).count() + 1
            self.Serial_No=f'{count}-{self.Document_No}'
            self.Version = 'v1'
        if not self.pk:
            latest_version = Parts_Parent.objects.filter(Document_No=self.Document_No).order_by('-Version').first()
            if latest_version:
                self.Version = latest_version.Version
            else:
                self.Version = 'v1'
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        balance_data_exists=Quotation_Balance_Quantity.objects.filter(Quotation_No=self.Document_No,Part_No=self.item,Serial_No=self.Serial_No).first()
        if balance_data_exists:
            balance_data_exists.delete()
        try:
            data=Quotation_Balance_Quantity.objects.create(
                Quotation_No=self.Document_No,
                Part_No=self.item,
                Quotation_Balance_Quantity=self.Quantity,
                Serial_No=self.Serial_No
            )
            print(f"Balance Quantity instance created: {data}")
        except Exception as e:
            print(f"Error creating Balance Quantity: {e}")
        # balance_data_exists=Quotation_Balance_Quantity.objects.filter(Quotation_No=self.Document_No,Part_No=self.item,Serial_No=self.Serial_No).exists()
        # if not balance_data_exists:
        #     try:
        #         data=Quotation_Balance_Quantity.objects.create(
        #             Quotation_No=self.Document_No,
        #             Part_No=self.item,
        #             Quotation_Balance_Quantity=self.Quantity,
        #             Serial_No=self.Serial_No
        #         )
        #         print(f"Balance Quantity instance created: {data}")
        #     except Exception as e:
        #         print(f"Error creating Balance Quantity: {e}")
        super().save(*args,**kwargs) 



class PartsParentHistory(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Convert_To_Lso=models.CharField(max_length=100,null=True,blank=True)
    # Timestamp = models.DateTimeField(auto_now_add=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)



class Master_Terms_Conditions(models.Model):
    Company = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Conditions = models.TextField(null=True,blank=True)
    Voucher_Type = models.CharField(max_length=100,null=True,blank=True)


class Lso_Parent(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date = models.DateField(null=True,blank=True)
    Po_Amount = models.BigIntegerField(null=True,blank=True)
    Po_Number = models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment = models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date = models.DateField(null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Status = models.CharField(max_length=100,default="Pending")
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Dc_Status = models.CharField(max_length=100,default="Pending")
    def save(self,*args,**kwargs):
        from clientapp.models import Master_Branch,Master_Company_Division,office_details_emp
        if not self.pk:
            latest_version = Lso_Parent.objects.filter(Lso_Number=self.Lso_Number).order_by('-Lso_Version').first()
            if latest_version:
                self.Lso_Version = latest_version.Lso_Version
            else:
                self.Lso_Version = 'v1'
        if self.Document_Date.month >= 4:
            self.Academic_Year = int(f'{self.Document_Date.year % 100}{(self.Document_Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Document_Date.year - 1) % 100}{self.Document_Date.year % 100}')
        if self.Validity_Period:
            self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
        if self.Division:
            division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
            self.Division_Logo = division_data.Division_Logo
            # off_data = office_details_emp.objects.filter(Division=self.Division).first()
            self.Company_Name = division_data.Company_Name
        Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Company_Name,Division=self.Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        if self.Template_Name != "Notepad":
            if Terms_Data:
                self.Terms_Condition=Terms_Data.Terms_Conditions
        else:
            pass
        # Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Employee_Company,Division=self.Employee_Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        # if self.Template_Name != "Notepad":
        #     if Terms_Data:
        #         self.Terms_Condition=Terms_Data.Terms_Conditions
        if self.pk:
            old = Lso_Parent.objects.filter(pk=self.pk).first()
            if old:
                if old.modified_by_Emp_No != self.modified_by_Emp_No:
                    self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                if old.Created_By_Emp_No != self.Created_By_Emp_No:
                    self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            if self.modified_by_Emp_No:
                self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if self.Created_By_Emp_No:
                self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # if self.modified_by_Emp_No:
        #     self.modified_Date=timezone.now()
        # if self.Created_By_Emp_No:
        #     self.Created_By_Emp_No_Date=timezone.now()
        if self.Branch:
            branch_data = Master_Branch.objects.get(Branch_Name=self.Branch)
            self.Branch_GST = branch_data.Branch_GSTIN
            self.Branch_Email = branch_data.Branch_Contact_Email
            self.Branch_Address = branch_data.Branch_Address
            self.Branch_Code = branch_data.Branch
            self.Branch_Region = branch_data.Branch_Region
            self.Branch_State = branch_data.Branch_State_Name
        # if self.Division:
        #     division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
        #     self.Division_Logo = division_data.Division_Logo
        #     # off_data = office_details_emp.objects.filter(Division=self.Division).first()
        #     self.Company_Name = division_data.Company_Name
        super().save(*args,**kwargs)
    


class Lso_Parts(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.pk:
            count = Lso_Parts.objects.filter(Lso_Number=self.Lso_Number).count() + 1
            self.Lso_Serial_No=f'{count}-{self.Lso_Number}'
        if not self.pk:
            latest_version = Lso_Parts.objects.filter(Lso_Number=self.Lso_Number).order_by('-Lso_Version').first()
            if latest_version:
                self.Lso_Version = latest_version.Lso_Version
            else:
                self.Lso_Version = 'v1'
        # balance_data = Quotation_Balance_Quantity.objects.filter(Quotation_No=self.Document_No, Part_No=self.item,Serial_No=self.Serial_No).first()
        # if balance_data:
        #     try:
        #         balance_data.Lso += self.Quantity
        #         balance_data.save()
        #         print(f"Existing Balance Quantity instance updated: {balance_data}")
        #     except Exception as e:
        #         print(f"Error updating Balance Quantity: {e}")
        # else:
        #     print("No existing record found. Proceeding with new record creation.")
        # Invoice_balance_data_exists=Invoice_Balance_Quantity.objects.filter(Lso_No=self.Lso_Number,Part_No=self.item,Lso_Serial_No=self.Lso_Serial_No).exists()
        # if not Invoice_balance_data_exists:
        #     try:
        #         data=Invoice_Balance_Quantity.objects.create(
        #             Lso_No=self.Lso_Number,
        #             Part_No=self.item,
        #             Invoice_Balance_Quantity=self.Quantity,
        #             Lso_Serial_No=self.Lso_Serial_No
        #         )
        #         print(f"Invoice Balance Quantity instance created: {data}")
        #     except Exception as e:
        #         print(f"Error creating Invoice Balance Quantity: {e}")
        Invoice_balance_data_exists=Invoice_Balance_Quantity.objects.filter(Lso_No=self.Lso_Number,Part_No=self.item,Lso_Serial_No=self.Lso_Serial_No).first()
        if Invoice_balance_data_exists:
            Invoice_balance_data_exists.delete()
        try:
            data=Invoice_Balance_Quantity.objects.create(
                Lso_No=self.Lso_Number,
                Part_No=self.item,
                Invoice_Balance_Quantity=self.Quantity,
                Lso_Serial_No=self.Lso_Serial_No
            )
            print(f"Invoice Balance Quantity instance created: {data}")
        except Exception as e:
            print(f"Error creating Invoice Balance Quantity: {e}")
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # Delivery_Challan_balane_data_exists=Delivery_Challan_Balance_Quantity.objects.filter(Lso_No=self.Lso_Number,Part_No=self.item,Lso_Serial_No=self.Lso_Serial_No).exists()
        # if not Delivery_Challan_balane_data_exists:
        #     try:
        #         data=Delivery_Challan_Balance_Quantity.objects.create(
        #             Lso_No=self.Lso_Number,
        #             Part_No=self.item,
        #             Delivery_Challan_Balance_Quantity=self.Quantity,
        #             Lso_Serial_No=self.Lso_Serial_No
        #         )
        #         print(f"Delivery Challan Balance Quantity instance created: {data}")
        #     except Exception as e:
        #         print(f"Error creating Delivery Challan Balance Quantity: {e}") 
        Delivery_Challan_balane_data_exists=Delivery_Challan_Balance_Quantity.objects.filter(Lso_No=self.Lso_Number,Part_No=self.item,Lso_Serial_No=self.Lso_Serial_No).first()
        if Delivery_Challan_balane_data_exists:
            Delivery_Challan_balane_data_exists.delete()
        try:
            data=Delivery_Challan_Balance_Quantity.objects.create(
                Lso_No=self.Lso_Number,
                Part_No=self.item,
                Delivery_Challan_Balance_Quantity=self.Quantity,
                Lso_Serial_No=self.Lso_Serial_No
            )
            print(f"Delivery Challan Balance Quantity instance created: {data}")
        except Exception as e:
            print(f"Error creating Delivery Challan Balance Quantity: {e}")
        super().save(*args, **kwargs)



class Invoice_Parent(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    # Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.DateField(null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date= models.DateField(null=True,blank=True)
    Po_Amount= models.BigIntegerField(null=True,blank=True)
    Po_Number= models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment= models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Transport_Mode = models.CharField(max_length=100,null=True,blank=True)
    Transport_Id = models.CharField(max_length=100,null=True,blank=True)
    Transport_Name = models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date=models.DateField(null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Date=models.DateField(null=True,blank=True)
    Cerdit_Days = models.CharField(max_length=100,null=True,blank=True)
    Cerdit_Date = models.CharField(max_length=100,null=True,blank=True)
    Lr_Number = models.CharField(max_length=100,null=True,blank=True)
    Lr_Date = models.DateField(null=True,blank=True)
    Ware_House = models.CharField(max_length=100,null=True,blank=True)
    Sales_Account = models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Date=models.DateField(null=True,blank=True)
    Invoice_Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Invoice = models.JSONField(default=list)
    Cr_Note_Status = models.CharField(max_length=100,default="Pending")
    Payment_Status = models.CharField(max_length=20, default='Pending')
    Lso_Approved_Id = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Version = models.CharField(max_length=100,null=True,blank=True)

    
    def save(self,*args,**kwargs):
        from clientapp.models import Master_Branch,Master_Company_Division,office_details_emp
        if not self.pk:
            latest_version = Invoice_Parent.objects.filter(Invoice_Number=self.Invoice_Number).order_by('-Invoice_Version').first()
            if latest_version:
                self.Invoice_Version = latest_version.Invoice_Version
            else:
                self.Invoice_Version = 'v1'
        
        if self.Document_Date.month >= 4:
            self.Academic_Year = int(f'{self.Document_Date.year % 100}{(self.Document_Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Document_Date.year - 1) % 100}{self.Document_Date.year % 100}')
        # if self.Validity_Period:
        #     self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
        # if self.Cerdit_Days:
        #     self.Cerdit_Date = self.Invoice_Date + timedelta(days=int(self.Cerdit_Days))   
        if self.Validity_Period and self.Document_Date:
            try:
                if isinstance(self.Document_Date, str):
                    self.Document_Date = datetime.strptime(self.Document_Date, '%Y-%m-%d').date()
                self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
            except (ValueError, TypeError) as e:
                print(f"Error calculating Validity_Period_Date: {e}")
        if self.Cerdit_Days and self.Invoice_Date:
            try:
                if isinstance(self.Invoice_Date, str):
                    self.Invoice_Date = datetime.strptime(self.Invoice_Date, '%Y-%m-%d').date()
                self.Cerdit_Date = self.Invoice_Date + timedelta(days=int(self.Cerdit_Days))
            except (ValueError, TypeError) as e:
                print(f"Error calculating Cerdit_Date: {e}")
        if self.Division:
            division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
            self.Division_Logo = division_data.Division_Logo
            # off_data = office_details_emp.objects.filter(Division=self.Division).first()
            self.Company_Name = division_data.Company_Name
        Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Company_Name,Division=self.Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        if self.Template_Name != "Notepad":
            if Terms_Data:
                self.Terms_Condition=Terms_Data.Terms_Conditions
        else:
            pass
        # Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Employee_Company,Division=self.Employee_Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        # if self.Template_Name != "Notepad":
        #     if Terms_Data:
        #         self.Terms_Condition=Terms_Data.Terms_Conditions
        # else:
        #     pass
        if self.pk:
            old = Invoice_Parent.objects.filter(pk=self.pk).first()
            if old:
                if old.modified_by_Emp_No != self.modified_by_Emp_No:
                    self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                if old.Created_By_Emp_No != self.Created_By_Emp_No:
                    self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            if self.modified_by_Emp_No:
                self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if self.Created_By_Emp_No:
                self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # if self.modified_by_Emp_No:
        #     self.modified_Date=timezone.now()
        # if self.Created_By_Emp_No:
        #     self.Created_By_Emp_No_Date=timezone.now()
        if self.Branch:
            branch_data = Master_Branch.objects.get(Branch_Name=self.Branch)
            self.Branch_GST = branch_data.Branch_GSTIN
            self.Branch_Email = branch_data.Branch_Contact_Email
            self.Branch_Address = branch_data.Branch_Address
            self.Branch_Code = branch_data.Branch
            self.Branch_Region = branch_data.Branch_Region
            self.Branch_State = branch_data.Branch_State_Name
        # if self.Division:
        #     division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
        #     self.Division_Logo = division_data.Division_Logo
        #     # off_data = office_details_emp.objects.filter(Division=self.Division).first()
        #     self.Company_Name = division_data.Company_Name
        # if self.Branch:
        #     Branch_Data=Master_Branch.objects.get(Branch_Name=self.Branch)
        #     self.Branch_GST=Branch_Data.Branch_GSTIN
        #     self.Branch_Email=Branch_Data.Branch_Contact_Email
        #     self.Branch_Address=Branch_Data.Branch_Address
        #     self.Branch_State=Branch_Data.Branch_State_Name
        #     self.Branch_Code=Branch_Data.Branch
        #     self.Branch_Region=Branch_Data.Branch_Region
        super().save(*args,**kwargs)




class Invoice_Parts(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Update = models.BooleanField(default=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Dc_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Version = models.CharField(max_length=100,null=True,blank=True)
    Pucharse_Invoice = models.JSONField(null=True,blank=True)
    
    def save(self, *args, **kwargs):
        if not self.pk:
            count = Invoice_Parts.objects.filter(Invoice_Number=self.Invoice_Number).count() + 1
            self.Invoice_Serial_No=f'{count}-{self.Invoice_Number}'
        if not self.pk:
            latest_version = Invoice_Parts.objects.filter(Invoice_Number=self.Invoice_Number).order_by('-Invoice_Version').first()
            if latest_version:
                self.Invoice_Version = latest_version.Invoice_Version
            else:
                self.Invoice_Version = 'v1'
        balance_data1 = Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No, Part_No=self.item,Delivery_Challan_Serial_No=self.Dc_Serial_No).first()
        if balance_data1:
            try:
                balance_data1.Invoice += self.Quantity
                balance_data1.save()
                print(f"Existing Invoice DC Balance Quantity instance updated: {balance_data1}")
            except Exception as e:
                print(f"Error updating Invoice DC Balance Quantity: {e}")
        else:
            print("No existing record found. Proceeding with new record creation.")
        # balance_data = Invoice_Balance_Quantity.objects.filter(Lso_No=self.Lso_Number, Part_No=self.item,Lso_Serial_No=self.Lso_Serial_No).first()
        # if balance_data:
        #     try:
        #         balance_data.Invoice += self.Quantity
        #         balance_data.save()
        #         print(f"Existing Invoice Balance Quantity instance updated: {balance_data}")
        #     except Exception as e:
        #         print(f"Error updating Invoice Balance Quantity: {e}")
        # else:
        #     print("No existing record found. Proceeding with new record creation.")
        # if not self.pk:
        #     self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # balance_data1 = Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No, Part_No=self.item,Delivery_Challan_Serial_No=self.Dc_Serial_No).first()
        # if balance_data1:
        #     try:
        #         balance_data1.Invoice += self.Quantity
        #         balance_data1.save()
        #         print(f"Existing Invoice DC Balance Quantity instance updated: {balance_data1}")
        #     except Exception as e:
        #         print(f"Error updating Invoice DC Balance Quantity: {e}")
        # else:
        #     print("No existing record found. Proceeding with new record creation.")
        # Cr_Note_balance_data_exists=Cr_Note_Balance_Quantity.objects.filter(Invoice_Number=self.Invoice_Number,Part_No=self.item,Invoice_Serial_No=self.Invoice_Serial_No).exists()
        # if not Cr_Note_balance_data_exists:
        #     try:
        #         data=Cr_Note_Balance_Quantity.objects.create(
        #             Invoice_Number=self.Invoice_Number,
        #             Part_No=self.item,
        #             Cr_Note_Balance_Quantity=self.Quantity,
        #             Invoice_Serial_No=self.Invoice_Serial_No
        #         )
        #         print(f"Invoice Cr Note Balance Quantity instance created: {data}")
        #     except Exception as e:
        #         print(f"Error creating Invoice Cr Note Balance Quantity: {e}")
        Cr_Note_balance_data_exists=Cr_Note_Balance_Quantity.objects.filter(Invoice_Number=self.Invoice_Number,Part_No=self.item,Invoice_Serial_No=self.Invoice_Serial_No).first()
        if Cr_Note_balance_data_exists:
            Cr_Note_balance_data_exists.delete()
        try:
            data=Cr_Note_Balance_Quantity.objects.create(
                Invoice_Number=self.Invoice_Number,
                Part_No=self.item,
                Cr_Note_Balance_Quantity=self.Quantity,
                Invoice_Serial_No=self.Invoice_Serial_No
            )
            print(f"Invoice Cr Note Balance Quantity instance created: {data}")
        except Exception as e:
            print(f"Error creating Invoice Cr Note Balance Quantity: {e}")
        super().save(*args, **kwargs)



class Quotation_Balance_Quantity(models.Model):
    Quotation_No = models.CharField(max_length=100,null=True,blank=True)
    Part_No = models.CharField(max_length=100,null=True,blank=True)
    Quotation_Balance_Quantity = models.FloatField(default=0)
    Lso = models.FloatField(default=0)
    Status =  models.CharField(max_length=100,default="Pending")
    Serial_No = models.CharField(max_length=100,null=True,blank=True)


class Invoice_Balance_Quantity(models.Model):
    Lso_No = models.CharField(max_length=100,null=True,blank=True)
    Part_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Balance_Quantity = models.FloatField(default=0)
    Invoice = models.FloatField(default=0)
    Status =  models.CharField(max_length=100,default="Pending")
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Dc = models.FloatField(default=0)



class Temp_Parts(models.Model):
    item_no = models.CharField(max_length=100,null=True,blank=True)
    temp_id = models.CharField(max_length=100,null=True,blank=True)
    Selling_Price = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)




class Receipt_Parent_Bank(models.Model):
    Receipt_Date=models.DateField(null=True,blank=True)
    Receipt_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Cash=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True,blank=True)
    Utr_Ref=models.CharField(max_length=100,null=True,blank=True)
    Check_No=models.CharField(max_length=100,null=True,blank=True)
    Check_Date=models.DateField(null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Attachment=models.FileField(upload_to='Receipt_Attachments/',null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Type=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Receipt_Parts = models.JSONField(null=True,blank=True)
    Receipt_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        self.Receipt_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')    
        super().save(*args,**kwargs)
        
    



    # def save(self,*args,**kwargs):
    #     if self.Receipt_Date.month >= 4:
    #         self.Academic_Year = int(f'{self.Receipt_Date.year % 100}{(self.Receipt_Date.year + 1) % 100}')
    #     else:
    #         self.Academic_Year = int(f'{(self.Receipt_Date.year - 1) % 100}{self.Receipt_Date.year % 100}')
    #     super(Receipt_Parent_Bank,self).save(*args,**kwargs)

class Receipt_Parts_Bank(models.Model):
    Receipt_Date=models.DateField(null=True,blank=True)
    Receipt_No=models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Utr_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Amount=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Reference=models.JSONField(max_length=100,null=True,blank=True)
    New_Reference=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    On_Account=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Part_Serial_No=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Receipt_Count = models.CharField(max_length=100,null=True,blank=True)
    Receipt_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)


    def save(self,*args,**kwargs):
            if self.Receipt_No:
                receipt = Receipt_Parts_Bank.objects.filter(Receipt_No=self.Receipt_No).exclude(pk=self.pk).count()+1
                self.Receipt_Count = f'{self.Receipt_No} - {receipt}'
            if not self.pk:
                self.Receipt_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                super().save(*args,**kwargs)
        


class Updated_Receipt_Parts_Bank(models.Model):
    Receipt_Date=models.DateField(default=date.today)
    Receipt_No=models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Utr_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Amount=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Reference=models.JSONField(max_length=100,null=True,blank=True)
    New_Reference=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    On_Account=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    
    def save(self,*args,**kwargs):
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        super(Updated_Receipt_Parts_Bank,self).save(*args,**kwargs)
@receiver(post_save,sender=Receipt_Parts_Bank)
def Capture_Updated_Receipt_Parts_Bank(sender, instance, created, **kwargs):
    if created:
        Updated_Receipt_Parts_Bank.objects.create(
            Receipt_Date=instance.Receipt_Date,
            Receipt_No=instance.Receipt_No,
            Cost_Center=instance.Cost_Center,
            Utr_Ref=instance.Utr_Ref,
            Customer_Name=instance.Customer_Name,
            Amount=instance.Amount,
            Reference=instance.Reference,
            New_Reference=instance.New_Reference,
            On_Account=instance.On_Account,
            Remarks=instance.Remarks,
            Created_Emp_No=instance.Created_Emp_No,
            Updated_Emp_No=instance.Updated_Emp_No,
            Focus_Document_No=instance.Focus_Document_No
        )

class Accounts_Debit_Credit(models.Model):
    Voucher_Type=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Account=models.CharField(max_length=100,null=True,blank=True)
    Debit=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Credit=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    
class JournalVoucher(models.Model):
    Voucher_Type = models.CharField(max_length=100, default="JV")
    Document_No = models.CharField(max_length=100, unique=False)
    Document_Date = models.DateField()
    Account = models.CharField(max_length=100)
    Debit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Credit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Narration = models.TextField(null=True, blank=True)
    Reference = models.JSONField(null=True, blank=True)
    Branch = models.CharField(max_length=100, null=True, blank=True)
    Division = models.CharField(max_length=100, null=True, blank=True)
    Created_Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Info = models.JSONField(null=True, blank=True)
    def save(self, *args, **kwargs):
        if isinstance(self.Document_Date, str):  
            try:
                self.Document_Date = datetime.strptime(self.Document_Date, "%Y-%m-%d")
            except ValueError:
                raise ValueError("Invalid date format for Document_Date. Expected YYYY-MM-DD.")
        if self.Document_Date.month >= 4:
            self.Academic_Year = int(f'{self.Document_Date.year % 100}{(self.Document_Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Document_Date.year - 1) % 100}{self.Document_Date.year % 100}')
        super().save(*args, **kwargs)
    def __str__(self):
        return f"{self.Voucher_Type} - {self.Document_No}"




class JournalVoucherHistory(models.Model):
    Voucher_Type = models.CharField(max_length=100, default="JV")
    Document_No = models.CharField(max_length=100)
    Document_Date = models.DateField()
    Account = models.CharField(max_length=100)
    Debit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Credit = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Narration = models.TextField(null=True, blank=True)
    Reference = models.JSONField(null=True, blank=True)
    Updated_At = models.DateTimeField(auto_now_add=True)
    Created_Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Branch = models.CharField(max_length=100, null=True, blank=True)
    Division = models.CharField(max_length=100, null=True, blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)

class Conversion_Drop_Down(models.Model):
    Conversion_Drop_Down_Name = models.CharField(max_length=100,null=True,blank=True)
    values_list=models.JSONField(default=list)


class Updated_quotation_data(models.Model):
    Lead_OPP_Id = models.CharField(max_length=100, blank=True, null=True)
    Lead_Quotation = models.CharField(max_length=100, blank=True, null=True)
    Remarks = models.CharField(max_length=100, blank=True, null=True)
    TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        self.TimeStamp= datetime.now(pytz.timezone('Asia/Kolkata'))
        super().save(*args,**kwargs)

@receiver(pre_save, sender=Lead_Opportunity)
def track_quotation_status(sender,instance,**kwargs):
    if instance.pk:
        old_instance = Lead_Opportunity.objects.get(pk=instance.pk)
        instance._old_quote_status = old_instance.Lead_Quotation
    else:
        instance._old_quote_status = None

@receiver(post_save,sender=Lead_Opportunity)
def save_quotation_data(sender,instance,created,**kwargs):
    if not created and instance._old_quote_status != instance.Lead_Quotation:
        quotation_values = (
            ", ".join(instance.Lead_Quotation) if isinstance(instance.Lead_Quotation, list) else str(instance.Lead_Quotation)
        )
        Updated_quotation_data.objects.create(
            Lead_OPP_Id=instance.Lead_OPP_Id,
            Lead_Quotation=instance.Lead_Quotation,
            Remarks=f"Quotation Updated To {quotation_values}",
            Updated_Emp_Name=instance.Updated_Emp_Name,
            Updated_Emp_No=instance.Updated_Emp_No
        )

class Updated_lso_data(models.Model):
    Lead_OPP_Id = models.CharField(max_length=100, blank=True, null=True)
    Lead_Lso= models.CharField(max_length=100, blank=True, null=True)
    Remarks = models.CharField(max_length=100, blank=True, null=True)
    TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        self.TimeStamp= datetime.now(pytz.timezone('Asia/Kolkata'))
        super().save(*args,**kwargs)

@receiver(pre_save, sender=Lead_Opportunity)
def track_lso_status(sender,instance,**kwargs):
    if instance.pk:
        old_instance = Lead_Opportunity.objects.get(pk=instance.pk)
        instance._old_lso_status = old_instance.Lead_Lso
    else:
        instance._old_lso_status = None

@receiver(post_save,sender=Lead_Opportunity)
def save_lso_data(sender,instance,created,**kwargs):
    if not created and instance._old_lso_status != instance.Lead_Lso:
        lso_values = (
            ", ".join(instance.Lead_Lso) if isinstance(instance.Lead_Lso, list) else str(instance.Lead_Lso)
        )
        Updated_lso_data.objects.create(
            Lead_OPP_Id=instance.Lead_OPP_Id,
            Lead_Lso=instance.Lead_Lso,
            Remarks=f"Lso Updated To {lso_values}",
            Updated_Emp_Name=instance.Updated_Emp_Name,
            Updated_Emp_No=instance.Updated_Emp_No
        )


class Updated_invoice_data(models.Model):
    Lead_OPP_Id = models.CharField(max_length=100, blank=True, null=True)
    Lead_Invoice= models.CharField(max_length=100, blank=True, null=True)
    Remarks = models.CharField(max_length=100, blank=True, null=True)
    TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        self.TimeStamp= datetime.now(pytz.timezone('Asia/Kolkata'))
        super().save(*args,**kwargs)

@receiver(pre_save, sender=Lead_Opportunity)
def track_invoice_status(sender,instance,**kwargs):
    if instance.pk:
        old_instance = Lead_Opportunity.objects.get(pk=instance.pk)
        instance._old_invoice_status = old_instance.Lead_Invoice
    else:
        instance._old_invoice_status = None

@receiver(post_save,sender=Lead_Opportunity)
def save_invoice_data(sender,instance,created,**kwargs):
    if not created and instance._old_invoice_status != instance.Lead_Invoice:
        invoice_values = (
            ", ".join(instance.Lead_Invoice) if isinstance(instance.Lead_Invoice, list) else str(instance.Lead_Invoice)
        )
        Updated_invoice_data.objects.create(
            Lead_OPP_Id=instance.Lead_OPP_Id,
            Lead_Invoice=instance.Lead_Invoice,
            Remarks=f"Invoice Updated To {invoice_values}",
            Updated_Emp_Name=instance.Updated_Emp_Name,
            Updated_Emp_No=instance.Updated_Emp_No
        )
        
        
class Discussion_End_Data(models.Model):
    Visit_Id = models.CharField(max_length=100, blank=True, null=True)
    Lead_ID = models.CharField(max_length=100, blank=True, null=True)
    End_Latitude = models.CharField(max_length=100, blank=True, null=True)
    End_Longitude = models.CharField(max_length=100, blank=True, null=True)
    Discussion_End = models.TextField(null=True,blank=True)
    End_TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        self.End_TimeStamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        super().save(*args,**kwargs)
    
    
class Updated_Next_Visit_Date(models.Model):
    Updated_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Lead_ID = models.CharField(max_length=100,null=True,blank=True)
    Next_Visit_Date = models.DateTimeField(blank=True, null=True)
    Remarks = models.CharField(max_length=100,blank=True,null=True)
    TimeStamp = models.DateTimeField(null=True,blank=True)
    def save(self,*args,**kwargs):
        self.TimeStamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.Lead_ID:
            self.Remarks=f"Next visit date has been updated by {self.Updated_Emp_Name}({self.Updated_Emp_No})"
        super().save(*args,**kwargs)


class Delivery_Challan_Parent(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    # Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Cerdit_Date = models.DateField(null=True,blank=True)
    Validity_Period_Date=models.DateField(null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date= models.DateField(null=True,blank=True)
    Po_Amount= models.BigIntegerField(null=True,blank=True)
    Po_Number= models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment= models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Transport_Mode = models.CharField(max_length=100,null=True,blank=True)
    Transport_Id = models.CharField(max_length=100,null=True,blank=True)
    Transport_Name = models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date=models.DateField(null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Date=models.DateField(null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Date=models.DateField(null=True,blank=True)
    Cerdit_Days = models.CharField(max_length=100,null=True,blank=True)
    # Cerdit_Date = models.CharField(max_length=100,null=True,blank=True)
    Lr_Number = models.CharField(max_length=100,null=True,blank=True)
    Lr_Date = models.DateField(null=True,blank=True)
    Ware_House = models.CharField(max_length=100,null=True,blank=True)
    Sales_Account = models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Status = models.CharField(max_length=100,default="Pending")
    Invoice_Delivery_Challan = models.JSONField(default=list)
    Type = models.CharField(max_length=100,null=True,blank=True)
    Lso_Approved_Id = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        from clientapp.models import Master_Branch,Master_Company_Division,office_details_emp
        if not self.pk:
            latest_version = Delivery_Challan_Parent.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No).order_by('-Dc_Version').first()
            if latest_version:
                self.Dc_Version = latest_version.Dc_Version
            else:
                self.Dc_Version = 'v1'
        if self.Document_Date.month >= 4:
            self.Academic_Year = int(f'{self.Document_Date.year % 100}{(self.Document_Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Document_Date.year - 1) % 100}{self.Document_Date.year % 100}')
        if self.Validity_Period and self.Document_Date:
            try:
                if isinstance(self.Document_Date, str):
                    self.Document_Date = datetime.strptime(self.Document_Date, '%Y-%m-%d').date()
                self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
            except (ValueError, TypeError) as e:
                print(f"Error calculating Validity_Period_Date: {e}")
        
        if self.Cerdit_Days and self.Delivery_Challan_Date:
            try:
                if isinstance(self.Delivery_Challan_Date, str):
                    self.Delivery_Challan_Date = datetime.strptime(self.Delivery_Challan_Date, '%Y-%m-%d').date()
                self.Cerdit_Date = self.Delivery_Challan_Date + timedelta(days=int(self.Cerdit_Days))
            except (ValueError, TypeError) as e:
                print(f"Error calculating Cerdit_Date: {e}")
        # if self.Validity_Period:
        #     self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
        # if self.Cerdit_Days:
        #     self.Cerdit_Date = self.Delivery_Challan_Date + timedelta(days=int(self.Cerdit_Days))   
        # Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Employee_Company,Division=self.Employee_Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        # if self.Template_Name != "Notepad":
        #     if Terms_Data:
        #         self.Terms_Condition=Terms_Data.Terms_Conditions
        # else:
        #     pass
        if self.Division:
            division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
            self.Division_Logo = division_data.Division_Logo
            # off_data = office_details_emp.objects.filter(Division=self.Division).first()
            self.Company_Name = division_data.Company_Name
        Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Company_Name,Division=self.Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        if self.Template_Name != "Notepad":
            if Terms_Data:
                self.Terms_Condition=Terms_Data.Terms_Conditions
        else:
            pass
        if self.pk:
            old = Delivery_Challan_Parent.objects.filter(pk=self.pk).first()
            if old:
                if old.modified_by_Emp_No != self.modified_by_Emp_No:
                    self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                if old.Created_By_Emp_No != self.Created_By_Emp_No:
                    self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            if self.modified_by_Emp_No:
                self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if self.Created_By_Emp_No:
                self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # if self.modified_by_Emp_No:
        #     self.modified_Date=timezone.now()
        # if self.Created_By_Emp_No:
        #     self.Created_By_Emp_No_Date=timezone.now()
        # if self.Branch:
        #     Branch_Data=Master_Branch.objects.get(Branch_Name=self.Branch)
        #     self.Branch_GST=Branch_Data.Branch_GSTIN
        #     self.Branch_Email=Branch_Data.Branch_Contact_Email
        #     self.Branch_Address=Branch_Data.Branch_Address
        #     self.Branch_State=Branch_Data.Branch_State_Name
        #     self.Branch_Code=Branch_Data.Branch
        #     self.Branch_Region=Branch_Data.Branch_Region
        if self.Branch:
            branch_data = Master_Branch.objects.get(Branch_Name=self.Branch)
            self.Branch_GST = branch_data.Branch_GSTIN
            self.Branch_Email = branch_data.Branch_Contact_Email
            self.Branch_Address = branch_data.Branch_Address
            self.Branch_Code = branch_data.Branch
            self.Branch_Region = branch_data.Branch_Region
            self.Branch_State = branch_data.Branch_State_Name
        # if self.Division:
        #     division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
        #     self.Division_Logo = division_data.Division_Logo
        #     # off_data = office_details_emp.objects.filter(Division=self.Division).first()
        #     self.Company_Name = division_data.Company_Name
        super().save(*args,**kwargs)




class Delivery_Challan_Parts(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    # Timestamp = models.DateTimeField(auto_now_add=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Update = models.BooleanField(default=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    
    def save(self, *args, **kwargs):
        if not self.pk:
            count = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No).count() + 1
            self.Delivery_Challan_Serial_No=f'{count}-{self.Delivery_Challan_No}'
        if not self.pk:
            latest_version = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No).order_by('-Dc_Version').first()
            if latest_version:
                self.Dc_Version = latest_version.Dc_Version
            else:
                self.Dc_Version = 'v1'

        # balance_data = Delivery_Challan_Balance_Quantity.objects.filter(Lso_No=self.Lso_Number, Part_No=self.item,Lso_Serial_No=self.Lso_Serial_No).first()
        # if balance_data:
        #     try:
        #         balance_data.Delivery_Challan += self.Quantity
        #         balance_data.save()
        #         print(f"Existing Balance Quantity instance updated: {balance_data}")
        #     except Exception as e:
        #         print(f"Error updating Balance Quantity: {e}")
        # else:
        #     print("No existing record found. Proceeding with new record creation.")
        
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # Invoice_DC_balance_data_exists=Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No,Part_No=self.item,Delivery_Challan_Serial_No=self.Delivery_Challan_Serial_No).exists()
        # if not Invoice_DC_balance_data_exists:
        #     try:
        #         data=Invoice_DC_Balance_Quantity.objects.create(
        #             Delivery_Challan_No=self.Delivery_Challan_No,
        #             Part_No=self.item,
        #             Invoice_DC_Balance_Quantity=self.Quantity,
        #             Delivery_Challan_Serial_No=self.Delivery_Challan_Serial_No,
        #             Lso_Serial_No=self.Lso_Serial_No
        #         )
        #         print(f"Invoice Delivery Challan Balance Quantity instance created: {data}")
        #     except Exception as e:
        #         print(f"Error creating Invoice Delivery Challan Balance Quantity: {e}")
        Invoice_DC_balance_data_exists=Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No,Part_No=self.item,Delivery_Challan_Serial_No=self.Delivery_Challan_Serial_No).first()
        if Invoice_DC_balance_data_exists:
            Invoice_DC_balance_data_exists.delete()
        try:
            data=Invoice_DC_Balance_Quantity.objects.create(
                Delivery_Challan_No=self.Delivery_Challan_No,
                Part_No=self.item,
                Invoice_DC_Balance_Quantity=self.Quantity,
                Delivery_Challan_Serial_No=self.Delivery_Challan_Serial_No,
                Lso_Serial_No=self.Lso_Serial_No
            )
            print(f"Invoice Delivery Challan Balance Quantity instance created: {data}")
        except Exception as e:
            print(f"Error creating Invoice Delivery Challan Balance Quantity: {e}")
        super().save(*args, **kwargs)

class Delivery_Challan_Balance_Quantity(models.Model):
    Lso_No = models.CharField(max_length=100,null=True,blank=True)
    Part_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Balance_Quantity = models.FloatField(default=0)
    Delivery_Challan = models.FloatField(default=0)
    Status =  models.CharField(max_length=100,default="Pending")
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)

class Invoice_DC_Balance_Quantity(models.Model):
    Delivery_Challan_No = models.CharField(max_length=100,null=True,blank=True)
    Part_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_DC_Balance_Quantity = models.FloatField(default=0)
    Invoice = models.FloatField(default=0)
    Status =  models.CharField(max_length=100,default="Pending")
    Delivery_Challan_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Cancel_Quantity = models.FloatField(default=0)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)


class Delivery_Challan_Cancel(models.Model):
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No = models.CharField(max_length=100,null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Cancel_Date = models.DateField(default=date.today)
    Cancel_Quantity = models.FloatField(default=0)
    Cancel_Remarks = models.TextField(null=True,blank=True)
    Cancel_ID = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.pk:
            self.Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            count = Delivery_Challan_Cancel.objects.filter(Delivery_Challan_No=self.Delivery_Challan_No).count()
            self.Cancel_ID = f"Can-{self.Delivery_Challan_No}-{count + 1}"
        super().save(*args, **kwargs)



from django.utils.timezone import now
class Direct_GRN(models.Model):
    Document_No = models.CharField(max_length=250, blank=True, null=True)
    Date = models.DateField(blank=True, null=True)
    Vendor = models.CharField(max_length=100, blank=True, null=True)
    Branch = models.CharField(max_length=100, blank=True, null=True)
    Cost_Center = models.CharField(max_length=100, blank=True, null=True)
    Warehouse = models.CharField(max_length=250, blank=True, null=True)
    Narration = models.CharField(max_length=250, blank=True, null=True)
    Payment_Terms = models.CharField(max_length=250, blank=True, null=True) #(30 days,credit ,cash)
    Mode_Of_Transport = models.CharField(max_length=100, blank=True, null=True)
    CDOC_Po_Rel = models.CharField(max_length=250, blank=True, null=True)
    CDOC_Po_Rel_Date = models.DateField(blank=True, null=True)
    Division = models.CharField(max_length=100, blank=True, null=True)  #(Our Division)
    Suppiler_Details = models.CharField(max_length=250, blank=True, null=True)
    Attachment = models.FileField(null=True, blank=True)
    IS_IGST = models.CharField(max_length=50, blank=True, null=True) #(CGST,SGST)
    Place_Of_Supply = models.CharField(max_length=250, blank=True, null=True)
    Preferred_Transport = models.CharField(max_length=250, blank=True, null=True)
    Delivery_Terms = models.CharField(max_length=250, blank=True, null=True)
    Terms_Conditions = models.TextField(blank=True, null=True)
    LR_Date = models.DateField(blank=True, null=True)
    Invoice_No = models.CharField(max_length=250, blank=True, null=True)
    Invoice_Date = models.DateField(blank=True, null=True)
    Bin = models.TextField(blank=True, null=True) #(Part Location)
    Part_No = models.CharField(max_length=250, blank=True, null=True)
    Describtion = models.TextField(blank=True, null=True)
    Type_Of_Purchase = models.CharField(max_length=100, blank=True, null=True) #(Drop_Down)
    CSI_Code = models.CharField(max_length=250, blank=True, null=True)
    MOQ = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Quantity = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Link = models.CharField(max_length=250, blank=True, null=True) #(Purchase_Orde)
    Rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Gross = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Discount = models.CharField(max_length=250, blank=True, null=True)
    Freight = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) #Amount
    CGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    SGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    IGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Taxable_Value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) #(rate*qty-discount)
    Remarks = models.TextField(blank=True, null=True)
    Vocher_Type = models.CharField(max_length=100, blank=True, null=True) #(Direct_GRN or Other_GRN)
    Units=models.CharField(max_length=100, blank=True, null=True)
    Total_Amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Created_By=models.CharField(max_length=100,blank=True,null=True)
    HSN_Code=models.CharField(max_length=100,blank=True,null=True)
    Discount_Type=models.CharField(max_length=100,blank=True,null=True)
    Line_Item_Id=models.CharField(max_length=250,blank=True,null=True)
    Timeline=models.JSONField(blank=True,null=True)
    LR_No = models.CharField(max_length=250,blank=True,null=True)
    Created_AT=models.CharField(max_length=100,blank=True,null=True)
    Voucher_Status=models.CharField(max_length=100,blank=True,null=True)
    def save(self, *args, **kwargs):
        if not self.Document_No:
            today = now().strftime('%Y%m%d')
            prefix = f"GRN-{today}-"

            count_today = Direct_GRN.objects.filter(Document_No__startswith=prefix).count() + 1
            self.Document_No = f"{prefix}{str(count_today).zfill(3)}" 
        if not self.Line_Item_Id:
            today = now().strftime('%Y%m%d')
            prefix = f"LT-{today}-"
            count_today = Direct_GRN.objects.filter(Line_Item_Id__startswith=prefix).count() + 1
            self.Line_Item_Id = f"{prefix}{str(count_today).zfill(3)}" 
        # if not self.Total_Amount:
        self.Total_Amount = (self.Taxable_Value or 0) + (self.CGST or 0) + (self.SGST or 0) + (self.IGST or 0)+(self.Freight or 0)
        if not self.IS_IGST:
            if self.IGST is not None:
                self.IS_IGST='Yes' 
            else:
                self.IS_IGST='No'

        super().save(*args, **kwargs)


class Master_Type_Of_Purchase(models.Model):
    Type_Of_Purchase = models.CharField(max_length=100, blank=True, null=True)


class Cr_Note_Parent(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date= models.DateField(null=True,blank=True)
    Po_Amount= models.BigIntegerField(null=True,blank=True)
    Po_Number= models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment= models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Transport_Mode = models.CharField(max_length=100,null=True,blank=True)
    Transport_Id = models.CharField(max_length=100,null=True,blank=True)
    Transport_Name = models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date=models.DateField(null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Date=models.DateField(null=True,blank=True)
    Cerdit_Days = models.CharField(max_length=100,null=True,blank=True)
    Cerdit_Date = models.CharField(max_length=100,null=True,blank=True)
    Lr_Number = models.CharField(max_length=100,null=True,blank=True)
    Lr_Date = models.DateField(null=True,blank=True)
    Ware_House = models.CharField(max_length=100,null=True,blank=True)
    Sales_Account = models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Date=models.DateField(null=True,blank=True)
    Invoice_Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Invoice = models.JSONField(default=list)
    Cr_Note_Date = models.DateField(null=True,blank=True)
    Cr_Note_No = models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        from clientapp.models import Master_Branch,Master_Company_Division,office_details_emp
        
        if self.Document_Date.month >= 4:
            self.Academic_Year = int(f'{self.Document_Date.year % 100}{(self.Document_Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Document_Date.year - 1) % 100}{self.Document_Date.year % 100}')
        # if self.Validity_Period:
        #     self.Validity_Period_Date = self.Document_Date + timedelta(days=int(self.Validity_Period))
        # if self.Cerdit_Days:
        #     self.Cerdit_Date = self.Invoice_Date + timedelta(days=int(self.Cerdit_Days))   
        # Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Employee_Company,Division=self.Employee_Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        # if self.Template_Name != "Notepad":
        #     if Terms_Data:
        #         self.Terms_Condition=Terms_Data.Terms_Conditions
        # else:
        #     pass
        if self.Division:
            division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
            self.Division_Logo = division_data.Division_Logo
            # off_data = office_details_emp.objects.filter(Division=self.Division).first()
            self.Company_Name = division_data.Company_Name
        Terms_Data=Master_Terms_Conditions.objects.get(Company=self.Company_Name,Division=self.Division,Voucher_Type="Quotation",Template_Name=self.Template_Name)
        if self.Template_Name != "Notepad":
            if Terms_Data:
                self.Terms_Condition=Terms_Data.Terms_Conditions
        else:
            pass
        if self.pk:
            old = Cr_Note_Parent.objects.filter(pk=self.pk).first()
            if old:
                if old.modified_by_Emp_No != self.modified_by_Emp_No:
                    self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                if old.Created_By_Emp_No != self.Created_By_Emp_No:
                    self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        else:
            if self.modified_by_Emp_No:
                self.modified_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            if self.Created_By_Emp_No:
                self.Created_Times_Stamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # if self.modified_by_Emp_No:
        #     self.modified_Date=timezone.now()
        # if self.Created_By_Emp_No:
        #     self.Created_By_Emp_No_Date=timezone.now()
        # if self.Branch:
        #     branch_data = Master_Branch.objects.get(Branch_Name=self.Branch)
        #     self.Branch_GST = branch_data.Branch_GSTIN
        #     self.Branch_Email = branch_data.Branch_Contact_Email
        #     self.Branch_Address = branch_data.Branch_Address
        #     self.Branch_Code = branch_data.Branch
        #     self.Branch_Region = branch_data.Branch_Region
        #     self.Branch_State = branch_data.Branch_State_Name
        # if self.Division:
        #     division_data = Master_Company_Division.objects.get(Company_Division=self.Division)
        #     self.Division_Logo = division_data.Division_Logo
        #     # off_data = office_details_emp.objects.filter(Division=self.Division).first()
        #     self.Company_Name = division_data.Company_Name
        if self.Branch:
            Branch_Data=Master_Branch.objects.get(Branch_Name=self.Branch)
            self.Branch_GST=Branch_Data.Branch_GSTIN
            self.Branch_Email=Branch_Data.Branch_Contact_Email
            self.Branch_Address=Branch_Data.Branch_Address
            self.Branch_State=Branch_Data.Branch_State_Name
            self.Branch_Code=Branch_Data.Branch
            self.Branch_Region=Branch_Data.Branch_Region
        super().save(*args,**kwargs)

class Cr_Note_Parts(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.DateTimeField(auto_now_add=True)
    modified_Times_Stamp = models.DateTimeField(null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Update = models.BooleanField(default=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Dc_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Cr_Note_No = models.CharField(max_length=100,null=True,blank=True)
    Cr_Note_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    
    def save(self, *args, **kwargs):
        balance_data = Cr_Note_Balance_Quantity.objects.filter(Invoice_Number=self.Invoice_Number, Part_No=self.item,Invoice_Serial_No=self.Invoice_Serial_No).first()
        if balance_data:
            try:
                balance_data.Cr_Note += self.Quantity
                balance_data.save()
                print(f"Existing Cr_Note Balance Quantity instance updated: {balance_data}")
            except Exception as e:
                print(f"Error updating Cr_Note Balance Quantity: {e}")
        else:
            print("No existing record found. Proceeding with new record creation.") 
        if not self.pk:
            self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        super().save(*args, **kwargs)


class Cr_Note_Balance_Quantity(models.Model):
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Part_No = models.CharField(max_length=100,null=True,blank=True)
    Cr_Note_Balance_Quantity = models.FloatField(default=0)
    Cr_Note = models.FloatField(default=0)
    Status =  models.CharField(max_length=100,default="Pending")
    Invoice_Serial_No = models.CharField(max_length=100,null=True,blank=True)

class Opening_Balance_Sales(models.Model):
    Document_No = models.CharField(max_length=250, blank=True, null=True)
    Date = models.DateField(default = date.today)
    Invoice_No=models.CharField(max_length=100,blank=True,null=True)
    Invoice_Date=models.CharField(max_length=100,blank=True,null=True)
    Division= models.CharField(max_length = 100,null = True,blank = True)
    Amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Type = models.CharField(max_length=100,null=True,blank=True)
    Created_By=models.CharField(max_length=100,blank=True,null=True)
    Customer_Group_Code = models.CharField(max_length=100,blank=True,null=True)
    Customer_Group_Name = models.CharField(max_length=100,blank=True,null=True)
    Employee_Company = models.CharField(max_length=100,blank=True,null=True)
    Branch_Code = models.CharField(max_length=100,blank=True,null=True)
    Cost_Center = models.CharField(max_length=100,blank=True,null=True)
    Ref_Doc_No = models.CharField(max_length=250, blank=True, null=True)
    As_On_Date=models.DateField(blank=True,null=True)
    Unique_ID=models.CharField(max_length=250,blank=True,null=True)
    Attachement=models.FileField(upload_to='Opening_Balance_Sales/',blank=True,null=True)
    Opb_Amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Reference=models.JSONField(max_length=100,null=True,blank=True)
    history_reference = models.JSONField(null=True, blank=True)
    
    def save(self, *args, **kwargs):
        if not self.Document_No:
            today = now().strftime('%Y%m%d')
            prefix = f"OPB-CU-{today}-"
            count_today = Opening_Balance_Sales.objects.filter(Document_No__startswith=prefix).count() + 1
            self.Document_No = f"{prefix}{str(count_today).zfill(3)}" 

        super().save(*args, **kwargs)
        if self.Type == 'INV':
            Accounts_Debit_Credit(
                Voucher_Type="Invoice",
                Document_No=self.Invoice_No,
                Account=self.Customer_Name,
                Debit=self.Amount,
                Credit=None,
                Document_Date=self.Invoice_Date
            ).save()

        elif self.Type == 'BANK PAYMENT':
            Accounts_Debit_Credit(
                Voucher_Type="Bank Payment",
                Document_No=self.Invoice_No,
                Account=self.Customer_Name,
                Debit=self.Amount,
                Credit=None,
                Document_Date=self.Invoice_Date
            ).save()

        elif self.Type == 'BANK RECEIPT':
            Accounts_Debit_Credit(
                Voucher_Type="Bank Receipt",
                Document_No=self.Invoice_No,
                Account=self.Customer_Name,
                Debit=None,
                Credit=self.Amount,
                Document_Date=self.Invoice_Date
            ).save()



class Stock_Audit_Assign(models.Model):
    Assigned_To=models.JSONField(blank=True,null=True)
    Assigned_By_No=models.CharField(max_length=100,blank=True,null=True)
    Assigned_By_Name=models.CharField(max_length=100,blank=True,null=True)
    Assigned_Date=models.DateField(blank=True,null=True)
    Warehouse=models.CharField(max_length=100,null=True,blank=True)
    Unique_Id=models.CharField(max_length=100,blank=True,null=True)
    Assists=models.JSONField(blank=True,null=True)
    Created_DateTime=models.DateTimeField(blank=True,null=True)
    def save(self, *args, **kwargs):
        if not self.Unique_Id:
            today = now().strftime('%Y%m%d')
            prefix = f"Stock-{today}-"
            count_today = Stock_Audit_Assign.objects.filter(Unique_Id__startswith=prefix).count() + 1
            self.Unique_Id = f"{prefix}{str(count_today).zfill(3)}" 
        super(Stock_Audit_Assign, self).save(*args, **kwargs)
    

from decimal import Decimal
from django.db.models import Sum, Avg
def get_stock_audit_data(date, warehouse):
    grn_data = (
        Direct_GRN.objects
        .filter(Date__lte=date, Warehouse=warehouse)
        .values('Part_No', 'Describtion')
        .annotate(
            total_grn=Sum('Quantity'),
            avg_rate=Avg('Rate')
        )
    )

    invoice_nos = Invoice_Parent.objects.filter(Ware_House=warehouse).values_list('Invoice_Number', flat=True)
    invoice_data = (
        Invoice_Parts.objects
        .filter(
            Document_Date__lte=date,
            Invoice_Number__in=invoice_nos
        )
        .values('item')
        .annotate(total_invoice=Sum('Quantity'))
    )
    invoice_dict = {item['item']: item['total_invoice'] for item in invoice_data}

    result = []
    for item in grn_data:
        part_no = item['Part_No']
        grn_qty = item['total_grn']
        invoice_qty = invoice_dict.get(part_no, 0)

        remaining_qty = Decimal(grn_qty) - Decimal(invoice_qty)

        if remaining_qty != 0:
            result.append({
                'Part_No': part_no,
                'Describtion': item['Describtion'],
                'Remaining_Quantity': float(remaining_qty),
                'Average_Rate': float(item['avg_rate']) if item['avg_rate'] else None
            })

    return result

def handle_stock_assignment(assign_obj):
    if Stock_Closing_As_Per_Software.objects.filter(
        Warehouse=assign_obj.Warehouse,
        Date=assign_obj.Assigned_Date
    ).exists():
        return
    data = get_stock_audit_data(assign_obj.Assigned_Date, assign_obj.Warehouse)

    for item in data:
        Stock_Closing_As_Per_Software.objects.create(
            Warehouse=assign_obj.Warehouse,
            Part_No=item['Part_No'],
            Part_Desc=item['Describtion'],
            Qty=item['Remaining_Quantity'],
            Avg_Rate=item['Average_Rate'],
            Created_By=assign_obj.Assigned_By_Name,
            Date=assign_obj.Assigned_Date,
            Unique_Id=assign_obj.Unique_Id,
        )


class Stock_Closing_As_Per_Software(models.Model):
    Warehouse=models.CharField(max_length=100,null=True,blank=True)
    Part_No=models.CharField(max_length=100,null=True,blank=True)
    Part_Desc=models.CharField(max_length=250,null=True,blank=True)
    Qty=models.DecimalField(max_digits=10,decimal_places=2,blank=True,null=True)
    Avg_Rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Created_By=models.CharField(max_length=100,blank=True,null=True)
    Date=models.DateField(blank=True,null=True)
    Unique_Id=models.CharField(max_length=100,blank=True,null=True)


class Stock_Audit(models.Model):
    Part_No=models.CharField(max_length=100,null=True,blank=True)
    Part_Desc=models.CharField(max_length=250,null=True,blank=True)
    Date=models.DateField(blank=True,null=True)
    Warehouse=models.CharField(max_length=100,null=True,blank=True)
    Qty=models.DecimalField(max_digits=10,decimal_places=2,blank=True,null=True)
    Remarks=models.TextField(null=True,blank=True)
    Emp_No=models.CharField(max_length=100,blank=True,null=True)
    Emp_Name=models.CharField(max_length=100,blank=True,null=True)
    Created_Date=models.DateTimeField(blank=True,null=True)
    Part_Qty_Guess=models.DecimalField(max_digits=10,decimal_places=2,blank=True,null=True)
    Invoice_No=models.JSONField(null=True,blank=True)
    Invoice_Qty=models.JSONField(null=True,blank=True)
    Unique_Id=models.CharField(max_length=100,blank=True,null=True)
    Is_Patch=models.JSONField(null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Unique_Id:
            today = now().strftime('%Y%m%d')
            prefix = f"Stock-{today}-"
            count_today = Stock_Audit.objects.filter(Unique_Id__startswith=prefix).count() + 1
            self.Unique_Id = f"{prefix}{str(count_today).zfill(3)}" 
        info=Stock_Closing_As_Per_Software.objects.filter(Warehouse=self.Warehouse,Unique_Id=self.Unique_Id,Part_No=self.Part_No).first()
        if info:
            self.Part_Qty_Guess=info.Qty
        super().save(*args, **kwargs)
        


class Lso_Invoice_Approval(models.Model):
    Approval_Date = models.DateField(default=date.today)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Customer_ID = models.CharField(max_length=100,null=True,blank=True)
    Quotation_Number = models.CharField(max_length=100,null=True,blank=True)
    Quotation_Date = models.DateField(null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date = models.DateField(null=True,blank=True)
    Lso_Amount = models.FloatField(default=0)
    Out_Standing_Amount = models.FloatField(default=0)
    Invoice_Amount = models.FloatField(default=0)
    Previous_Invoice_Amount = models.FloatField(default=0)
    Receipt_No = models.JSONField(default=list)
    Payment_Mode = models.CharField(max_length=100,null=True,blank=True)
    Payment_Mode_Remark = models.CharField(max_length=100,null=True,blank=True)
    Created_By_Employee = models.CharField(max_length=100,null=True,blank=True)
    Created_TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    Level_Status = models.BooleanField(null=True,blank=True)
    Level1_EmpNo = models.CharField(max_length=100,null=True,blank=True)
    Level1_Name = models.CharField(max_length=100,null=True,blank=True)
    Level1_Amount = models.FloatField(default=0)
    Level1_Status = models.CharField(max_length=100,null=True,blank=True)
    Level1_Remark = models.TextField(null=True,blank=True)
    Level1_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Level2_EmpNo = models.CharField(max_length=100,null=True,blank=True)
    Level2_Name = models.CharField(max_length=100,null=True,blank=True)
    Level2_Amount = models.FloatField(default=0)
    Level2_Status = models.CharField(max_length=100,null=True,blank=True)
    Level2_Remark = models.TextField(null=True,blank=True)
    Level2_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Credit_Limit = models.FloatField(default=0)
    Status = models.CharField(max_length=100,default="Pending")
    Credit_Days = models.IntegerField(null=True,blank=True)
    Type = models.CharField(max_length=100,null=True,blank=True)
    Lso_Invoice_Approval_Id = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Due_Days = models.BigIntegerField(default=0)
    Invoice_Numbers = models.JSONField(default=list)
    DC_Numbers = models.JSONField(default=list)
    def save(self,*args,**kwargs):
        from clientapp.models import office_details_emp
        if self.Approval_Date.month>=4:
            self.Academic_Year = int(f'{self.Approval_Date.year % 100}{(self.Approval_Date.year +1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Approval_Date.year - 1) % 100}{self.Approval_Date.year % 100}')
        if not self.pk:
            if self.Division and self.Academic_Year:
                Count = Lso_Invoice_Approval.objects.filter(Division=self.Division,Academic_Year=self.Academic_Year).count()
                self.Lso_Invoice_Approval_Id = f"ID-{self.Division}-{self.Academic_Year}-{Count + 1}"
            if self.Created_By_Employee:
                self.Created_TimeStamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Due_Days > 30:
            self.Level_Status = True
        else:
            self.Level_Status = False
        # if self.Division and self.Invoice_Amount:
        #     Invoice_limit = Master_Invoice_Level_Wise_Amounts.objects.filter(Division=self.Division).first()
        #     if Invoice_limit:
        #         if self.Invoice_Amount>Invoice_limit.Limit_Amount:
        #             self.Level_Status = True
        #         else:
        #             self.Level_Status = False
        
        if self.Customer_ID:
            Customer_Data = Master_Customer_Billing.objects.get(Customer_Code=self.Customer_ID)
            if Customer_Data:
                self.Credit_Limit = Customer_Data.Balance_Limit
        if self.Lso_Number:
            lso_data = Lso_Parent.objects.get(Lso_Number=self.Lso_Number)
        if lso_data:
            try:
                branch = lso_data.Branch
                division = lso_data.Division
                master_limit_data = Master_Lso_Limit_Levels.objects.get(Branch=branch,Division=division)
                invoice_approval_data = master_limit_data.Levels
                if isinstance(invoice_approval_data,dict):
                    self.Level1_EmpNo = invoice_approval_data.get('Level1','')
            except Master_Lso_Limit_Levels.DoesNotExist:
                pass
        if lso_data and self.Due_Days >30:
            try:
                branch = lso_data.Branch
                division = lso_data.Division
                master_limit_data = Master_Lso_Limit_Levels.objects.get(Branch=branch,Division=division)
                invoice_approval_data = master_limit_data.Levels
                if isinstance(invoice_approval_data,dict):
                    self.Level2_EmpNo = invoice_approval_data.get('Level2','')
            except Master_Lso_Limit_Levels.DoesNotExist:
                pass

        # if self.Created_By_Employee:
        #     try:
        #         approval_obj = Master_Approvals.objects.get(Emp_No = self.Created_By_Employee)
        #         invoice_approval_data = approval_obj.Lso_Invoice_Approval
        #         if isinstance(invoice_approval_data,dict):
        #             self.Level1_Name = invoice_approval_data.get('Level1','')
        #             # self.Level2_Name = invoice_approval_data.get('Level2','')
        #     except Master_Approvals.DoesNotExist:
        #         pass
        # if self.Created_By_Employee and self.Due_Days > 30:
        #     try:
        #         approval_obj = Master_Approvals.objects.get(Emp_No = self.Created_By_Employee)
        #         invoice_approval_data = approval_obj.Lso_Invoice_Approval
        #         if isinstance(invoice_approval_data,dict):
        #             # self.Level1_Name = invoice_approval_data.get('Level1','')
        #             self.Level2_Name = invoice_approval_data.get('Level2','')
        #     except Master_Approvals.DoesNotExist:
        #         pass
        
        if self.Level_Status is False and self.Level1_Status == "Approved":
            self.Status = "Approved"
        elif self.Level_Status is False and self.Level1_Status == "Rejected":
            self.Status = "Rejected"
        elif self.Level_Status is True and self.Level2_Status == "Approved":
            self.Status = "Approved"
        elif self.Level_Status is True and self.Level2_Status == "Rejected":
            self.Status = "Rejected"
        else:
            self.Status = "Pending"
        if self.Level1_Status:
            self.Level1_Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Level2_Status:
            self.Level2_Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Level1_EmpNo:
            offc_data = office_details_emp.objects.get(Emp_No=self.Level1_EmpNo)
            self.Level1_Name = offc_data.Emp_Name
        if self.Level2_EmpNo:
            offc_data = office_details_emp.objects.get(Emp_No=self.Level2_EmpNo)
            self.Level2_Name = offc_data.Emp_Name
        super().save(*args,**kwargs)


class Master_Lso_Limit_Levels(models.Model):
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Levels = models.JSONField(null=True,blank=True)
    Created_By_Employee = models.CharField(max_length=100,null=True,blank=True)
    Created_TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    Modified_By_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    class Meta:
        unique_together = ('Branch','Division')
    def save(self,*args,**kwargs):
        if not self.pk:
            if self.Created_By_Employee:
                self.Created_TimeStamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        super().save(*args,**kwargs)


class Master_Lso_Limit_Levels_History(models.Model):
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Levels = models.JSONField(null=True,blank=True)
    Created_By_Employee = models.CharField(max_length=100,null=True,blank=True)
    Created_TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    Modified_By_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Modified_By_TimeStamp = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        self.Modified_By_TimeStamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        super().save(*args,**kwargs)

from django.apps import apps

class Opening_Balance_Purcharse(models.Model):
    Document_No = models.CharField(max_length=250, blank=True, null=True)
    Date = models.DateField(default = date.today)
    Part_No=models.CharField(max_length=100,null=True,blank=True)
    Part_Desc=models.CharField(max_length=250,null=True,blank=True)
    Qty=models.DecimalField(max_digits=10,decimal_places=2,blank=True,null=True)
    Invoice_No = models.CharField(max_length=250, blank=True, null=True)
    Invoice_Date = models.DateField(blank=True, null=True)
    Warehouse = models.CharField(max_length=250, blank=True, null=True)
    Vendor = models.CharField(max_length=100, blank=True, null=True)
    Rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Taxable_Value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) #(rate*qty-discount)
    Created_By=models.CharField(max_length=100,blank=True,null=True)
    As_On_Date=models.DateField(blank=True,null=True)
    Unique_ID=models.CharField(max_length=250,blank=True,null=True)
    Division=models.CharField(max_length=100,blank=True,null=True)
    Attachement=models.FileField(upload_to='Opening_Balance_Purcharse/',blank=True,null=True)
    def save(self, *args, **kwargs):
        if not self.Document_No:
            today = now().strftime('%Y%m%d')
            prefix = f"OPB-STK-{today}-"
            count_today = Opening_Balance_Purcharse.objects.filter(Document_No__startswith=prefix).count() + 1
            self.Document_No = f"{prefix}{str(count_today).zfill(3)}"

        if not self.Part_Desc:
            Master_Parts_Data = apps.get_model('clientapp', 'Master_Parts_Data')  # lazy import
            try:
                part_des = Master_Parts_Data.objects.filter(Part_No=self.Part_No).latest('id')
                self.Part_Desc = part_des.Part_Desc
            except Master_Parts_Data.DoesNotExist:
                self.Part_Desc = None
        if not self.Taxable_Value:
            self.Taxable_Value=(self.Rate or 0)(self.Qty0)
        super().save(*args, **kwargs)



class Master_Group_Code(models.Model):
    Pan_Number = models.CharField(max_length=100,unique=True)
    Group_Code = models.CharField(max_length=100,null=True,unique=True)
    Type = models.CharField(max_length=100,null=True,blank=True)
    Group_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Address = models.TextField(null=True, blank=True)
    Area = models.CharField(max_length=100,null=True,blank=True)
    City = models.CharField(max_length=100,null=True,blank=True)
    District = models.CharField(max_length=100,null=True,blank=True)
    State = models.CharField(max_length=100,null=True,blank=True)
    Pincode = models.CharField(max_length=100,null=True,blank=True)
    Created_By_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**kwargs):
        if not self.pk:
            if self.Group_Customer_Name and self.Type:
                name_letter = self.Group_Customer_Name[0].upper()
                type_letter = self.Type[0].upper()
                prefix = f"{name_letter}-{type_letter}"
                count = Master_Group_Code.objects.filter(Group_Code__startswith=name_letter).count() + 1
                number = str(count).zfill(6)
                self.Group_Code = f"{prefix}{number}"
        if not self.pk:
            if self.Created_By_Emp_No:
                self.Created_Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        super().save(*args,**kwargs)


class Purchase_Return(models.Model):
    Document_No = models.CharField(max_length=250, blank=True, null=True)
    Date = models.DateField(default=date.today)
    Branch = models.CharField(max_length=100, blank=True, null=True)
    Cost_Center = models.CharField(max_length=100, blank=True, null=True)
    Warehouse = models.CharField(max_length=250, blank=True, null=True)
    Narration = models.CharField(max_length=250, blank=True, null=True)
    Payment_Terms = models.CharField(max_length=250, blank=True, null=True) 
    Mode_Of_Transport = models.CharField(max_length=100, blank=True, null=True)
    CDOC_Po_Rel = models.CharField(max_length=250, blank=True, null=True)
    CDOC_Po_Rel_Date = models.DateField(blank=True, null=True)
    Division = models.CharField(max_length=100, blank=True, null=True) 
    Suppiler_Details = models.CharField(max_length=250, blank=True, null=True)
    Attachment = models.FileField(null=True, blank=True)
    IS_IGST = models.CharField(max_length=50, blank=True, null=True)
    Place_Of_Supply = models.CharField(max_length=250, blank=True, null=True)
    Preferred_Transport = models.CharField(max_length=250, blank=True, null=True)
    Delivery_Terms = models.CharField(max_length=250, blank=True, null=True)
    Terms_Conditions = models.TextField(blank=True, null=True)
    LR_Date = models.DateField(blank=True, null=True)
    Invoice_No = models.CharField(max_length=250, blank=True, null=True)
    Invoice_Date = models.DateField(blank=True, null=True)
    Bin = models.TextField(blank=True, null=True) 
    Part_No = models.CharField(max_length=250, blank=True, null=True)
    Describtion = models.TextField(blank=True, null=True)
    Type_Of_Purchase = models.CharField(max_length=100, blank=True, null=True)
    CSI_Code = models.CharField(max_length=250, blank=True, null=True)
    MOQ = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Quantity = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Link = models.CharField(max_length=250, blank=True, null=True) 
    Rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Gross = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Discount = models.CharField(max_length=250, blank=True, null=True)
    Freight = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) 
    CGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    SGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    IGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Taxable_Value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) 
    Remarks = models.TextField(blank=True, null=True)
    Vocher_Type = models.CharField(max_length=100, blank=True, null=True) 
    Units=models.CharField(max_length=100, blank=True, null=True)
    Total_Amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Created_By=models.CharField(max_length=100,blank=True,null=True)
    HSN_Code=models.CharField(max_length=100,blank=True,null=True)
    Discount_Type=models.CharField(max_length=100,blank=True,null=True)
    Return_Quantity=models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Return_Remarks=models.TextField(null=True,blank=True)
    Return_Date=models.DateField(null=True,blank=True)
    Vendor = models.CharField(max_length=100, blank=True, null=True)
    Line_Item_Id=models.CharField(max_length=250,blank=True,null=True)
    Timeline=models.JSONField(blank=True,null=True)
    LR_No = models.CharField(max_length=250,blank=True,null=True)
    Created_AT=models.CharField(max_length=100,blank=True,null=True)
    Grn_Document_No=models.CharField(max_length=100,blank=True,null=True)
    def save(self, *args, **kwargs):
        if not self.Document_No:
            today = now().strftime('%Y%m%d')
            prefix = f"PR-{today}-"
            count_today = Purchase_Return.objects.filter(Document_No__startswith=prefix).count() + 1
            self.Document_No = f"{prefix}{str(count_today).zfill(3)}"  

        self.Total_Amount = (self.Taxable_Value or 0) + (self.CGST or 0) + (self.SGST or 0) + (self.IGST or 0) +(self.Freight or 0)

        super().save(*args, **kwargs)


class Lso_Parent_History(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.CharField(max_length=100,null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date = models.DateField(null=True,blank=True)
    Po_Amount = models.BigIntegerField(null=True,blank=True)
    Po_Number = models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment = models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date = models.DateField(null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Status = models.CharField(max_length=100,default="Pending")
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Dc_Status = models.CharField(max_length=100,default="Pending")
  

class Lso_Parts_History(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)

class Delivery_Challan_Parent_History(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date= models.DateField(null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date= models.DateField(null=True,blank=True)
    Po_Amount= models.BigIntegerField(null=True,blank=True)
    Po_Number= models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment= models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Transport_Mode = models.CharField(max_length=100,null=True,blank=True)
    Transport_Id = models.CharField(max_length=100,null=True,blank=True)
    Transport_Name = models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date=models.DateField(null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Date=models.DateField(null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Date=models.DateField(null=True,blank=True)
    Cerdit_Days = models.CharField(max_length=100,null=True,blank=True)
    Cerdit_Date =  models.DateField(null=True,blank=True)
    Lr_Number = models.CharField(max_length=100,null=True,blank=True)
    Lr_Date = models.DateField(null=True,blank=True)
    Ware_House = models.CharField(max_length=100,null=True,blank=True)
    Sales_Account = models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Status = models.CharField(max_length=100,default="Pending")
    Invoice_Delivery_Challan = models.JSONField(default=list)
    Type = models.CharField(max_length=100,null=True,blank=True)
    Lso_Approved_Id = models.CharField(max_length=100,null=True,blank=True)

class Delivery_Challan_Parts_History(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp =  models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp =  models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Update = models.BooleanField(default=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)


class Invoice_Parent_History(models.Model):
    Employee_Division=models.CharField(max_length=100,null=True,blank=True)
    Employee_Company=models.CharField(max_length=100,null=True,blank=True)
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Billing_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Customer_Address=models.CharField(max_length=100,null=True,blank=True)
    Customer_City=models.CharField(max_length=100,null=True,blank=True)
    Customer_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Customer_State = models.CharField(max_length=100,null=True,blank=True)
    Customer_Gst=models.CharField(max_length=100,null=True,blank=True)
    Customer_Group_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Sub_Code = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Address=models.CharField(max_length=100,null=True,blank=True)
    Consignee_City=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Pin_Code=models.CharField(max_length=100,null=True,blank=True)
    Consignee_State = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Gst=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_GST=models.CharField(max_length=100,null=True,blank=True)
    Branch_Email = models.CharField(max_length=100,null=True,blank=True)
    Branch_Address = models.CharField(max_length=100,null=True,blank=True)
    Branch_State = models.CharField(max_length=100,null=True,blank=True)
    Branch_Code = models.CharField(max_length=100,null=True,blank=True)
    Branch_Region = models.CharField(max_length=100,null=True,blank=True)
    Company_Name = models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Division_Logo = models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Sales_Executive=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True, blank=True)
    Customer_Enq_Ref=models.CharField(max_length=100,null=True,blank=True)
    Customer_Enq_Date=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_No=models.CharField(max_length=100,null=True,blank=True)
    Sales_Enq_Date=models.DateField(max_length=100,null=True,blank=True)
    Validity_Period=models.CharField(max_length=100,null=True,blank=True)
    Validity_Period_Date=models.DateField(null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Payment_Terms = models.CharField(max_length=100,null=True,blank=True)
    Cp_Mobile_No = models.BigIntegerField(null=True, blank=True)
    Dms_Ticket_No = models.CharField(max_length=100,null=True,blank=True)
    Dms_Ticket_Date = models.DateField(null=True,blank=True)
    Is_Igst = models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Supply = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Version = models.CharField(max_length=100,null=True,blank=True)
    Es_En_No = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Template_Name = models.CharField(max_length=100,null=True,blank=True)
    Terms_Condition = models.TextField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Po_Date= models.DateField(null=True,blank=True)
    Po_Amount= models.BigIntegerField(null=True,blank=True)
    Po_Number= models.CharField(max_length=100,null=True,blank=True)
    Po_Attachment= models.FileField(upload_to="Po_Attachment/",null=True,blank=True)
    Transport_Mode = models.CharField(max_length=100,null=True,blank=True)
    Transport_Id = models.CharField(max_length=100,null=True,blank=True)
    Transport_Name = models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Lso_Date=models.DateField(null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Date=models.DateField(null=True,blank=True)
    Cerdit_Days = models.CharField(max_length=100,null=True,blank=True)
    Cerdit_Date = models.DateField(null=True,blank=True)
    Lr_Number = models.CharField(max_length=100,null=True,blank=True)
    Lr_Date = models.DateField(null=True,blank=True)
    Ware_House = models.CharField(max_length=100,null=True,blank=True)
    Sales_Account = models.CharField(max_length=100,null=True,blank=True)
    Customer_Email = models.CharField(max_length=100,null=True,blank=True)
    Customer_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Customer_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Email = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Contact_Person = models.CharField(max_length=100,null=True,blank=True)
    Consignee_Mobile_Number = models.CharField(max_length=100,null=True,blank=True)
    Shipping_Instructions=models.CharField(max_length=100,null=True,blank=True)
    Consignee_Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Dispatch_Through = models.CharField(max_length=100,null=True,blank=True)
    Destination = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Date=models.DateField(null=True,blank=True)
    Invoice_Lso_Status = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_Invoice = models.JSONField(default=list)
    Cr_Note_Status = models.CharField(max_length=100,default="Pending")
    Payment_Status = models.CharField(max_length=20, default='Pending')
    Lso_Approved_Id = models.CharField(max_length=100,null=True,blank=True)

class Invoice_Parts_History(models.Model):
    Document_No=models.CharField(max_length=100,null=True,blank=True)
    Document_Date=models.DateField(null=True,blank=True)
    item = models.CharField(max_length=100,null=True,blank=True)
    item_no = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.CharField(max_length=100,null=True,blank=True)
    Units = models.CharField(max_length=100,null=True,blank=True)
    Quantity = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Rate_Difference = models.FloatField(default=0)
    Rate = models.FloatField(default=0)
    Gross = models.FloatField(default=0)
    Discount = models.FloatField(default=0)
    Discount_Amount = models.FloatField(default=0)
    Taxable_Value = models.FloatField(default=0)
    Tax_Percentage = models.FloatField(default=0)
    Tax_Amount = models.FloatField(default=0)
    Stock_Availability = models.FloatField(default=0)
    CGST = models.FloatField(default=0)
    CGST_Amount = models.FloatField(default=0)
    SGST = models.FloatField(default=0)
    SGST_Amount = models.FloatField(default=0)
    IGST = models.FloatField(default=0)
    IGST_Amount = models.FloatField(default=0)
    Total_Amount = models.FloatField(default=0)
    Cess = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null=True,blank=True)
    Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Lso_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Version = models.CharField(max_length=100,null=True,blank=True)
    Lso_Version = models.CharField(max_length=100,null=True,blank=True)
    Dc_Version = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Version = models.CharField(max_length=100,null=True,blank=True)
    Temp_quote_Number = models.CharField(max_length=100,null=True,blank=True)
    Ltrs = models.FloatField(default=0)
    Part_Date=models.DateField(null=True,blank=True)
    Created_By_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    modified_by_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    modified_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Lso_Number = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Update = models.BooleanField(default=True)
    Part_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Delivery_Challan_No=models.CharField(max_length=100,null=True,blank=True)
    Dc_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Invoice_Lso_Status = models.CharField(max_length=100,null=True,blank=True)


class Direct_Voucher(models.Model):
    Document_No = models.CharField(max_length=250, blank=True, null=True)
    Voucher_Date = models.DateField(blank=True, null=True)
    Vendor = models.CharField(max_length=100, blank=True, null=True)
    Branch = models.CharField(max_length=100, blank=True, null=True)
    Cost_Center = models.CharField(max_length=100, blank=True, null=True)
    Warehouse = models.CharField(max_length=250, blank=True, null=True)
    Narration = models.CharField(max_length=250, blank=True, null=True)
    Payment_Terms = models.CharField(max_length=250, blank=True, null=True) #(30 days,credit ,cash)
    Mode_Of_Transport = models.CharField(max_length=100, blank=True, null=True)
    CDOC_Po_Rel = models.CharField(max_length=250, blank=True, null=True)
    CDOC_Po_Rel_Date = models.DateField(blank=True, null=True)
    Division = models.CharField(max_length=100, blank=True, null=True)  #(Our Division)
    Suppiler_Details = models.CharField(max_length=250, blank=True, null=True)
    Attachment = models.FileField(null=True, blank=True)
    IS_IGST = models.CharField(max_length=50, blank=True, null=True) #(CGST,SGST)
    Place_Of_Supply = models.CharField(max_length=250, blank=True, null=True)
    Preferred_Transport = models.CharField(max_length=250, blank=True, null=True)
    Delivery_Terms = models.CharField(max_length=250, blank=True, null=True)
    Terms_Conditions = models.TextField(blank=True, null=True)
    LR_Date = models.DateField(blank=True, null=True)
    Invoice_No = models.CharField(max_length=250, blank=True, null=True)
    Invoice_Date = models.DateField(blank=True, null=True)
    Bin = models.TextField(blank=True, null=True) #(Part Location)
    Part_No = models.CharField(max_length=250, blank=True, null=True)
    Describtion = models.TextField(blank=True, null=True)
    Type_Of_Purchase = models.CharField(max_length=100, blank=True, null=True) #(Drop_Down)
    CSI_Code = models.CharField(max_length=250, blank=True, null=True)
    MOQ = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Quantity = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Link = models.CharField(max_length=250, blank=True, null=True) #(Purchase_Orde)
    Rate = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Gross = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Discount = models.CharField(max_length=250, blank=True, null=True)
    Freight = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) #Amount
    CGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    SGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    IGST = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Taxable_Value = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True) #(rate*qty-discount)
    Remarks = models.TextField(blank=True, null=True)
    Vocher_Type = models.CharField(max_length=100, blank=True, null=True) #(Direct_GRN or Other_GRN)
    Units=models.CharField(max_length=100, blank=True, null=True)
    Total_Amount = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    Created_By=models.CharField(max_length=100,blank=True,null=True)
    HSN_Code=models.CharField(max_length=100,blank=True,null=True)
    Discount_Type=models.CharField(max_length=100,blank=True,null=True)
    Line_Item_Id=models.CharField(max_length=250,blank=True,null=True)
    Timeline=models.JSONField(blank=True,null=True)
    LR_No = models.CharField(max_length=250,blank=True,null=True)
    Created_AT=models.CharField(max_length=100,blank=True,null=True)
    Grn_Document_No=models.CharField(max_length=100,blank=True,null=True)
    def save(self, *args, **kwargs):
        if not self.Document_No:
            today = now().strftime('%Y%m%d')
            prefix = f"DV-{today}-"

            count_today = Direct_Voucher.objects.filter(Document_No__startswith=prefix).count() + 1
            self.Document_No = f"{prefix}{str(count_today).zfill(3)}" 

        self.Total_Amount = (self.Taxable_Value or 0) + (self.CGST or 0) + (self.SGST or 0) + (self.IGST or 0)+(self.Freight or 0)
        super().save(*args, **kwargs)


class Payment_Parent_Bank(models.Model):
    Payments_Date=models.DateField(null=True,blank=True)
    Payments_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Cash=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Narration=models.TextField(null=True,blank=True)
    Utr_Ref=models.CharField(max_length=100,null=True,blank=True)
    Check_No=models.CharField(max_length=100,null=True,blank=True)
    Check_Date=models.DateField(null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Attachment=models.FileField(upload_to='Payments_Attachments/',null=True,blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Type=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Payments_Parts = models.JSONField(null=True,blank=True)
    Payments_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        self.Payments_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')    
        super().save(*args,**kwargs)


class Payment_Parts_Bank(models.Model):
    Payments_Date=models.DateField(null=True,blank=True)
    Payments_No=models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Utr_Ref=models.CharField(max_length=100,null=True,blank=True)
    Vendor=models.CharField(max_length=100,null=True,blank=True)
    Amount=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Reference=models.JSONField(max_length=100,null=True,blank=True)
    New_Reference=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    On_Account=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Part_Serial_No=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    Payments_Count = models.CharField(max_length=100,null=True,blank=True)
    Payments_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)


    def save(self,*args,**kwargs):
            if self.Payments_No:
                payments = Payment_Parts_Bank.objects.filter(Payments_No=self.Payments_No).exclude(pk=self.pk).count()+1
                self.Payments_Count = f'{self.Payments_No} - {payments}'
            if not self.pk:
                self.Payments_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                super().save(*args,**kwargs)
        


class Updated_Payment_Parts_Bank(models.Model):
    Payments_Date=models.DateField(default=date.today)
    Payments_No=models.CharField(max_length=100,null=True,blank=True)
    Cost_Center=models.CharField(max_length=100,null=True,blank=True)
    Utr_Ref=models.CharField(max_length=100,null=True,blank=True)
    Vendor=models.CharField(max_length=100,null=True,blank=True)
    Amount=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Reference=models.JSONField(max_length=100,null=True,blank=True)
    New_Reference=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    On_Account=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Updated_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Focus_Document_No = models.CharField(max_length=100,null=True,blank=True)
    
    def save(self,*args,**kwargs):
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        super(Updated_Payment_Parts_Bank,self).save(*args,**kwargs)

@receiver(post_save,sender=Payment_Parts_Bank)
def Capture_Updated_Payment_Parts_Bank(sender, instance, created, **kwargs):
    if created:
        Updated_Payment_Parts_Bank.objects.create(
            Payments_Date=instance.Payments_Date,
            Payments_No=instance.Payments_No,
            Cost_Center=instance.Cost_Center,
            Utr_Ref=instance.Utr_Ref,
            Vendor=instance.Vendor,
            Amount=instance.Amount,
            Reference=instance.Reference,
            New_Reference=instance.New_Reference,
            On_Account=instance.On_Account,
            Remarks=instance.Remarks,
            Created_Emp_No=instance.Created_Emp_No,
            Updated_Emp_No=instance.Updated_Emp_No,
            Focus_Document_No=instance.Focus_Document_No
        )







class LoanLead(models.Model):
    Lead_Date = models.DateField(default=date.today)
    Lead_Id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    Lead_Name = models.CharField(max_length=100, null=True, blank=True)
    Lead_Address = models.CharField(max_length=250, null=True, blank=True) 
    Lead_contact = models.CharField(max_length=15)
    loan_type = models.CharField(max_length=100)
    loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
    broker_name = models.CharField(max_length=200)
    broker_contact = models.CharField(max_length=15)
    bank_name = models.CharField(max_length=200, null=True, blank=True)
    bank_contact = models.CharField(max_length=15)
    bank_meeting_date = models.DateField(null=True, blank=True)
    customer_meeting_date = models.DateField(null=True, blank=True) 
    source_of_lead = models.CharField(max_length=200, null=True, blank=True)  
    reference_name = models.CharField(max_length=200, null=True, blank=True)
    remarks = models.TextField(null=True, blank=True) 
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    def save(self, *args, **kwargs):
        if not self.Lead_Id:
            last_lead = LoanLead.objects.exclude(Lead_Id__isnull=True).order_by('id').last()
            if last_lead and last_lead.Lead_Id:
                try:
                    last_id = int(last_lead.Lead_Id.replace('LL', ''))
                    new_id = f"LL{last_id + 1:04d}"
                except ValueError:
                    new_id = "LL0001"
            else:
                new_id = "LL0001"
            self.Lead_Id = new_id
        super(LoanLead, self).save(*args, **kwargs)

    def __str__(self):
        return f"{self.Lead_Id} - {self.Lead_Name}"

class Lead(models.Model):
    Lead_Id = models.CharField(max_length=100, unique=True, null=True, blank=True)
    Lead_Name = models.CharField(max_length=100, null=True, blank=True)
    Lead_Address = models.CharField(max_length=250, null=True, blank=True) 
    Lead_contact = models.CharField(max_length=15)
    loan_type = models.CharField(max_length=100)
    Expecting_Amount= models.DecimalField(max_digits=12, decimal_places=2)
    cibil = models.DecimalField(max_digits=12, decimal_places=2)
    Any_previous_loan= models.CharField(max_length=100, null=True, blank=True)
    Status_previous_loan = models.CharField(max_length=100, null=True, blank=True)
    Remarks = models.TextField(null=True, blank=True) 
    Source_of_Lead = models.CharField(max_length = 100, null = True,blank = True)
    Refernce = models.CharField(max_length = 100, null = True,blank = True)
    visit_date = models.DateField(null=True, blank=True)
    Approved_amount= models.DecimalField(max_digits=12, decimal_places=2, null = True,blank = True)
    Broker_incentive = models.DecimalField(max_digits=12, decimal_places=2, null = True,blank = True)
    Date = models.DateTimeField(null = True,blank = True)
    Status = models.CharField(max_length=100,default="new")

    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if not self.Lead_Id:
            last_lead = (Lead.objects.order_by('-Lead_Id').first())
            if last_lead:
                try:
                    last_num = int(last_lead.Lead_Id.replace("lead", ""))
                    new_id = f"lead{last_num + 1:03d}" 
                except:
                    new_id = "lead001"
            else:
                new_id = "lead001"

            self.Lead_Id = new_id

        super().save(*args, **kwargs)
    

    # def save(self, *args, **kwargs):
    #     if not self.Lead_Id:
    #         last_lead = LoanLead.objects.exclude(Lead_Id__isnull=True).order_by('id').last()
    #         if last_lead and last_lead.Lead_Id:
    #             try:
    #                 last_id = int(last_lead.Lead_Id.replace('LL', ''))
    #                 new_id = f"LL{last_id + 1:04d}"
    #             except ValueError:
    #                 new_id = "LL0001"
    #         else:
    #             new_id = "LL0001"
    #         self.Lead_Id = new_id
    #     super().save(*args, **kwargs)


class Lead_Banks(models.Model):
    Bank_Name =models.CharField(max_length = 100, null = True,blank = True)
    Contact=models.CharField(max_length = 100, null = True,blank = True)
    Remarks=models.CharField(max_length = 100, null = True,blank = True)
    Lead_Id = models.CharField(max_length=100, null=True, blank=True)
    Lead_Eligibilty=models.CharField(max_length = 100, null = True,blank = True)
    unquid_Id=models.CharField(max_length = 100, null = True,blank = True)
    given_date=models.DateField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    def save(self, *args, **kwargs):
        if not self.unquid_Id:
            last_bank = Lead_Banks.objects.order_by('id').last()
            if last_bank and last_bank.unquid_Id:
                try:
                    last_num = int(last_bank.unquid_Id.replace('UB', ''))
                    new_id = f"UB{last_num + 1:04d}"
                except ValueError:
                    new_id = "UB0001"
            else:
                new_id = "UB0001"
            self.unquid_Id = new_id
        super(Lead_Banks, self).save(*args, **kwargs)

    def __str__(self):
        return self.Bank_Name or self.unquid_Id

class history(models.Model):
    Lead_Date = models.DateField(default=date.today)
    Ref_Id=models.CharField(max_length = 100, null = True,blank = True)
    visit_date = models.DateField(null=True, blank=True)
    Remarks=models.CharField(max_length = 100, null = True,blank = True)
    
from django.db import models

class Master_Bank(models.Model):
    Bank_Name =models.CharField(max_length = 100, null = True,blank = True)
    unquid_Id=models.CharField(max_length = 100, null = True,blank = True)
    created_at = models.DateTimeField(auto_now_add=True)



# class LoanLeadUpdate(models.Model):
#     Lead_Id = models.CharField(max_length=100)
#     bank_update = models.CharField(max_length=255, null=True, blank=True)
#     customer_update = models.CharField(max_length=255, null=True, blank=True)
#     next_meeting_customer_date = models.DateField(null=True, blank=True)
#     next_meeting_bank_date = models.DateField(null=True, blank=True)
#     document_name = models.CharField(max_length=200)         
#     document_status = models.CharField(max_length=50, default="Pending")  
#     received_date = models.DateField(null=True, blank=True)
#     #follow_up_status = models.CharField(max_length=50, null=True, blank=True)
#     remarks = models.TextField(null=True, blank=True)
   
#     updated_by = models.CharField(max_length=100, null=True, blank=True)
#     updated_at = models.DateTimeField(auto_now_add=True)

#     def __str__(self):
#         return f"Update for {self.Lead_Id}"

class LoanLeadUpdate(models.Model):
    Lead_Id = models.CharField(max_length=100)
    update_type = models.CharField(max_length=20)  
    remarks = models.TextField(null=True, blank=True)
    update_date = models.DateField(default=date.today)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Update ({self.update_type}) - {self.Lead_Id}"



