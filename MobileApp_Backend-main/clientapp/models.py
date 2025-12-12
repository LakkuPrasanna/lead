from django.db import models
from datetime import timedelta
from datetime import datetime,date
from django.utils import timezone
from django.db.models.signals import post_delete,post_save,pre_save
from django.dispatch import receiver
import calendar
from django.db.models import Sum,Avg,Q
from collections import defaultdict
from django.core.exceptions import ValidationError,ObjectDoesNotExist
from django.db import models
from datetime import date
import threading
from django.db.utils import IntegrityError
import pytz
from crmapp.models import Lead_Opportunity,Assign_Opportunity
from django.utils.timezone import now

# class Office_Details(models.Model):
#     Emp_ID=models.CharField(max_length=100,primary_key=True)
#     Department=models.CharField(max_length=100)
#     Designation=models.CharField(max_length=100)
#     Company=models.CharField(max_length=100)
#     Division=models.CharField(max_length=100)
#     Type=models.CharField(max_length=100)
#     Rolls=models.CharField(max_length=100)
#     Branch=models.CharField(max_length=100)
#     Office_Address=models.CharField(max_length=100) 
#     Work_Email=models.EmailField()
#     Work_Phone_Number=models.BigIntegerField()
#     Work_Mobile_Number=models.BigIntegerField()
#     Working_Status=models.CharField(max_length=100)
#     Client_Company=models.CharField(max_length=100,blank=True,null=True)
#     Client_Working_Address=models.CharField(max_length=100,blank=True,null=True)
#     Position=models.CharField(max_length=100,blank=True,null=True)
#     DOJ=models.DateField()
#     DOR = models.DateField(null=True, blank=True)
#     Manager=models.CharField(max_length=100)
#     Team_Lead=models.CharField(max_length=100)
#     PF_No=models.CharField(max_length=100,blank=True,null=True)
#     UAN=models.CharField(max_length=100,blank=True,null=True)
#     ESI_No=models.CharField(max_length=100,blank=True,null=True)

#     def save(self, *args, **kwargs):
#         if self.Working_Status.lower() == 'off-site':
#             self.Client_Company = ' '
#             self.Client_Working_Address = ' '
#             self.Position = ' '
#         if self.Rolls == 'off-rolls':
#             self.PF_No = ' '
#             self.UAN = ' '
#             self.ESI_No=' '
#         super().save(*args,**kwargs)
# class DeletedOffice_Details(models.Model):
#     Emp_ID=models.CharField(max_length=100,primary_key=True)
#     Department=models.CharField(max_length=100)
#     Designation=models.CharField(max_length=100)
#     Company=models.CharField(max_length=100)
#     Division=models.CharField(max_length=100)
#     Type=models.CharField(max_length=100)
#     Rolls=models.CharField(max_length=100)
#     Branch=models.CharField(max_length=100)
#     Office_Address=models.CharField(max_length=100)
#     Work_Email=models.EmailField()
#     Work_Phone_Number=models.BigIntegerField()
#     Work_Mobile_Number=models.BigIntegerField()
#     Working_Status=models.CharField(max_length=100)
#     Client_Company=models.CharField(max_length=100,blank=True,null=True)
#     Client_Working_Address=models.CharField(max_length=100,blank=True,null=True)
#     Position=models.CharField(max_length=100,blank=True,null=True)
#     DOJ=models.DateField()
#     DOR = models.DateField(null=True, blank=True)
#     Manager=models.CharField(max_length=100)
#     Team_Lead=models.CharField(max_length=100)
#     PF_No=models.CharField(max_length=100,blank=True,null=True)
#     UAN=models.CharField(max_length=100,blank=True,null=True)
#     ESI_No=models.CharField(max_length=100,blank=True,null=True)

# @receiver(post_delete,sender=Office_Details)
# def Capture_Deleted_Office_Details(sender,instance,**kwargs):
#     DeletedOffice_Details.objects.create(
#         Emp_ID=instance.Emp_ID,
#         Department=instance.Department,
#         Designation=instance.Designation,
#         Company=instance.Company,
#         Division=instance.Division,
#         Type=instance.Type,
#         Rolls=instance.Rolls,
#         Branch=instance.Branch,
#         Office_Address=instance.Office_Address,
#         Work_Email=instance.Work_Email,
#         Work_Phone_Number=instance.Work_Phone_Number,
#         Work_Mobile_Number=instance.Work_Mobile_Number,
#         Working_Status=instance.Working_Status,
#         Client_Company=instance.Client_Company,
#         Client_Working_Address=instance.Client_Working_Address,
#         Position=instance.Position,
#         DOJ=instance.DOJ,
#         DOR=instance.DOR,
#         Manager=instance.Manager,
#         Team_Lead=instance.Team_Lead,
#         PF_No=instance.PF_No,
#         UAN=instance.UAN,
#         ESI_No=instance.ESI_No
#     )


# class Bank_Details(models.Model):
#     Emp_ID=models.CharField(max_length=100,primary_key=True)
#     Bank_Name=models.CharField(max_length=100)
#     Bank_Account_No=models.CharField(max_length=100)
#     Bank_Branch=models.CharField(max_length=100)
#     IFSC_Code=models.CharField(max_length=100)
# class DeletedBank_Details(models.Model):
#     Emp_ID=models.CharField(max_length=100,primary_key=True)
#     Bank_Name=models.CharField(max_length=100)
#     Bank_Account_No=models.CharField(max_length=100)
#     Bank_Branch=models.CharField(max_length=100)
#     IFSC_Code=models.CharField(max_length=100)
# @receiver(post_delete,sender=Bank_Details)
# def Capture_Deleted_Bank_Details(sender,instance,**kwargs):
#     DeletedBank_Details.objects.create(
#         Emp_ID=instance.Emp_ID,
#         Bank_Name=instance.Bank_Name,
#         Bank_Account_No=instance.Bank_Account_No,
#         Bank_Branch=instance.Bank_Branch,
#         IFSC_Code=instance.IFSC_Code
#     )
# class Emergency_Details(models.Model):
#     Emp_ID=models.CharField(max_length=100)
#     Contact_Name1=models.CharField(max_length=100)
#     Phone_Number1=models.BigIntegerField()
#     Relationship1=models.CharField(max_length=100)
#     Cantact_Name2=models.CharField(max_length=100,null=True,blank=True)
#     Phone_Number2=models.BigIntegerField(null=True,blank=True)
#     Relationship2=models.CharField(max_length=100,null=True,blank=True)
# class DeletedEmergency_Details(models.Model):
#     Emp_ID=models.CharField(max_length=100)
#     Contact_Name1=models.CharField(max_length=100)
#     Phone_Number1=models.BigIntegerField()
#     Relationship1=models.CharField(max_length=100)
#     Cantact_Name2=models.CharField(max_length=100,null=True,blank=True)
#     Phone_Number2=models.BigIntegerField(null=True,blank=True)
#     Relationship2=models.CharField(max_length=100,null=True,blank=True)
# @receiver(post_delete,sender=Emergency_Details)
# def Capture_Deleted_Emergency_Details(sender,instance,**kwargs):
#     DeletedEmergency_Details.objects.create(
#         Emp_ID=instance.Emp_ID,
#         Contact_Name1=instance.Contact_Name1,
#         Phone_Number1=instance.Phone_Number1,
#         Relationship1=instance.Relationship1,
#         Cantact_Name2=instance.Cantact_Name2,
#         Phone_Number2=instance.Phone_Number2,
#         Relationship2=instance.Relationship2
#     )
# class Leave_Balance(models.Model):
#     Emp_ID=models.CharField(max_length=100)
#     Days = models.BigIntegerField(default = 0)
#     Salary = models.FloatField(default = 0)
#     DOJ = models.DateField(null = True,blank = True)
#     Year=models.BigIntegerField()
#     January=models.FloatField(default=0)
#     February=models.FloatField(default=0)
#     March=models.FloatField(default=0)
#     April=models.FloatField(default=0)
#     May=models.FloatField(default=0)
#     June=models.FloatField(default=0)
#     july=models.FloatField(default=0)
#     August=models.FloatField(default=0)
#     September=models.FloatField(default=0)
#     October=models.FloatField(default=0)
#     November=models.FloatField(default=0)
#     December=models.FloatField(default=0)
#     Total_Leaves=models.FloatField(default=0)
#     Casual_Leaves=models.FloatField(default=0)
#     Sick_Leaves=models.FloatField(default=0)
#     Earned_Leaves=models.FloatField(default=0)
#     Previous_leaves=models.FloatField(default=0)
#     Total_Earned_Leaves = models.FloatField(default = 0)

# # class pay_sheet(models.Model):
# #     Emp_ID=models.CharField(max_length=100)
# #     Month=models.CharField(max_length=100)
# #     Year=models.BigIntegerField()
# #     Employee_Name=models.CharField(max_length=100)
# #     Department=models.CharField(max_length=100)
# #     Designation=models.CharField(max_length=100)
# #     Location=models.CharField(max_length=100)
# #     DOJ=models.DateField(null=True,blank=True)
# #     PF_No=models.CharField(null=True,blank=True)
# #     UAN=models.CharField(null=True,blank=True)
# #     ESI_No=models.CharField(null=True,blan=True)
# #     Net_Days=models.BigIntegerField(default=0)
# #     Previous_Gross=models.BigIntegerField()
# #     Increment=models.BigIntegerField(default=0)
# #     Earning_Gross_Actual=models.BigIntegerField(default=0)
# #     Basic_Actual=models.BigIntegerField(default=0)
# #     HRA_Actual=models.BigIntegerField(default=0)
# #     Special_Allowance_Actual=models.BigIntegerField(default=0)
# #     Food_Allowance_Actual=models.BigIntegerField(default=0)
# #     Arrears_Actual=models.BigIntegerField(default=0)
# #     Gross_Actual=models.BigIntegerField(default=0)
# #     Other_Reimbursments_Actual=models.BigIntegerField(default=0)
# #     PF_Actual=models.BigIntegerField(default=0)
# #     ESI_Actual=models.BigIntegerField(default=0)
# #     PT_Actual=models.BigIntegerField(default=0)
# #     TDS_Acutal=models.BigIntegerField(default=0)
# #     Salary_Advance_Loan_Actual=models.BigIntegerField(default=0)
# #     House_Rent_Actual=models.BigIntegerField(default=0)
# #     Other_Deductions_Actual=models.BigIntegerField(default=0)
# #     CHK_TOT=models.BigIntegerField(default=0)
# #     Total_Days=models.BigIntegerField(default=0)
# #     Absent_LOP=models.BigIntegerField(default=0)
# #     Basic_Current=models.BigIntegerField(default=0)
# #     HRA_Current=models.BigIntegerField(default=0)
# #     Special_Allowance_Current=models.BigIntegerField(default=0)
# #     Food_Allowane_Current=models.BigIntegerField(default=0)
# #     Arrears_Current=models.BigIntegerField(default=0)
# #     Gross_Current=models.BigIntegerField(default=0)
# #     Other_Reimbursments_Current=models.BigIntegerField(default=0)
# #     Earning_Gross_Current=models.BigIntegerField(default=0)
# #     PF_Current=models.BigIntegerField(default=0)
# #     ESI_Current=models.BigIntegerField(default=0)
# #     PT_Current=models.BigIntegerField(default=0)
# #     TDS_Current=models.BigIntegerField(default=0)
# #     Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
# #     House_Rent_Current=models.BigIntegerField(default=0)
# #     Other_Deductions_Current=models.BigIntegerField(default=0)
# #     Total_Earnings=models.BigIntegerField(default=0)
# #     Total_Deductions=models.BigIntegerField(default=0)
# #     Other_Details=models.BigIntegerField(default=0)
# #     Bonus=models.BigIntegerField(default=0)
# #     Net_Payable=models.BigIntegerField(default=0)

# #     def save(self, *args, **kwargs):
# #         emp_info = about_me_emp.objects.filter(Emp_ID = self.Emp_ID).first()
# #         if emp_info:
# #             self.Name = emp_info.First_Name + " " + emp_info.Last_Name
# #         office_info = Office_Details.objects.filter(Emp_ID=self.Emp_ID).first()
# #         if office_info:
# #             self.Department = office_info.Department
# #             self.Location=office_info.Branch
# #             self.DOJ=office_info.DOJ
# #             self.UAN=office_info.UAN
# #             self.PF_No=office_info.PF_No
# #             self.ESI_No=office_info.ESI_No
# #             self.Designation=office_info.Designation
# #         self.Earning_Gross_Actual=self.Increment+self.Previous_Gross
    
# # class pay_slip(models.Model):
# #     Emp_ID=models.CharField(max_length=100)
# #     Department=models.CharField(max_length=100,null=True,blank=True)
# #     Office_Address=models.CharField(max_length=100,null=True,blank=True)
# #     DOJ=models.CharField(max_length=100,null=True,blank=True)
# #     UAN=models.CharField(max_length=100,null=True,blank=True)
# #     PF_No=models.CharField(max_length=100,null=True,blank=True)
# #     ESI_No=models.CharField(max_length=100,null=True,blank=True)
# #     Net_Days=models.BigIntegerField(null=True,blank=True)
# #     Earning_Gross_Actual=models.BigIntegerField()
# #     Earning_Gross_Current=models.BigIntegerField(default=0)
# #     Basic_Actual=models.BigIntegerField(default=0)
# #     Basic_Current=models.BigIntegerField(default=0)
# #     HRA_Actual=models.BigIntegerField(default=0)
# #     HRA_Current=models.BigIntegerField(default=0)
# #     Special_Allowance_Actual=models.BigIntegerField(default=0)
# #     Special_Allowance_Current=models.BigIntegerField(default=0)
# #     Food_Allowane_Actual=models.BigIntegerField(default=0)
# #     Food_Allowane_Current=models.BigIntegerField(default=0)
# #     Arrears_Actual=models.BigIntegerField(default=0)
# #     Arrears_Current=models.BigIntegerField(default=0)
# #     Gross_Actual=models.BigIntegerField(default=0)
# #     Gross_Current=models.BigIntegerField(default=0)
# #     Other_Reimbursments_Actual=models.BigIntegerField(default=0)
# #     Other_Reimbursments_Current=models.BigIntegerField(default=0)
# #     Bank_Name=models.CharField(max_length=100,null=True,blank=True)
# #     Bank_Acc_No=models.CharField(max_length=100,null=True,blank=True)
# #     Branch=models.CharField(max_length=100,null=True,blank=True)
# #     PF_Actual=models.BigIntegerField(default=0)
# #     PF_Current=models.BigIntegerField(default=0)
# #     ESI_Actual=models.BigIntegerField(default=0)
# #     ESI_Current=models.BigIntegerField(default=0)
# #     PT_Actual=models.BigIntegerField(default=0)
# #     PT_Current=models.BigIntegerField(default=0)
# #     TDS_Acutal=models.BigIntegerField(default=0)
# #     TDS_Current=models.BigIntegerField(default=0)
# #     Salary_Advance_Loan_Actual=models.BigIntegerField(default=0)
# #     Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
# #     House_Rent_Actual=models.BigIntegerField(default=0)
# #     House_Rent_Current=models.BigIntegerField(default=0)
# #     Other_Deductions_Actual=models.BigIntegerField(default=0)
# #     Other_Deductions_Current=models.BigIntegerField(default=0)
#     # Total_Earnings=models.BigIntegerField(default=0)
#     # Total_Deductions=models.BigIntegerField(default=0)
#     # Other_Details=models.BigIntegerField(default=0)
#     # Net_Payable=models.BigIntegerField(default=0)
# #     Employee_Name=models.CharField(max_length=100,default=' ')
# #     Designation=models.CharField(max_length=100,default=' ')
# #     Date=models.DateField()
# #     month=models.CharField(max_length=100,null=True,blank=True)
# #     year=models.BigIntegerField(null=True,blank=True)
# #     unapproved_leaves=models.BigIntegerField(default=0)
    


# #     def get_days_in_month(self):
# #         try:
# #             year = self.Date.year
# #             month = self.Date.month
# #             days_in_month = calendar.monthrange(year, month)[1]
# #             return days_in_month
# #         except AttributeError:
# #             return 0  # Return 0 if Date field is empty or improperly formatted
# #     def get_current_gross(self):
# #         sal_per_day=self.Earning_Gross_Actual/self.get_days_in_month()
# #         current_gross=sal_per_day*self.Net_Days
# #         return current_gross

# #     def save(self, *args, **kwargs):
# #         self.Net_Days=self.get_days_in_month()-self.unapproved_leaves
# #         self.Earning_Gross_Current=self.get_current_gross()
# #         self.month = self.Date.strftime('%B')
# #         self.year = self.Date.year 
# #         emp_info = about_me_emp.objects.filter(Emp_ID = self.Emp_ID).first()
# #         if emp_info:
# #             self.Name = emp_info.First_Name + " " + emp_info.Last_Name
# #         office_info = Office_Details.objects.filter(Emp_ID=self.Emp_ID).first()
# #         if office_info:
# #             self.Department = office_info.Department
# #             self.Office_Address=office_info.Office_Address
# #             self.DOJ=office_info.DOJ
# #             self.UAN=office_info.UAN
# #             self.PF_No=office_info.PF_No
# #             self.ESI_No=office_info.ESI_No
# #             self.Designation=office_info.Designation
# #         bank_info = Bank_Details.objects.filter(Emp_ID=self.Emp_ID).first()
# #         if bank_info:
# #             self.Bank_Name=bank_info.Bank_Name
# #             self.Bank_Acc_No=bank_info.Bank_Account_No
# #             self.Branch=bank_info.Bank_Branch
# #         if self.Earning_Gross_Actual < 10000:
# #             self.Basic_Actual=self.Earning_Gross_Actual * 0.6
# #         else:
# #             self.Basic_Actual=self.Earning_Gross_Actual * 0.5
# #         if self.Earning_Gross_Current <10000:
# #             self.Basic_Current=self.Earning_Gross_Current * 0.6
# #         else:
# #             self.Basic_Current=self.Earning_Gross_Current * 0.5
# #         self.HRA_Actual = self.Basic_Actual * 0.4
# #         self.HRA_Current = self.Basic_Current * 0.4
# #         self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
# #         self.Special_Allowance_Current = self.Earning_Gross_Current - self.Basic_Current - self.HRA_Current
# #         self.Gross_Actual=self.Basic_Actual + self.HRA_Actual + self.Special_Allowance_Actual+self.Food_Allowane_Actual+self.Arrears_Actual
# #         self.Gross_Current=self.Basic_Current + self.HRA_Current + self.Special_Allowance_Current+self.Food_Allowane_Current+self.Arrears_Current
# #         if self.Basic_Actual < 15000:
# #             self.PF_Actual = self.Basic_Actual * 0.12
# #         elif self.Basic_Actual >= 15000:
# #             self.PF_Actual = 15000 * 0.12
# #         if self.Basic_Current < 15000:
# #             self.PF_Current =  self.Basic_Current * 0.12
# #         elif self.Basic_Current >= 15000:
# #             self.PF_Current = 15000 * 0.12
# #         if self.Gross_Actual <= 21000:
# #             self.ESI_Actual = self.Gross_Actual * 0.0075
# #         if self.Gross_Current <= 21000:
# #             self.ESI_Current = self.Gross_Current * 0.0075
# #         if self.Gross_Actual <= 15000:
# #             self.PT_Actual = 0
# #         elif self.Gross_Actual <= 20000:
# #             self.PT_Actual = 150
# #         if self.Gross_Actual > 20000:
# #             self.PT_Actual = 200
# #         if self.Gross_Actual <= 15000:
# #             self.PT_Current = 0
# #         elif self.Gross_Actual <= 20000:
# #             self.PT_Current = 150
# #         if self.Gross_Actual > 20000:
# #             self.PT_Current = 200
# #         self.TDS_Acutal=self.PF_Actual + self.ESI_Actual + self.PT_Actual + self.Salary_Advance_Loan_Actual + self.House_Rent_Actual + self.Other_Deductions_Actual
# #         self.TDS_Current=self.PF_Current +self.ESI_Current + self.PT_Current + self.Salary_Advance_Loan_Current + self.House_Rent_Current + self.Other_Deductions_Current
# #         self.Total_Earnings=self.Gross_Current
# #         self.Total_Deductions=self.TDS_Current
# #         self.Net_Payable=self.Total_Earnings - self.Total_Deductions + self.Other_Details
# #         super(pay_slip, self).save(*args, **kwargs)

# # class deleted_payslip(models.Model):
# #     Emp_ID=models.CharField(max_length=100)
# #     Department=models.CharField(max_length=100,null=True,blank=True)
# #     Office_Address=models.CharField(max_length=100,null=True,blank=True)
# #     DOJ=models.CharField(max_length=100,null=True,blank=True)
# #     UAN=models.CharField(max_length=100,null=True,blank=True)
# #     PF_No=models.CharField(max_length=100,null=True,blank=True)
# #     ESI_No=models.CharField(max_length=100,null=True,blank=True)
# #     Net_Days=models.BigIntegerField()
# #     Earning_Gross_Actual=models.BigIntegerField()
# #     Earning_Gross_Current=models.BigIntegerField()
# #     Basic_Actual=models.BigIntegerField(default=0)
# #     Basic_Current=models.BigIntegerField(default=0)
# #     HRA_Actual=models.BigIntegerField(default=0)
# #     HRA_Current=models.BigIntegerField(default=0)
# #     Special_Allowance_Actual=models.BigIntegerField(default=0)
# #     Special_Allowance_Current=models.BigIntegerField(default=0)
# #     Food_Allowane_Actual=models.BigIntegerField(default=0)
# #     Food_Allowane_Current=models.BigIntegerField(default=0)
# #     Arrears_Actual=models.BigIntegerField(default=0)
# #     Arrears_Current=models.BigIntegerField(default=0)
# #     Gross_Actual=models.BigIntegerField(default=0)
# #     Gross_Current=models.BigIntegerField(default=0)
# #     Other_Reimbursments_Actual=models.BigIntegerField(default=0)
# #     Other_Reimbursments_Current=models.BigIntegerField(default=0)
# #     Bank_Name=models.CharField(max_length=100,null=True,blank=True)
# #     Bank_Acc_No=models.CharField(max_length=100,null=True,blank=True)
# #     Branch=models.CharField(max_length=100,null=True,blank=True)
# #     PF_Actual=models.BigIntegerField(default=0)
# #     PF_Current=models.BigIntegerField(default=0)
# #     ESI_Actual=models.BigIntegerField(default=0)
# #     ESI_Current=models.BigIntegerField(default=0)
# #     PT_Actual=models.BigIntegerField(default=0)
# #     PT_Current=models.BigIntegerField(default=0)
# #     TDS_Acutal=models.BigIntegerField(default=0)
# #     TDS_Current=models.BigIntegerField(default=0)
# #     Salary_Advance_Loan_Actual=models.BigIntegerField(default=0)
# #     Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
# #     House_Rent_Actual=models.BigIntegerField(default=0)
# #     House_Rent_Current=models.BigIntegerField(default=0)
# #     Other_Deductions_Actual=models.BigIntegerField(default=0)
# #     Other_Deductions_Current=models.BigIntegerField(default=0)
# #     Total_Earnings=models.BigIntegerField(default=0)
# #     Total_Deductions=models.BigIntegerField(default=0)
# #     Other_Details=models.BigIntegerField(default=0)
# #     Net_Payable=models.BigIntegerField(default=0)
# #     Employee_Name=models.CharField(max_length=100,default=' ')
# #     Designation=models.CharField(max_length=100,default=' ')
# #     Date=models.DateField()
# #     month=models.CharField(max_length=100,null=True,blank=True)
# #     year=models.BigIntegerField(null=True,blank=True)
# #     unapproved_leaves=models.BigIntegerField(default=0)

# # @receiver(post_delete, sender=pay_slip)
# # def Capture_Deleted_Pay_Slip_Info(sender,instance,**kwargs):
# #     deleted_payslip.objects.create(
# #         Emp_ID=instance.Emp_ID,
# #         Department=instance.Department,
# #         Office_Address=instance.Office_Address,
# #         DOJ=instance.DOJ,
# #         UAN=instance.UAN,
# #         PF_No=instance.PF_No,
# #         ESI_No=instance.ESI_No,
# #         Net_Days=instance.Net_Days,
# #         Earning_Gross_Actual=instance.Earning_Gross_Actual,
# #         Earning_Gross_Current=instance.Earning_Gross_Current,
# #         Basic_Actual=instance.Basic_Actual,
# #         Basic_Current=instance.Basic_Current,
# #         HRA_Actual=instance.HRA_Actual,
# #         HRA_Current=instance.HRA_Current,
# #         Special_Allowance_Actual=instance.Special_Allowance_Actual,
# #         Special_Allowance_Current=instance.Special_Allowance_Current,
# #         Food_Allowane_Actual=instance.Food_Allowane_Actual,
# #         Food_Allowane_Current=instance.Food_Allowane_Current,
# #         Arrears_Actual=instance.Arrears_Actual,
# #         Arrears_Current=instance.Arrears_Current,
# #         Gross_Actual=instance.Gross_Actual,
# #         Gross_Current=instance.Gross_Current,
# #         Other_Reimbursments_Actual=instance.Other_Reimbursments_Actual,
# #         Other_Reimbursments_Current=instance.Other_Reimbursments_Current,
# #         Bank_Name=instance.Bank_Name,
# #         Bank_Acc_No=instance.Bank_Acc_No,
# #         Branch=instance.Branch,
# #         PF_Actual=instance.PF_Actual,
# #         PF_Current=instance.PF_Current,
# #         ESI_Actual=instance.ESI_Actual,
# #         ESI_Current=instance.ESI_Current,
# #         PT_Actual=instance.PT_Actual,
# #         PT_Current=instance.PT_Current,
# #         TDS_Acutal=instance.TDS_Acutal,
# #         TDS_Current=instance.TDS_Current,
# #         Salary_Advance_Loan_Actual=instance.Salary_Advance_Loan_Actual,
# #         Salary_Advance_Loan_Current=instance.Salary_Advance_Loan_Current,
# #         House_Rent_Actual=instance.House_Rent_Actual,
# #         House_Rent_Current=instance.House_Rent_Current,
# #         Other_Deductions_Actual=instance.Other_Deductions_Actual,
# #         Other_Deductions_Current=instance.Other_Deductions_Current,
# #         Total_Earnings=instance.Total_Earnings,
# #         Total_Deductions=instance.Total_Deductions,
# #         Other_Details=instance.Other_Details,
# #         Net_Payable=instance.Net_Payable,
# #         Employee_Name=instance.Employee_Name,
# #         Designation=instance.Designation,
# #         Date=instance.Date,
# #         month=instance.month,
# #         year=instance.year,
# #         unapproved_leaves=instance.unapproved_leaves
# #     )





class Data(models.Model):
    Company_Name=models.CharField(max_length=100)
    State=models.CharField(max_length=100)
    Branch=models.CharField(max_length=100)
    Region=models.CharField(max_length=100)
    Location_Area=models.CharField(max_length=100)
    Customer_Name=models.CharField(max_length=100)
    Invoice_Number=models.CharField(max_length=100,unique=True)
    Invoice_Date=models.DateField()
    Taxable_Amount=models.FloatField(default=0)
    Tax_Amount=models.FloatField(default=0)
    Invoice_Amount=models.FloatField(default=0)
    Po_Number=models.CharField(max_length=100)
    Po_Date=models.CharField(max_length=100)
    Po_Amount=models.FloatField(default=0)
    Lr_Number=models.CharField(max_length=100)
    Lr_Date=models.CharField(max_length=100)
    Credit_Days=models.BigIntegerField()
    Narration_Remarks=models.CharField(max_length=1000)
    GST=models.CharField(max_length=100,blank=True)
    Group_Code=models.CharField(max_length=100,blank=True)
    
class payment_details(models.Model):
    Invoice_Number=models.CharField(max_length=100)
    Advance_Amount=models.FloatField(default=0)
    Advance_Amount_Date=models.CharField(max_length=100,null=True,blank=True)
    Advance_Amount_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount1=models.FloatField(default=0)
    Received_Amount1_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount1_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount2=models.FloatField(default=0)
    Received_Amount2_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount2_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount3=models.FloatField(default=0)
    Received_Amount3_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount3_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount4=models.FloatField(default=0)
    Received_Amount4_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount4_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount5=models.FloatField(default=0)
    Received_Amount5_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount5_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount6=models.FloatField(default=0)
    Received_Amount6_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount6_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount7=models.FloatField(default=0)
    Received_Amount7_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount7_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount8=models.FloatField(default=0)
    Received_Amount8_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount8_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount9=models.FloatField(default=0)
    Received_Amount9_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount9_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Received_Amount10=models.FloatField(default=0)
    Received_Amount10_Date=models.CharField(max_length=100,null=True,blank=True)
    Received_Amount10_Payment_Reference=models.CharField(max_length=1000,null=True,blank=True)
    Total_Recived_Amount=models.FloatField(default=0)
    Due_Amount=models.FloatField(default=0)
    Invoice_Amount=models.FloatField(default=0)
   
    Due_Date=models.CharField(max_length=100,default=0)
    Due_Days=models.CharField(max_length=100,default=0)
    Payment_Status=models.CharField(max_length=100,default=0)
    Customer_Name=models.CharField(max_length=100,default=' ')
    Comapany_Name=models.CharField(max_length=100,default=' ')
    Payment_Remarks=models.CharField(max_length=1000)
    name=models.CharField(max_length=100,null=True,blank=True)
    Payment_Remarks_Date=models.DateField(max_length=100,null=True,blank=True)
    Invoice_Date=models.DateField(default='1900-01-01')
    GST=models.CharField(max_length=100,blank=True)
    Group_Code=models.CharField(max_length=100,blank=True)
  
    def save(self, *args, **kwargs):
        data_info=Data.objects.filter(Invoice_Number=self.Invoice_Number).first()
        if data_info:
            self.Invoice_Amount=data_info.Invoice_Amount
        self.Comapany_Name=data_info.Company_Name
        self.Customer_Name=data_info.Customer_Name
        
        if self.Payment_Remarks:
            self.Payment_Remarks_Date = timezone.now().date()
        self.Advance_Amount = round(self.Advance_Amount, 2)
        self.Received_Amount1 = round(self.Received_Amount1, 2)
        self.Received_Amount2 = round(self.Received_Amount2, 2)
        self.Received_Amount3 = round(self.Received_Amount3, 2)
        self.Received_Amount4 = round(self.Received_Amount4, 2)
        self.Received_Amount5 = round(self.Received_Amount5, 2)
        self.Received_Amount6 = round(self.Received_Amount6, 2)
        self.Received_Amount7 = round(self.Received_Amount7, 2)
        self.Received_Amount8 = round(self.Received_Amount8, 2)
        self.Received_Amount9 = round(self.Received_Amount9, 2)
        self.Received_Amount10 = round(self.Received_Amount10, 2)
        self.Total_Recived_Amount=(self.Advance_Amount + (self.Received_Amount1 or 0) + (self.Received_Amount2 or 0) + (self.Received_Amount3 or 0) + (self.Received_Amount4 or 0) + (self.Received_Amount5 or 0) + (self.Received_Amount6 or 0) + (self.Received_Amount7 or 0) + (self.Received_Amount8 or 0) + (self.Received_Amount9 or 0) + (self.Received_Amount10 or 0))
        self.Due_Amount = self.Invoice_Amount - self.Total_Recived_Amount
        self.Due_Amount= round(self.Due_Amount, 2)
        due_date = data_info.Invoice_Date + timedelta(days=data_info.Credit_Days)
        self.Due_Date = due_date.strftime('%Y-%m-%d')
        today_date = datetime.now().date()
        self.Due_Days = (due_date-today_date).days
        
        if self.Due_Days > 0:
            self.Payment_Status = 'due'
        if self.Due_Days < 0:
            self.Payment_Status = 'overdue'
        if self.Due_Amount == 0:
            self.Payment_Status = 'clear'
        if self.Payment_Status == 'clear':
            self.Due_Days = 0
        super(payment_details,self).save(*args, **kwargs)
        
        # payment_remarks_instance = Payment_Remarks.objects.create(
        #     Invoice_Number=self.Invoice_Number,
        #     Payment_Remarks=self.Payment_Remarks,
        #     Payment_Remarks_Date=self.Payment_Remarks_Date,
        #     name=self.name
        # )
          
class Payment_Remarks(models.Model):
    Invoice_Number=models.CharField(max_length=100,null=True,blank=True)
    Payment_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Payment_Remarks_Date=models.DateField(max_length=100,null=True,blank=True)
    name=models.CharField(max_length=100,null=True,blank=True)
    
class AttachmentModel(models.Model):
    Invoice_Number=models.CharField(max_length=100)
    Attachment1=models.FileField(upload_to='Invoice/',null=True)
    Attachment2=models.FileField(upload_to='Invoice/',null=True)
    Attachment3=models.FileField(upload_to='Invoice/',null=True)
    Attachment4=models.FileField(upload_to='Invoice/',null=True)
    Attachment5=models.FileField(upload_to='Invoice/',null=True)
    Attachment1_Name=models.CharField(max_length=100,null=True)
    Attachment2_Name=models.CharField(max_length=100,null=True)
    Attachment3_Name=models.CharField(max_length=100,null=True)
    Attachment4_Name=models.CharField(max_length=100,null=True)
    Attachment5_Name=models.CharField(max_length=100,null=True)
    
# class AttachmentModel(models.Model):
#     Invoice_Number=models.CharField(max_length=100)
#     Attachment1=models.BinaryField(null=True,blank=True)
#     Attachment2=models.BinaryField(null=True,blank=True)
#     Attachment3=models.BinaryField(null=True,blank=True)
#     Attachment4=models.BinaryField(null=True,blank=True)
#     Attachment5=models.BinaryField(null=True,blank=True)
#     Attachment1_Name=models.CharField(max_length=100,blank=True)
#     Attachment2_Name=models.CharField(max_length=100,blank=True)
#     Attachment3_Name=models.CharField(max_length=100,blank=True)
#     Attachment4_Name=models.CharField(max_length=100,blank=True)
#     Attachment5_Name=models.CharField(max_length=100,blank=True)

class EmployeeAuth(models.Model):
    emp_id = models.CharField(max_length=20, unique=True,null=True,blank=True)
    password = models.CharField(max_length=128,null=True,blank=True)
    confirm_password=models.CharField(max_length=128,null=True,blank=True)
    name=models.CharField(max_length=100,null=True,blank=True)
    company_name=models.CharField(max_length=100,null=True,blank=True)
    designation=models.CharField(max_length=100,null=True,blank=True)
    division=models.CharField(max_length=100,null=True,blank=True)
    Can_id = models.CharField(max_length=100,null=True,blank=True)
    Emp_Status=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    
# import logging
# logger = logging.getLogger(__name__)
class UserProfile(models.Model):
    emp_id=models.CharField(max_length=100,null=True,blank=True)
    name=models.CharField(max_length=100,null=True,blank=True)
    company_name=models.CharField(max_length=100,null=True,blank=True)
    designation=models.CharField(max_length=100,null=True,blank=True)
    login_time=models.CharField(max_length=100,null=True,blank=True)
    logout_time=models.CharField(max_length=100,null=True,blank=True)
    @staticmethod
    def get_current_time():
        return now().astimezone(pytz.timezone('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S.%f%z')

    def save(self, *args, **kwargs):
        if not self.login_time:
            self.login_time = self.get_current_time()

        # logger.info(f"Saving UserProfile for {self.emp_id} at {self.login_time}")
        # print(f"[DEBUG] Saving UserProfile for {self.emp_id} at {self.login_time}")

        super().save(*args, **kwargs)

        # Debugging: Check last run date
        last_run_date = Visits_Info.objects.order_by('-Date').values_list('Date', flat=True).first()
        yesterday = now().date() - timedelta(days=1)

        # logger.info(f"Last run date in Visits_Info: {last_run_date}, Yesterday: {yesterday}")
        # print(f"[DEBUG] Last run date in Visits_Info: {last_run_date}, Yesterday: {yesterday}")

        if last_run_date != yesterday:
            # logger.info("Running add_missing_visits()...")
            # print("[DEBUG] Running add_missing_visits()...")
            self.add_missing_visits()
        # else:
            # logger.info("Skipping add_missing_visits() as it's already run for yesterday.")
            # print("[DEBUG] Skipping add_missing_visits() as it's already run for yesterday.")

    @staticmethod
    def add_missing_visits():
        """Ensures visits are recorded for employees who neither logged in nor took leave.
        If today is Monday, check for missing visits on Saturday instead of skipping Sunday.
        """

        yesterday = now().date() - timedelta(days=1)

        # If yesterday was Sunday, check for Saturday instead
        if yesterday.weekday() == 6:  # Sunday
            # print("[DEBUG] Yesterday was Sunday. Checking for missing visits on Saturday instead.")
            yesterday -= timedelta(days=1)  # Move to Saturday

        excluded_branches = ['HUTTI', 'ACC-WADI', 'MALKHED']
        

        employees = office_details_emp.objects.filter(
            Q(Designation__icontains="Sales") | Q(Designation__icontains="Service")
        ).exclude(Employee_Status='In Active').exclude(Designation='Service Coordinator').exclude(Rolls='Consultant').exclude(Branch__in=excluded_branches)

        # print(f"[DEBUG] Checking {employees.count()} employees for missing visits on {yesterday}.")

        for emp in employees:
            emp_no = emp.Emp_No
            emp_name = emp.Emp_Name
            division = emp.Division
            designation = emp.Designation

            on_leave = Leaves_Form.objects.filter(Emp_No=emp_no, From_Date__lte=yesterday, To_Date__gte=yesterday,Is_Cancelled='No').exists()
            service_visit = Service_Visit.objects.filter(Emp_No=emp_no, Visit_Date=yesterday).exists()
            sale_visit = Sales.objects.filter(Emp_No=emp_no, Visit_Date=yesterday).exists()
            office_visit = Office_Visits.objects.filter(Emp_No=emp_no, Date=yesterday).exists()
            existing_visit = Visits_Info.objects.filter(Emp_No=emp_no, Date=yesterday).exists()

            # print(f"[DEBUG] Employee {emp_no}: Leave={on_leave}, Service={service_visit}, Sales={sale_visit}, Office={office_visit}, Existing={existing_visit}")

            if not (on_leave or service_visit or sale_visit or office_visit or existing_visit):
                Visits_Info.objects.create(
                    Emp_No=emp_no,
                    Emp_Name=emp_name,
                    Division=division,
                    Designation=designation,
                    Date=yesterday
                )
                # print(f"[DEBUG] Created missing visit for {emp_no} on {yesterday}")
    
    
    # def get_current_time():
    #     """Returns the current time in Asia/Kolkata timezone as a formatted string"""
    #     return datetime.now(pytz.timezone('Asia/Kolkata')).strftime('%Y-%m-%d %H:%M:%S.%f%z')

    # def save(self, *args, **kwargs):
    #     """Save method with logic to check if today's entry exists before calling add_missing_visits."""
        
    #     if not self.login_time:
    #         self.login_time = get_current_time()  # Save time in correct format

    #     today_date = now().date().strftime('%Y-%m-%d')
    #     entry_exists = UserProfile.objects.filter(login_time__startswith=today_date).exists()

    #     super().save(*args, **kwargs)

    #     if not entry_exists:
    #         self.add_missing_visits()

    # @staticmethod
    # def add_missing_visits():
    #     """Checks employees and adds missing visit records for the previous day if no visit or leave is recorded.
    #     Skips Sundays."""
        
    #     yesterday = now().date() - timedelta(days=1)

    #     # Skip if yesterday was a Sunday
    #     if yesterday.weekday() == 6:  # Sunday is represented by 6 in Python's weekday()
    #         return
        
    #     excluded_branches = ['HUTTI','ACC-WADI','MALKHED']

    #     sales_service_employees = office_details_emp.objects.filter(
    #         Q(Designation__icontains="Sales") | Q(Designation__icontains="Service")
    #     ).exclude(Employee_Status='In Active').exclude(Designation='Service Coordinator').exclude(Rolls='Consultant').exclude(Branch__in=excluded_branches)

    #     # sales_service_employees = EmployeeAuth.objects.filter(
    #     #     Q(designation__icontains="Sales") | Q(designation__icontains="Service")
    #     # ).exclude(Emp_Status='In Active').exclude(designation='Service Coordinator')

    #     for employee in sales_service_employees:
    #         emp_no = employee.Emp_No
    #         emp_name = employee.Emp_Name
    #         division = employee.Division
    #         designation = employee.Designation

    #         on_leave = Leaves_Form.objects.filter(
    #             Emp_No=emp_no, 
    #             From_Date__lte=yesterday, 
    #             To_Date__gte=yesterday
    #         ).exists()
            
    #         service_visit = Service_Visit.objects.filter(Emp_No=emp_no, Visit_Date=yesterday).exists()
    #         sale_visit = Sales.objects.filter(Emp_No=emp_no, Visit_Date=yesterday).exists()
    #         office_visit = Office_Visits.objects.filter(Emp_No=emp_no, Date=yesterday).exists()

    #         if not (on_leave or service_visit or sale_visit or office_visit):
    #             Visits_Info.objects.create(
    #                 Emp_No=emp_no,
    #                 Emp_Name=emp_name,
    #                 Division=division,
    #                 Designation=designation,
    #                 Date=yesterday
    #             )
    
class Master_State(models.Model):
    State_Name=models.CharField(max_length=100)
    Code=models.CharField(max_length=100)
    State_Code=models.CharField(max_length=100,null=True)

# class Master_Branch(models.Model):
#     Branch=models.CharField(max_length=100)
#     Branch_Address=models.CharField(max_length=100,null=True,blank=True)
#     Branch_Name=models.CharField(max_length=100,null=True,blank=True)

class Master_Branch(models.Model):
    Branch=models.CharField(max_length=100)
    Branch_Address=models.CharField(max_length=100,null=True,blank=True)
    Branch_Name=models.CharField(max_length=100,null=True,blank=True,unique=True)
    Branch_Group=models.CharField(max_length=100,null=True,blank=True)
    Branch_Sub_Group=models.CharField(max_length=100,null=True,blank=True)
    Branch_Alias=models.CharField(max_length=100,null=True,blank=True)
    Branch_Address2=models.CharField(max_length=100,null=True,blank=True)
    Branch_City=models.CharField(max_length=100,null=True,blank=True)
    Branch_District=models.CharField(max_length=100,null=True,blank=True)
    Branch_State_Name=models.CharField(max_length=100,null=True,blank=True)
    Branch_Pin_Code=models.BigIntegerField(null=True,blank=True)
    Branch_GSTIN=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Number=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Email=models.EmailField(null=True,blank=True)
    Branch_Contact_Person_Designation=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Person1=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Number1=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Email1=models.CharField(max_length=100,null=True,blank=True)
    Branch_Contact_Designation1=models.CharField(max_length=100,null=True,blank=True)
    Branch_TIN=models.CharField(max_length=100,null=True,blank=True)
    Branch_CST_No=models.CharField(max_length=100,null=True,blank=True)
    Branch_Excise=models.CharField(max_length=100,null=True,blank=True)
    Branch_ECC_No=models.CharField(max_length=100,null=True,blank=True)
    Branch_PAN_No=models.CharField(max_length=100,null=True,blank=True)
    Branch_Service_Tax=models.CharField(max_length=100,null=True,blank=True)
    Branch_Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Branch_Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Branch_Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch_Bank_IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    Branch_TAN=models.CharField(max_length=100,null=True,blank=True)
    Branch_Status=models.CharField(max_length=100,default="Active")
    In_Active_Date=models.DateField(null=True,blank=True)
    Re_Active_Date=models.DateField(null=True,blank=True)
    Branch_Region=models.CharField(max_length=100,null=True,blank=True)
    fixed_latitude=models.CharField(max_length=100,null=True,blank=True)
    fixed_longitude=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if self.pk:
            original = Master_Branch.objects.get(pk=self.pk)
            if original.Branch_Status != self.Branch_Status:
                if self.Branch_Status == 'In Active' and original.Branch_Status != 'In Active':
                    self.In_Active_Date = date.today()
                elif self.Branch_Status == 'Active' and original.Branch_Status != 'Active':
                    self.Re_Active_Date = date.today()
        super(Master_Branch, self).save(*args, **kwargs)


class Master_Condition_of_Machine(models.Model):
    Condition_Of_Machine=models.CharField(max_length=100)

class Master_Type_Of_Service(models.Model):
    Type_Of_Service=models.CharField(max_length=100)

class Master_Complaint_Status(models.Model):
    Complaint_Status=models.CharField(max_length=100)

class Master_Requirement(models.Model):
    Requirement=models.CharField(max_length=100)

class Master_If_Sale_Requirement_YES_Mention_Time_Period(models.Model):
    If_Sale_Requirements_YES_Mention_Time_Period=models.CharField(max_length=100)

class Master_Type_Of_Visit(models.Model):
    Type_Of_Visit=models.CharField(max_length=100)
    Division = models.JSONField(blank=True, default=list)

class Master_Customer_Type(models.Model):
    Customer_Type=models.CharField(max_length=100)

class Master_Working_Segment(models.Model):
    Working_Segment=models.CharField(max_length=100)
    Division = models.JSONField(blank=True, default=list)

class Master_Conversion_Status(models.Model):
    Conversion_Status=models.CharField(max_length=100)

class Master_Mode_Of_Meeting(models.Model):
    Mode_Of_Meeting=models.CharField(max_length=100)

class Master_Division(models.Model):
    Division=models.CharField(max_length=100)

class Master_Sub_Division(models.Model):
    Sub_Division=models.CharField(max_length=100)

class Master_Lead_Type(models.Model):
    Lead_Type=models.CharField(max_length=100)

class Master_Department(models.Model):
    Department=models.CharField(max_length=100)

class Master_Designation(models.Model):
    Designation=models.CharField(max_length=100)
    Range=models.SmallIntegerField(null=True,blank=True)

# class Master_Company_Division(models.Model):
#     Company_Division=models.CharField(max_length=100)
#     Status=models.CharField(max_length=100)

class Master_Company_Division(models.Model):
    Company_Division=models.CharField(max_length=100)
    Division_Code=models.CharField(max_length=100)
    Status=models.CharField(max_length=100)
    Company_Name=models.CharField(max_length=100)
    Company_Code=models.CharField(max_length=100)
    Division_Logo=models.FileField(upload_to='media/Division_Logo/',null=True,blank=True)
    # Division_Logo=models.ImageField(null=True,blank=True)


class Master_Company(models.Model):
    company=models.CharField(max_length=100)

class Master_company_Code(models.Model):
    company_code=models.CharField(max_length=100)

class Master_Combine(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Employee_Name=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.CharField(max_length=100,null=True,blank=True)
    DOR=models.CharField(max_length=100,null=True,blank=True)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Reporting_Manager=models.CharField(max_length=100,null=True,blank=True)

class Master_Task_Type(models.Model):
    Type=models.CharField(max_length=100,null=True,blank=True)
class Master_Task_Priority(models.Model):
    Priority=models.CharField(max_length=100,null=True,blank=True)

# class TR_Data(models.Model):
#     Emp_No=models.CharField(max_length=100)
#     Visit=models.CharField(max_length=100,null=True,blank=True)
#     Attachment1=models.BinaryField(null=True,blank=True)
#     Attachment2=models.BinaryField(null=True,blank=True)
#     Attachment3=models.BinaryField(null=True,blank=True)
#     Attachment1_Name=models.CharField(max_length=100,blank=True)
#     Attachment2_Name=models.CharField(max_length=100,blank=True)
#     Attachment3_Name=models.CharField(max_length=100,blank=True)

import os
from django.utils.text import slugify
def visit_file_path(instance, filename):
    ext = filename.split('.')[-1]
    if instance.Visit:
        visit_number = slugify(instance.Visit)  
    else:
        visit_number = "unknown"
    new_filename = f"{visit_number}.{ext}"
    return os.path.join('Visits', new_filename)

# class TR_Data(models.Model):
#     Emp_No=models.CharField(max_length=100,null=True,blank=True)
#     Visit=models.CharField(max_length=100,null=True,blank=True)
#     Form_Name=models.CharField(max_length=100,null=True,blank=True)
#     Attachment1=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment1_Amount=models.BigIntegerField(default=0)
#     Attachment2=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment2_Amount=models.BigIntegerField(default=0)
#     Attachment3=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment3_Amount=models.BigIntegerField(default=0)
#     Attachment1_Name=models.CharField(max_length=100,blank=True)
#     Attachment2_Name=models.CharField(max_length=100,blank=True)
#     Attachment3_Name=models.CharField(max_length=100,blank=True)
#     Site_Distance_Travelled=models.BigIntegerField(null=True,blank=True)
#     Distance_Amount=models.BigIntegerField(default=0)
#     Total_Tr_Amount=models.BigIntegerField(default=0)
#     def save(self,*args,**kwargs): 
#         self.Distance_Amount=self.Site_Distance_Travelled * 3
#         self.Total_Tr_Amount = self.Attachment1_Amount+self.Attachment2_Amount+self.Attachment3_Amount+self.Distance_Amount
#         super().save(*args,**kwargs)

# class TR_Data(models.Model):
#     Emp_No=models.CharField(max_length=100,null=True,blank=True)
#     Employee_division=models.CharField(max_length=100,null=True,blank=True)
#     Employee_department=models.CharField(max_length=100,null=True,blank=True)
#     Employee_designation=models.CharField(max_length=100,null=True,blank=True)
#     Visit=models.CharField(max_length=100,null=True,blank=True)
#     Form_Name=models.CharField(max_length=100,null=True,blank=True)
#     Attachment1=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment1_Amount=models.BigIntegerField(default=0)
#     Attachment1_Status=models.CharField(max_length=100,null=True,blank=True)
#     Attachment2=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment2_Amount=models.BigIntegerField(default=0)
#     Attachment3=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment3_Amount=models.BigIntegerField(default=0)
#     Attachment4=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment4_Amount=models.BigIntegerField(default=0)
#     Attachment5=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment5_Amount=models.BigIntegerField(default=0)
#     Attachment6=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment6_Amount=models.BigIntegerField(default=0)
#     Attachment7=models.FileField(upload_to=visit_file_path,null=True,blank=True)
#     Attachment7_Amount=models.BigIntegerField(default=0)
#     Attachment1_Name=models.CharField(max_length=100,blank=True)
#     Attachment2_Name=models.CharField(max_length=100,blank=True)
#     Attachment3_Name=models.CharField(max_length=100,blank=True)
#     Attachment4_Name=models.CharField(max_length=100,blank=True)
#     Attachment5_Name=models.CharField(max_length=100,blank=True)
#     Attachment6_Name=models.CharField(max_length=100,blank=True)
#     Attachment7_Name=models.CharField(max_length=100,blank=True)
#     Attachment1_Remark=models.TextField(null=True,blank=True)
#     Attachment2_Remark=models.TextField(null=True,blank=True)
#     Attachment3_Remark=models.TextField(null=True,blank=True)
#     Attachment4_Remark=models.TextField(null=True,blank=True)
#     Attachment5_Remark=models.TextField(null=True,blank=True)
#     Attachment6_Remark=models.TextField(null=True,blank=True)
#     Attachment7_Remark=models.TextField(null=True,blank=True)
#     Daily_Allowance=models.BigIntegerField(default=0)
#     Site_Distance_Travelled=models.BigIntegerField(null=True,blank=True)
#     Distance_Amount=models.BigIntegerField(default=0)
#     Total_Tr_Amount=models.BigIntegerField(default=0)
#     Tr_Date = models.DateField(default=date.today)
#     Status = models.CharField(max_length=100,default="No")
#     Update_Status = models.CharField(max_length=100,blank=True)
#     Tr_Id = models.CharField(max_length=100,blank=True)
#     Level1_Name = models.CharField(max_length=100,null=True,blank=True)
#     Branch = models.CharField(max_length=100,null=True,blank=True)
#     Level2_Name = models.CharField(max_length=100,null=True,blank=True)
#     Level3_Name = models.CharField(max_length=100,null=True,blank=True)
#     Level4_Name = models.CharField(max_length=100,null=True,blank=True)
#     Level5_Name = models.CharField(max_length=100,null=True,blank=True)
#     Level1_Status = models.CharField(max_length=100,null=True,blank=True)
#     Level2_Status = models.CharField(max_length=100,null=True,blank=True)
#     Level3_Status = models.CharField(max_length=100,null=True,blank=True)
#     Level4_Status = models.CharField(max_length=100,null=True,blank=True)
#     Level5_Status = models.CharField(max_length=100,null=True,blank=True)
#     Updated_Total_Amount1 = models.BigIntegerField(null=True,blank=True)
#     Updated_Total_Amount2 = models.BigIntegerField(null=True,blank=True)
#     Updated_Total_Amount3 = models.BigIntegerField(null=True,blank=True)
#     Updated_Total_Amount4 = models.BigIntegerField(null=True,blank=True)
#     Remarks1 = models.TextField(null=True,blank=True)
#     Remarks2 = models.TextField(null=True,blank=True)
#     Remarks3 = models.TextField(null=True,blank=True)
#     Remarks4 = models.TextField(null=True,blank=True)
#     Remarks5 = models.TextField(null=True,blank=True)
#     Transfer_Names = models.JSONField(default=list,null=True,blank=True)
#     Total_Amount = models.BigIntegerField(null=True,blank=True)
#     Emp_Name=models.CharField(max_length=100,null=True,blank=True)
#     Customer_Name=models.CharField(max_length=100,null=True,blank=True)
#     Start_From=models.CharField(max_length=250,null=True,blank=True)
#     End_At=models.CharField(max_length=250,null=True,blank=True)
#     Visit_Date = models.DateField(null=True,blank=True)
#     Submit = models.CharField(max_length=100,null=True,blank=True)
#     Approvals_Timelines=models.JSONField(null=True,blank=True)
#     TR_Voucher_No = models.CharField(max_length=100,null=True,blank=True)
#     TR_Voucher_Date= models.DateField(null=True,blank=True)
#     Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
#     UTR_No= models.CharField(max_length=100,null=True,blank=True)
#     Updated_Total_Amount5= models.BigIntegerField(null=True,blank=True)
    
#     class Meta:
#         unique_together = ('Emp_No','Visit')


#     def save(self, *args, **kwargs):
#         emp_details = Master_Approvals.objects.get(Emp_No=self.Emp_No)
#         category = emp_details.Tr_Update
#         division = self.Employee_division.strip().lower()
        
#         if self.Submit is not None:
#             if self.Level1_Name is None:
#                 master_approvals = Master_Approvals.objects.filter(Emp_No=self.Emp_No).first()
#                 if master_approvals:
#                         if master_approvals.Tr_Approval:
#                             level1_approval = Master_Approvals.objects.filter(
#                                 Emp_Name=master_approvals.Tr_Approval.get("Level1"),
#                                 Status='Active'
#                             ).first()
#                             self.Level1_Name = level1_approval.Emp_Name if level1_approval else None
#                         if not self.Level1_Name:
#                             self.Level1_Name = "NA"
#                             self.Level1_Status = "NA"
#                         if self.Level1_Name == "NA":
#                             if master_approvals.Tr_Approval:
#                                 level2_approval = Master_Approvals.objects.filter(
#                                     Emp_Name=master_approvals.Tr_Approval.get("Level2"),
#                                     Status='Active'
#                                 ).first()
#                                 self.Level2_Name = level2_approval.Emp_Name if level2_approval else None
#                             if not self.Level2_Name:
#                                 self.Level2_Name = "NA"
#                                 self.Level2_Status = "NA"
#                         if self.Level2_Name == "NA":
#                             if master_approvals.Tr_Approval:
#                                 level3_approval = Master_Approvals.objects.filter(
#                                     Emp_Name=master_approvals.Tr_Approval.get("Level3"),
#                                     Status='Active'
#                                 ).first()
#                                 self.Level3_Name = level3_approval.Emp_Name if level3_approval else None
#                             if not self.Level3_Name:
#                                 self.Level3_Name = "NA"
#                                 self.Level3_Status = "NA"
#                         if self.Level3_Name == "NA":
#                             if master_approvals.Tr_Approval:
#                                 level4_approval = Master_Approvals.objects.filter(
#                                     Emp_Name=master_approvals.Tr_Approval.get("Level4"),
#                                     Status='Active'
#                                 ).first()
#                                 self.Level4_Name = level4_approval.Emp_Name if level4_approval else None
#                             if not self.Level4_Name:
#                                 self.Level4_Name = "NA"
#                                 self.Level4_Status = "NA"
#                         if self.Level4_Name == "NA":
#                             if master_approvals.Tr_Approval:
#                                 level5_approval = Master_Approvals.objects.filter(
#                                     Emp_Name=master_approvals.Tr_Approval.get("Level5"),
#                                     Status='Active'
#                                 ).first()
#                                 self.Level5_Name = level5_approval.Emp_Name if level5_approval else None
#                             if not self.Level5_Name:
#                                 self.Level5_Name = "NA"
#                                 self.Level5_Status = "NA"
#                 else:
#                     pass
   

#         if not self.Attachment1_Status:
#             self.Status = "No"
#         else:
#             self.Status = "Yes"
#         if division == self.Employee_division.strip().lower():
#             price_entries = Master_Tr_Price.objects.filter(
#                 Q(Category=category),
#                 Q(Status="Active"),
#                 Q(From_Date__lte=self.Tr_Date),
#                 Q(Division=self.Employee_division),
#                 Q(To_Date__gte=self.Tr_Date) | Q(To_Date__isnull=True)
#             )
#             distance = self.Site_Distance_Travelled or 0
            
#             selected_price_entry = None

#             for price_entry in price_entries:
#                 km_range = price_entry.Km_Range.strip()
#                 if km_range.startswith('<') and distance <= int(km_range[1:]):
#                     selected_price_entry = price_entry
#                     break

#             if selected_price_entry:
#                 if selected_price_entry.Price_Km.strip().lower() != "actual":
#                     self.Distance_Amount = int(float(selected_price_entry.Price_Km) * distance)
#                     self.Attachment1_Amount = self.Distance_Amount
#                     self.Attachment1_Name = f"Distance Travelled {self.Site_Distance_Travelled} Km"
#                     self.Update_Status = selected_price_entry.Update_Status
#                 elif selected_price_entry.Price_Km.strip().lower() == "actual":
#                     self.Distance_Amount = self.Attachment1_Amount
#                     self.Attachment1_Amount = self.Distance_Amount
#                     self.Attachment1_Name = f"Distance Travelled {self.Site_Distance_Travelled} Km"
#                     self.Update_Status = selected_price_entry.Update_Status

#             if self.Status == "No":
#                 selected_price_entry = None
#                 for price_entry in price_entries:
#                     km_range = price_entry.Km_Range.strip()
#                     if km_range.startswith('>') and distance > int(km_range[1:]):
#                         selected_price_entry = price_entry
#                         break

#                 if selected_price_entry:
#                     if selected_price_entry.Price_Km.strip().lower() != "actual":
#                         self.Distance_Amount = int(float(selected_price_entry.Price_Km) * distance)
#                         self.Attachment1_Amount = self.Distance_Amount
#                         self.Attachment1_Name = f"Distance Travelled {self.Site_Distance_Travelled} Km"
#                         self.Update_Status = selected_price_entry.Update_Status
#                 # else:
#                 #     print(f"No matching Km_Range found for distance: {distance}")

#         if self.Status=="No":
#             self.Total_Tr_Amount = (
#                 self.Attachment2_Amount +self.Attachment3_Amount + 
#                 self.Attachment4_Amount + self.Attachment5_Amount + 
#                 self.Attachment6_Amount + self.Attachment7_Amount +
#                 self.Daily_Allowance + self.Distance_Amount
#             )
#         elif self.Status=="Yes":
#             self.Total_Tr_Amount = (
#                 self.Attachment1_Amount + self.Attachment2_Amount +
#                 self.Attachment3_Amount + self.Attachment4_Amount + 
#                 self.Attachment5_Amount + self.Attachment6_Amount + 
#                 self.Attachment7_Amount + self.Daily_Allowance
#             )
#         if not self.Tr_Id:
#             latest_Tr = TR_Data.objects.filter(Emp_No=self.Emp_No).order_by('-Tr_Id').first()
#             last_Tr_number = 1
#             if latest_Tr:
#                 if latest_Tr.Tr_Id and '-' in latest_Tr.Tr_Id:
#                     Tr_parts = latest_Tr.Tr_Id.split('-')
#                     if len(Tr_parts) == 4:
#                         _, _,_, last_Tr_number_str = Tr_parts
#                         last_Tr_number = int(last_Tr_number_str) + 1
#             Tr_year = self.Tr_Date.year
#             Tr_month = self.Tr_Date.month
#             if Tr_month >= 4 and latest_Tr and latest_Tr.Tr_Date and latest_Tr.Tr_Date.month == 3:
#                 last_Tr_number = 1
#             self.Tr_Id = f"Tr{Tr_year}-{Tr_month:02}-{self.Emp_No}-{last_Tr_number:04}"
#         self.Total_Amount=self.Daily_Allowance+self.Attachment1_Amount+self.Attachment2_Amount+self.Attachment3_Amount+self.Attachment4_Amount+self.Attachment5_Amount+self.Attachment6_Amount+self.Attachment7_Amount
#         super().save(*args, **kwargs)


class TR_Data(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Employee_division=models.CharField(max_length=100,null=True,blank=True)
    Employee_department=models.CharField(max_length=100,null=True,blank=True)
    Employee_designation=models.CharField(max_length=100,null=True,blank=True)
    Visit=models.CharField(max_length=100,null=True,blank=True)
    Form_Name=models.CharField(max_length=100,null=True,blank=True)
    Attachment1=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment1_Amount=models.BigIntegerField(default=0)
    Attachment1_Status=models.CharField(max_length=100,null=True,blank=True)
    Attachment2=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment2_Amount=models.BigIntegerField(default=0)
    Attachment3=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment3_Amount=models.BigIntegerField(default=0)
    Attachment4=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment4_Amount=models.BigIntegerField(default=0)
    Attachment5=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment5_Amount=models.BigIntegerField(default=0)
    Attachment6=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment6_Amount=models.BigIntegerField(default=0)
    Attachment7=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment7_Amount=models.BigIntegerField(default=0)
    Attachment1_Name=models.CharField(max_length=100,blank=True)
    Attachment2_Name=models.CharField(max_length=100,blank=True)
    Attachment3_Name=models.CharField(max_length=100,blank=True)
    Attachment4_Name=models.CharField(max_length=100,blank=True)
    Attachment5_Name=models.CharField(max_length=100,blank=True)
    Attachment6_Name=models.CharField(max_length=100,blank=True)
    Attachment7_Name=models.CharField(max_length=100,blank=True)
    Attachment1_Remark=models.TextField(null=True,blank=True)
    Attachment2_Remark=models.TextField(null=True,blank=True)
    Attachment3_Remark=models.TextField(null=True,blank=True)
    Attachment4_Remark=models.TextField(null=True,blank=True)
    Attachment5_Remark=models.TextField(null=True,blank=True)
    Attachment6_Remark=models.TextField(null=True,blank=True)
    Attachment7_Remark=models.TextField(null=True,blank=True)
    Daily_Allowance=models.BigIntegerField(default=0)
    Site_Distance_Travelled=models.BigIntegerField(null=True,blank=True)
    Distance_Amount=models.BigIntegerField(default=0)
    Total_Tr_Amount=models.BigIntegerField(default=0)
    Tr_Date = models.DateField(default=date.today)
    Status = models.CharField(max_length=100,default="No")
    Update_Status = models.CharField(max_length=100,blank=True)
    Tr_Id = models.CharField(max_length=100,blank=True)
    Level1_Name = models.CharField(max_length=100,null=True,blank=True)
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Level2_Name = models.CharField(max_length=100,null=True,blank=True)
    Level3_Name = models.CharField(max_length=100,null=True,blank=True)
    Level4_Name = models.CharField(max_length=100,null=True,blank=True)
    Level5_Name = models.CharField(max_length=100,null=True,blank=True)
    Level1_Status = models.CharField(max_length=100,null=True,blank=True)
    Level2_Status = models.CharField(max_length=100,null=True,blank=True)
    Level3_Status = models.CharField(max_length=100,null=True,blank=True)
    Level4_Status = models.CharField(max_length=100,null=True,blank=True)
    Level5_Status = models.CharField(max_length=100,null=True,blank=True)
    Updated_Total_Amount1 = models.BigIntegerField(null=True,blank=True)
    Updated_Total_Amount2 = models.BigIntegerField(null=True,blank=True)
    Updated_Total_Amount3 = models.BigIntegerField(null=True,blank=True)
    Updated_Total_Amount4 = models.BigIntegerField(null=True,blank=True)
    Remarks1 = models.TextField(null=True,blank=True)
    Remarks2 = models.TextField(null=True,blank=True)
    Remarks3 = models.TextField(null=True,blank=True)
    Remarks4 = models.TextField(null=True,blank=True)
    Remarks5 = models.TextField(null=True,blank=True)
    Transfer_Names = models.JSONField(default=list,null=True,blank=True)
    Total_Amount = models.BigIntegerField(null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Start_From=models.CharField(max_length=250,null=True,blank=True)
    End_At=models.CharField(max_length=250,null=True,blank=True)
    Visit_Date = models.DateField(null=True,blank=True)
    Submit = models.CharField(max_length=100,null=True,blank=True)
    Approvals_Timelines=models.JSONField(null=True,blank=True)
    TR_Voucher_No = models.CharField(max_length=100,null=True,blank=True)
    TR_Voucher_Date= models.DateField(null=True,blank=True)
    Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
    UTR_No= models.CharField(max_length=100,null=True,blank=True)
    Updated_Total_Amount5= models.BigIntegerField(null=True,blank=True)
    
    class Meta:
        unique_together = ('Emp_No','Visit')


    def save(self, *args, **kwargs):
        emp_details = Master_Approvals.objects.get(Emp_No=self.Emp_No)
        category = emp_details.Tr_Update
        division = self.Employee_division.strip().lower()
        
        if self.Submit is not None:
            if self.Level1_Name is None:
                master_approvals = Master_Approvals.objects.filter(Emp_No=self.Emp_No).first()
                if master_approvals:
                        if master_approvals.Tr_Approval:
                            level1_approval = Master_Approvals.objects.filter(
                                Emp_Name=master_approvals.Tr_Approval.get("Level1"),
                                Status='Active'
                            ).first()
                            self.Level1_Name = level1_approval.Emp_Name if level1_approval else None
                        if not self.Level1_Name:
                            self.Level1_Name = "NA"
                            self.Level1_Status = "NA"
                        if self.Level1_Name == "NA":
                            if master_approvals.Tr_Approval:
                                level2_approval = Master_Approvals.objects.filter(
                                    Emp_Name=master_approvals.Tr_Approval.get("Level2"),
                                    Status='Active'
                                ).first()
                                self.Level2_Name = level2_approval.Emp_Name if level2_approval else None
                            if not self.Level2_Name:
                                self.Level2_Name = "NA"
                                self.Level2_Status = "NA"
                        if self.Level2_Name == "NA":
                            if master_approvals.Tr_Approval:
                                level3_approval = Master_Approvals.objects.filter(
                                    Emp_Name=master_approvals.Tr_Approval.get("Level3"),
                                    Status='Active'
                                ).first()
                                self.Level3_Name = level3_approval.Emp_Name if level3_approval else None
                            if not self.Level3_Name:
                                self.Level3_Name = "NA"
                                self.Level3_Status = "NA"
                        if self.Level3_Name == "NA":
                            if master_approvals.Tr_Approval:
                                level4_approval = Master_Approvals.objects.filter(
                                    Emp_Name=master_approvals.Tr_Approval.get("Level4"),
                                    Status='Active'
                                ).first()
                                self.Level4_Name = level4_approval.Emp_Name if level4_approval else None
                            if not self.Level4_Name:
                                self.Level4_Name = "NA"
                                self.Level4_Status = "NA"
                        if self.Level4_Name == "NA":
                            if master_approvals.Tr_Approval:
                                level5_approval = Master_Approvals.objects.filter(
                                    Emp_Name=master_approvals.Tr_Approval.get("Level5"),
                                    Status='Active'
                                ).first()
                                self.Level5_Name = level5_approval.Emp_Name if level5_approval else None
                            if not self.Level5_Name:
                                self.Level5_Name = "NA"
                                self.Level5_Status = "NA"
                else:
                    pass
   

        if not self.Attachment1_Status:
            self.Status = "No"
        else:
            self.Status = "Yes"
        if division == self.Employee_division.strip().lower():
            price_entries = Master_Tr_Price.objects.filter(
                Q(Category=category),
                Q(Status="Active"),
                Q(From_Date__lte=self.Tr_Date),
                Q(Division=self.Employee_division),
                Q(To_Date__gte=self.Tr_Date) | Q(To_Date__isnull=True)
            )
            distance = self.Site_Distance_Travelled or 0
            
            selected_price_entry = None

            for price_entry in price_entries:
                km_range = price_entry.Km_Range.strip()
                if km_range.startswith('<') and distance <= int(km_range[1:]):
                    selected_price_entry = price_entry
                    break

            if selected_price_entry:
                if selected_price_entry.Price_Km.strip().lower() != "actual":
                    self.Distance_Amount = int(float(selected_price_entry.Price_Km) * distance)
                    self.Attachment1_Amount = self.Distance_Amount
                    self.Attachment1_Name = f"Distance Travelled {self.Site_Distance_Travelled} Km"
                    self.Update_Status = selected_price_entry.Update_Status
                elif selected_price_entry.Price_Km.strip().lower() == "actual":
                    self.Distance_Amount = self.Attachment1_Amount
                    self.Attachment1_Amount = self.Distance_Amount
                    self.Attachment1_Name = f"Distance Travelled {self.Site_Distance_Travelled} Km"
                    self.Update_Status = selected_price_entry.Update_Status

            if self.Status == "No":
                selected_price_entry = None
                for price_entry in price_entries:
                    km_range = price_entry.Km_Range.strip()
                    if km_range.startswith('>') and distance > int(km_range[1:]):
                        selected_price_entry = price_entry
                        break

                if selected_price_entry:
                    if selected_price_entry.Price_Km.strip().lower() != "actual":
                        self.Distance_Amount = int(float(selected_price_entry.Price_Km) * distance)
                        self.Attachment1_Amount = self.Distance_Amount
                        self.Attachment1_Name = f"Distance Travelled {self.Site_Distance_Travelled} Km"
                        self.Update_Status = selected_price_entry.Update_Status
                # else:
                #     print(f"No matching Km_Range found for distance: {distance}")

        if self.Status=="No":
            self.Total_Tr_Amount = (
                self.Attachment2_Amount +self.Attachment3_Amount + 
                self.Attachment4_Amount + self.Attachment5_Amount + 
                self.Attachment6_Amount + self.Attachment7_Amount +
                self.Daily_Allowance + self.Distance_Amount
            )
        elif self.Status=="Yes":
            self.Total_Tr_Amount = (
                self.Attachment1_Amount + self.Attachment2_Amount +
                self.Attachment3_Amount + self.Attachment4_Amount + 
                self.Attachment5_Amount + self.Attachment6_Amount + 
                self.Attachment7_Amount + self.Daily_Allowance
            )
        if not self.Tr_Id:
            latest_Tr = TR_Data.objects.filter(Emp_No=self.Emp_No).order_by('-Tr_Id').first()
            last_Tr_number = 1
            if latest_Tr:
                if latest_Tr.Tr_Id and '-' in latest_Tr.Tr_Id:
                    Tr_parts = latest_Tr.Tr_Id.split('-')
                    if len(Tr_parts) == 4:
                        _, _,_, last_Tr_number_str = Tr_parts
                        last_Tr_number = int(last_Tr_number_str) + 1
            Tr_year = self.Tr_Date.year
            Tr_month = self.Tr_Date.month
            if Tr_month >= 4 and latest_Tr and latest_Tr.Tr_Date and latest_Tr.Tr_Date.month == 3:
                last_Tr_number = 1
            self.Tr_Id = f"Tr{Tr_year}-{Tr_month:02}-{self.Emp_No}-{last_Tr_number:04}"
        self.Total_Amount=self.Daily_Allowance+self.Attachment1_Amount+self.Attachment2_Amount+self.Attachment3_Amount+self.Attachment4_Amount+self.Attachment5_Amount+self.Attachment6_Amount+self.Attachment7_Amount
        super().save(*args, **kwargs)




# class Sales(models.Model):
#     Emp_ID=models.CharField(max_length = 100,null = True,blank = True)
#     Manager_Remarks = models.CharField(max_length = 100,null = True,blank = True)
#     Prospect_Status = models.CharField(max_length = 100,null = True,blank = True)
#     Timestamp = models.DateTimeField(auto_now_add=True)
#     Visit_Date=models.DateField(null=True,blank=True)
#     Sales_Executive_Name = models.CharField(max_length = 100,null = True,blank = True)
#     Lead_Type = models.CharField(max_length = 100,null = True,blank = True)
#     Company_Name = models.CharField(max_length = 100,null = True,blank = True)
#     Customer_Address = models.CharField(max_length = 100,null = True,blank = True)
#     Email = models.CharField(max_length = 100,null = True,blank = True)
#     Customer_Contact_Name = models.CharField(max_length = 100,null = True,blank = True)
#     Customer_Contact_Number = models.BigIntegerField(null = True,blank = True)
#     Type_of_visit = models.CharField(max_length = 100,null =True,blank = True)
#     Customer_type = models.CharField(max_length = 100,null = True,blank = True)
#     Working_segment = models.CharField(max_length = 100,null = True,blank = True)
#     Cross_selling = models.CharField(max_length=100,null=True, blank=True)
#     Requirement = models.CharField(max_length = 100,null = True,blank = True)
#     Sales_requirement_yes_mention_time_period = models.CharField(max_length = 100,null = True,blank = True)
#     Time_period_others=models.CharField(max_length = 100,null = True,blank = True)
#     Equipment_model= models.CharField(max_length = 100,null = True,blank = True)
#     Conversion_status= models.CharField(max_length = 100,null = True,blank = True)
#     Order_loss_to_whom= models.CharField(max_length = 100,null = True,blank = True)
#     Order_loss_Remarks= models.CharField(max_length = 100,null = True,blank = True)
#     Customer_remarks = models.CharField(max_length = 100,null = True,blank = True)
#     Mode_of_meeting= models.CharField(max_length = 100,null = True,blank = True)
#     Branch= models.CharField(max_length = 100,null = True,blank = True)
#     # Division= models.CharField(max_length = 100,null = True,blank = True)
#     # Sub_division = models.CharField(max_length = 100,null = True,blank = True)
#     Site_distance_travelled = models.BigIntegerField(default=0)
#     District = models.CharField(max_length = 100,null = True,blank = True)
#     Project_details = models.CharField(max_length = 100,null = True,blank = True)
#     Sub_contracts_customer_name = models.CharField(max_length = 100,null = True,blank = True)
#     Upcoming_project= models.CharField(max_length = 100,null = True,blank = True)
#     From_Pv=models.CharField(max_length=100,null=True,blank=True)
#     To_Pv=models.CharField(max_length=100,null=True,blank=True)
#     Mode_Of_Travel_Pv=models.CharField(max_length=100,null=True,blank=True)
#     Any_Other_Mode_Of_Travel_Pv=models.CharField(max_length=100,null=True,blank=True)
#     visit=models.CharField(max_length=100,null=True,blank=True)
#     Total_visits = []
#     Academic_visits = models.CharField(max_length = 100,null = True,blank = True)
#     year_wise_visits = models.CharField(max_length = 100,null = True,blank = True)
#     Total_visits1 = models.CharField(max_length = 100,null = True,blank = True)
#     Other_Amount=models.BigIntegerField(default=0)
#     Tr_Amount=models.BigIntegerField(null=True,blank=True)
#     Total_Amount=models.BigIntegerField(default=0)


    
    
#     def save(self, *args, **kwargs):
#         if not self.visit:  # Only increment if the visit field is not already set
#             latest_sales = Sales.objects.filter(Emp_ID=self.Emp_ID).order_by('-visit').first()
#             if latest_sales and '-' in latest_sales.visit:
#                 # Extracting the visit number without considering the year and month
#                 visit_parts = latest_sales.visit.split('-')
#                 if len(visit_parts) == 3:
#                     last_visit_year, last_visit_month, last_visit_number = visit_parts
#                     last_visit_number = int(last_visit_number) + 1
#                 else:
#                     last_visit_number = 1
#             else:
#                 last_visit_number = 1

#             # Get the year and month from the Visited_Date
#             visit_year = self.Visit_Date.year
#             visit_month = self.Visit_Date.month

#             # Check if the current month is April (4)
#             if visit_month >= 4:
#                 # If the previous month was March (3), reset last_visit_number to 0 and move it to total_visits
#                 if latest_sales and latest_sales.Visit_Date.month == 3:
#                     last_visit_number = 1
#                 else:
#                     int(last_visit_number)+1 
            
#             self.visit = f"V{visit_year}-{visit_month:02}-{last_visit_number:04}"  # Use nine digits for the visit number
#             self.Total_visits.append(self.visit)
#             # print("Total visits:", self.Total_visits)
#             academic = []
#             last_element = None
#             for visit  in self.Total_visits:
#                 last_number = visit.split('-')[-1]
#                 if last_element is not None and int(last_number) == 1:
#                     academic.append(last_element)
#                 last_element = last_number
                
#             # print(academic)
#             if academic:
#                 last_academic_value = academic[-1]
#                 self.Academic_visits = last_academic_value
#                 print("academic visits:",last_academic_value)


            
#             year_counts = {}
#             for visit in self.Total_visits:
#                 year = visit.split('-')[0]
#                 year_counts[year] = year_counts.get(year, 0) + 1

#             # print("Total visits:", self.Total_visits)
#             # print("Year-wise visit counts:", year_counts)
#             # print("Total visits count:", len(self.Total_visits))
#             self.year_wise_visits = year_counts
#             self.Total_visits1 = len(self.Total_visits)

#             # print(self.Total_visits)
#             # print("Total visits count:", len(self.Total_visits))

#             if self.Academic_visits:
#                 self.Academic_visits = self.Academic_visits.lstrip('0') or '0'
#             # self.Tr_Amount=self.Site_distance_travelled * 3
#             # other=TR_Data.objects.filter(Emp_ID=self.Emp_ID,Visit=self.visit).first()
#             # if other:
#             #     self.Other_Amount=other.Other_Amount1+other.Other_Amount2+other.Other_Amount3
#             # self.Total_Amount=self.Other_Amount+self.Tr_Amount
#         super().save(*args, **kwargs)

# class Sales(models.Model):
#     Emp_No=models.CharField(max_length = 100,null = True,blank = True)
#     Manager_Remarks = models.CharField(max_length = 100,null = True,blank = True)
#     Prospect_Status = models.CharField(max_length = 100,null = True,blank = True)
#     Timestamp = models.DateTimeField(auto_now_add=True)
#     Visit_Date=models.DateField(null=True,blank=True)
#     Sales_Executive_Name = models.CharField(max_length = 100,null = True,blank = True)
#     Lead_Type = models.CharField(max_length = 100,null = True,blank = True)
#     Company_Name = models.CharField(max_length = 100,null = True,blank = True)
#     Customer_Address = models.TextField(null = True,blank = True)
#     Email = models.CharField(max_length = 100,null = True,blank = True)
#     Customer_Contact_Name = models.CharField(max_length = 100,null = True,blank = True)
#     Customer_Contact_Number = models.BigIntegerField(null = True,blank = True)
#     Type_of_visit = models.CharField(max_length = 100,null =True,blank = True)
#     Customer_type = models.CharField(max_length = 100,null = True,blank = True)
#     Working_segment = models.CharField(max_length = 100,null = True,blank = True)
#     Cross_selling = models.CharField(max_length=100,null=True, blank=True)
#     Requirement = models.CharField(max_length = 100,null = True,blank = True)
#     Sales_requirement_yes_mention_time_period = models.CharField(max_length = 100,null = True,blank = True)
#     Time_period_others=models.CharField(max_length = 100,null = True,blank = True)
#     Equipment_model= models.CharField(max_length = 100,null = True,blank = True)
#     Conversion_status= models.CharField(max_length = 100,null = True,blank = True)
#     Order_loss_to_whom= models.CharField(max_length = 100,null = True,blank = True)
#     Order_loss_Remarks= models.CharField(max_length = 100,null = True,blank = True)
#     Customer_remarks = models.TextField(null=True,blank=True)
#     Mode_of_meeting= models.CharField(max_length = 100,null = True,blank = True)
#     Branch= models.CharField(max_length = 100,null = True,blank = True)
#     Division= models.CharField(max_length = 100,null = True,blank = True)
#     # Sub_division = models.CharField(max_length = 100,null = True,blank = True)
#     Site_distance_travelled = models.BigIntegerField(default=0)
#     District = models.CharField(max_length = 100,null = True,blank = True)
#     Project_details = models.CharField(max_length = 100,null = True,blank = True)
#     Sub_contracts_customer_name = models.CharField(max_length = 100,null = True,blank = True)
#     Upcoming_project= models.CharField(max_length = 100,null = True,blank = True)
#     From_Pv=models.CharField(max_length=100,null=True,blank=True)
#     To_Pv=models.CharField(max_length=100,null=True,blank=True)
#     Mode_Of_Travel_Pv=models.CharField(max_length=100,null=True,blank=True)
#     Any_Other_Mode_Of_Travel_Pv=models.CharField(max_length=100,null=True,blank=True)
#     visit=models.CharField(max_length=100,null=True,blank=True)
#     Total_visits = []
#     Academic_visits = models.CharField(max_length = 100,null = True,blank = True)
#     year_wise_visits = models.CharField(max_length = 100,null = True,blank = True)
#     Total_visits1 = models.CharField(max_length = 100,null = True,blank = True)
#     Machine = models.JSONField(null=True, blank=True)
#     Location_Image = models.FileField(upload_to='Sales/',null=True,blank=True)
#     Call_Type = models.CharField(max_length=100,null=True,blank=True)
#     Form_Name = models.CharField(max_length=100,default="Sales")
#     Month=models.CharField(max_length=100,null=True,blank=True)
#     Year=models.CharField(max_length=100,null=True,blank=True)
#     # Other_Amount1=models.BigIntegerField(default=0)
#     # Other_Amount1_Name=models.CharField(max_length=100,null=True,blank=True)
#     # Other_Amount2=models.BigIntegerField(default=0)
#     # Other_Amount2_Name=models.CharField(max_length=100,null=True,blank=True)
#     # Other_Amount3=models.BigIntegerField(default=0)
#     # Other_Amount3_Name=models.CharField(max_length=100,null=True,blank=True)
#     # Other_Amount=models.BigIntegerField(default=0)
#     # Tr_Amount=models.BigIntegerField(default=0)
#     # Total_Amount=models.BigIntegerField(default=0)


    
    
#     def save(self, *args, **kwargs):
#         off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         self.Division=off_info.Division
#         if self.Visit_Date:
#             self.Month = self.Visit_Date.strftime('%B')
#             self.Year = self.Visit_Date.strftime('%Y')
#         if not self.visit:  # Only increment if the visit field is not already set
#             latest_sales = Sales.objects.filter(Emp_No=self.Emp_No).order_by('-visit').first()
#             if latest_sales and '-' in latest_sales.visit:
#                 # Extracting the visit number without considering the year and month
#                 visit_parts = latest_sales.visit.split('-')
#                 if len(visit_parts) == 3:
#                     last_visit_year, last_visit_month, last_visit_number = visit_parts
#                     last_visit_number = int(last_visit_number) + 1
#                 else:
#                     last_visit_number = 1
#             else:
#                 last_visit_number = 1

#             # Get the year and month from the Visited_Date
#             visit_year = self.Visit_Date.year
#             visit_month = self.Visit_Date.month

#             # Check if the current month is April (4)
#             if visit_month >= 4:
#                 # If the previous month was March (3), reset last_visit_number to 0 and move it to total_visits
#                 if latest_sales and latest_sales.Visit_Date.month == 3:
#                     last_visit_number = 1
#                 else:
#                     int(last_visit_number)+1 
            
#             self.visit = f"V{visit_year}-{visit_month:02}-{last_visit_number:04}"  # Use nine digits for the visit number
#             self.Total_visits.append(self.visit)
#             # print("Total visits:", self.Total_visits)
#             academic = []
#             last_element = None
#             for visit  in self.Total_visits:
#                 last_number = visit.split('-')[-1]
#                 if last_element is not None and int(last_number) == 1:
#                     academic.append(last_element)
#                 last_element = last_number
                
#             # print(academic)
#             if academic:
#                 last_academic_value = academic[-1]
#                 self.Academic_visits = last_academic_value
#                 # print("academic visits:",last_academic_value)


            
#             year_counts = {}
#             for visit in self.Total_visits:
#                 year = visit.split('-')[0]
#                 year_counts[year] = year_counts.get(year, 0) + 1

#             # print("Total visits:", self.Total_visits)
#             # print("Year-wise visit counts:", year_counts)
#             # print("Total visits count:", len(self.Total_visits))
#             self.year_wise_visits = year_counts
#             self.Total_visits1 = len(self.Total_visits)

#             # print(self.Total_visits)
#             # print("Total visits count:", len(self.Total_visits))

#             if self.Academic_visits:
#                 self.Academic_visits = self.Academic_visits.lstrip('0') or '0'
#             # self.Tr_Amount=self.Site_distance_travelled * 3
#             # self.Other_Amount=self.Other_Amount1+self.Other_Amount2+self.Other_Amount3
#             # self.Total_Amount=self.Tr_Amount+self.Other_Amount
#         try:
#             data = TR_Data.objects.create(
#                 Emp_No=self.Emp_No,
#                 Visit=self.visit,
#                 Form_Name=self.Form_Name,
#                 Site_Distance_Travelled=self.Site_distance_travelled
#             )
#             # print(f"TR_Data instance created: {data}")
#         except Exception as e:
#             print(f"Error creating TR_Data: {e}")
#         super().save(*args, **kwargs)

class Sales(models.Model):
    Emp_No=models.CharField(max_length = 100,null = True,blank = True)
    Manager_Remarks = models.CharField(max_length = 100,null = True,blank = True)
    Prospect_Status = models.CharField(max_length = 100,null = True,blank = True)
    # Timestamp = models.DateTimeField(auto_now_add=True)
    Timestamp = models.CharField(max_length = 100,null = True,blank = True)
    Visit_Date=models.DateField(default = date.today)
    # Visit_Date=models.DateField(null=True,blank=True)
    Sales_Executive_Name = models.CharField(max_length = 100,null = True,blank = True)
    Lead_Type = models.CharField(max_length = 100,null = True,blank = True)
    Company_Name = models.CharField(max_length = 100,null = True,blank = True)
    Customer_Address = models.TextField(null = True,blank = True)
    Email = models.CharField(max_length = 100,null = True,blank = True)
    Customer_Contact_Name = models.CharField(max_length = 100,null = True,blank = True)
    Customer_Contact_Number = models.BigIntegerField(null = True,blank = True)
    Type_of_visit = models.CharField(max_length = 100,null =True,blank = True)
    Customer_type = models.CharField(max_length = 100,null = True,blank = True)
    Working_segment = models.CharField(max_length = 100,null = True,blank = True)
    Cross_selling = models.CharField(max_length=100,null=True, blank=True)
    Requirement = models.CharField(max_length = 100,null = True,blank = True)
    Sales_requirement_yes_mention_time_period = models.CharField(max_length = 100,null = True,blank = True)
    Time_period_others=models.CharField(max_length = 100,null = True,blank = True)
    Equipment_model= models.CharField(max_length = 100,null = True,blank = True)
    Conversion_status= models.CharField(max_length = 100,null = True,blank = True)
    Order_loss_to_whom= models.CharField(max_length = 100,null = True,blank = True)
    Order_loss_Remarks= models.CharField(max_length = 100,null = True,blank = True)
    Customer_remarks = models.TextField(null=True,blank=True)
    Mode_of_meeting= models.CharField(max_length = 100,null = True,blank = True)
    Branch= models.CharField(max_length = 100,null = True,blank = True)
    Division= models.CharField(max_length = 100,null = True,blank = True)
    # Sub_division = models.CharField(max_length = 100,null = True,blank = True)
    Site_distance_travelled = models.BigIntegerField(default=0)
    District = models.CharField(max_length = 100,null = True,blank = True)
    Project_details = models.CharField(max_length = 100,null = True,blank = True)
    Sub_contracts_customer_name = models.CharField(max_length = 100,null = True,blank = True)
    Upcoming_project= models.CharField(max_length = 100,null = True,blank = True)
    From_Pv=models.CharField(max_length=100,null=True,blank=True)
    To_Pv=models.CharField(max_length=100,null=True,blank=True)
    Mode_Of_Travel_Pv=models.CharField(max_length=100,null=True,blank=True)
    Any_Other_Mode_Of_Travel_Pv=models.CharField(max_length=100,null=True,blank=True)
    visit=models.CharField(max_length=100,null=True,blank=True)
    Total_visits = []
    Academic_visits = models.CharField(max_length = 100,null = True,blank = True)
    year_wise_visits = models.CharField(max_length = 100,null = True,blank = True)
    Total_visits1 = models.CharField(max_length = 100,null = True,blank = True)
    Machine = models.JSONField(null=True, blank=True)
    Location_Image = models.FileField(upload_to='Sales/',null=True,blank=True)
    Call_Type = models.CharField(max_length=100,null=True,blank=True)
    Form_Name = models.CharField(max_length=100,default="Sales")
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    # Tr_Status=models.CharField(max_length=100,default="No")
    Assigned_Emp_No=models.JSONField(blank=True, default=list)
    Lattitude=models.CharField(max_length=100,null=True,blank=True)
    Longitude=models.CharField(max_length=100,null=True,blank=True)
    Status_Tr=models.BooleanField(max_length=100,default="False")
    Lead_From=models.CharField(max_length=100,null=True,blank=True)
    Quotation=models.JSONField(null=True, blank=True)
    Lso=models.JSONField(null=True, blank=True)
    Invoice=models.JSONField(null=True, blank=True)
    Discussion_Start=models.TextField(null=True,blank=True)
    Discussion_End=models.TextField(null=True,blank=True)
    Start_Latitude=models.CharField(max_length=100,null=True,blank=True)
    Start_Longitude=models.CharField(max_length=100,null=True,blank=True)
    End_Latitude=models.CharField(max_length=100,null=True,blank=True)
    End_Longitude=models.CharField(max_length=100,null=True,blank=True)
    Lead_ID = models.CharField(max_length=100,null=True,blank=True)
    Auto_Remark=models.CharField(max_length=100,null=True,blank=True) 
    End_TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Start_TimeStamp=models.CharField(max_length=100,null=True,blank=True)
    Row_Status = models.CharField(max_length=100,default="Active")
    Row_Status_Remarks =models.CharField(max_length=100,null=True,blank=True)

    # Other_Amount1=models.BigIntegerField(default=0)
    # Other_Amount1_Name=models.CharField(max_length=100,null=True,blank=True)
    # Other_Amount2=models.BigIntegerField(default=0)
    # Other_Amount2_Name=models.CharField(max_length=100,null=True,blank=True)
    # Other_Amount3=models.BigIntegerField(default=0)
    # Other_Amount3_Name=models.CharField(max_length=100,null=True,blank=True)
    # Other_Amount=models.BigIntegerField(default=0)
    # Tr_Amount=models.BigIntegerField(default=0)
    # Total_Amount=models.BigIntegerField(default=0)
    
    def save(self, *args, **kwargs):
        if self.Form_Name == "Sales" and not self.Lead_ID:
            print(f"[ERROR] Form_Name is 'Sales' but Lead_ID is missing. Skipping save for Emp_No {self.Emp_No}.")
            return
        # if self.Visit_Date and self.Emp_No:
        #     visit_info = Visits_Info.objects.filter(Date=self.Visit_Date, Emp_No=self.Emp_No).first()
        #     if visit_info:  
        #         visit_info.Emp_Status = "Filled"
        #         visit_info.save()
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        self.Division=off_info.Division
        self.Branch=off_info.Branch
        if self.Visit_Date:
            self.Month = self.Visit_Date.strftime('%B')
            self.Year = self.Visit_Date.strftime('%Y')
        if not self.pk:
            self.Start_TimeStamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            
        if not self.visit:
            latest_sales = Sales.objects.filter(Emp_No=self.Emp_No).order_by('-visit').first()
            if latest_sales and '-' in latest_sales.visit:
                visit_parts = latest_sales.visit.split('-')
                if len(visit_parts) == 4:
                    last_visit_year, last_visit_month,Last_Emp_No, last_visit_number = visit_parts
                    last_visit_number = int(last_visit_number) + 1
                else:
                    last_visit_number = 1
            else:
                last_visit_number = 1

            visit_year = self.Visit_Date.year
            visit_month = self.Visit_Date.month


            if visit_month >= 4:

                if latest_sales and latest_sales.Visit_Date.month == 3:
                    last_visit_number = 1
                else:
                    int(last_visit_number)+1 
            
            self.visit = f"V{visit_year}-{visit_month:02}-{self.Emp_No}-{last_visit_number:04}" 
            self.Total_visits.append(self.visit)

            academic = []
            last_element = None
            for visit  in self.Total_visits:
                last_number = visit.split('-')[-1]
                if last_element is not None and int(last_number) == 1:
                    academic.append(last_element)
                last_element = last_number
                

            if academic:
                last_academic_value = academic[-1]
                self.Academic_visits = last_academic_value
                print("academic visits:",last_academic_value)


            
            year_counts = {}
            for visit in self.Total_visits:
                year = visit.split('-')[0]
                year_counts[year] = year_counts.get(year, 0) + 1


            self.year_wise_visits = year_counts
            self.Total_visits1 = len(self.Total_visits)



            if self.Academic_visits:
                self.Academic_visits = self.Academic_visits.lstrip('0') or '0'
        tr_data_exists = TR_Data.objects.filter(Emp_No=self.Emp_No, Visit=self.visit).exists()
        if self.Lead_Type in ["Old Lead Follow Up", "Assigned Leads","New Lead Enquiry"]:
            self.Auto_Remark=f"Went on a sales visit {self.visit}"
        # if self.Tr_Status == "Yes":
        # if self.Status_Tr is True:
        if self.Status_Tr is True and self.Row_Status == "Active":
            if self.Mode_of_meeting=="Person Visit" and not tr_data_exists:
                emp_details = office_details_emp.objects.get(Emp_No=self.Emp_No)
                try:
                    data = TR_Data.objects.create(
                        Emp_No=self.Emp_No,
                        Visit=self.visit,
                        Form_Name=self.Form_Name,
                        Site_Distance_Travelled=self.Site_distance_travelled,
                        Employee_division=emp_details.Division,
                        Employee_department=emp_details.Department,
                        Employee_designation=emp_details.Designation,
                        Branch=emp_details.Branch,
                        Customer_Name=self.Company_Name,
                        Emp_Name=emp_details.Emp_Name,
                        Visit_Date=self.Visit_Date,
                        Start_From=self.From_Pv,
                        End_At=self.To_Pv
                    )
                    print(f"TR_Data instance created: {data}")
                except Exception as e:
                    print(f"Error creating TR_Data: {e}")
        self.Timestamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # if self.Tr_Status == "No":
        if self.Status_Tr is False:
            if self.Assigned_Emp_No:
                ofc_details = office_details_emp.objects.get(Emp_No=self.Emp_No)
                for idx, emp_no in enumerate(self.Assigned_Emp_No, start=1):
                    try:
                        emps_details = office_details_emp.objects.get(Emp_No=emp_no)
                        sales_visit_with_count = f"{self.visit}-{idx}"
                        data = Assign_Opportunity.objects.create(
                            Sales_Visit = sales_visit_with_count,
                            Updated_Emp_Name=ofc_details.Emp_Name,
                            Updated_Emp_No=ofc_details.Emp_No,
                            Assign_Emp_Name=emps_details.Emp_Name,
                            Assign_Emp_No=emps_details.Emp_No
                        )
                        print(f"Assign_Opportunity instance created: {data}")
                    except office_details_emp.DoesNotExist:
                        print(f"Error: Employee with Emp_No {emp_no} does not exist.")
                    except Exception as e:
                        print(f"Error creating Assign_Opportunity for Emp_No {emp_no}: {e}")
        # if self.Tr_Status == "No":
        # if self.Status_Tr is False:
        #     if self.Assigned_Emp_No:
        #         office_details = office_details_emp.objects.get(Emp_No=self.Emp_No)
        #         for idx, emp_no in enumerate(self.Assigned_Emp_No, start=1):
        #             try:
        #                 employee_details = office_details_emp.objects.get(Emp_No=emp_no)
        #                 division = employee_details.Division.upper()
        #                 sales_visit_with_count = f"{self.visit}-{idx}"
        #                 machine_values = []
        #                 if self.Machine and division in self.Machine:
        #                     machine_values = self.Machine[division]
        #                 data=Lead_Opportunity.objects.create(
        #                     Lead_Name = machine_values,
        #                     Sales_Visit = sales_visit_with_count,
        #                     Description = self.Customer_remarks,
        #                     Coustomer_segment = self.Working_segment,
        #                     Customer_Name = self.Company_Name,
        #                     Customer_Address = self.Customer_Address,
        #                     Contact_Person = self.Customer_Contact_Name,
        #                     Contact_Phone = self.Customer_Contact_Number,
        #                     Division = employee_details.Division,
        #                     Created_Emp_Name = office_details.Emp_Name,
        #                     Created_Emp_No = self.Emp_No,
        #                     Product_Status = "Lead",
        #                     Status = "Lead"

        #                 )
        #                 print(f"Lead_Opportunity instance created: {data}")
        #             except office_details_emp.DoesNotExist:
        #                 print(f"Error: Employee with Emp_No {emp_no} does not exist.")
        #             except Exception as e:
        #                 print(f"Error creating Lead_Opportunity for Emp_No {emp_no}: {e}")
        super().save(*args, **kwargs)
@receiver(post_save, sender=Sales)
def capture_updated_visit_info(sender, instance, **kwargs):
    # Find all Visits_Info for this employee
    visit_infos = Visits_Info.objects.filter(Emp_No=instance.Emp_No)

    for visit_info in visit_infos:
        # For each visit_info, check if Sales exists for that date
        sales_exists = Sales.objects.filter(
            Visit_Date=visit_info.Date,
            Emp_No=visit_info.Emp_No
        ).exists()

        if sales_exists and visit_info.Emp_Status != "Filled":
            visit_info.Emp_Status = "Filled"
            visit_info.save()

# class Tr_info(models.Model):
#     Emp_No=models.CharField(max_length = 100,null = True,blank = True)
#     visit=models.CharField(max_length=100,null=True,blank=True)
#     Site_distance_travelled=models.BigIntegerField(default=0)
#     Other_Amount1=models.BigIntegerField(default=0)
#     Other_Amount1_Name=models.CharField(max_length=100,null=True,blank=True)
#     Other_Amount2=models.BigIntegerField(default=0)
#     Other_Amount2_Name=models.CharField(max_length=100,null=True,blank=True)
#     Other_Amount3=models.BigIntegerField(default=0)
#     Other_Amount3_Name=models.CharField(max_length=100,null=True,blank=True)
#     Other_Amount=models.BigIntegerField(default=0)
#     Tr_Amount=models.BigIntegerField(default=0)
#     Total_Amount=models.BigIntegerField(default=0)
#     RM_Status=models.CharField(max_length=100,null=True,blank=True)
#     Send_SM=models.CharField(max_length=100,null=True,blank=True)
#     SM_Status=models.CharField(max_length=100,null=True,blank=True)
#     Send_BH=models.CharField(max_length=100,null=True,blank=True)
#     BH_Status=models.CharField(max_length=100,null=True,blank=True)
#     Division=models.CharField(max_length=100,null=True,blank=True)
#     Approved_Amount_RM=models.CharField(max_length=100,null=True,blank=True)
#     Approved_Amount_SM=models.CharField(max_length=100,null=True,blank=True)
#     Approved_Amount_BH=models.CharField(max_length=100,null=True,blank=True)
#     Remarks_RM=models.CharField(max_length=100,null=True,blank=True)
#     Remarks_SM=models.CharField(max_length=100,null=True,blank=True)
#     Remarks_BH=models.CharField(max_length=100,null=True,blank=True)

#     # def save(self, *args, **kwargs):    
#     #     Sales_Data = Sales.objects.filter(Emp_ID=self.Emp_ID, visit=self.visit).first()
#     #     if Sales_Data:
#     #         self.Site_distance_travelled = Sales_Data.Site_distance_travelled
#     #     self.Tr_Amount = self.Site_distance_travelled * 3
#     #     try:
#     #         self.Other_Amount = int(self.Other_Amount1) + int(self.Other_Amount2) + int(self.Other_Amount3)
#     #     except (TypeError, ValueError):
#     #         # Handle the case where one of the fields is not a valid integer
#     #         self.Other_Amount = 0  # Or handle it in a way suitable for your application
#     #     self.Total_Amount = self.Tr_Amount + self.Other_Amount
#     #     super().save(*args, **kwargs)

#     def save(self, *args, **kwargs):
#         Sales_Data=Sales.objects.filter(Emp_No=self.Emp_No,visit=self.visit).first()
#         if Sales_Data:
#             self.Site_distance_travelled=Sales_Data.Site_distance_travelled
#         self.Tr_Amount=self.Site_distance_travelled * 3
#         self.Other_Amount = int(self.Other_Amount1) + int(self.Other_Amount2) + int(self.Other_Amount3)
#         self.Total_Amount=self.Tr_Amount+self.Other_Amount
#         super().save(*args, **kwargs)

class Tr_info(models.Model):
    Emp_No=models.CharField(max_length = 100,null = True,blank = True)
    visit=models.CharField(max_length=100,null=True,blank=True)
    Site_distance_travelled_manual=models.BigIntegerField(default=0)
    Site_distance_travelled_auto=models.BigIntegerField(default=0)
    Other_Amount1=models.BigIntegerField(default=0)
    Other_Amount1_Name=models.CharField(max_length=100,null=True,blank=True)
    Other_Amount1_Attachment=models.FileField(upload_to='TrInfo/',null=True,blank=True)
    Other_Amount2=models.BigIntegerField(default=0)
    Other_Amount2_Name=models.CharField(max_length=100,null=True,blank=True)
    Other_Amount2_Attachment=models.FileField(upload_to='TrInfo/',null=True,blank=True)
    Other_Amount3=models.BigIntegerField(default=0)
    Other_Amount3_Name=models.CharField(max_length=100,null=True,blank=True)
    Other_Amount3_Attachment=models.FileField(upload_to='TrInfo/',null=True,blank=True)
    Other_Amount4=models.BigIntegerField(default=0)
    Other_Amount4_Name=models.CharField(max_length=100,null=True,blank=True)
    Other_Amount4_Attachment=models.FileField(upload_to='TrInfo/',null=True,blank=True)
    Other_Amount=models.BigIntegerField(default=0)
    Tr_Amount_Manual=models.BigIntegerField(default=0)
    Tr_Amount_Auto=models.BigIntegerField(default=0)
    Total_Amount_Manual=models.BigIntegerField(default=0)
    Total_Amount_Auto=models.BigIntegerField(default=0)
    RM_Status=models.CharField(max_length=100,null=True,blank=True)
    Send_SM=models.CharField(max_length=100,null=True,blank=True)
    SM_Status=models.CharField(max_length=100,null=True,blank=True)
    Send_BH=models.CharField(max_length=100,null=True,blank=True)
    BH_Status=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Approved_Amount_RM=models.CharField(max_length=100,null=True,blank=True)
    Approved_Amount_SM=models.CharField(max_length=100,null=True,blank=True)
    Approved_Amount_BH=models.CharField(max_length=100,null=True,blank=True)
    Remarks_RM=models.CharField(max_length=100,null=True,blank=True)
    Remarks_SM=models.CharField(max_length=100,null=True,blank=True)
    Remarks_BH=models.CharField(max_length=100,null=True,blank=True)


    def save(self, *args, **kwargs):
        emp_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        self.Division=emp_info.division
        Service_Data=Sspl_Visit.objects.filter(Emp_No=self.Emp_No,visit=self.visit).first()
        if Service_Data:
            self.Site_distance_travelled_manual=Service_Data.Manual_Distance
            self.Site_distance_travelled_auto=Service_Data.Distance
        self.Tr_Amount_Manual=round(self.Site_distance_travelled_manual * 2.75)
        self.Tr_Amount_Auto=round(self.Site_distance_travelled_auto * 2.75)
        self.Other_Amount = round(int(self.Other_Amount1) + int(self.Other_Amount2) + int(self.Other_Amount3) + int(self.Other_Amount4))
        self.Total_Amount_Manual=round(self.Tr_Amount_Manual+self.Other_Amount)
        self.Total_Amount_Auto=round(self.Tr_Amount_Auto+self.Other_Amount)
        super().save(*args, **kwargs)


class Service(models.Model):
    Emp_No=models.CharField(max_length = 100,null = True,blank = True)
    Name=models.CharField(max_length = 100,null = True,blank = True)
    Timestamp = models.CharField(max_length = 100,null = True,blank = True)
    Service_engineer_name_employee_no= models.CharField(max_length = 100,null = True,blank = True)
    Branch= models.CharField(max_length = 100,null = True,blank = True)
    Call_ticket_no= models.BigIntegerField(null = True,blank = True)
    AttendedDate= models.DateField(null=True,blank=True)
    Customer_name= models.CharField(max_length = 100,null = True,blank = True)
    Machine_model= models.CharField(max_length = 100,null = True,blank = True)
    Machine_serial_number = models.BigIntegerField(null = True,blank = True)
    Machine_model= models.CharField(max_length = 100,null = True,blank = True)
    Engine_model= models.CharField(max_length = 100,null = True,blank = True)
    Engine_serial_number= models.BigIntegerField(null = True,blank = True)
    SMR= models.CharField(max_length = 100,null = True,blank = True)
    Problem= models.CharField(max_length = 100,null = True,blank = True)
    Types_of_Service= models.CharField(max_length = 100,null = True,blank = True)
    Machine_location= models.CharField(max_length = 100,null = True,blank = True)
    Contact_person_name= models.CharField(max_length = 100,null = True,blank = True)
    Contact_person_number= models.BigIntegerField(null = True,blank = True)
    Operator_name= models.CharField(max_length = 100,null = True,blank = True)
    Operator_number= models.BigIntegerField(null = True,blank = True)
    Condition_of_machine= models.CharField(max_length = 100,null = True,blank = True)
    Complaint_status= models.CharField(max_length = 100,null = True,blank = True)
    Parts_requirement= models.CharField(max_length = 100,null = True,blank = True)
    Operator_qualification= models.CharField(max_length = 100,null = True,blank = True)
    Operator_experience= models.CharField(max_length = 100,null = True,blank = True)
    Operator_DOB= models.DateField(default = date.today)
    Operator_Anniversary_date=  models.DateField(default = date.today)
    Latitude_and_longitude = models.CharField(max_length = 100,null = True,blank = True)
    Complaint= models.CharField(max_length = 100,null = True,blank = True)
    Distnce_travelled= models.FloatField(null = True,blank = True)
    Tr_amount= models.FloatField(null = True,blank = True)
    SE_branch= models.CharField(max_length = 100,null = True,blank = True)
    Machine_state= models.CharField(max_length = 100,null = True,blank = True)

class Day_Login(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Start_Date=models.DateField(null=True,blank=True)
    # Start_From=models.CharField(max_length=100,null=True,blank=True)
    # Start_To=models.CharField(max_length=100,null=True,blank=True)
    # End_From=models.CharField(max_length=100,blank=True)
    # End_To=models.CharField(max_length=100,blank=True)



class Master_Part(models.Model):
    Part_No=models.CharField(max_length=100,null=True,blank=True)
    Desc=models.CharField(max_length=100,null=True,blank=True)
    Alias=models.CharField(max_length=100,null=True,blank=True)
    ltrs=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Category=models.CharField(max_length=100,null=True,blank=True)
    Category1=models.CharField(max_length=100,null=True,blank=True)
    Type=models.CharField(max_length=100,null=True,blank=True)
    Basic_Unit=models.CharField(max_length=100,null=True,blank=True)
    With_Effect_From=models.DateField(null=True,blank=True)
    CGST = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    SGST = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    IGST = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    HSN_Code=models.BigIntegerField(null=True,blank=True)
    Purchase_Price=models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Selling_Price=models.DecimalField(max_digits=10, decimal_places=2, null=True,blank=True)

class SalesRegister(models.Model):
    FYI = models.CharField(max_length=100,null = True,blank = True)
    Division = models.CharField(max_length=100,null = True,blank = True)
    StateName = models.CharField(max_length=100,null = True,blank = True)
    Document_No = models.CharField(max_length=100,null = True,blank = True)
    Date = models.DateField(default = date.today)
    Customer_Name = models.CharField(max_length=100, null=True, blank=True)
    GSTIN = models.CharField(max_length=100, null=True, blank=True)
    Branch = models.CharField(max_length=100, null=True, blank=True)
    Cost_Center = models.CharField(max_length=100, null=True, blank=True)
    Warehouse = models.CharField(max_length=100, null=True, blank=True)
    Part_No = models.CharField(max_length=100, null=True, blank=True)
    Description = models.CharField(max_length=100, null=True, blank=True)
    Quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # PF_Percent = models.FloatField(null = True,blank = True)  # Assuming P_F stands for Packing and Forwarding
    HIS_Percent = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    FRD_Percent = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Rate_Diff = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Discount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Final_Rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Taxable_Value = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Gross = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    CGST_Percentage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    CGST = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    SGST_Percentage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    SGST = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    IGST_Percentage = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    IGST = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    TCS = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Net = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Narration = models.CharField(max_length=255, null=True, blank=True)
    Payment_Mode = models.CharField(max_length=100, null=True, blank=True)
    POS = models.CharField(max_length=100, null=True, blank=True)
    Invoice_No = models.CharField(max_length=100, null=True, blank=True)
    Invoice_Date = models.DateField(null=True, blank=True)
    Code = models.CharField(max_length=100, null=True, blank=True)
    Ltrs1= models.IntegerField(null = True,blank = True)
    Customer_Order_No = models.CharField(max_length=100, null=True, blank=True)
    Customer_Order_Date = models.DateField(null=True, blank=True)
    TCS_New = models.CharField(max_length=100, null=True, blank=True)  # Assuming TCS stands for Tax Collected at Source
    IRN_Number = models.CharField(max_length=100, null=True, blank=True)  # Assuming IRN stands for Invoice Registration Number
    Ack_No = models.CharField(max_length=100, null=True, blank=True)  # Assuming Ack No is acknowledgement number
    Ack_Dt = models.DateField(null=True, blank=True)  # Assuming Ack Dt is acknowledgement date
    # QRCode = models.CharField(max_length = 100,null=True, blank=True)  # Assuming QRCode Links contain URLs
    Links = models.CharField(max_length = 100,null=True, blank=True)
    # Sales_Quote_No = models.CharField(max_length=100, null=True, blank=True)
    Sales_Quote_Date = models.DateField(default = date.today)
    # Sales_Head = models.CharField(max_length=100, null=True, blank=True)
    Sale_order_No = models.CharField(max_length=100, null=True, blank=True)
    Sale_order_Date = models.DateField(default = date.today)
    Group_Companies = models.CharField(max_length=100, null=True, blank=True)
    Catagory = models.CharField(max_length=100, null=True, blank=True)
    P_Catagory2 = models.CharField(max_length=100, null=True, blank=True)
    P_Class = models.CharField(max_length=100, null=True, blank=True)
    Brand = models.CharField(max_length=100, null=True, blank=True)
    Sale_Person_Name = models.CharField(max_length=100, null=True, blank=True)
    P_Rate_Avg = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  
    avg_rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    CSI_Code = models.CharField(max_length=100, null=True, blank=True)
    Region = models.CharField(max_length=100, null=True, blank=True)
    # Ltrs =  models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    # Total_Ltrs = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)

class PurchaseRegister(models.Model):
    # FYI = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default=date.today)
    Document_No = models.CharField(max_length=100, null=True, blank=True)
    Catagory = models.CharField(max_length=100, null=True, blank=True)
    PCatagory2 = models.CharField(max_length=100, null=True, blank=True)
    PClass = models.CharField(max_length=100, null=True, blank=True)
    Branch = models.CharField(max_length=100, null=True, blank=True)
    Warehouse = models.CharField(max_length=100, null=True, blank=True)
    Cost_Center = models.CharField(max_length=100, null=True, blank=True)
    Part_No = models.CharField(max_length = 100,null = True,blank = True)
    Description = models.CharField(max_length=1000, null=True, blank=True)
    Quantity = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Rate = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Gross = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Net = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    CDOC_PO_Ref = models.CharField(max_length=100, null=True, blank=True)
    Invoice_No = Narration = models.CharField(max_length=255, null=True, blank=True)
    Invoice_Date = models.DateField(default = date.today)
    Narration = models.CharField(max_length=255, null=True, blank=True)
    Name = models.CharField(max_length=255, null=True, blank=True)
class BalancePS(models.Model):
    From_Date = models.DateField(default = date.today)
    To_Date = models.DateField(default = date.today)
    Part_No = models.CharField(max_length = 100,null = True,blank = True )
    Desc=models.CharField(max_length = 100,null = True,blank = True )
    Open_Stock_Quantity= models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Open_Stock_ltrs = models.DecimalField(max_digits=20, decimal_places=2,default = 0)
    Open_Stock_Value= models.DecimalField(max_digits=20, decimal_places=2, null=True, blank=True)
    In_Stock_Quantity = models.DecimalField(max_digits=10, decimal_places=2,default = 0)
    In_Stock_ltrs = models.DecimalField(max_digits=20, decimal_places=2,default = 0)
    In_Stock_Value = models.DecimalField(max_digits=20, decimal_places=2, default = 0)
    In_Stock_Value_Year_Wise = models.JSONField(default=list)
    Out_Stock_Quantity = models.DecimalField(max_digits=10, decimal_places=2, default = 0)
    Out_Stock_ltrs = models.DecimalField(max_digits=20, decimal_places=2,default = 0)
    Out_Stock_Value = models.DecimalField(max_digits=20, decimal_places=2, default = 0)
    Out_Stock_Value_Year_Wise = models.JSONField(default=list)
    Profit = models.DecimalField(max_digits=20, decimal_places=2,default = 0)
    Balance_Stock_Quantity = models.DecimalField(max_digits=10, decimal_places=2, default = 0)
    Balance_Stock_ltrs = models.DecimalField(max_digits=20, decimal_places=2,default = 0)
    Balance_Stock_Value = models.DecimalField(max_digits=20, decimal_places=2, default = 0)
    Latest_Sale_Date=models.DateField(null=True,blank=True)
    Sale_Type=models.CharField(max_length=100,null=True,blank=True)
    ltrs=models.DecimalField(max_digits=20, decimal_places=2, default = 0)
    Category=models.CharField(max_length=100,null=True,blank=True)
    Category1=models.CharField(max_length=100,null=True,blank=True)
    # Total_Ltrs=models.DecimalField(max_digits=20, decimal_places=2, default = 0)
    def save(self, *args, **kwargs):
            if self.Part_No:
                part_master_ltrs_sum = Master_Part.objects.filter(Part_No=self.Part_No).aggregate(total_ltrs=Sum('ltrs'))['total_ltrs'] or 0
                self.ltrs = part_master_ltrs_sum
            else:
                part_master_ltrs_sum = Master_Part.objects.aggregate(total_ltrs=Sum('ltrs'))['total_ltrs'] or 0
                self.ltrs = part_master_ltrs_sum
            if self.From_Date and self.To_Date:
                # Determine the filter based on whether Part_No is specified
                part_filter = {'Date__lt': self.From_Date}
                if self.Part_No:
                    part_filter['Part_No'] = self.Part_No
                sales_quantity_before = SalesRegister.objects.filter(**part_filter).aggregate(total_quantity=Sum('Quantity'))['total_quantity'] or 0
                purchase_quantity_before = PurchaseRegister.objects.filter(**part_filter).aggregate(total_quantity=Sum('Quantity'))['total_quantity'] or 0
                self.Open_Stock_Quantity = abs(purchase_quantity_before + sales_quantity_before)
                self.Open_Stock_ltrs = self.ltrs * self.Open_Stock_Quantity

                open_stock_value = 0
                remaining_quantity = self.Open_Stock_Quantity
                purchases = PurchaseRegister.objects.filter(**part_filter).order_by('-Date')
                for purchase in purchases:
                    purchase_quantity = purchase.Quantity
                    if purchase_quantity <= remaining_quantity:
                        open_stock_value += purchase_quantity * purchase.Rate
                        remaining_quantity -= purchase_quantity
                    else:
                        open_stock_value += remaining_quantity * purchase.Rate
                        break

                self.Open_Stock_Value = open_stock_value

            if self.From_Date and self.To_Date:
                if self.Part_No:
                    sales_totals = SalesRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),Part_No=self.Part_No,).aggregate(total_quantity=Sum('Quantity'),total_gross=Sum('Gross'))
                    if sales_totals['total_quantity'] is not None:
                        self.Out_Stock_Quantity = sales_totals['total_quantity']
                        self.Out_Stock_ltrs = self.ltrs * self.Out_Stock_Quantity
                    sales_totals = SalesRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),Part_No=self.Part_No,Quantity__lt=0).aggregate(total_quantity=Sum('Quantity'),total_gross=Sum('Gross'))
                    sales_totals1 = SalesRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),Part_No=self.Part_No,Quantity__gt=0).aggregate(total_quantity=Sum('Quantity'),total_gross1=Sum('Gross'))
                    if sales_totals['total_gross'] is not None and sales_totals1 ['total_gross1'] is not None:
                        self.Out_Stock_Value = sales_totals['total_gross'] - sales_totals1['total_gross1']
                    elif sales_totals['total_gross'] :
                        self.Out_Stock_Value = sales_totals['total_gross']
                    purchase_totals = PurchaseRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),Part_No=self.Part_No,).aggregate(total_quantity=Sum('Quantity'),total_gross=Sum('Gross'))
                    if purchase_totals['total_quantity'] is not None:
                        self.In_Stock_Quantity = purchase_totals['total_quantity']
                        self.In_Stock_ltrs = self.ltrs * self.In_Stock_Quantity
                    if purchase_totals['total_gross'] is not None: 
                        self.In_Stock_Value = purchase_totals['total_gross']

                else:
                    sales_totals = SalesRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),).aggregate(total_quantity=Sum('Quantity'),total_gross=Sum('Gross'))
                    if sales_totals['total_quantity'] is not None:
                        self.Out_Stock_Quantity = sales_totals['total_quantity']
                        self.Out_Stock_ltrs = self.ltrs * self.Out_Stock_Quantity
                    sales_totals = SalesRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),Quantity__lt=0).aggregate(total_gross=Sum('Gross'))
                    sales_totals1 = SalesRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),Quantity__gt=0).aggregate(total_gross1=Sum('Gross'))
                    if sales_totals['total_gross'] is not None and  sales_totals1['total_gross1']is not None:
                        self.Out_Stock_Value = sales_totals['total_gross'] - sales_totals1['total_gross1']  

                
                    purchase_totals = PurchaseRegister.objects.filter(Date__range=(self.From_Date, self.To_Date),).aggregate(total_quantity=Sum('Quantity'),total_gross=Sum('Gross'))
                
                    if purchase_totals['total_quantity'] is not None:
                        self.In_Stock_Quantity = purchase_totals['total_quantity']
                        self.In_Stock_ltrs = self.ltrs * self.In_Stock_Quantity

                    if purchase_totals['total_gross'] is not None:
                        self.In_Stock_Value = purchase_totals['total_gross']
                        
                self.Profit = self.Out_Stock_Value - self.In_Stock_Value

                self.Balance_Stock_Quantity = abs(self.Open_Stock_Quantity + self.In_Stock_Quantity + self.Out_Stock_Quantity)
                self.Balance_Stock_ltrs = self.ltrs * self.Balance_Stock_Quantity

                if self.In_Stock_Quantity == 0 and self.In_Stock_Value == 0 and self.Out_Stock_Quantity == 0 and self.Out_Stock_Value == 0:
                    self.Balance_Stock_Value = self.Open_Stock_Value
                else:
                    balance_stock_value = 0
                    remaining_quantity = self.Balance_Stock_Quantity

                    if self.Part_No:
                        purchases = PurchaseRegister.objects.filter(Date__range=(self.From_Date, self.To_Date), Part_No=self.Part_No).order_by('-Date')
                        for purchase in purchases:
                            purchase_quantity = purchase.Quantity
                            purchase_rate = purchase.Rate

                            if purchase_quantity <= remaining_quantity:
                                balance_stock_value += purchase_quantity * purchase_rate
                                remaining_quantity -= purchase_quantity
                            else:
                                balance_stock_value += remaining_quantity * purchase_rate
                                break
                        self.Balance_Stock_Value = balance_stock_value
                    else:
                        balance_stock_value = 0
                        remaining_quantity = self.Balance_Stock_Quantity
                        if self.Part_No:
                            purchases = PurchaseRegister.objects.filter(Date__range=(self.From_Date, self.To_Date), Part_No=self.Part_No).order_by('-Date')
                        else:
                            purchases = PurchaseRegister.objects.filter(Date__range=(self.From_Date, self.To_Date)).order_by('-Date')
                        for purchase in purchases:
                            purchase_quantity = purchase.Quantity
                            purchase_rate = purchase.Rate

                            if purchase_quantity <= remaining_quantity:
                                balance_stock_value += purchase_quantity * purchase_rate
                                remaining_quantity -= purchase_quantity
                            else:
                                balance_stock_value += remaining_quantity * purchase_rate
                                break

                        self.Balance_Stock_Value = balance_stock_value
            


            super().save(*args,**kwargs)
class Temp_Joining_Report(models.Model):
    Candidate_ID=models.CharField(max_length=100,null=True,blank=True)
    First_Name=models.CharField(max_length=100,null=True,blank=True)
    Last_Name=models.CharField(max_length=100,null=True,blank=True)
    Mother_Name=models.CharField(max_length=100,null=True,blank=True)
    Religion=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Designation=models.CharField(max_length=100,blank=True)
    Department=models.CharField(max_length=100,blank=True)
    Personal_Number=models.BigIntegerField(null=True,blank=True)
    Alternate_Contact_Number=models.BigIntegerField(null=True,blank=True)
    Pan_No=models.CharField(max_length=100,null=True,blank=True)
    Personal_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    # Preferred_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    # Employee_Signature=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Branch=models.CharField(max_length=100,blank=True)
    Offical_Mail_ID=models.EmailField(max_length=100,blank=True)
    Hr_Coordinator_Name=models.CharField(max_length=100,blank=True)
    Reporting_manager=models.CharField(max_length=100,blank=True)
    Date=models.DateField(max_length=100,null=True,blank=True)
    Rolls=models.CharField(max_length=100,blank=True)
    # Name2=models.CharField(max_length=100,null=True,blank=True)
    Present_Address=models.CharField(max_length=100,null=True,blank=True)
    Telephone=models.BigIntegerField(null=True,blank=True)
    Email_IDS=models.EmailField(max_length=100,null=True,blank=True)
    Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
    Telephone1=models.BigIntegerField(null=True,blank=True)
    Email_IDS1=models.EmailField(max_length=100,null=True,blank=True)
    DOB=models.DateField(null=True,blank=True)
    Sex=models.CharField(max_length=100,null=True,blank=True)
    Driving_License_No=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_No=models.BigIntegerField(null=True,blank=True)
    Father_Name=models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Birth=models.CharField(max_length=100,null=True,blank=True)
    Marital_Status=models.CharField(max_length=100,null=True,blank=True)
    If_Married_Date_Of_Marriage=models.CharField(max_length=100,null=True,blank=True)
    Nationality=models.CharField(max_length=100,null=True,blank=True)
    Any_Physical_Disabilities=models.CharField(max_length=100,null=True,blank=True)
    If_Yes_Tick_The_Category=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree1=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address1=models.CharField(max_length=100,null=True,blank=True)
    subjects1=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization1=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing1=models.BigIntegerField(null=True,blank=True)
    Marks_percentage1=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree2=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address2=models.CharField(max_length=100,null=True,blank=True)
    subjects2=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization2=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing2=models.BigIntegerField(null=True,blank=True)
    Marks_percentage2=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree3=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address3=models.CharField(max_length=100,null=True,blank=True)
    subjects3=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization3=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing3=models.BigIntegerField(null=True,blank=True)
    Marks_percentage3=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree4=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address4=models.CharField(max_length=100,null=True,blank=True)
    subjects4=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization4=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing4=models.BigIntegerField(null=True,blank=True)
    Marks_percentage4=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree5=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address5=models.CharField(max_length=100,null=True,blank=True)
    subjects5=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization5=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing5=models.BigIntegerField(null=True,blank=True)
    Marks_percentage5=models.CharField(max_length=100,null=True,blank=True)
    sno1=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer1=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept1=models.CharField(max_length=100,null=True,blank=True)
    Period_From1=models.CharField(max_length=100,null=True,blank=True)
    Period_To1=models.CharField(max_length=100,null=True,blank=True)
    Period_Total1=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities1=models.CharField(max_length=100,null=True,blank=True)
    Salary1=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name1=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email1=models.EmailField(null=True,blank=True)
    Refernce_Mobile1=models.BigIntegerField(null=True,blank=True)
    sno2=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer2=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept2=models.CharField(max_length=100,null=True,blank=True)
    Period_From2=models.CharField(max_length=100,null=True,blank=True)
    Period_To2=models.CharField(max_length=100,null=True,blank=True)
    Period_Total2=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities2=models.CharField(max_length=100,null=True,blank=True)
    Salary2=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name2=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email2=models.EmailField(null=True,blank=True)
    Refernce_Mobile2=models.BigIntegerField(null=True,blank=True)
    sno3=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer3=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept3=models.CharField(max_length=100,null=True,blank=True)
    Period_From3=models.CharField(max_length=100,null=True,blank=True)
    Period_To3=models.CharField(max_length=100,null=True,blank=True)
    Period_Total3=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities3=models.CharField(max_length=100,null=True,blank=True)
    Salary3=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name3=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email3=models.EmailField(null=True,blank=True)
    Refernce_Mobile3=models.BigIntegerField(null=True,blank=True)
    sno4=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer4=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept4=models.CharField(max_length=100,null=True,blank=True)
    Period_From4=models.CharField(max_length=100,null=True,blank=True)
    Period_To4=models.CharField(max_length=100,null=True,blank=True)
    Period_Total4=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities4=models.CharField(max_length=100,null=True,blank=True)
    Salary4=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name4=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email4=models.EmailField(null=True,blank=True)
    Refernce_Mobile4=models.BigIntegerField(null=True,blank=True)
    # Name_Of_The_Employee=models.CharField(max_length=100,null=True,blank=True)
    # Employee_No=models.CharField(max_length=100,null=True,blank=True)
    # Desig_Dept=models.CharField(max_length=100,null=True,blank=True)
    # DOB1=models.CharField(max_length=100,null=True,blank=True)
    s_no1=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member1=models.CharField(max_length=100,null=True,blank=True)
    Relationship1=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth1=models.DateField(null=True,blank=True)
    Occupation1=models.CharField(max_length=100,null=True,blank=True)
    s_no2=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member2=models.CharField(max_length=100,null=True,blank=True)
    Relationship2=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth2=models.DateField(null=True,blank=True)
    Occupation2=models.CharField(max_length=100,null=True,blank=True)
    s_no3=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member3=models.CharField(max_length=100,null=True,blank=True)
    Relationship3=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth3=models.DateField(null=True,blank=True)
    Occupation3=models.CharField(max_length=100,null=True,blank=True)
    s_no4=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member4=models.CharField(max_length=100,null=True,blank=True)
    Relationship4=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth4=models.DateField(null=True,blank=True)
    Occupation4=models.CharField(max_length=100,null=True,blank=True)
    s_no5=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member5=models.CharField(max_length=100,null=True,blank=True)
    Relationship5=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth5=models.DateField(null=True,blank=True)
    Occupation5=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Relation=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Address=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Mobile_Number=models.BigIntegerField(null=True,blank=True)
    Employee_Blood_Group=models.CharField(max_length=100,null=True,blank=True)
    Allergic_To=models.CharField(max_length=100,null=True,blank=True)
    Blood_Pressure=models.CharField(max_length=100,null=True,blank=True)
    Sugar=models.CharField(max_length=100,null=True,blank=True)
    Eye_Sight=models.CharField(max_length=100,null=True,blank=True)
    # Eye_Sight_right=models.CharField(max_length=100,null=True,blank=True)
    Any_Major_illness=models.CharField(max_length=100,null=True,blank=True)
    Language1=models.CharField(max_length=100,null=True,blank=True)
    Read1=models.BooleanField(max_length=100,null=True,blank=True)
    Write1=models.BooleanField(max_length=100,null=True,blank=True)
    Speak1=models.BooleanField(max_length=100,null=True,blank=True)
    Language2=models.CharField(max_length=100,null=True,blank=True)
    Read2=models.BooleanField(max_length=100,null=True,blank=True)
    Write2=models.BooleanField(max_length=100,null=True,blank=True)
    Speak2=models.BooleanField(max_length=100,null=True,blank=True)
    Language3=models.CharField(max_length=100,null=True,blank=True)
    Read3=models.BooleanField(max_length=100,null=True,blank=True)
    Write3=models.BooleanField(max_length=100,null=True,blank=True)
    Speak3=models.BooleanField(max_length=100,null=True,blank=True)
    Passport_Size_Photos_Copies=models.CharField(max_length=100,null=True,blank=True)
    Academic_Certificate_Copies=models.CharField(max_length=100,null=True,blank=True)
    Pan_Card=models.CharField(max_length=100,null=True,blank=True)
    Professional_Exp_Proof_Certificates=models.CharField(max_length=100,null=True,blank=True)
    Present_Employment_Relieving_Letter=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_Card=models.CharField(max_length=100,null=True,blank=True)
    Address_Proof=models.CharField(max_length=100,null=True,blank=True)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    
class Joining_Report(models.Model):
    Candidate_ID=models.CharField(max_length=100,null=True,blank=True)
    First_Name=models.CharField(max_length=100,null=True,blank=True)
    Last_Name=models.CharField(max_length=100,null=True,blank=True)
    Mother_Name=models.CharField(max_length=100,null=True,blank=True)
    Religion=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Designation=models.CharField(max_length=100,blank=True)
    Department=models.CharField(max_length=100,blank=True)
    Personal_Number=models.BigIntegerField(null=True,blank=True)
    Alternate_Contact_Number=models.BigIntegerField(null=True,blank=True)
    Pan_No=models.CharField(max_length=100,null=True,blank=True)
    Personal_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    # Preferred_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    # Employee_Signature=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Branch=models.CharField(max_length=100,blank=True)
    Offical_Mail_ID=models.EmailField(max_length=100,blank=True)
    Hr_Coordinator_Name=models.CharField(max_length=100,blank=True)
    Reporting_manager=models.CharField(max_length=100,blank=True)
    Date=models.DateField(max_length=100,null=True,blank=True)
    Rolls=models.CharField(max_length=100,blank=True)
    # Name2=models.CharField(max_length=100,null=True,blank=True)
    Present_Address=models.CharField(max_length=100,null=True,blank=True)
    Telephone=models.BigIntegerField(null=True,blank=True)
    Email_IDS=models.EmailField(max_length=100,null=True,blank=True)
    Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
    Telephone1=models.BigIntegerField(null=True,blank=True)
    Email_IDS1=models.EmailField(max_length=100,null=True,blank=True)
    DOB=models.DateField(null=True,blank=True)
    Sex=models.CharField(max_length=100,null=True,blank=True)
    Driving_License_No=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_No=models.BigIntegerField(null=True,blank=True)
    Father_Name=models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Birth=models.CharField(max_length=100,null=True,blank=True)
    Marital_Status=models.CharField(max_length=100,null=True,blank=True)
    If_Married_Date_Of_Marriage=models.CharField(max_length=100,null=True,blank=True)
    Nationality=models.CharField(max_length=100,null=True,blank=True)
    Any_Physical_Disabilities=models.CharField(max_length=100,null=True,blank=True)
    If_Yes_Tick_The_Category=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree1=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address1=models.CharField(max_length=100,null=True,blank=True)
    subjects1=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization1=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing1=models.BigIntegerField(null=True,blank=True)
    Marks_percentage1=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree2=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address2=models.CharField(max_length=100,null=True,blank=True)
    subjects2=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization2=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing2=models.BigIntegerField(null=True,blank=True)
    Marks_percentage2=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree3=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address3=models.CharField(max_length=100,null=True,blank=True)
    subjects3=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization3=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing3=models.BigIntegerField(null=True,blank=True)
    Marks_percentage3=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree4=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address4=models.CharField(max_length=100,null=True,blank=True)
    subjects4=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization4=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing4=models.BigIntegerField(null=True,blank=True)
    Marks_percentage4=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree5=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address5=models.CharField(max_length=100,null=True,blank=True)
    subjects5=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization5=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing5=models.BigIntegerField(null=True,blank=True)
    Marks_percentage5=models.CharField(max_length=100,null=True,blank=True)
    sno1=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer1=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept1=models.CharField(max_length=100,null=True,blank=True)
    Period_From1=models.CharField(max_length=100,null=True,blank=True)
    Period_To1=models.CharField(max_length=100,null=True,blank=True)
    Period_Total1=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities1=models.CharField(max_length=100,null=True,blank=True)
    Salary1=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name1=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email1=models.EmailField(null=True,blank=True)
    Refernce_Mobile1=models.BigIntegerField(null=True,blank=True)
    sno2=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer2=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept2=models.CharField(max_length=100,null=True,blank=True)
    Period_From2=models.CharField(max_length=100,null=True,blank=True)
    Period_To2=models.CharField(max_length=100,null=True,blank=True)
    Period_Total2=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities2=models.CharField(max_length=100,null=True,blank=True)
    Salary2=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name2=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email2=models.EmailField(null=True,blank=True)
    Refernce_Mobile2=models.BigIntegerField(null=True,blank=True)
    sno3=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer3=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept3=models.CharField(max_length=100,null=True,blank=True)
    Period_From3=models.CharField(max_length=100,null=True,blank=True)
    Period_To3=models.CharField(max_length=100,null=True,blank=True)
    Period_Total3=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities3=models.CharField(max_length=100,null=True,blank=True)
    Salary3=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name3=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email3=models.EmailField(null=True,blank=True)
    Refernce_Mobile3=models.BigIntegerField(null=True,blank=True)
    sno4=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer4=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept4=models.CharField(max_length=100,null=True,blank=True)
    Period_From4=models.CharField(max_length=100,null=True,blank=True)
    Period_To4=models.CharField(max_length=100,null=True,blank=True)
    Period_Total4=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities4=models.CharField(max_length=100,null=True,blank=True)
    Salary4=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name4=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email4=models.EmailField(null=True,blank=True)
    Refernce_Mobile4=models.BigIntegerField(null=True,blank=True)
    # Name_Of_The_Employee=models.CharField(max_length=100,null=True,blank=True)
    # Employee_No=models.CharField(max_length=100,null=True,blank=True)
    # Desig_Dept=models.CharField(max_length=100,null=True,blank=True)
    # DOB1=models.CharField(max_length=100,null=True,blank=True)
    s_no1=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member1=models.CharField(max_length=100,null=True,blank=True)
    Relationship1=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth1=models.DateField(null=True,blank=True)
    Occupation1=models.CharField(max_length=100,null=True,blank=True)
    s_no2=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member2=models.CharField(max_length=100,null=True,blank=True)
    Relationship2=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth2=models.DateField(null=True,blank=True)
    Occupation2=models.CharField(max_length=100,null=True,blank=True)
    s_no3=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member3=models.CharField(max_length=100,null=True,blank=True)
    Relationship3=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth3=models.DateField(null=True,blank=True)
    Occupation3=models.CharField(max_length=100,null=True,blank=True)
    s_no4=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member4=models.CharField(max_length=100,null=True,blank=True)
    Relationship4=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth4=models.DateField(null=True,blank=True)
    Occupation4=models.CharField(max_length=100,null=True,blank=True)
    s_no5=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member5=models.CharField(max_length=100,null=True,blank=True)
    Relationship5=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth5=models.DateField(null=True,blank=True)
    Occupation5=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Relation=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Address=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Mobile_Number=models.BigIntegerField(null=True,blank=True)
    Employee_Blood_Group=models.CharField(max_length=100,null=True,blank=True)
    Allergic_To=models.CharField(max_length=100,null=True,blank=True)
    Blood_Pressure=models.CharField(max_length=100,null=True,blank=True)
    Sugar=models.CharField(max_length=100,null=True,blank=True)
    Eye_Sight=models.CharField(max_length=100,null=True,blank=True)
    # Eye_Sight_right=models.CharField(max_length=100,null=True,blank=True)
    Any_Major_illness=models.CharField(max_length=100,null=True,blank=True)
    Language1=models.CharField(max_length=100,null=True,blank=True)
    Read1=models.BooleanField(max_length=100,null=True,blank=True)
    Write1=models.BooleanField(max_length=100,null=True,blank=True)
    Speak1=models.BooleanField(max_length=100,null=True,blank=True)
    Language2=models.CharField(max_length=100,null=True,blank=True)
    Read2=models.BooleanField(max_length=100,null=True,blank=True)
    Write2=models.BooleanField(max_length=100,null=True,blank=True)
    Speak2=models.BooleanField(max_length=100,null=True,blank=True)
    Language3=models.CharField(max_length=100,null=True,blank=True)
    Read3=models.BooleanField(max_length=100,null=True,blank=True)
    Write3=models.BooleanField(max_length=100,null=True,blank=True)
    Speak3=models.BooleanField(max_length=100,null=True,blank=True)
    Passport_Size_Photos_Copies=models.CharField(max_length=100,null=True,blank=True)
    Academic_Certificate_Copies=models.CharField(max_length=100,null=True,blank=True)
    Pan_Card=models.CharField(max_length=100,null=True,blank=True)
    Professional_Exp_Proof_Certificates=models.CharField(max_length=100,null=True,blank=True)
    Present_Employment_Relieving_Letter=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_Card=models.CharField(max_length=100,null=True,blank=True)
    Address_Proof=models.CharField(max_length=100,null=True,blank=True)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        # if not self.pk:
        #     count = Joining_Report.objects.count()
        #     count += 1
        #     self.Serial_Number = f'SL{count}'
        # if self.Division in  ['Epiroc','Acil','Shell','LNT','Komatsu','OM','IT','Almanord','Tanishq','Cummins']:
        divisions = list(Master_Company_Division.objects.values_list('Company_Division', flat=True))

        if self.Division in divisions:
            if not Approved_Joining_Report.objects.filter(Candidate_ID=self.Candidate_ID).exists():
                try:
                    new_data =  Approved_Joining_Report.objects.create(
                        # Assign fields from Joining_Report instance to Approved_Joining_Report instance
                        Candidate_ID=self.Candidate_ID,
                        First_Name=self.First_Name,
                        Last_Name=self.Last_Name,
                        Mother_Name=self.Mother_Name,
                        Religion=self.Religion,
                        DOJ=self.DOJ,
                        Designation=self.Designation,
                        Department=self.Department,
                        Personal_Number=self.Personal_Number,
                        Alternate_Contact_Number=self.Alternate_Contact_Number,
                        Pan_No=self.Pan_No,
                        Personal_Mail_ID=self.Personal_Mail_ID,
                        Emp_No=self.Emp_No,
                        Company=self.Company,
                        Division=self.Division,
                        Branch=self.Branch,
                        Offical_Mail_ID=self.Offical_Mail_ID,  # Note the typo correction here
                        Hr_Coordinator_Name=self.Hr_Coordinator_Name,
                        Reporting_manager=self.Reporting_manager,
                        Date=self.Date,
                        Rolls=self.Rolls,
                        Present_Address=self.Present_Address,
                        Telephone=self.Telephone,
                        Email_IDS=self.Email_IDS,
                        Permanent_Address=self.Permanent_Address,
                        Telephone1=self.Telephone1,
                        Email_IDS1=self.Email_IDS1,
                        DOB=self.DOB,
                        Sex=self.Sex,
                        Driving_License_No=self.Driving_License_No,
                        Aadhar_No=self.Aadhar_No,
                        Father_Name=self.Father_Name,
                        Place_Of_Birth=self.Place_Of_Birth,
                        Marital_Status=self.Marital_Status,
                        If_Married_Date_Of_Marriage=self.If_Married_Date_Of_Marriage,
                        Nationality=self.Nationality,
                        Any_Physical_Disabilities=self.Any_Physical_Disabilities,
                        If_Yes_Tick_The_Category=self.If_Yes_Tick_The_Category,
                        Class_Degree1=self.Class_Degree1,
                        Board_University_Institution_Address1=self.Board_University_Institution_Address1,
                        subjects1=self.subjects1,
                        Area_Of_Specialization1=self.Area_Of_Specialization1,
                        Year_of_passing1=self.Year_of_passing1,
                        Marks_percentage1=self.Marks_percentage1,
                        Class_Degree2=self.Class_Degree2,
                        Board_University_Institution_Address2=self.Board_University_Institution_Address2,
                        subjects2=self.subjects2,
                        Area_Of_Specialization2=self.Area_Of_Specialization2,
                        Year_of_passing2=self.Year_of_passing2,
                        Marks_percentage2=self.Marks_percentage2,
                        Class_Degree3=self.Class_Degree3,
                        Board_University_Institution_Address3=self.Board_University_Institution_Address3,
                        subjects3=self.subjects3,
                        Area_Of_Specialization3=self.Area_Of_Specialization3,
                        Year_of_passing3=self.Year_of_passing3,
                        Marks_percentage3=self.Marks_percentage3,
                        Class_Degree4=self.Class_Degree4,
                        Board_University_Institution_Address4=self.Board_University_Institution_Address4,
                        subjects4=self.subjects4,
                        Area_Of_Specialization4=self.Area_Of_Specialization4,
                        Year_of_passing4=self.Year_of_passing4,
                        Marks_percentage4=self.Marks_percentage4,
                        Class_Degree5=self.Class_Degree5,
                        Board_University_Institution_Address5=self.Board_University_Institution_Address5,
                        subjects5=self.subjects5,
                        Area_Of_Specialization5=self.Area_Of_Specialization5,
                        Year_of_passing5=self.Year_of_passing5,
                        Marks_percentage5=self.Marks_percentage5,
                        sno1=self.sno1,
                        Name_Address_Of_The_Employer1=self.Name_Address_Of_The_Employer1,
                        Desig_Dept1=self.Desig_Dept1,
                        Period_From1=self.Period_From1,
                        Period_To1=self.Period_To1,
                        Period_Total1=self.Period_Total1,
                        Major_Responsibilities1=self.Major_Responsibilities1,
                        Salary1=self.Salary1,
                        Refernce_Name1=self.Refernce_Name1,
                        Refernce_Email1=self.Refernce_Email1,
                        Refernce_Mobile1=self.Refernce_Mobile1,
                        sno2=self.sno2,
                        Name_Address_Of_The_Employer2=self.Name_Address_Of_The_Employer2,
                        Desig_Dept2=self.Desig_Dept2,
                        Period_From2=self.Period_From2,
                        Period_To2=self.Period_To2,
                        Period_Total2=self.Period_Total2,
                        Major_Responsibilities2=self.Major_Responsibilities2,
                        Salary2=self.Salary2,
                        Refernce_Name2=self.Refernce_Name2,
                        Refernce_Email2=self.Refernce_Email2,
                        Refernce_Mobile2=self.Refernce_Mobile2,
                        sno3=self.sno3,
                        Name_Address_Of_The_Employer3=self.Name_Address_Of_The_Employer3,
                        Desig_Dept3=self.Desig_Dept3,
                        Period_From3=self.Period_From3,
                        Period_To3=self.Period_To3,
                        Period_Total3=self.Period_Total3,
                        Major_Responsibilities3=self.Major_Responsibilities3,
                        Salary3=self.Salary3,
                        Refernce_Name3=self.Refernce_Name3,
                        Refernce_Email3=self.Refernce_Email3,
                        Refernce_Mobile3=self.Refernce_Mobile3,
                        sno4=self.sno4,
                        Name_Address_Of_The_Employer4=self.Name_Address_Of_The_Employer4,
                        Desig_Dept4=self.Desig_Dept4,
                        Period_From4=self.Period_From4,
                        Period_To4=self.Period_To4,
                        Period_Total4=self.Period_Total4,
                        Major_Responsibilities4=self.Major_Responsibilities4,
                        Salary4=self.Salary4,
                        Refernce_Name4=self.Refernce_Name4,
                        Refernce_Email4=self.Refernce_Email4,
                        Refernce_Mobile4=self.Refernce_Mobile4,
                        s_no1=self.s_no1,
                        Name_of_Dependant_Family_Member1=self.Name_of_Dependant_Family_Member1,
                        Relationship1=self.Relationship1,
                        Date_Of_Birth1=self.Date_Of_Birth1,
                        Occupation1=self.Occupation1,
                        s_no2=self.s_no2,
                        Name_of_Dependant_Family_Member2=self.Name_of_Dependant_Family_Member2,
                        Relationship2=self.Relationship2,
                        Date_Of_Birth2=self.Date_Of_Birth2,
                        Occupation2=self.Occupation2,
                        s_no3=self.s_no3,
                        Name_of_Dependant_Family_Member3=self.Name_of_Dependant_Family_Member3,
                        Relationship3=self.Relationship3,
                        Date_Of_Birth3=self.Date_Of_Birth3,
                        Occupation3=self.Occupation3,
                        s_no4=self.s_no4,
                        Name_of_Dependant_Family_Member4=self.Name_of_Dependant_Family_Member4,
                        Relationship4=self.Relationship4,
                        Date_Of_Birth4=self.Date_Of_Birth4,
                        Occupation4=self.Occupation4,
                        s_no5=self.s_no5,
                        Name_of_Dependant_Family_Member5=self.Name_of_Dependant_Family_Member5,
                        Relationship5=self.Relationship5,
                        Date_Of_Birth5=self.Date_Of_Birth5,
                        Occupation5=self.Occupation5,
                        Contact_Person=self.Contact_Person,
                        Contact_Person_Relation=self.Contact_Person_Relation,
                        Emergency_Address=self.Emergency_Address,
                        Emergency_Mobile_Number=self.Emergency_Mobile_Number,
                        Employee_Blood_Group=self.Employee_Blood_Group,
                        Allergic_To=self.Allergic_To,
                        Blood_Pressure=self.Blood_Pressure,
                        Sugar=self.Sugar,
                        Eye_Sight=self.Eye_Sight,
                        Any_Major_illness=self.Any_Major_illness,
                        Language1=self.Language1,
                        Read1=self.Read1,
                        Write1=self.Write1,
                        Speak1=self.Speak1,
                        Language2=self.Language2,
                        Read2=self.Read2,
                        Write2=self.Write2,
                        Speak2=self.Speak2,
                        Language3=self.Language3,
                        Read3=self.Read3,
                        Write3=self.Write3,
                        Speak3=self.Speak3,
                        Passport_Size_Photos_Copies=self.Passport_Size_Photos_Copies,
                        Academic_Certificate_Copies=self.Academic_Certificate_Copies,
                        Pan_Card=self.Pan_Card,
                        Professional_Exp_Proof_Certificates=self.Professional_Exp_Proof_Certificates,
                        Present_Employment_Relieving_Letter=self.Present_Employment_Relieving_Letter,
                        Aadhar_Card=self.Aadhar_Card,
                        Address_Proof=self.Address_Proof,
                        Bank_Name=self.Bank_Name,
                        Bank_Account_No=self.Bank_Account_No,
                        Bank_Branch=self.Bank_Branch,
                        IFSC_Code=self.IFSC_Code
                    )
                    new_data.save()
                except IntegrityError:
                    print("A record with this Candidate_ID already exists.")
            data =about_me_emp.objects.create(
                # Assign fields from Joining_Report instance to Approved_Joining_Report instance
                Emp_No=self.Emp_No,
                First_Name=self.First_Name,
                Last_Name=self.Last_Name,
                Father_Name=self.Father_Name,
                Mother_Name=self.Mother_Name,
                Religion=self.Religion,
                Marital_Status=self.Marital_Status,
                Present_Address=self.Present_Address,
                Permanent_Address=self.Permanent_Address,
                DOB=self.DOB,
                Personal_Mail_ID=self.Personal_Mail_ID,
                Employee_Blood_Group=self.Employee_Blood_Group,
                Pan_No=self.Pan_No,
                Aadhar_No=self.Aadhar_No,
                If_Married_Date_Of_Marriage=self.If_Married_Date_Of_Marriage,
                Driving_License_No=self.Driving_License_No,
                Alternate_Contact_Number=self.Alternate_Contact_Number,
                Contact_Number=self.Personal_Number,
                Gender = self.Sex
                )
            data.save()
            Ofc_Data = office_details_emp.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.First_Name + " " + self.Last_Name,
                Department=self.Department,
                Designation=self.Designation,
                Company=self.Company,
                Division=self.Division,
                Branch=self.Branch,
                Rolls=self.Rolls,
                Offical_Mail_ID=self.Offical_Mail_ID,
                DOJ=self.DOJ,
                Reporting_manager=self.Reporting_manager,
                Type=" ",
                Office_Address=" ",
                Work_Phone_Number=" ",
                Work_Mobile_Number=" ",
                Working_Status=" ",
                Client_Company=" ",
                Client_Working_Address=" ",
                Position=" ",
                DOR=None,
                Team_Lead=" ",
                PF_No=" ",
                UAN=" ",
                ESI_No=" ",
                Employee_Status=" ",
                # orginal_Emp_No=" "
                orginal_Emp_No=self.Emp_No
            )
            Ofc_Data.save()
            bank_Data=bank_details_emp.objects.create(
                Emp_No=self.Emp_No,
                Bank_Name=self.Bank_Name,
                Bank_Account_No=self.Bank_Account_No,
                Bank_Branch=self.Bank_Branch,
                IFSC_Code=self.IFSC_Code
            )
            bank_Data.save()
            Emer_Data=emergency_details_emp.objects.create(
                Emp_No=self.Emp_No,
                Contact_Person=self.Contact_Person,
                Contact_Person_Relation=self.Contact_Person_Relation,
                Emergency_Mobile_Number=self.Emergency_Mobile_Number
            )
            Emer_Data.save()

        super().save(*args, **kwargs)
        if self.Emp_No:
            try:
                candidate_login = Candidate_Login.objects.get(Candidate_ID=self.Candidate_ID)
                candidate_login.Emp_Status = "In Active"
                candidate_login.save()
            except Candidate_Login.DoesNotExist:
                pass

class about_me_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    First_Name=models.CharField(max_length=100,null=True,blank=True)
    Last_Name=models.CharField(max_length=100,null=True,blank=True)
    Father_Name=models.CharField(max_length=100,null=True,blank=True)
    Mother_Name=models.CharField(max_length=100,default=" ")
    Religion=models.CharField(max_length=100,default=" ")
    Marital_Status=models.CharField(max_length=100,null=True,blank=True)
    Age=models.IntegerField(null=True,blank=True)
    Present_Address=models.CharField(max_length=100,null=True,blank=True)
    Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
    DOB=models.DateField(null=True,blank=True)
    Personal_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    Most_Recent_Education=models.CharField(max_length=100,null=True,blank=True)
    Hobbies=models.CharField(max_length=100,null=True,blank=True)
    Employee_Blood_Group=models.CharField(max_length=100,null=True,blank=True)
    Pan_No=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_No=models.BigIntegerField(null=True,blank=True)
    If_Married_Date_Of_Marriage=models.CharField(max_length=100,null=True,blank=True)
    Driving_License_No=models.CharField(max_length=100,null=True,blank=True)
    Passport_No=models.CharField(max_length=100,null=True,blank=True)
    Alternate_Contact_Number=models.BigIntegerField(null=True,blank=True)
    Contact_Number=models.BigIntegerField(null=True,blank=True)
    Gender=models.CharField(max_length=100,null=True,blank=True)

class Deletedabout_me_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    First_Name=models.CharField(max_length=100,null=True,blank=True)
    Last_Name=models.CharField(max_length=100,null=True,blank=True)
    Father_Name=models.CharField(max_length=100,null=True,blank=True)
    Mother_Name=models.CharField(max_length=100,default=" ")
    Religion=models.CharField(max_length=100,default=" ")
    Marital_Status=models.CharField(max_length=100,null=True,blank=True)
    Age=models.IntegerField(null=True,blank=True)
    Present_Address=models.CharField(max_length=100,null=True,blank=True)
    Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
    DOB=models.DateField(null=True,blank=True)
    Personal_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    Most_Recent_Education=models.CharField(max_length=100,null=True,blank=True)
    Hobbies=models.CharField(max_length=100,null=True,blank=True)
    Employee_Blood_Group=models.CharField(max_length=100,null=True,blank=True)
    Pan_No=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_No=models.BigIntegerField(null=True,blank=True)
    If_Married_Date_Of_Marriage=models.CharField(max_length=100,null=True,blank=True)
    Driving_License_No=models.CharField(max_length=100,null=True,blank=True)
    Passport_No=models.CharField(max_length=100,null=True,blank=True)
    Alternate_Contact_Number=models.BigIntegerField(null=True,blank=True)
    Contact_Number=models.BigIntegerField(null=True,blank=True)
    Gender=models.CharField(max_length=100,null=True,blank=True)
@receiver(post_delete,sender=about_me_emp)
def capture_deleted_about_me_emp_info(sender, instance, **kwargs):
    Deletedabout_me_emp.objects.create(
        Emp_No = instance.Emp_No,
        First_Name = instance.First_Name,
        Last_Name = instance.Last_Name,
        Father_Name = instance.Father_Name,
        Mother_Name = instance.Mother_Name,
        Religion=instance.Religion,
        Marital_Status = instance.Marital_Status, 
        Age = instance.Age,
        Present_Address = instance.Present_Address,
        Permanent_Address = instance.Permanent_Address,
        DOB = instance.DOB,
        Personal_Mail_ID = instance.Personal_Mail_ID,
        Most_Recent_Education = instance.Most_Recent_Education,
        Hobbies = instance.Hobbies,
        Employee_Blood_Group = instance.Employee_Blood_Group,
        Pan_No = instance.Pan_No,
        Aadhar_No = instance.Aadhar_No,
        If_Married_Date_Of_Marriage = instance.If_Married_Date_Of_Marriage,
        Driving_License_No = instance.Driving_License_No,
        Passport_No = instance.Passport_No,
        Alternate_Contact_Number = instance.Alternate_Contact_Number,
        Contact_Number = instance.Contact_Number,
        Gender = instance.Gender
    )
class Updatedabout_me_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    First_Name=models.CharField(max_length=100,null=True,blank=True)
    Last_Name=models.CharField(max_length=100,null=True,blank=True)
    Father_Name=models.CharField(max_length=100,null=True,blank=True)
    Mother_Name=models.CharField(max_length=100,default=" ")
    Religion=models.CharField(max_length=100,default=" ")
    Marital_Status=models.CharField(max_length=100,null=True,blank=True)
    Age=models.IntegerField(null=True,blank=True)
    Present_Address=models.CharField(max_length=100,null=True,blank=True)
    Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
    DOB=models.DateField(null=True,blank=True)
    Personal_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    Most_Recent_Education=models.CharField(max_length=100,null=True,blank=True)
    Hobbies=models.CharField(max_length=100,null=True,blank=True)
    Employee_Blood_Group=models.CharField(max_length=100,null=True,blank=True)
    Pan_No=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_No=models.BigIntegerField(null=True,blank=True)
    If_Married_Date_Of_Marriage=models.CharField(max_length=100,null=True,blank=True)
    Driving_License_No=models.CharField(max_length=100,null=True,blank=True)
    Passport_No=models.CharField(max_length=100,null=True,blank=True)
    Alternate_Contact_Number=models.BigIntegerField(null=True,blank=True)
    Contact_Number=models.BigIntegerField(null=True,blank=True)
    Gender=models.CharField(max_length=100,null=True,blank=True)
@receiver(post_save, sender=about_me_emp)
def capture_updated_about_me_emp_info(sender, instance, created, **kwargs):
    if not created:
        # Create entry in Updatedabout_me_emp for updated about_me_emp instance
        Updatedabout_me_emp.objects.create(
            Emp_No = instance.Emp_No,
            First_Name = instance.First_Name,
            Last_Name = instance.Last_Name,
            Father_Name = instance.Father_Name,
            Mother_Name = instance.Mother_Name,
            Religion = instance.Religion,
            Marital_Status = instance.Marital_Status, 
            Age = instance.Age,
            Present_Address = instance.Present_Address,
            Permanent_Address = instance.Permanent_Address,
            DOB = instance.DOB,
            Personal_Mail_ID = instance.Personal_Mail_ID,
            Most_Recent_Education = instance.Most_Recent_Education,
            Hobbies = instance.Hobbies,
            Employee_Blood_Group = instance.Employee_Blood_Group,
            Pan_No = instance.Pan_No,
            Aadhar_No = instance.Aadhar_No,
            If_Married_Date_Of_Marriage = instance.If_Married_Date_Of_Marriage,
            Driving_License_No = instance.Driving_License_No,
            Passport_No = instance.Passport_No,
            Alternate_Contact_Number = instance.Alternate_Contact_Number,
            Contact_Number = instance.Contact_Number,
            Gender = instance.Gender
        )
        
class office_details_emp(models.Model):
    Emp_No = models.CharField(max_length=100, blank=True)
    Emp_Name = models.CharField(max_length=100, blank=True)
    Department = models.CharField(max_length=100, blank=True)
    Designation = models.CharField(max_length=100, blank=True)
    Company = models.CharField(max_length=100, blank=True)
    Division = models.CharField(max_length=100, blank=True)
    Branch = models.CharField(max_length=100, blank=True)
    Rolls = models.CharField(max_length=100, blank=True)
    Offical_Mail_ID = models.EmailField(max_length=100, blank=True)
    DOJ = models.DateField(null=True, blank=True)
    Reporting_manager = models.CharField(max_length=100, blank=True)
    Type = models.CharField(max_length=100, blank=True)
    Office_Address = models.CharField(max_length=100, default=" ", blank=True)
    Work_Phone_Number = models.CharField(max_length=100, blank=True)
    Work_Mobile_Number = models.CharField(max_length=100, blank=True)
    Working_Status = models.CharField(max_length=100, blank=True)
    Client_Company = models.CharField(max_length=100, blank=True, null=True)
    Client_Working_Address = models.CharField(max_length=100, blank=True, null=True)
    Position = models.CharField(max_length=100, blank=True, null=True)
    DOR = models.DateField(null=True, blank=True)
    Team_Lead = models.CharField(max_length=100, blank=True)
    PF_No = models.CharField(max_length=100, blank=True, null=True)
    UAN = models.CharField(max_length=100, blank=True, null=True)
    ESI_No = models.CharField(max_length=100, blank=True, null=True)
    Employee_Status = models.CharField(max_length=100, null=True, blank=True)
    orginal_Emp_No = models.CharField(max_length=100, null=True, blank=True)
    ESI_Attachment1 = models.FileField(upload_to='ESI_Upload/',null=True,blank=True)
    ESI_Attachment2 = models.FileField(upload_to='ESI_Upload/',null=True,blank=True)
    UAN_Attachment = models.FileField(upload_to='UAN_Upload/',null=True,blank=True)
    Level = models.CharField(max_length=100,null=True,blank=True)
    def save(self,*args,**Kwargs):
        if not self.pk:
            Level_Data=Master_Designation.objects.get(Designation=self.Designation)
            if Level_Data:
                self.Level=f"Level{Level_Data.Range}"
        super().save(*args,**Kwargs)
        org_structure = Organization_Structure.objects.filter(Emp_Name=self.Emp_Name).first()
        master_approvals = Master_Approvals.objects.filter(Emp_No=self.Emp_No).first()
    
        if org_structure:
            # Update the existing record in Organization_Structure
            org_structure.Emp_No = self.Emp_No
            org_structure.Emp_Name = self.Emp_Name
            org_structure.Designation = self.Designation
            org_structure.Mail_ID = self.Offical_Mail_ID
            org_structure.Reporting_Manager = self.Reporting_manager
            org_structure.Division = self.Division
            org_structure.Branch = self.Branch
            org_structure.Employee_Status = self.Employee_Status
            org_structure.save()
        else:
            # Create a new record if it doesn't exist
            Organization_Structure.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.Emp_Name,
                Designation=self.Designation,
                Mail_ID=self.Offical_Mail_ID,
                Reporting_Manager=self.Reporting_manager,
                Division=self.Division,
                Branch=self.Branch,
                Employee_Status=self.Employee_Status
            )
        if master_approvals:
            master_approvals.Emp_No = self.Emp_No
            master_approvals.Emp_Name = self.Emp_Name
            master_approvals.Designation = self.Designation
            master_approvals.Department = self.Department
            master_approvals.Division = self.Division
            master_approvals.Branch = self.Branch
            master_approvals.Status = self.Employee_Status
            master_approvals.save()
        else:
            Master_Approvals.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.Emp_Name,
                Designation=self.Designation,
                Department=self.Department,
                Division=self.Division,
                Branch=self.Branch,
                Status=self.Employee_Status
            )

        # if not Organization_Structure.objects.filter(Emp_Name=self.Emp_Name).exists():
        #     Organization_Structure.objects.create(
        #         Emp_No=self.Emp_No,
        #         Emp_Name=self.Emp_Name,
        #         Designation=self.Designation,
        #         Mail_ID=self.Offical_Mail_ID,
        #         Reporting_Manager=self.Reporting_manager,
        #         Division=self.Division,
        #         Branch=self.Branch,
        #         Employee_Status=self.Employee_Status
        #         )
def default_office_Division():
    instance = office_details_emp.objects.first()
    if instance:
        return instance.Division
    return ''

@receiver(pre_save, sender=office_details_emp)
def update_office_details(sender, instance, **kwargs):
    if instance.pk:  # Ensure this is an update (patch)
        if instance.Working_Status.lower() == 'off-site':
            instance.Client_Company = ' '
            instance.Client_Working_Address = ' '
            instance.Position = ' '
        if instance.Rolls.lower() in ['off-rolls', 'retainer', 'consultant']:
            instance.PF_No = ' '
            instance.UAN = ' '
            instance.ESI_No = ' '
        if instance.Rolls.lower() not in ["consultant"]:
            Master_Combine.objects.filter(Emp_No=instance.Emp_No).delete()
            master_combine_data = Master_Combine.objects.create(
                Emp_No=instance.Emp_No,
                Employee_Name=instance.Emp_Name,
                Division=instance.Division,
                Designation=instance.Designation,
                Department=instance.Department,
                DOJ=instance.DOJ,
                DOR=instance.DOR,
                Company=instance.Company,
                Reporting_Manager=instance.Reporting_manager          
            )
            master_combine_data.save()

@receiver(pre_save, sender=office_details_emp)
def update_employee_status(sender, instance, **kwargs):
    if instance.pk is not None:  # Ensure instance is not new
        try:
            old_instance = sender.objects.get(pk=instance.pk)
            if instance.DOR != old_instance.DOR:
                update_employee_status_field(instance)
        except sender.DoesNotExist:
            pass
    else:
        update_employee_status_field(instance)

def update_employee_status_field(instance):
    if instance.DOR:
        instance.Employee_Status = "In Active"
    else:
        instance.Employee_Status = "Active"
    if instance.Employee_Status== "In Active":
        try:
            emp_login = EmployeeAuth.objects.get(emp_id=instance.Emp_No)
            emp_login.Emp_Status = "In Active"
            emp_login.save()
        except EmployeeAuth.DoesNotExist:
            pass
class Deletedoffice_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Department=models.CharField(max_length=100,blank=True)
    Designation=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Branch=models.CharField(max_length=100,blank=True)
    Rolls=models.CharField(max_length=100,blank=True)
    Offical_Mail_ID=models.EmailField(max_length=100,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Reporting_manager=models.CharField(max_length=100,blank=True)
    Type=models.CharField(max_length=100,blank=True)
    Office_Address=models.CharField(max_length=100,blank=True)
    Work_Phone_Number=models.CharField(max_length=100,blank=True)
    Work_Mobile_Number=models.CharField(max_length=100,blank=True)
    Working_Status=models.CharField(max_length=100,blank=True)
    Client_Company=models.CharField(max_length=100,blank=True,null=True)
    Client_Working_Address=models.CharField(max_length=100,blank=True,null=True)
    Position=models.CharField(max_length=100,blank=True,null=True)
    DOR = models.DateField(null=True, blank=True)
    Team_Lead=models.CharField(max_length=100,blank=True)
    PF_No=models.CharField(max_length=100,blank=True,null=True)
    UAN=models.CharField(max_length=100,blank=True,null=True)
    ESI_No=models.CharField(max_length=100,blank=True,null=True)

@receiver(post_delete,sender=office_details_emp)
def Capture_Deleted_Office_Details(sender,instance,**kwargs):
    Deletedoffice_details_emp.objects.create(
        Emp_No = instance.Emp_No,
        Department = instance.Department,
        Designation = instance.Designation,
        Company = instance.Company,
        Division = instance.Division,
        Branch = instance.Branch,
        Rolls = instance.Rolls,
        Offical_Mail_ID = instance.Offical_Mail_ID,
        DOJ = instance.DOJ,
        Reporting_manager = instance.Reporting_manager,
        Type = instance.Type,
        Office_Address = instance.Office_Address,
        Work_Phone_Number = instance.Work_Phone_Number,
        Work_Mobile_Number = instance.Work_Mobile_Number,
        Working_Status = instance.Working_Status,
        Client_Company = instance.Client_Company,
        Client_Working_Address = instance.Client_Working_Address,
        Position = instance.Position,
        DOR = instance.DOR,
        Team_Lead = instance.Team_Lead,
        PF_No = instance.PF_No,
        UAN = instance.UAN,
        ESI_No = instance.ESI_No
    )
class Updatedoffice_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Department=models.CharField(max_length=100,blank=True)
    Designation=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Branch=models.CharField(max_length=100,blank=True)
    Rolls=models.CharField(max_length=100,blank=True)
    Offical_Mail_ID=models.EmailField(max_length=100,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Reporting_manager=models.CharField(max_length=100,blank=True)
    Type=models.CharField(max_length=100,blank=True)
    Office_Address=models.CharField(max_length=100,blank=True)
    Work_Phone_Number=models.CharField(max_length=100,blank=True)
    Work_Mobile_Number=models.CharField(max_length=100,blank=True)
    Working_Status=models.CharField(max_length=100,blank=True)
    Client_Company=models.CharField(max_length=100,blank=True,null=True)
    Client_Working_Address=models.CharField(max_length=100,blank=True,null=True)
    Position=models.CharField(max_length=100,blank=True,null=True)
    DOR = models.DateField(null=True, blank=True)
    Team_Lead=models.CharField(max_length=100,blank=True)
    PF_No=models.CharField(max_length=100,blank=True,null=True)
    UAN=models.CharField(max_length=100,blank=True,null=True)
    ESI_No=models.CharField(max_length=100,blank=True,null=True)
@receiver(post_save, sender=office_details_emp)
def capture_updated_office_details_emp_info(sender, instance, created, **kwargs):
    if not created:
        Updatedoffice_details_emp.objects.create(
            Emp_No = instance.Emp_No,
            Department = instance.Department,
            Designation = instance.Designation,
            Company = instance.Company,
            Division = instance.Division,
            Branch = instance.Branch,
            Rolls = instance.Rolls,
            Offical_Mail_ID = instance.Offical_Mail_ID,
            DOJ = instance.DOJ,
            Reporting_manager = instance.Reporting_manager,
            Type = instance.Type,
            Office_Address = instance.Office_Address,
            Work_Phone_Number = instance.Work_Phone_Number,
            Work_Mobile_Number = instance.Work_Mobile_Number,
            Working_Status = instance.Working_Status,
            Client_Company = instance.Client_Company,
            Client_Working_Address = instance.Client_Working_Address,
            Position = instance.Position,
            DOR = instance.DOR,
            Team_Lead = instance.Team_Lead,
            PF_No = instance.PF_No,
            UAN = instance.UAN,
            ESI_No = instance.ESI_No
        )
class bank_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
class Deletedbank_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
@receiver(post_delete,sender=bank_details_emp)
def Capture_Deleted_Bank_Details(sender,instance,**kwargs):
    Deletedbank_details_emp.objects.create(
        Emp_No=instance.Emp_No,
        Bank_Name=instance.Bank_Name,
        Bank_Account_No=instance.Bank_Account_No,
        Bank_Branch=instance.Bank_Branch,
        IFSC_Code=instance.IFSC_Code
    )
class Updatebank_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
@receiver(post_save, sender=bank_details_emp)
def capture_updated_bank_details_emp_info(sender, instance, created, **kwargs):
    if not created:
        Updatebank_details_emp.objects.create(
            Emp_No=instance.Emp_No,
            Bank_Name=instance.Bank_Name,
            Bank_Account_No=instance.Bank_Account_No,
            Bank_Branch=instance.Bank_Branch,
            IFSC_Code=instance.IFSC_Code
        )
class emergency_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Relation=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Mobile_Number=models.BigIntegerField(null=True,blank=True)
    Cantact_Name2=models.CharField(max_length=100,null=True,blank=True)
    Phone_Number2=models.BigIntegerField(null=True,blank=True)
    Relationship2=models.CharField(max_length=100,null=True,blank=True)
class Deletedemergency_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Relation=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Mobile_Number=models.BigIntegerField(null=True,blank=True)
    Cantact_Name2=models.CharField(max_length=100,null=True,blank=True)
    Phone_Number2=models.BigIntegerField(null=True,blank=True)
    Relationship2=models.CharField(max_length=100,null=True,blank=True)
@receiver(post_delete,sender=emergency_details_emp)
def Capture_Deleted_Emergency_Details(sender,instance,**kwargs):
    Deletedemergency_details_emp.objects.create(
        Emp_No=instance.Emp_No,
        Contact_Person=instance.Contact_Person,
        Contact_Person_Relation=instance.Contact_Person_Relation,
        Emergency_Mobile_Number=instance.Emergency_Mobile_Number,
        Cantact_Name2=instance.Cantact_Name2,
        Phone_Number2=instance.Phone_Number2,
        Relationship2=instance.Relationship2
    )
class Updateemergency_details_emp(models.Model):
    Emp_No=models.CharField(max_length=100,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Relation=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Mobile_Number=models.BigIntegerField(null=True,blank=True)
    Cantact_Name2=models.CharField(max_length=100,null=True,blank=True)
    Phone_Number2=models.BigIntegerField(null=True,blank=True)
    Relationship2=models.CharField(max_length=100,null=True,blank=True)
@receiver(post_save, sender=emergency_details_emp)
def capture_updated_emergency_details_emp_info(sender, instance, created, **kwargs):
    if not created:
        Updateemergency_details_emp.objects.create(
            Emp_No=instance.Emp_No,
            Contact_Person=instance.Contact_Person,
            Contact_Person_Relation=instance.Contact_Person_Relation,
            Emergency_Mobile_Number=instance.Emergency_Mobile_Number,
            Cantact_Name2=instance.Cantact_Name2,
            Phone_Number2=instance.Phone_Number2,
            Relationship2=instance.Relationship2
        )
# class Joining_Report_Attachments(models.Model):
#     Candidate_ID=models.CharField(max_length=100,null=True,blank=True)
#     Attachment1=models.BinaryField(null=True,blank=True)
#     Attachment2=models.BinaryField(null=True,blank=True)
#     Attachment3=models.BinaryField(null=True,blank=True)
#     Attachment4=models.BinaryField(null=True,blank=True)
#     Attachment5=models.BinaryField(null=True,blank=True)
#     Attachment6=models.BinaryField(null=True,blank=True)
#     Attachment7=models.BinaryField(null=True,blank=True)
#     Attachment8=models.BinaryField(null=True,blank=True)
#     Attachment1_Name=models.CharField(max_length=100,blank=True)
#     Attachment2_Name=models.CharField(max_length=100,blank=True)
#     Attachment3_Name=models.CharField(max_length=100,blank=True)
#     Attachment4_Name=models.CharField(max_length=100,blank=True)
#     Attachment5_Name=models.CharField(max_length=100,blank=True)
#     Attachment6_Name=models.CharField(max_length=100,blank=True)
#     Attachment7_Name=models.CharField(max_length=100,blank=True)
#     Attachment8_Name=models.CharField(max_length=100,blank=True)

class Joining_Report_Attachments(models.Model):
    Candidate_ID=models.CharField(max_length=100,null=True,blank=True)
    Attachment=models.FileField(upload_to='attachments_pdfs/')
    Attachment_Name=models.CharField(max_length=100,blank=True)


class Approved_Joining_Report(models.Model):
    Candidate_ID=models.CharField(max_length=100,null=True,blank=True)
    First_Name=models.CharField(max_length=100,null=True,blank=True)
    Last_Name=models.CharField(max_length=100,null=True,blank=True)
    Mother_Name=models.CharField(max_length=100,default=" ")
    Religion=models.CharField(max_length=100,default=" ")
    DOJ=models.DateField(null=True,blank=True)
    Designation=models.CharField(max_length=100,blank=True)
    Department=models.CharField(max_length=100,blank=True)
    Personal_Number=models.BigIntegerField(null=True,blank=True)
    Alternate_Contact_Number=models.BigIntegerField(null=True,blank=True)
    Pan_No=models.CharField(max_length=100,null=True,blank=True)
    Personal_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    # Preferred_Mail_ID=models.EmailField(max_length=100,null=True,blank=True)
    # Employee_Signature=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Branch=models.CharField(max_length=100,blank=True)
    Offical_Mail_ID=models.EmailField(max_length=100,blank=True)
    Hr_Coordinator_Name=models.CharField(max_length=100,blank=True)
    Reporting_manager=models.CharField(max_length=100,blank=True)
    Date=models.DateField(max_length=100,null=True,blank=True)
    Rolls=models.CharField(max_length=100,blank=True)
    # Name2=models.CharField(max_length=100,null=True,blank=True)
    Present_Address=models.CharField(max_length=100,null=True,blank=True)
    Telephone=models.BigIntegerField(null=True,blank=True)
    Email_IDS=models.EmailField(max_length=100,null=True,blank=True)
    Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
    Telephone1=models.BigIntegerField(null=True,blank=True)
    Email_IDS1=models.EmailField(max_length=100,null=True,blank=True)
    DOB=models.DateField(null=True,blank=True)
    Sex=models.CharField(max_length=100,null=True,blank=True)
    Driving_License_No=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_No=models.BigIntegerField(null=True,blank=True)
    Father_Name=models.CharField(max_length=100,null=True,blank=True)
    Place_Of_Birth=models.CharField(max_length=100,null=True,blank=True)
    Marital_Status=models.CharField(max_length=100,null=True,blank=True)
    If_Married_Date_Of_Marriage=models.CharField(max_length=100,null=True,blank=True)
    Nationality=models.CharField(max_length=100,null=True,blank=True)
    Any_Physical_Disabilities=models.CharField(max_length=100,null=True,blank=True)
    If_Yes_Tick_The_Category=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree1=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address1=models.CharField(max_length=100,null=True,blank=True)
    subjects1=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization1=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing1=models.BigIntegerField(null=True,blank=True)
    Marks_percentage1=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree2=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address2=models.CharField(max_length=100,null=True,blank=True)
    subjects2=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization2=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing2=models.BigIntegerField(null=True,blank=True)
    Marks_percentage2=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree3=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address3=models.CharField(max_length=100,null=True,blank=True)
    subjects3=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization3=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing3=models.BigIntegerField(null=True,blank=True)
    Marks_percentage3=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree4=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address4=models.CharField(max_length=100,null=True,blank=True)
    subjects4=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization4=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing4=models.BigIntegerField(null=True,blank=True)
    Marks_percentage4=models.CharField(max_length=100,null=True,blank=True)
    Class_Degree5=models.CharField(max_length=100,null=True,blank=True)
    Board_University_Institution_Address5=models.CharField(max_length=100,null=True,blank=True)
    subjects5=models.CharField(max_length=100,null=True,blank=True)
    Area_Of_Specialization5=models.CharField(max_length=100,null=True,blank=True)
    Year_of_passing5=models.BigIntegerField(null=True,blank=True)
    Marks_percentage5=models.CharField(max_length=100,null=True,blank=True)
    sno1=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer1=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept1=models.CharField(max_length=100,null=True,blank=True)
    Period_From1=models.CharField(max_length=100,null=True,blank=True)
    Period_To1=models.CharField(max_length=100,null=True,blank=True)
    Period_Total1=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities1=models.CharField(max_length=100,null=True,blank=True)
    Salary1=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name1=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email1=models.EmailField(null=True,blank=True)
    Refernce_Mobile1=models.BigIntegerField(null=True,blank=True)
    sno2=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer2=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept2=models.CharField(max_length=100,null=True,blank=True)
    Period_From2=models.CharField(max_length=100,null=True,blank=True)
    Period_To2=models.CharField(max_length=100,null=True,blank=True)
    Period_Total2=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities2=models.CharField(max_length=100,null=True,blank=True)
    Salary2=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name2=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email2=models.EmailField(null=True,blank=True)
    Refernce_Mobile2=models.BigIntegerField(null=True,blank=True)
    sno3=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer3=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept3=models.CharField(max_length=100,null=True,blank=True)
    Period_From3=models.CharField(max_length=100,null=True,blank=True)
    Period_To3=models.CharField(max_length=100,null=True,blank=True)
    Period_Total3=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities3=models.CharField(max_length=100,null=True,blank=True)
    Salary3=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name3=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email3=models.EmailField(null=True,blank=True)
    Refernce_Mobile3=models.BigIntegerField(null=True,blank=True)
    sno4=models.IntegerField(null=True,blank=True)
    Name_Address_Of_The_Employer4=models.CharField(max_length=100,null=True,blank=True)
    Desig_Dept4=models.CharField(max_length=100,null=True,blank=True)
    Period_From4=models.CharField(max_length=100,null=True,blank=True)
    Period_To4=models.CharField(max_length=100,null=True,blank=True)
    Period_Total4=models.CharField(max_length=100,null=True,blank=True)
    Major_Responsibilities4=models.CharField(max_length=100,null=True,blank=True)
    Salary4=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Name4=models.CharField(max_length=100,null=True,blank=True)
    Refernce_Email4=models.EmailField(null=True,blank=True)
    Refernce_Mobile4=models.BigIntegerField(null=True,blank=True)
    # Name_Of_The_Employee=models.CharField(max_length=100,null=True,blank=True)
    # Employee_No=models.CharField(max_length=100,null=True,blank=True)
    # Desig_Dept=models.CharField(max_length=100,null=True,blank=True)
    # DOB1=models.CharField(max_length=100,null=True,blank=True)
    s_no1=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member1=models.CharField(max_length=100,null=True,blank=True)
    Relationship1=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth1=models.DateField(null=True,blank=True)
    Occupation1=models.CharField(max_length=100,null=True,blank=True)
    s_no2=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member2=models.CharField(max_length=100,null=True,blank=True)
    Relationship2=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth2=models.DateField(null=True,blank=True)
    Occupation2=models.CharField(max_length=100,null=True,blank=True)
    s_no3=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member3=models.CharField(max_length=100,null=True,blank=True)
    Relationship3=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth3=models.DateField(null=True,blank=True)
    Occupation3=models.CharField(max_length=100,null=True,blank=True)
    s_no4=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member4=models.CharField(max_length=100,null=True,blank=True)
    Relationship4=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth4=models.DateField(null=True,blank=True)
    Occupation4=models.CharField(max_length=100,null=True,blank=True)
    s_no5=models.IntegerField(null=True,blank=True)
    Name_of_Dependant_Family_Member5=models.CharField(max_length=100,null=True,blank=True)
    Relationship5=models.CharField(max_length=100,null=True,blank=True)
    Date_Of_Birth5=models.DateField(null=True,blank=True)
    Occupation5=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Relation=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Address=models.CharField(max_length=100,null=True,blank=True)
    Emergency_Mobile_Number=models.BigIntegerField(null=True,blank=True)
    Employee_Blood_Group=models.CharField(max_length=100,null=True,blank=True)
    Allergic_To=models.CharField(max_length=100,null=True,blank=True)
    Blood_Pressure=models.CharField(max_length=100,null=True,blank=True)
    Sugar=models.CharField(max_length=100,null=True,blank=True)
    Eye_Sight=models.CharField(max_length=100,null=True,blank=True)
    # Eye_Sight_right=models.CharField(max_length=100,null=True,blank=True)
    Any_Major_illness=models.CharField(max_length=100,null=True,blank=True)
    Language1=models.CharField(max_length=100,null=True,blank=True)
    Read1=models.BooleanField(max_length=100,null=True,blank=True)
    Write1=models.BooleanField(max_length=100,null=True,blank=True)
    Speak1=models.BooleanField(max_length=100,null=True,blank=True)
    Language2=models.CharField(max_length=100,null=True,blank=True)
    Read2=models.BooleanField(max_length=100,null=True,blank=True)
    Write2=models.BooleanField(max_length=100,null=True,blank=True)
    Speak2=models.BooleanField(max_length=100,null=True,blank=True)
    Language3=models.CharField(max_length=100,null=True,blank=True)
    Read3=models.BooleanField(max_length=100,null=True,blank=True)
    Write3=models.BooleanField(max_length=100,null=True,blank=True)
    Speak3=models.BooleanField(max_length=100,null=True,blank=True)
    Passport_Size_Photos_Copies=models.CharField(max_length=100,null=True,blank=True)
    Academic_Certificate_Copies=models.CharField(max_length=100,null=True,blank=True)
    Pan_Card=models.CharField(max_length=100,null=True,blank=True)
    Professional_Exp_Proof_Certificates=models.CharField(max_length=100,null=True,blank=True)
    Present_Employment_Relieving_Letter=models.CharField(max_length=100,null=True,blank=True)
    Aadhar_Card=models.CharField(max_length=100,null=True,blank=True)
    Address_Proof=models.CharField(max_length=100,null=True,blank=True)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Account_No=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    Permission_Status=models.CharField(max_length=100,null=True,blank=True)
    Permission_Emp=models.CharField(max_length=100,null=True,blank=True)
    Permission=models.CharField(max_length=100,null=True,blank=True)
    Edit_By=models.CharField(max_length=100,null=True,blank=True)
    Tr_Permission_Status=models.CharField(max_length=100,null=True,blank=True)
    Tr_Permission_Emp=models.CharField(max_length=100,null=True,blank=True)
    Tr_By=models.CharField(max_length=100,null=True,blank=True)
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        
        if self.Permission_Status == 'Default':
            default_permissions = Default_Permissions.objects.all()

            if self.Permission == 'New':
                existing_permissions = permissions_on_the_methods.objects.filter(Emp_No=self.Emp_No)

                # Backup to history before deletion
                history_entries = [
                    Permission_History(
                        Emp_No=perm.Emp_No,
                        Screen_Name=perm.Screen_Name,
                        Designation=perm.Designation,
                        Screen_Url=perm.Screen_Url,
                        Division=perm.Division,
                        Emp_Name=perm.Emp_Name,
                        update=perm.update,
                        View=perm.View,
                        Delete=perm.Delete,
                        Submit=perm.Submit,
                        deleted_by=self.Edit_By
                    )
                    for perm in existing_permissions
                ]

                # Save to history table
                Permission_History.objects.bulk_create(history_entries)

                # Delete current employee's permissions
                existing_permissions.delete()
            
            for default_perm in default_permissions:
                screen = Permissions.objects.filter(Screen_Code=default_perm.Screen_Code).first()
                
                if screen:
                    permission, created = permissions_on_the_methods.objects.get_or_create(
                        Emp_No=self.Emp_No,
                        Screen_Name=screen.Screen_Name,
                        defaults={
                            'Designation': self.Designation,
                            'Screen_Url': screen.Screen_Url,
                            'Division': self.Division,
                            'Emp_Name': f"{self.First_Name} {self.Last_Name}",
                            'update': default_perm.update,
                            'View': default_perm.View,
                            'Delete': default_perm.Delete,
                            'Submit': default_perm.Submit
                        }
                    )
                    
                    if not created:
                        permission.update = default_perm.update
                        permission.View = default_perm.View
                        permission.Delete = default_perm.Delete
                        permission.Submit = default_perm.Submit
                        permission.save()

        if self.Permission_Status == 'Choose' and self.Permission_Emp:
            source_permissions = permissions_on_the_methods.objects.filter(Emp_No=self.Permission_Emp)

            if self.Permission == 'New':
                existing_permissions = permissions_on_the_methods.objects.filter(Emp_No=self.Emp_No)

                history_entries = [
                    Permission_History(
                        Emp_No=perm.Emp_No,
                        Screen_Name=perm.Screen_Name,
                        Designation=perm.Designation,
                        Screen_Url=perm.Screen_Url,
                        Division=perm.Division,
                        Emp_Name=perm.Emp_Name,
                        update=perm.update,
                        View=perm.View,
                        Delete=perm.Delete,
                        Submit=perm.Submit,
                        deleted_by=self.Edit_By
                    )
                    for perm in existing_permissions
                ]

                # Save to history table
                Permission_History.objects.bulk_create(history_entries)

                # Delete current employee's permissions
                existing_permissions.delete()

            for perm in source_permissions:
                permission, created = permissions_on_the_methods.objects.get_or_create(
                    Emp_No=self.Emp_No,
                    Screen_Name=perm.Screen_Name,
                    defaults={
                        'Designation': self.Designation,
                        'Screen_Url': perm.Screen_Url,
                        'Division': self.Division,
                        'Emp_Name': f"{self.First_Name} {self.Last_Name}",
                        'update': perm.update,
                        'View': perm.View,
                        'Delete': perm.Delete,
                        'Submit': perm.Submit
            
                    }
                )

                if self.Permission == 'Merge' and not created:
                    permission.update = perm.update
                    permission.View = perm.View
                    permission.Delete = perm.Delete
                    permission.Submit = perm.Submit
                    permission.save()
        
        
        if self.Tr_Permission_Status == 'New' and self.Tr_Permission_Emp:
            try:
                source_approvals = Master_Approvals.objects.get(Emp_No=self.Tr_Permission_Emp)

                # Try to fetch the existing approval to compare
                try:
                    existing = Master_Approvals.objects.get(Emp_No=self.Emp_No)
                except Master_Approvals.DoesNotExist:
                    existing = None

                # Create or update Master_Approvals
                obj, created = Master_Approvals.objects.update_or_create(
                    Emp_No=self.Emp_No,
                    defaults={
                        'Emp_Name': f"{self.First_Name} {self.Last_Name}",
                        'Status': source_approvals.Status,
                        'Designation': self.Designation,
                        'Department': self.Department,
                        'Division': self.Division,
                        'Branch': self.Branch,
                        'Tr_Update': source_approvals.Tr_Update,
                        'Tr_Approval': source_approvals.Tr_Approval,
                        'Sales_Over_All': source_approvals.Sales_Over_All,
                        'Service_Over_All': source_approvals.Service_Over_All,
                        'Service_Sales_Branch': source_approvals.Service_Sales_Branch,
                        'Otherclaims_Approval': source_approvals.Otherclaims_Approval,
                    }
                )

                if not created and existing:
                    fields_to_check = [
                        'Tr_Update', 'Tr_Approval', 'Sales_Over_All', 'Service_Over_All',
                        'Service_Sales_Branch', 'Otherclaims_Approval'
                    ]
                    current_emp_name = f"{self.First_Name} {self.Last_Name}"

                    for field in fields_to_check:
                        old_value = getattr(existing, field)
                        new_value = getattr(source_approvals, field)

                        if str(old_value) != str(new_value):
                            MasterApprovalHistory.objects.create(
                                Emp_No=self.Emp_No,
                                Field_Changed=field,
                                Old_Value=str(old_value),
                                New_Value=str(new_value),
                                Changed_By=self.Tr_By
                            )

                    # Save final updates
                    obj.save()

            except Master_Approvals.DoesNotExist:
                pass

        if self.Tr_Permission_Status == 'Change' and self.Tr_Permission_Emp:
            try:
                # Get new employee name
                new_emp = EmployeeAuth.objects.get(emp_id=self.Tr_Permission_Emp)
                new_name = new_emp.name

                # Build current employee name
                current_emp_name = f"{(self.First_Name or '').strip()} {(self.Last_Name or '').strip()}".strip()

                approvals = Master_Approvals.objects.all()

                for approval in approvals:
                    updated = False
                    if approval.Tr_Approval:
                        updated_approval = {}
                        for k, v in approval.Tr_Approval.items():
                            cleaned_v = (v or "").strip()
                            if cleaned_v == current_emp_name:
                                MasterApprovalHistory.objects.create(
                                    Emp_No=approval.Emp_No,
                                    Field_Changed=f"Tr_Approval[{k}]",
                                    Old_Value=cleaned_v,
                                    New_Value=new_name,
                                    Changed_By=current_emp_name
                                )
                                updated_approval[k] = new_name
                                updated = True
                            else:
                                updated_approval[k] = v
                        if updated:
                            approval.Tr_Approval = updated_approval

                    if approval.Otherclaims_Approval:
                        updated_otherclaims = {}
                        for k, v in approval.Otherclaims_Approval.items():
                            cleaned_v = (v or "").strip()
                            if cleaned_v == current_emp_name:
                                MasterApprovalHistory.objects.create(
                                    Emp_No=approval.Emp_No,
                                    Field_Changed=f"Otherclaims_Approval[{k}]",
                                    Old_Value=cleaned_v,
                                    New_Value=new_name,
                                    Changed_By=self.Tr_By
                                )
                                updated_otherclaims[k] = new_name
                                updated = True
                            else:
                                updated_otherclaims[k] = v
                        if updated:
                            approval.Otherclaims_Approval = updated_otherclaims

                    if updated:
                        approval.save()

            except EmployeeAuth.DoesNotExist:
                print("Tr_Permission_Emp not found in EmployeeAuth")
        
        # # Get all Default_Permissions
        # default_permissions = Default_Permissions.objects.all()
        
        # for default_perm in default_permissions:
        #     # Get corresponding Permission
        #     screen = Permissions.objects.filter(Screen_Code=default_perm.Screen_Code).first()
            
        #     if screen:
        #         # Create or update permissions_on_the_methods
        #         permission, created = permissions_on_the_methods.objects.get_or_create(
        #             Emp_No=self.Emp_No,
        #             Screen_Name=screen.Screen_Name,
        #             defaults={
        #                 'Designation': self.Designation,
        #                 'Screen_Url': screen.Screen_Url,
        #                 'Division': self.Division,
        #                 'Emp_Name': f"{self.First_Name} {self.Last_Name}",
        #                 'update': default_perm.update,
        #                 'View': default_perm.View,
        #                 'Delete': default_perm.Delete,
        #                 'Submit': default_perm.Submit
        #             }
        #         )
                
        #         if not created:
        #             # Update existing permission with default values
        #             permission.update = default_perm.update
        #             permission.View = default_perm.View
        #             permission.Delete = default_perm.Delete
        #             permission.Submit = default_perm.Submit
        #             permission.save()
    
    # def save(self, *args, **kwargs):
    #     super().save(*args, **kwargs)
        
    #     # Assign permissions for the newly saved instance
    #     screen_names = Permissions.objects.all()
    #     for screen in screen_names:
    #         if not permissions_on_the_methods.objects.filter(Emp_No=self.Emp_No, Screen_Name=screen.Screen_Name).exists():
    #             permissions_on_the_methods.objects.create(
    #                 Emp_No=self.Emp_No,
    #                 Designation=self.Designation,
    #                 Screen_Url=screen.Screen_Url,
    #                 Screen_Name=screen.Screen_Name,
    #                 update=False,
    #                 View=False,
    #                 Delete=False,
    #                 Submit=False,
    #                 Division=self.Division,
    #                 Emp_Name=self.First_Name+" "+self.Last_Name
    #             )
        
# class Emp_Provident_Fund(models.Model):
#     Serial_Number=models.CharField(max_length=100,null=True,blank=True)
#     Name_Title=models.CharField(max_length=100,null=True,blank=True)
#     Name=models.CharField(max_length=100,null=True,blank=True)
#     DOB=models.DateField(null=True,blank=True)
#     Father_Husband_Name=models.CharField(max_length=100,null=True,blank=True)
#     Relationship_In_Respect_Of_Above=models.CharField(max_length=100,null=True,blank=True)
#     Gender=models.CharField(max_length=100,null=True,blank=True)
#     Mobile_Number=models.BigIntegerField(null=True,blank=True)
#     Email_ID=models.EmailField(null=True,blank=True)
#     Member_EPF_1952=models.CharField(max_length=100,null=True,blank=True)
#     Member_EPF_1995=models.CharField(max_length=100,null=True,blank=True)
#     UAN=models.CharField(max_length=100,null=True,blank=True)
#     PF_Member_ID_Region_Code=models.CharField(max_length=100,null=True,blank=True)
#     PF_Member_ID_Office_Code=models.CharField(max_length=100,null=True,blank=True)
#     PF_Member_ID_EST_ID=models.CharField(max_length=100,null=True,blank=True)
#     PF_Member_ID_Extension=models.CharField(max_length=100,null=True,blank=True)
#     PF_Member_ID_Account_Number=models.CharField(max_length=100,null=True,blank=True)
#     Date_Of_Member_ID=models.DateField(null=True,blank=True)
#     Scheme_Certificate_Number=models.CharField(max_length=100,null=True,blank=True)
#     PPO_Number=models.CharField(max_length=100,null=True,blank=True)
#     International_Worker=models.CharField(max_length=100,null=True,blank=True)
#     Country_Of_Orign=models.CharField(max_length=100,null=True,blank=True)
#     Passport_Number=models.CharField(max_length=100,null=True,blank=True)
#     Passport_Valid_From=models.DateField(null=True,blank=True)
#     Passport_Valid_To=models.DateField(null=True,blank=True)
#     Educational_Qualification=models.CharField(max_length=100,null=True,blank=True)
#     Marital_Status=models.CharField(max_length=100,null=True,blank=True)
#     Specially_Abled=models.CharField(max_length=100,null=True,blank=True)
#     If_Yes_Tick_The_Category=models.CharField(max_length=100,null=True,blank=True)
#     Bank_Account_Name_As_On_Kyc_Doucment=models.CharField(max_length=100,null=True,blank=True)
#     Bank_Account_Number=models.CharField(max_length=100,null=True,blank=True)
#     Bank_Account_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     NPR_Aadhar_Name_As_On_Kyc_Document=models.CharField(max_length=100,null=True,blank=True)
#     NPR_Aadhar_Number=models.CharField(max_length=100,null=True,blank=True)
#     NPR_Aadhar_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Pan_Name_As_On_Kyc_Document=models.CharField(max_length=100,null=True,blank=True)
#     Pan_Number=models.CharField(max_length=100,null=True,blank=True)
#     Pan_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Passport_Name_As_On_Kyc_Account=models.CharField(max_length=100,null=True,blank=True)
#     Passport_Number_kyc=models.CharField(max_length=100,null=True,blank=True)
#     Passport_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Driving_Licence_Name_As_On_Kyc_Account=models.CharField(max_length=100,null=True,blank=True)
#     Driving_Licence_Number=models.CharField(max_length=100,null=True,blank=True)
#     Driving_Licence_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Election_Card_Name_As_On_Kyc_Account=models.CharField(max_length=100,null=True,blank=True)
#     Election_Card_Number=models.CharField(max_length=100,null=True,blank=True)
#     Election_Card_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Ration_Card_Name_As_On_Kyc_Account=models.CharField(max_length=100,null=True,blank=True)
#     Ration_Card_Number=models.CharField(max_length=100,null=True,blank=True)
#     Ration_Card_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     ESIC_Card_Name_As_On_Kyc_Account=models.CharField(max_length=100,null=True,blank=True)
#     ESIC_Card_Number=models.CharField(max_length=100,null=True,blank=True)
#     ESIC_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Name_Title_Dec=models.CharField(max_length=100,null=True,blank=True)
#     Name_Dec=models.CharField(max_length=100,null=True,blank=True)
#     DOJ=models.DateField(null=True,blank=True)
#     Pf_Member_ID=models.CharField(max_length=100,null=True,blank=True)
#     UAN_Allotted_Member=models.CharField(max_length=100,null=True,blank=True)
#     UAN_Database=models.CharField(max_length=100,null=True,blank=True)
#     UAN_Tick_Appropriate_Option=models.CharField(max_length=100,null=True,blank=True)
#     def save(self, *args, **kwargs):
#         Joining_Info =Joining_Report.objects.filter(Serial_Number=self.Serial_Number).first()
#         print(Joining_Info)
#         if Joining_Info:
#             self.Name = Joining_Info.Last_Name + ' ' + Joining_Info.First_Name.upper()
#             self.DOB = Joining_Info.DOB
#             self.Gender = Joining_Info.Sex
#             self.Mobile_Number = Joining_Info.Personal_Number
#             self.Email_ID = Joining_Info.Personal_Mail_ID
#             self.Marital_Status = Joining_Info.Marital_Status
#             self.Specially_Abled = Joining_Info.Any_Physical_Disabilities
#             self.If_Yes_Tick_The_Category = Joining_Info.If_Yes_Tick_The_Category
#             self.Name_Dec = Joining_Info.Last_Name + ' ' + Joining_Info.First_Name.upper()
#             self.DOJ = Joining_Info.DOJ
#             self.Father_Husband_Name = Joining_Info.Father_Name
#             if Joining_Info.Marital_Status == "Married" and Joining_Info.Sex == "Female":
#                 self.Relationship_In_Respect_Of_Above = "Husband"
#             else:
#                 self.Relationship_In_Respect_Of_Above = "Father"
#         self.Name_Title_Dec = self.Name_Title  # Assuming you intended to set it to the same as Name_Title
#         super().save(*args, **kwargs)

# class ESI_Data(models.Model):
#     Serial_Number=models.CharField(max_length=100,null=True,blank=True)
#     Employers_Code_Number=models.CharField(max_length=100,null=True,blank=True)
#     Insurance_Number=models.CharField(max_length=100,null=True,blank=True)
#     Name_Dec_Form=models.CharField(max_length=100,null=True,blank=True)
#     Father_Husband_Name_Dec_Form=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Dec_Form=models.DateField(null=True,blank=True)
#     Marital_Status_Dec_Form=models.CharField(max_length=100,null=True,blank=True)
#     Sex_Dec=models.CharField(max_length=100,null=True,blank=True)
#     Present_Address=models.CharField(max_length=100,null=True,blank=True)
#     Present_Address_Pin=models.BigIntegerField(null=True,blank=True)
#     Present_Address_Email=models.EmailField(null=True,blank=True)
#     Permanent_Address=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_Pin=models.BigIntegerField(null=True,blank=True)
#     Permanent_Address_Email=models.EmailField(null=True,blank=True)
#     Branch_Office=models.CharField(max_length=100,null=True,blank=True)
#     Dispensary=models.CharField(max_length=100,null=True,blank=True)
#     Date_Of_Appointment=models.DateField(null=True,blank=True)
#     Name_Address_Of_The_Employer_present_Ins=models.CharField(max_length=100,null=True,blank=True)
#     Previous_Ins_Number=models.CharField(max_length=100,null=True,blank=True)
#     Emplrs_Code_Number=models.CharField(max_length=100,null=True,blank=True)
#     Name_Address_Of_The_Employer_Previous_Ins=models.CharField(max_length=100,null=True,blank=True)
#     Name_Of_The_Nomine=models.CharField(max_length=100,null=True,blank=True)
#     Relationship_With_Insured_Person=models.CharField(max_length=100,null=True,blank=True)
#     Address=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no1=models.IntegerField(null=True,blank=True)
#     Name1=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured1=models.DateField(null=True,blank=True)
#     Relationship_Insured1=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them1=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town1=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State1=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no2=models.IntegerField(null=True,blank=True)
#     Name2=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured2=models.DateField(null=True,blank=True)
#     Relationship_Insured2=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them2=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town2=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State2=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no3=models.IntegerField(null=True,blank=True)
#     Name3=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured3=models.DateField(null=True,blank=True)
#     Relationship_Insured3=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them3=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town3=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State3=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no4=models.IntegerField(null=True,blank=True)
#     Name4=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured4=models.DateField(null=True,blank=True)
#     Relationship_Insured4=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them4=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town4=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State4=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no5=models.IntegerField(null=True,blank=True)
#     Name5=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured5=models.DateField(null=True,blank=True)
#     Relationship_Insured5=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them5=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town5=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State5=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no6=models.IntegerField(null=True,blank=True)
#     Name6=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured6=models.DateField(null=True,blank=True)
#     Relationship_Insured6=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them6=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town6=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State6=models.CharField(max_length=100,null=True,blank=True)
#     Sl_no7=models.IntegerField(null=True,blank=True)
#     Name7=models.CharField(max_length=100,null=True,blank=True)
#     DOB_Insured7=models.DateField(null=True,blank=True)
#     Relationship_Insured7=models.CharField(max_length=100,null=True,blank=True)
#     Residing_with_them7=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_Town7=models.CharField(max_length=100,null=True,blank=True)
#     If_Not_State7=models.CharField(max_length=100,null=True,blank=True)
#     Name_ID_ESI=models.CharField(max_length=100,null=True,blank=True)
#     Ins_No=models.CharField(max_length=100,null=True,blank=True)
#     Date_Of_Entry=models.DateField(null=True,blank=True)
#     Father_Husband_Name_ID_ESI=models.CharField(max_length=100,null=True,blank=True)
#     Date_Of_Birth=models.DateField(null=True,blank=True)
#     Branch_Office_ID_ESI=models.CharField(max_length=100,null=True,blank=True)
#     Dispensary_ID_ESI=models.CharField(max_length=100,null=True,blank=True)
#     Name_Address_Code_No_Of_The_EMP=models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         Joining_Info=Joining_Report.objects.filter(Serial_Number=self.Serial_Number).first()
#         print(Joining_Info)
#         if Joining_Info:
#             self.Name_Dec_Form=Joining_Info.Last_Name+' '+Joining_Info.First_Name.upper()
#             self.DOB_Dec_Form=Joining_Info.DOB
#             self.Marital_Status_Dec_Form=Joining_Info.Marital_Status
#             self.Sex_Dec=Joining_Info.Sex
#             self.Present_Address=Joining_Info.Present_Address
#             self.Present_Address_Email=Joining_Info.Email_IDS
#             self.Permanent_Address=Joining_Info.Permanent_Address
#             self.Permanent_Address_Email=Joining_Info.Email_IDS1
#             self.Name_ID_ESI=Joining_Info.Last_Name+' '+Joining_Info.First_Name.upper()
#             self.Date_Of_Entry=Joining_Info.DOJ
#             self.Date_Of_Birth=Joining_Info.DOB
#         Emp_PF_Info=Emp_Provident_Fund.objects.filter(Serial_Number=self.Serial_Number).first()
#         if Emp_PF_Info:
#             self.Father_Husband_Name_Dec_Form=Emp_PF_Info.Father_Husband_Name
#             self.Father_Husband_Name_ID_ESI=Emp_PF_Info.Father_Husband_Name
#         self.Ins_No=self.Insurance_Number
#         self.Branch_Office_ID_ESI=self.Branch_Office
#         self.Dispensary_ID_ESI=self.Dispensary
#         if self.Name_Address_Of_The_Employer_present_Ins is not None and self.Employers_Code_Number is not None:
#             self.Name_Address_Code_No_Of_The_EMP = self.Name_Address_Of_The_Employer_present_Ins + ' ' + self.Employers_Code_Number
#         else:
#             # Handle the case when either of the variables is None
#             # For example:
#             self.Name_Address_Code_No_Of_The_EMP = "N/A"
#         self.Date_Of_Appointment_Statement=self.Date_Of_Appointment
#         super().save(*args,**kwargs)


# class Gratuity_Data(models.Model):
#     Serial_Number=models.CharField(max_length=100,null=True,blank=True)
#     Name_Title_Nomination=models.CharField(max_length=100,null=True,blank=True)
#     Name_Nomination=models.CharField(max_length=100,null=True,blank=True)
#     Name_With_Full_Address_Nominee1=models.CharField(max_length=100,null=True,blank=True)
#     Relationship_With_The_Employee1=models.CharField(max_length=100,null=True,blank=True)
#     Age_Of_Nominee1=models.IntegerField(null=True,blank=True)
#     Proportion_Gratuity1=models.IntegerField(null=True,blank=True)
#     Name_With_Full_Address_Nominee2=models.CharField(max_length=100,null=True,blank=True)
#     Relationship_With_The_Employee2=models.CharField(max_length=100,null=True,blank=True)
#     Age_Of_Nominee2=models.IntegerField(null=True,blank=True)
#     Proportion_Gratuity2=models.IntegerField(null=True,blank=True)
#     Name_With_Full_Address_Nominee3=models.CharField(max_length=100,null=True,blank=True)
#     Relationship_With_The_Employee3=models.CharField(max_length=100,null=True,blank=True)
#     Age_Of_Nominee3=models.IntegerField(null=True,blank=True)
#     Proportion_Gratuity3=models.IntegerField(null=True,blank=True)
#     Name_With_Full_Address_Nominee4=models.CharField(max_length=100,null=True,blank=True)
#     Relationship_With_The_Employee4=models.CharField(max_length=100,null=True,blank=True)
#     Age_Of_Nominee4=models.IntegerField(null=True,blank=True)
#     Proportion_Gratuity4=models.IntegerField(null=True,blank=True)
#     Name_Of_Emp_Statement=models.CharField(max_length=100,null=True,blank=True)
#     Sex=models.CharField(max_length=100,null=True,blank=True)
#     Religion=models.CharField(max_length=100,null=True,blank=True)
#     Marital_Status_Statement=models.CharField(max_length=100,null=True,blank=True)
#     Department_Branch_Section=models.CharField(max_length=100,null=True,blank=True)
#     Ticket_No_Serial_No=models.CharField(max_length=100,null=True,blank=True)
#     Date_Of_Appointment_Statement=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_Village=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_Thana=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_Subdivision=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_Post_Office=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_District=models.CharField(max_length=100,null=True,blank=True)
#     Permanent_Address_State=models.CharField(max_length=100,null=True,blank=True)
#     Name_AND_Address_Dec_By_Witness1=models.CharField(max_length=100,null=True,blank=True)
#     Name_AND_Address_Dec_By_Witness2=models.CharField(max_length=100,null=True,blank=True)
#     Employer_Reference_Number=models.CharField(max_length=100,null=True,blank=True)
#     def save(self, *args, **kwargs):
#         Joining_Info=Joining_Report.objects.filter(Serial_Number=self.Serial_Number).first()
#         if Joining_Info:
#             self.Name_Nomination=Joining_Info.Last_Name+' '+Joining_Info.First_Name.upper()
#             self.Name_Of_Emp_Statement=Joining_Info.Last_Name+' '+Joining_Info.First_Name.upper()
#             self.Sex=Joining_Info.Sex
#             self.Marital_Status_Statement=Joining_Info.Marital_Status
#         ESI_Info=ESI_Data.objects.filter(Serial_Number=self.Serial_Number).first()
#         if ESI_Info:
#              self.Date_Of_Appointment_Statement=ESI_Info.Date_Of_Appointment
#         super().save(*args, **kwargs)

# class Pay_Details_Actual(models.Model):
#     Emp_No = models.CharField(max_length=100, default=None)
#     Date = models.DateField()
#     Month = models.CharField(max_length=100, null=True, blank=True)
#     year = models.BigIntegerField(null=True, blank=True)
#     Name = models.CharField(max_length=100, default=None)
#     # Division = models.CharField(max_length=100)
#     # DOJ = models.CharField(max_length=100,null=True,blank=True)
#     Earning_Gross_Actual = models.BigIntegerField()
#     Basic_Actual = models.BigIntegerField(default=0)
#     HRA_Actual = models.BigIntegerField(default=0)
#     Special_Allowance_Actual = models.BigIntegerField(default=0)
#     Food_Allowance_Site_Allowance_Actual = models.BigIntegerField(default=0)
#     Gross_Actual = models.BigIntegerField(default=0)
#     # Arrears_Actual = models.BigIntegerField(default=0)
#     Total_Gross_Actual = models.BigIntegerField(default=0)
#     # Other_Reimbursments_Actual = models.BigIntegerField(default=0)
#     PF_Actual = models.BigIntegerField(default=0)
#     ESI_Actual = models.BigIntegerField(default=0)
#     PT_Actual = models.BigIntegerField(default=0)
#     # TDS_Acutal = models.BigIntegerField(default=0)
#     # Salary_Advance_Loan_Actual = models.BigIntegerField(default=0)
#     # House_Rent_Actual = models.BigIntegerField(default=0)
#     # Other_Deductions_Actual = models.BigIntegerField(default=0)
#     Division = models.CharField(max_length=100, null=True, blank=True)
#     Pay_Serial_No = models.CharField(max_length=100, null=True, blank=True)

#     def save(self, *args, **kwargs):
#         emp_no=self.Emp_No
#         self.Month = calendar.month_name[self.Date.month]
#         self.year = self.Date.year
#         office_info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         if office_info:
#             self.Name = office_info.Emp_Name
#             self.Division = office_info.Division
#         # if self.Earning_Gross_Actual < 10000:
#         #     self.Basic_Actual = self.Earning_Gross_Actual * 0.6
#         # if self.Earning_Gross_Actual is not None:
#         #     if self.Earning_Gross_Actual < 10000:
#         #         self.Basic_Actual = self.Earning_Gross_Actual * 0.6
#         #     else:
#         #         self.Basic_Actual = self.Earning_Gross_Actual * 0.5
#         if self.Basic_Actual == 0:
#             raise ValueError("Basic_Actual must be set manually and cannot be zero.")

#         self.HRA_Actual = self.Basic_Actual * 0.3
#         if self.Earning_Gross_Actual is not None and self.Basic_Actual is not None and self.HRA_Actual is not None:
#             self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
#         self.Gross_Actual = self.Basic_Actual + self.HRA_Actual + self.Special_Allowance_Actual + self.Food_Allowance_Site_Allowance_Actual
#         self.Total_Gross_Actual=self.Gross_Actual

#         office_details=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()

#         if office_details.Rolls not in ['off-rolls', 'retainer', 'consultant']:
#             if self.Basic_Actual is not None and self.Gross_Actual is not None and self.Earning_Gross_Actual is not None:
#                 if self.Basic_Actual < 15000:
#                     self.PF_Actual = self.Basic_Actual * 0.12
#                 else:
#                     self.PF_Actual = 15000 * 0.12

#                 if self.Gross_Actual <= 21000:
#                     self.ESI_Actual = self.Gross_Actual * 0.0075
#                 else:
#                     self.ESI_Actual = 0

#                 if self.Gross_Actual <= 15000:
#                     self.PT_Actual = 0
#                 elif self.Gross_Actual <= 20000:
#                     self.PT_Actual = 150
#                 elif self.Gross_Actual > 20000:
#                     self.PT_Actual = 200
#                 else:
#                     self.PT_Actual = 0
#                 if self.Earning_Gross_Actual < 10000:
#                     self.Basic_Actual = self.Earning_Gross_Actual * 0.6
#                 else:
#                     self.Basic_Actual = self.Earning_Gross_Actual * 0.5
#                 self.HRA_Actual = self.Basic_Actual * 0.3
#                 self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
#         else:
#             self.PF_Actual = 0
#             self.ESI_Actual = 0
#             self.PT_Actual = 0
#             self.Basic_Actual = 0
#             self.HRA_Actual = 0
#             self.Special_Allowance_Actual=0
#         if not self.pk:
#             count = Pay_Details_Actual.objects.all().count()
#             count += 1
#             self.Pay_Serial_No= f'P-{count}'
#         super(Pay_Details_Actual, self).save(*args, **kwargs)



class Pay_Details_Actual(models.Model):
    Emp_No = models.CharField(max_length=100, default=None)
    Date = models.DateField()
    Month = models.CharField(max_length=100, null=True, blank=True)
    year = models.BigIntegerField(null=True, blank=True)
    Name = models.CharField(max_length=100, default=None)
    # Division = models.CharField(max_length=100)
    # DOJ = models.CharField(max_length=100,null=True,blank=True)
    Earning_Gross_Actual = models.BigIntegerField()
    Basic_Actual = models.BigIntegerField(default=0)
    HRA_Actual = models.BigIntegerField(default=0)
    Special_Allowance_Actual = models.BigIntegerField(default=0)
    Food_Allowance_Site_Allowance_Actual = models.BigIntegerField(default=0)
    Gross_Actual = models.BigIntegerField(default=0)
    # Arrears_Actual = models.BigIntegerField(default=0)
    Total_Gross_Actual = models.BigIntegerField(default=0)
    # Other_Reimbursments_Actual = models.BigIntegerField(default=0)
    PF_Actual = models.BigIntegerField(default=0)
    ESI_Actual = models.BigIntegerField(default=0)
    PT_Actual = models.BigIntegerField(default=0)
    # TDS_Acutal = models.BigIntegerField(default=0)
    # Salary_Advance_Loan_Actual = models.BigIntegerField(default=0)
    # House_Rent_Actual = models.BigIntegerField(default=0)
    # Other_Deductions_Actual = models.BigIntegerField(default=0)
    Division = models.CharField(max_length=100, null=True, blank=True)
    Pay_Serial_No = models.CharField(max_length=100, null=True, blank=True)
    Action=models.CharField(max_length=50,null=True, blank=True)

    def save(self, *args, **kwargs):
        emp_no=self.Emp_No
        # self.Month = calendar.month_name[self.Date.month]
        # self.year = self.Date.year
        office_info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if office_info:
            self.Name = office_info.Emp_Name
            self.Division = office_info.Division
        # if self.Earning_Gross_Actual < 10000:
        #     self.Basic_Actual = self.Earning_Gross_Actual * 0.6
        # else:
        #     self.Basic_Actual = self.Earning_Gross_Actual * 0.5
        if self.Action=="Auto":
            self.HRA_Actual = self.Basic_Actual * 0.3
            self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
            self.Gross_Actual = self.Basic_Actual + self.HRA_Actual + self.Special_Allowance_Actual + self.Food_Allowance_Site_Allowance_Actual
            self.Total_Gross_Actual=self.Gross_Actual

            office_details=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()

            if office_details.Rolls not in ['Off-Rolls', 'retainer', 'Consultant','OffRolls']:
                if self.Basic_Actual < 15000:
                    self.PF_Actual = self.Basic_Actual * 0.12
                else:
                    self.PF_Actual = 15000 * 0.12

                if self.Gross_Actual <= 21000:
                    self.ESI_Actual = self.Gross_Actual * 0.0075
                else:
                    self.ESI_Actual = 0

                if self.Gross_Actual <= 15000:
                    self.PT_Actual = 0
                elif self.Gross_Actual <= 20000:
                    self.PT_Actual = 150
                elif self.Gross_Actual > 20000:
                    self.PT_Actual = 200
                else:
                    self.PT_Actual = 0
                # if self.Earning_Gross_Actual < 10000:
                #     self.Basic_Actual = self.Earning_Gross_Actual * 0.6
                # else:
                #     self.Basic_Actual = self.Earning_Gross_Actual * 0.5
                self.HRA_Actual = self.Basic_Actual * 0.3
                self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
            else:
                self.PF_Actual = 0
                self.ESI_Actual = 0
                self.PT_Actual = 0
                self.Basic_Actual = 0
                self.HRA_Actual = 0
                self.Special_Allowance_Actual=0
        if self.Action=="Manual":
            # self.HRA_Actual = self.Basic_Actual * 0.3
            # self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
            self.Gross_Actual = self.Basic_Actual + self.HRA_Actual + self.Special_Allowance_Actual + self.Food_Allowance_Site_Allowance_Actual
            self.Total_Gross_Actual=self.Gross_Actual

            office_details=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()

            if office_details.Rolls not in ['Off-Rolls', 'retainer', 'Consultant','OffRolls']:
                if self.Basic_Actual < 15000:
                    self.PF_Actual = self.Basic_Actual * 0.12
                else:
                    self.PF_Actual = 15000 * 0.12

                if self.Gross_Actual <= 21000:
                    self.ESI_Actual = self.Gross_Actual * 0.0075
                else:
                    self.ESI_Actual = 0

                if self.Gross_Actual <= 15000:
                    self.PT_Actual = 0
                elif self.Gross_Actual <= 20000:
                    self.PT_Actual = 150
                elif self.Gross_Actual > 20000:
                    self.PT_Actual = 200
                else:
                    self.PT_Actual = 0
                # if self.Earning_Gross_Actual < 10000:
                #     self.Basic_Actual = self.Earning_Gross_Actual * 0.6
                # else:
                #     self.Basic_Actual = self.Earning_Gross_Actual * 0.5
                # self.HRA_Actual = self.Basic_Actual * 0.3
                # self.Special_Allowance_Actual = self.Earning_Gross_Actual - self.Basic_Actual - self.HRA_Actual
            else:
                self.PF_Actual = 0
                self.ESI_Actual = 0
                self.PT_Actual = 0
                self.Basic_Actual = 0
                self.HRA_Actual = 0
                self.Special_Allowance_Actual=0
        if not self.pk:
            count = Pay_Details_Actual.objects.all().count()
            count += 1
            self.Pay_Serial_No= f'P-{count}'
        super(Pay_Details_Actual, self).save(*args, **kwargs)

    
        # leaves_data, created = Leaves_Data.objects.get_or_create(Emp_No=emp_no)

        # Optionally, you can update other fields in Leaves_Data if needed
        # leaves_data.save()


@receiver(post_save, sender=Pay_Details_Actual)
def create_leaves_data(sender, instance, created, **kwargs):
    if created:
        if Pay_Details_Actual.objects.filter(Emp_No=instance.Emp_No).count() == 1:
            Leaves_Data.objects.create(
                Emp_No=instance.Emp_No,
                Name=instance.Name,
                Salary=instance.Total_Gross_Actual,
                Division=instance.Division,
                Date=instance.Date,
            )
        if instance.Division == 'Tanishq':
            pass
        else:
            previous_actual = Pay_Details_Actual.objects.filter(Emp_No=instance.Emp_No).order_by('-Date')
            leaves_data = Leaves_Data.objects.filter(Emp_No=instance.Emp_No).first()
            Current_date = datetime.now().date()
            Days = (Current_date - leaves_data.DOJ).days
            if previous_actual and len(previous_actual) > 1:
                if previous_actual and previous_actual[1].Total_Gross_Actual <= 21000 and previous_actual[0].Total_Gross_Actual > 21000 and Days > 183:
                    remaining_Months = 12 - instance.Date.month
                    monthly_SL = 0.5
                    Leaves_Data.objects.create(
                        Emp_No=instance.Emp_No,
                        Name=instance.Name,
                        Salary=previous_actual[0].Total_Gross_Actual,
                        Division=instance.Division,
                        Date=instance.Date,
                        Sick_Leaves = remaining_Months * monthly_SL
                    )
                else:
                    pass


def generate_sequence():
    now = datetime.now()
    sequence = f"{now.year}-{now.month}-{now.day}-{now.hour}-{now.minute}-{now.second}"
    return sequence

class Increment(models.Model):
    Emp_No = models.CharField(max_length=100)
    Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default=date.today)
    Month = models.CharField(max_length=100)
    Year = models.CharField(max_length=100)   
    DOJ = models.DateField(null=True)
    Days = models.BigIntegerField(null=True)
    Division = models.CharField(max_length=40, null=True, blank=True)
    Designation = models.CharField(max_length=40, null=True, blank=True)
    Company = models.CharField(max_length=40, null=True, blank=True)
    Previous_Actual = models.BigIntegerField(null=True, blank=True)
    Increment = models.BigIntegerField(null=True, blank=True)
    Increment_Amount = models.BigIntegerField(null=True, blank=True)
    Remarks = models.CharField(max_length=300, null=True, blank=True)
    Salary_after_Increment = models.BigIntegerField(null=True, blank=True)
    Eligible_by = models.CharField(max_length=40, blank=True,null=True)
    Hr_Status = models.BooleanField(null=True, blank=True)
    Basic_Actual = models.BigIntegerField(null=True, blank=True)
    Buss_Head = models.BooleanField(null=True, blank=True)
    Director_Status = models.BooleanField(null=True, blank=True)
    Hr_Amount_Status = models.BooleanField(null=True, blank=True)
    Authorized_Signature = models.CharField(max_length=100, null=True, blank=True)
    sequence = models.CharField(max_length=100, null=True, blank=True)
    Finance_Status=models.CharField(max_length=10,default="pending")
    class Meta:
        unique_together = ('Emp_No', 'Month', 'Year', 'Division')
    def save(self, *args, **kwargs):
        pay_details_info = Pay_Details_Actual.objects.filter(Emp_No = self.Emp_No).order_by('-Date').first()
        if self.Hr_Amount_Status:
            new_pay_details = Pay_Details_Actual.objects.create(
                Emp_No=self.Emp_No,
                Date= self.Date,
                Earning_Gross_Actual=self.Salary_after_Increment,
                Basic_Actual=pay_details_info.Basic_Actual+self.Basic_Actual,
                year=self.Year,
                Month=self.Month,
                Action='Auto'
            )
            new_pay_details.save()
            self.Hr_Amount_Status=False
        self.sequence = generate_sequence()
        super(Increment, self).save(*args, **kwargs)

class Leaves_Data(models.Model):
    Days=models.BigIntegerField(null = True,blank = True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Name=models.CharField(max_length=100,null=True,blank=True)
    Salary=models.FloatField(null = True,blank = True)
    DOJ=models.DateField(default=date.today)
    Casual_Leaves=models.FloatField(default = 0)
    Sick_Leaves=models.FloatField(default = 0)
    Earned_Leaves=models.FloatField(default = 0)
    Previous_Earned_Leaves=models.FloatField(default = 0)
    Total_Earned_Leaves=models.FloatField(default = 0)
    Leave_Status_From_HR = models.CharField(max_length=100,null = True,blank=True)
    Leave_Status_From_DH = models.CharField(max_length=100,null= True,blank=True)
    Total_Days_Leaves = models.JSONField(default=list)
    Total_Lop_Leaves = models.JSONField(default=list)
    same_year_months_diff = models.CharField(max_length = 100,default = 0)
    total_month_diff = models.CharField(max_length = 100,default = 0)
    same_year_days_diff = models.BigIntegerField(default = 0)
    take_leave = models.FloatField(default = 0)
    # total_leaves = []
    total_leaves = models.JSONField(default=list)
    Type_Of_Leave = models.CharField(max_length=100,default="None")
    Permission = models.CharField(max_length = 100,default = "None")
    Which_month_leave = models.DateField(default = date.today)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default=date.today)
    month = models.CharField(max_length=100,null=True,blank=True)
    year = models.CharField(max_length=100,null=True,blank=True)
    Given_C_Off=models.FloatField(default=0)
    Given_Paid_Leave=models.FloatField(default=0)
    Count_C_Off=models.FloatField(default=0)
    Count_Paid_Leave=models.FloatField(default=0)
    C_Off_Date = models.DateField(null=True, blank=True)
    Half_Day = models.BooleanField(default=False)
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    Mj_Leaves=models.FloatField(default = 0)
    Previous_Mj_Leaves=models.FloatField(default = 0)
    Total_Mj_Leaves=models.FloatField(default = 0)
    Six_Status = models.CharField(max_length=100,null=True,blank=True)
    One_Year_Status = models.CharField(max_length=100,null=True,blank=True)
    Jan_Leaves_Status = models.CharField(max_length=100,null=True,blank=True)
    Leave_ID = models.CharField(max_length=100, null=True, blank=True)
    MJ_Leaves_Status = models.CharField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):
        # emp_info = about_me_emp.objects.filter(Emp_No = self.Emp_No).first()
        # if emp_info:
        #     self.Name = emp_info.First_Name + " " + emp_info.Last_Name
        office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
        if office_info:
            self.DOJ = office_info.DOJ
            self.Division = office_info.Division
            self.Emp_Name = office_info.Emp_Name
        salary_info = Pay_Details_Actual.objects.filter(Emp_No = self.Emp_No).latest('Total_Gross_Actual')
        if salary_info:
            self.Salary = salary_info.Total_Gross_Actual
        if not self.month:
            self.month = self.Date.strftime('%B')
        if not self.year:
            self.year = str(self.Date.year)
        Current_date = datetime.now().date()
        self.total_month_diff =(Current_date.year - self.DOJ.year) * 12 + Current_date.month - self.DOJ.month 
        self.Days = (Current_date - self.DOJ).days
        #last_day_of_year = datetime(self.DOJ.year, 12, 31)
        #date_difference= relativedelta(last_day_of_year, self.DOJ)
        #self.same_year_months_diff = date_difference.months +1
        #last = datetime(self.DOJ.year,12,31).date()
        #self.same_year_days_diff = relativedelta(Current_date, self.DOJ).months
        monthly_CL = 0.5
        monthly_SL = 0.5      
        monthly_EL = 1.25     
        #months_difference = relativedelta(current_date, doj).months

        # if self.Days <= 180:
        #     self.Casual_Leaves = 0
        #     self.Sick_Leaves = 0
        #     self.Earned_Leaves = 0
        #     self.Total_Earned_Leaves = -self.take_leave
        #     days_in_current_month = calendar.monthrange(Current_date.year, Current_date.month)[1]
        #     per_day_salary = self.Salary / days_in_current_month
        #     salary_deduction = self.take_leave * per_day_salary
        #     self.Salary = self.Salary - salary_deduction
        # else:
        #     if self.DOJ.month <=6  and self.Salary <= 21000:
        #         random = 12 - self.DOJ.month 
        #         remain= random - 6 +1
        #         self.Casual_Leaves = remain * monthly_CL
            
            
        #     if self.DOJ.month <=6  and self.Salary > 21000:
        #         random = 12 - self.DOJ.month 
        #         remain = random - 6 +1
        #         self.Casual_Leaves = remain* monthly_CL
        #         self.Sick_Leaves = remain * monthly_SL
            

        #     if self.DOJ.month >6 and self.Days > 180 and self.Days <= 365 and self.Salary <= 21000:
        #         random= 12 - self.DOJ.month + 1
        #         remain= abs(random + 6 - 12) 
        #         self.Casual_Leaves = (12 - remain) * monthly_CL

        #     if self.DOJ.month >6 and self.Days > 180 and self.Days <= 365 and self.Salary > 21000:
        #         random= 12 - self.DOJ.month + 1
        #         remain= abs(random + 6 - 12) 
        #         self.Casual_Leaves = (12 - remain) * monthly_CL
        #         self.Sick_Leaves = (12 - remain) * monthly_SL

        #     if self.Days > 365 and self.Salary > 21000:
        #         self.Casual_Leaves = 6
        #         self.Sick_Leaves = 6
                
            
        #     if self.Days > 365 and self.Salary <=21000:
        #         self.Casual_Leaves = 6
        #         self.Sick_Leaves = 0

        #     if self.Days >= 365 and self.Days < 395:
        #         remain = self.DOJ.month + 12 
        #         Earned_Leaves = abs(12 - remain + 1) * monthly_EL
        #         self.Earned_Leaves = 15 - Earned_Leaves

        #     if self.Days >395:
        #         self.Earned_Leaves = 15
            
        #     # if self.total_month_diff <= 12 :
        #     #     remain = self.DOJ.month + 12 
        #     #     Earned_Leaves = abs(remain - 12 - 1) 
        #     #     EL = 12 - Earned_Leaves 
        #     #     years = Current_date.year - self.DOJ.year
        #     #     self.Earned_Leaves = EL * monthly_EL
        
        #     if self.total_month_diff > 12 :
        #         # years = (Current_date- self.DOJ).years
        #         remain = self.DOJ.month + 12 
        #         Earned_Leaves = abs(remain - 12 - 1) 
        #         EL = 12 - Earned_Leaves 
        #         self.Earned_Leaves = EL * monthly_EL
        #         #self.Previous_Earned_Leaves = EL * monthly_EL
        #         Previous_Earned_Leaves = EL * monthly_EL
        #         years = Current_date.year - self.DOJ.year
        #         self.Previous_Earned_Leaves = max(Previous_Earned_Leaves + (years - 2)* 15,0)
        #         self.Earned_Leaves = 15
        #         self.Total_Earned_Leaves = self.Earned_Leaves + self.Previous_Earned_Leaves
    
        # try:
        #     leaves_info = HR_Leaves.objects.filter(Emp_No=self.Emp_No).latest('id')
            
        #     self.Name = leaves_info.Name
        #     self.Salary =leaves_info.Salary
        #     self.Casual_Leaves = leaves_info.Casual_Leaves
        #     self.Sick_Leaves = leaves_info.Sick_Leaves
        #     self.Earned_Leaves = leaves_info.Earned_Leaves
        #     self.Previous_Earned_Leaves = leaves_info.Previous_Earned_Leaves
        #     self.Total_Earned_Leaves = leaves_info.Total_Earned_Leaves
        #     self.Given_C_Off=leaves_info.Given_C_Off
        #     self.Given_Paid_Leave= leaves_info.Given_Paid_Leave
        #     self.Count_C_Off= leaves_info.Count_C_Off
        #     self.Count_Paid_Leave= leaves_info.Count_Paid_Leave

        # except ObjectDoesNotExist:
        #     pass

        super(Leaves_Data, self).save(*args, **kwargs)

class Employee_Leave(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Full_Name=models.CharField(max_length=100,null=True,blank=True)
    From_Date=models.DateField(null=True,blank=True)
    To_Date=models.DateField(null=True,blank=True)
    Type_of_Leave=models.CharField(max_length=100,null=True,blank=True)
    Hr_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    RM_Name =models.CharField(max_length=100,null=True,blank=True)
    Half_Day = models.BooleanField(default=False)
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    def save(self,*args,**kwargs):
        ofc_data = office_details_emp.objects.get(Emp_No=self.Emp_No)
        self.RM_Name = ofc_data.Reporting_manager
        leave_Form_Data=Leaves_Form.objects.create(
            Emp_No=self.Emp_No,
            Reason_For_Leave=self.Hr_Remarks,
            From_Date=self.From_Date,
            To_Date=self.To_Date,
            Type_Of_Leave=self.Type_of_Leave,
            Half_Day=self.Half_Day,
            Half_Day_Selection=self.Half_Day_Selection
        )
        leave_Form_Data.save()
        super().save(*args, **kwargs)

from datetime import datetime, time
def get_current_time():
    return datetime.now().time()
class Leaves_Form(models.Model):
    Emp_No = models.CharField(max_length=100)
    Leave_ID = models.CharField(max_length=100, null=True, blank=True)
    Name = models.CharField(max_length=100, null=True, blank=True)
    Designation = models.CharField(max_length=100, null=True, blank=True)
    Branch = models.CharField(max_length=100, null=True, blank=True)
    Salary = models.FloatField(null=True, blank=True)
    From_Date = models.DateField()
    To_Date = models.DateField()
    Reason_For_Leave = models.TextField()
    Contact_Number = models.BigIntegerField(null=True, blank=True)
    Address = models.CharField(max_length=255, null=True, blank=True)
    Date_Of_Application = models.DateField(default=date.today)
    Casual_Leaves = models.FloatField(default=0)
    Sick_Leaves = models.FloatField(default=0)
    Earned_Leaves = models.FloatField(default=0)
    Previous_Earned_Leaves = models.FloatField(default=0)
    Total_Earned_Leaves = models.FloatField(default=0)
    Days_Leaves = models.FloatField(default=0)
    Total_Days_Leaves = models.JSONField(default=list)
    Type_Of_Leave = models.CharField(max_length=100, null=True, blank=True)
    Division = models.CharField(max_length=100, null=True, blank=True)
    C_Off_Date = models.DateField(null=True, blank=True)
    Half_Day = models.BooleanField(default=False)
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    Time = models.TimeField(default=get_current_time)
    Is_Cancelled = models.CharField(max_length=20, default="No")
    Mj_Leaves=models.FloatField(default = 0)
    Previous_Mj_Leaves=models.FloatField(default = 0)
    Total_Mj_Leaves=models.FloatField(default = 0)
    RM_Name = models.CharField(max_length=100,null=True,blank=True)
    Month = models.CharField(max_length=100, null=True, blank=True)
    Year = models.CharField(max_length=100, null=True, blank=True)
    Status = models.CharField(max_length=100, null=True, blank=True)
    # class Meta:
        # unique_together = ('Emp_No', 'C_Off_Date')

    def save(self, *args, **kwargs):
        # if self.From_Date and self.To_Date and self.Emp_No:
        #     visit_info = Visits_Info.objects.filter(
        #         Date__range=(self.From_Date, self.To_Date),  
        #         Emp_No=self.Emp_No
        #     ).first()
        #     if visit_info:  
        #         visit_info.Emp_Status = "Filled"
        #         visit_info.save()
        if self.From_Date:
            self.Month = self.From_Date.strftime("%B")
            self.Year = self.From_Date.year
        about_Info = about_me_emp.objects.filter(Emp_No=self.Emp_No).first()
        if about_Info:
            self.Contact_Number = about_Info.Contact_Number
            self.Address = about_Info.Present_Address
        office_Info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if office_Info:
            self.Designation = office_Info.Designation
            self.Branch = office_Info.Branch
            self.Name = office_Info.Emp_Name
            self.RM_Name=office_Info.Reporting_manager
        leaves_info = Leaves_Data.objects.filter(Emp_No=self.Emp_No).order_by('-id').first()
        if leaves_info:
            self.Salary = round(leaves_info.Salary, 2)
            self.Casual_Leaves = leaves_info.Casual_Leaves
            self.Sick_Leaves = leaves_info.Sick_Leaves
            self.Earned_Leaves = leaves_info.Earned_Leaves
            self.Previous_Earned_Leaves = leaves_info.Previous_Earned_Leaves
            self.Total_Earned_Leaves = leaves_info.Total_Earned_Leaves
            self.Mj_Leaves=leaves_info.Mj_Leaves
            self.Previous_Mj_Leaves=leaves_info.Previous_Mj_Leaves
            self.Total_Mj_Leaves=leaves_info.Total_Mj_Leaves
        if self.Address and len(self.Address) > 300:
            self.Address = self.Address[:300]  # Truncate if necessary

        if self.Half_Day:
            if self.Half_Day_Selection == 'Morning':
                self.Days_Leaves = 0.5  # Half-day leave for the morning
            elif self.Half_Day_Selection == 'Afternoon':
                self.Days_Leaves = 0.5  # Half-day leave for the afternoon
        else:
            days_diff = abs((self.From_Date - self.To_Date).days)
            self.Days_Leaves = days_diff + 1

        if not self.pk:
            count = Leaves_Form.objects.filter(Emp_No=self.Emp_No).count()
            count += 1
            self.Leave_ID = f'{self.Emp_No}-LE{count}'

        Leaves_Info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if Leaves_Info:
            self.Division = Leaves_Info.Division
        
        Notifi_Info = office_details_emp.objects.filter(Emp_Name=self.RM_Name).exclude(Reporting_manager="SU").first()
        if Notifi_Info:
            Emp_No=Notifi_Info.Emp_No
        notification_create=Notifications.objects.create(
                    Emp_No=self.Emp_No,
                    Emp_Name=self.Name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=self.RM_Name ,
                    Table_Name='Leaves'  
                )
        notification_create.save()

        if self.Days_Leaves > 0:
            existing_leave = Reporting_Manager_Leaves.objects.filter(Emp_No=self.Emp_No, Leave_ID=self.Leave_ID).first()
            if not existing_leave:  # Only create if it doesn't exist
                new_leave_details = Reporting_Manager_Leaves.objects.create(
                    Emp_No=self.Emp_No,
                    Name=self.Name,
                    Salary=self.Salary,
                    Designation=self.Designation,
                    Branch=self.Branch,
                    From_Date=self.From_Date,
                    To_Date=self.To_Date,
                    Reason_For_Leave=self.Reason_For_Leave,
                    Contact_Number=self.Contact_Number,
                    Address=self.Address,
                    Date_Of_Application=self.Date_Of_Application,
                    Days_Leaves=self.Days_Leaves,
                    Type_Of_Leave=self.Type_Of_Leave,
                    Leave_ID=self.Leave_ID,
                    Division=self.Division,
                    Half_Day=self.Half_Day,
                    Half_Day_Selection=self.Half_Day_Selection,
                    C_Off_Date =self.C_Off_Date,
                    Is_Cancelled = self.Is_Cancelled

                )
                new_leave_details.save()

            elif existing_leave:  # Update if it exists
                existing_leave.From_Date = self.From_Date
                existing_leave.To_Date = self.To_Date
                existing_leave.Reason_For_Leave = self.Reason_For_Leave
                existing_leave.Date_Of_Application = self.Date_Of_Application
                existing_leave.Days_Leaves = self.Days_Leaves
                existing_leave.Type_Of_Leave = self.Type_Of_Leave
                existing_leave.Is_Cancelled = self.Is_Cancelled
                existing_leave.save()

        super(Leaves_Form, self).save(*args, **kwargs)
@receiver(post_save, sender=Leaves_Form)
def capture_updated_visit_info(sender, instance, **kwargs):
    visit_infos = Visits_Info.objects.filter(Emp_No=instance.Emp_No)

    for visit_info in visit_infos:
        leave_exists = Leaves_Form.objects.filter(
            Emp_No=visit_info.Emp_No,
            From_Date__lte=visit_info.Date,
            To_Date__gte=visit_info.Date
        ).exists()

        if leave_exists and visit_info.Emp_Status != "Leave":
            visit_info.Emp_Status = "Leave"
            visit_info.save()


class Reporting_Manager_Leaves(models.Model):
    Emp_No = models.CharField(max_length=100)
    Name = models.CharField(max_length=100,null = True,blank = True)
    Salary = models.FloatField(null = True,blank = True)
    Designation = models.CharField(max_length=100,null = True,blank = True)
    Branch = models.CharField(max_length=100,null = True,blank = True)
    # Type_Of_Leave = models.CharField(max_length=100)
    From_Date = models.DateField(default=date.today)
    To_Date = models.DateField(default=date.today)
    Reason_For_Leave = models.TextField(null = True,blank=True)
    Contact_Number = models.BigIntegerField(null = True,blank = True)
    Address = models.CharField(max_length=255,null = True,blank = True)
    Date_Of_Application = models.DateField(default=date.today)
    Casual_Leaves=models.FloatField(default = 0)
    Sick_Leaves=models.FloatField(default = 0)
    Earned_Leaves=models.FloatField(default = 0)
    Previous_Earned_Leaves=models.FloatField(default = 0)
    Total_Earned_Leaves=models.FloatField(default = 0)
    Leave_Status_From_RM = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null = True,blank = True)
    Days_Leaves = models.FloatField(default = 0)
    Type_Of_Leave = models.CharField(max_length=100, null=True, blank=True)
    Leave_ID = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    RM_Name = models.CharField(max_length=100,null=True,blank=True)
    Half_Day = models.BooleanField(default=False)
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    C_Off_Date = models.DateField(null=True, blank=True)
    Is_Cancelled = models.CharField(max_length=20, default="No")
    Mj_Leaves=models.FloatField(default = 0)
    Previous_Mj_Leaves=models.FloatField(default = 0)
    Total_Mj_Leaves=models.FloatField(default = 0)
    BH_Name = models.CharField(max_length=100,null=True,blank=True)
    RM_Escalation_status=models.CharField(max_length=100,default="Pending")
    BH_Escalation_status_RM=models.CharField(max_length=100,default="Pending")
    Timestamp = models.CharField(max_length=100, null=True, blank=True)



    def save(self,*args,**kwargs):
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.pk:
            previous_instance = Reporting_Manager_Leaves.objects.get(pk=self.pk)
            if previous_instance.Leave_Status_From_RM != "approved" and self.Leave_Status_From_RM == "approved":
                self.RM_Escalation_status = "Done"
                self.BH_Escalation_status_RM = "Done"
        if self.pk:
            previous_instance = Reporting_Manager_Leaves.objects.get(pk=self.pk)
            if previous_instance.Leave_Status_From_RM != "rejected" and self.Leave_Status_From_RM == "rejected":
                self.RM_Escalation_status = "Done"
                self.BH_Escalation_status_RM = "Done"

        ofc_data = office_details_emp.objects.filter(Emp_No=self.Emp_No).exclude(Reporting_manager="SU").first()
        if ofc_data:
            self.RM_Name = ofc_data.Reporting_manager
        division_queryset = Master_BH_Details.objects.filter(Division=self.Division)

        if division_queryset.count() > 1:
            bh_details = division_queryset.filter(Branch__contains=self.Branch).first()
        else:
            bh_details = division_queryset.first()
        if bh_details:
            self.BH_Name=bh_details.Business_Head_Name
        # business_head = office_details_emp.objects.filter(
        #     Division=self.Division,
        #     Designation='Business Head'
        # ).first()
        # if business_head:
        #     self.BH_Name=business_head.Emp_Name
            
        ofc_data = office_details_emp.objects.filter(Emp_No=self.Emp_No).exclude(Reporting_manager="SU").first()
        if ofc_data:
            self.RM_Name = ofc_data.Reporting_manager
        leaves_info = Leaves_Form.objects.filter(Emp_No=self.Emp_No, Leave_ID=self.Leave_ID).first()
        if leaves_info:
            self.Reason_For_Leave = leaves_info.Reason_For_Leave
        if self.Type_Of_Leave=="Lop":
            self.Leave_Status_From_RM="Unauthorized Leave"
        leaves_info = Leaves_Data.objects.filter(Emp_No=self.Emp_No).order_by('-id').first()
        if leaves_info:
            self.Casual_Leaves = leaves_info.Casual_Leaves
            self.Sick_Leaves = leaves_info.Sick_Leaves
            self.Earned_Leaves = leaves_info.Earned_Leaves
            self.Previous_Earned_Leaves = leaves_info.Previous_Earned_Leaves
            self.Total_Earned_Leaves = leaves_info.Total_Earned_Leaves
            self.Mj_Leaves=leaves_info.Mj_Leaves
            self.Previous_Mj_Leaves=leaves_info.Previous_Mj_Leaves
            self.Total_Mj_Leaves=leaves_info.Total_Mj_Leaves
        
        Notifi_Info = office_details_emp.objects.filter(Emp_Name=self.RM_Name).exclude(Reporting_manager="SU").first()
        if Notifi_Info:
            Emp_No=Notifi_Info.Emp_No
        # Notifi_Info = office_details_emp.objects.filter(Emp_Name=self.BH_Name).first()
        Notifi_Info = office_details_emp.objects.filter(Emp_Name=self.BH_Name,Division=self.Division,
            Designation='Business Head').exclude(Reporting_manager="SU").first()
        if Notifi_Info:
            BH_Emp_No=Notifi_Info.Emp_No
        
        if self.BH_Escalation_status_RM == 'Status not updated' and self.RM_Escalation_status == 'Status not updated':
            Notifications.objects.create(
                        Emp_No=Emp_No,
                        Emp_Name=self.RM_Name,
                        Assigned_Emp_No=BH_Emp_No,
                        Assigned_Emp_Name=self.BH_Name,
                        Table_Name='Leave approval pending RM'    
                    )
           
            Notifications.objects.create(
                        Emp_No=Emp_No,
                        Emp_Name=self.RM_Name,
                        Assigned_Emp_No=Emp_No,
                        Assigned_Emp_Name=self.RM_Name,
                        Table_Name='Pending leave approval',
                        Message=self.BH_Escalation_status_RM  
                    )


        elif self.Leave_Status_From_RM:
    
            notification_create=Notifications.objects.create(
                        Emp_No=Emp_No,
                        Emp_Name=self.RM_Name,
                        Assigned_Emp_No=BH_Emp_No,
                        Assigned_Emp_Name=self.BH_Name,
                        Table_Name='Leave From RM'    
                    )
            notification_create.save()
        
        if self.Leave_Status_From_RM:
            existing_dh_leave = Depart_Head_Leaves.objects.filter(Emp_No=self.Emp_No, Leave_ID=self.Leave_ID).first()
            if not existing_dh_leave:  # Only create if it doesn't exist
                prio = Priority_Employees.objects.filter(Emp_Name=self.RM_Name, Emp_Status='Active').exists()
                if prio or self.RM_Name == self.BH_Name:
                    new_leave_details = Depart_Head_Leaves.objects.create(
                        Emp_No=self.Emp_No,
                        Name=self.Name,
                        Salary=self.Salary,
                        Designation=self.Designation,
                        Branch=self.Branch,
                        From_Date=self.From_Date,
                        Days_Leaves=self.Days_Leaves,
                        To_Date=self.To_Date,
                        Reason_For_Leave=self.Reason_For_Leave,
                        Contact_Number=self.Contact_Number,
                        Address=self.Address,
                        Date_Of_Application=self.Date_Of_Application,
                        Leave_Status_From_RM=self.Leave_Status_From_RM,
                        RM_Remarks=self.Remarks,
                        Type_Of_Leave=self.Type_Of_Leave,
                        Leave_ID=self.Leave_ID,
                        Division =self.Division,
                        Half_Day=self.Half_Day,
                        Half_Day_Selection=self.Half_Day_Selection,
                        C_Off_Date =self.C_Off_Date,
                        BH_Name=self.BH_Name,
                        Leave_Status_From_DH=self.Leave_Status_From_RM,
                        Remarks=self.Remarks,
                    )
                    new_leave_details.save()
                else:
                    new_leave_details = Depart_Head_Leaves.objects.create(
                        Emp_No=self.Emp_No,
                        Name=self.Name,
                        Salary=self.Salary,
                        Designation=self.Designation,
                        Branch=self.Branch,
                        From_Date=self.From_Date,
                        Days_Leaves=self.Days_Leaves,
                        To_Date=self.To_Date,
                        Reason_For_Leave=self.Reason_For_Leave,
                        Contact_Number=self.Contact_Number,
                        Address=self.Address,
                        Date_Of_Application=self.Date_Of_Application,
                        Leave_Status_From_RM=self.Leave_Status_From_RM,
                        RM_Remarks=self.Remarks,
                        Type_Of_Leave=self.Type_Of_Leave,
                        Leave_ID=self.Leave_ID,
                        Division =self.Division,
                        Half_Day=self.Half_Day,
                        Half_Day_Selection=self.Half_Day_Selection,
                        C_Off_Date =self.C_Off_Date,
                        BH_Name=self.BH_Name
                    )
                    new_leave_details.save()
        super(Reporting_Manager_Leaves,self).save(*args,**kwargs)



class Depart_Head_Leaves(models.Model):
    Emp_No = models.CharField(max_length=100)
    Name = models.CharField(max_length=100,null = True,blank = True)
    Salary = models.FloatField(null = True,blank = True)
    Designation = models.CharField(max_length=100,null = True,blank = True)
    Branch = models.CharField(max_length=100,null = True,blank = True)
    # Type_Of_Leave = models.CharField(max_length=100)
    From_Date = models.DateField(default=date.today)
    To_Date = models.DateField(default=date.today)
    Reason_For_Leave = models.TextField(null = True,blank=True)
    Contact_Number = models.BigIntegerField(null = True,blank = True)
    Address = models.CharField(max_length=255,null = True,blank = True)
    Date_Of_Application = models.DateField(default=date.today)
    Casual_Leaves=models.FloatField(default = 0)
    Sick_Leaves=models.FloatField(default = 0)
    Earned_Leaves=models.FloatField(default = 0)
    Previous_Earned_Leaves=models.FloatField(default = 0)
    Total_Earned_Leaves=models.FloatField(default = 0)
    Leave_Status_From_DH = models.CharField(max_length=100,null=True,blank=True)
    Leave_Status_From_RM = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100,null = True,blank = True)
    RM_Remarks = models.CharField(max_length=100,null = True,blank = True)
    # Approved_From = models.DateField(default=date.today)
    # Aprroved_To = models.DateField(default=date.today)
    Days_Leaves = models.FloatField(default = 0)
    # Paid_Leave = models.CharField(max_length=100,null = True,blank=True)
    Type_Of_Leave = models.CharField(max_length=100, null=True, blank=True)
    Leave_ID = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Half_Day = models.BooleanField(default=False)
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    C_Off_Date = models.DateField(null=True, blank=True)
    Mj_Leaves=models.FloatField(default = 0)
    Previous_Mj_Leaves=models.FloatField(default = 0)
    Total_Mj_Leaves=models.FloatField(default = 0)
    BH_Name = models.CharField(max_length=100,null=True,blank=True)
    Hr_Name=models.CharField(max_length=100,null=True,blank=True)
    BH_Escalation_status=models.CharField(max_length=100,default="Pending")
    HR_Escalation_status_BH=models.CharField(max_length=100,default="Pending")
    Timestamp = models.CharField(max_length=100, null=True, blank=True)


    def save(self,*args,**kwargs):
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.pk:
            previous_instance = Depart_Head_Leaves.objects.get(pk=self.pk)
            if previous_instance.Leave_Status_From_DH != "approved" and self.Leave_Status_From_DH == "approved":
                self.BH_Escalation_status = "Done"
                self.HR_Escalation_status_BH = "Done"
        if self.pk:
            previous_instance = Depart_Head_Leaves.objects.get(pk=self.pk)
            if previous_instance.Leave_Status_From_DH != "rejected" and self.Leave_Status_From_DH == "rejected":
                self.BH_Escalation_status = "Done"
                self.HR_Escalation_status_BH = "Done"

        Hr_Info=EmployeeAuth.objects.filter(designation = 'Hr Head').last()
        if Hr_Info:
            self.Hr_Name=Hr_Info.name  
        hr_info=EmployeeAuth.objects.filter(designation = 'Hr Head').last()
        if hr_info:
            Emp_No=hr_info.emp_id 
        # Notifi_Info = office_details_emp.objects.filter(Emp_Name=self.BH_Name).first()
        Notifi_Info = office_details_emp.objects.filter(Emp_Name=self.BH_Name,Division=self.Division,
            Designation='Business Head').exclude(Reporting_manager="SU").first()
        if Notifi_Info:
            BH_Emp_No=Notifi_Info.Emp_No
        
        leaves_info = Leaves_Form.objects.filter(Emp_No=self.Emp_No, Leave_ID=self.Leave_ID).first()
        if leaves_info:
            self.Reason_For_Leave = leaves_info.Reason_For_Leave
        if self.Type_Of_Leave=="Lop":
            self.Leave_Status_From_DH="Unauthorized Leave"
        leaves_info = Leaves_Data.objects.filter(Emp_No=self.Emp_No).order_by('-id').first()
        if leaves_info:
            self.Casual_Leaves = leaves_info.Casual_Leaves
            self.Sick_Leaves = leaves_info.Sick_Leaves
            self.Earned_Leaves = leaves_info.Earned_Leaves
            self.Previous_Earned_Leaves = leaves_info.Previous_Earned_Leaves
            self.Total_Earned_Leaves = leaves_info.Total_Earned_Leaves
            self.Mj_Leaves=leaves_info.Mj_Leaves
            self.Previous_Mj_Leaves=leaves_info.Previous_Mj_Leaves
            self.Total_Mj_Leaves=leaves_info.Total_Mj_Leaves
        
        # if self.Leave_Status_From_DH:
        #     notification_create=Notifications.objects.create(
        #             Emp_No=BH_Emp_No,
        #             Emp_Name=self.BH_Name,
        #             Assigned_Emp_No=Emp_No,
        #             Assigned_Emp_Name=self.Hr_Name ,
        #             Table_Name='Leave From BH'  
        #         )
        #     notification_create.save()
        
        
        
        if self.Leave_Status_From_DH:
        # Check if HR_Leaves instance already exists
            existing_hr_leave = HR_Leaves.objects.filter(Emp_No=self.Emp_No, Leave_ID=self.Leave_ID).first()
            if not existing_hr_leave:  # Only create if it doesn't exist
                new_leave_details = HR_Leaves.objects.create(
                    Emp_No=self.Emp_No,
                    Name=self.Name,
                    Salary=self.Salary,
                    Designation=self.Designation,
                    Branch=self.Branch,
                    From_Date=self.From_Date,
                    To_Date=self.To_Date,
                    Reason_For_Leave=self.Reason_For_Leave,
                    Contact_Number=self.Contact_Number,
                    Address=self.Address,
                    Date_Of_Application=self.Date_Of_Application,
                    Leave_Status_From_DH=self.Leave_Status_From_DH,
                    Remarks=self.Remarks,
                    Type_Of_Leave=[self.Type_Of_Leave],
                    Leave_ID=self.Leave_ID,
                    Division =self.Division,
                    Half_Day=self.Half_Day,
                    Half_Day_Selection=self.Half_Day_Selection,
                    C_Off_Date =self.C_Off_Date

                )
                new_leave_details.save()
                
        if self.BH_Escalation_status == 'Status not updated' and self.HR_Escalation_status_BH == 'Status not updated':
            Notifications.objects.create(
                    Emp_No=BH_Emp_No,
                    Emp_Name=self.BH_Name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=self.Hr_Name ,
                    Table_Name='Leave approval pending BH'  
                )
            Notifications.objects.create(
                    Emp_No=BH_Emp_No,
                    Emp_Name=self.BH_Name,
                    Assigned_Emp_No=BH_Emp_No,
                    Assigned_Emp_Name=self.BH_Name,
                    Table_Name='Pending leaves approval',
                    Message=self.BH_Escalation_status  
                )


        elif self.Leave_Status_From_DH:
            notification_create=Notifications.objects.create(
                    Emp_No=BH_Emp_No,
                    Emp_Name=self.BH_Name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=self.Hr_Name,
                    Table_Name='Leave From BH'  
                )
            notification_create.save()

        super(Depart_Head_Leaves,self).save(*args,**kwargs)

class HR_Leaves(models.Model):
    Emp_No = models.CharField(max_length=100)
    Name = models.CharField(max_length=100, null=True, blank=True)
    Salary = models.FloatField(null=True, blank=True)
    Designation = models.CharField(max_length=100, null=True, blank=True)
    Branch = models.CharField(max_length=100, null=True, blank=True)
    From_Date = models.DateField()
    To_Date = models.DateField()
    Reason_For_Leave = models.TextField(null = True,blank=True)
    Contact_Number = models.BigIntegerField(null=True, blank=True)
    Address = models.CharField(max_length=255, null=True, blank=True)
    Date_Of_Application = models.DateField(default=date.today)
    Casual_Leaves = models.FloatField(default=0)
    Sick_Leaves = models.FloatField(default=0)
    Earned_Leaves = models.FloatField(default=0)
    Previous_Earned_Leaves = models.FloatField(default=0)
    Total_Earned_Leaves = models.FloatField(default=0)
    Leave_Status_From_DH = models.CharField(max_length=100,null=True,blank=True)
    Remarks = models.CharField(max_length=100, null=True, blank=True)
    Given_Casual = models.FloatField(default=0)
    Given_Sick = models.FloatField(default=0)
    Given_Earned = models.FloatField(default=0)
    Given_Previous_Leaves = models.FloatField(null=True, blank=True)
    LOP = models.FloatField(default=0)
    Days_Leaves = models.FloatField(default=0)
    Leave_Status_From_HR = models.CharField(max_length=100, null=True, blank=True)
    Total_Days_Leaves = models.JSONField(default=list, null=True, blank=True)
    Total_Lop_Leaves = models.JSONField(default=list, null=True, blank=True)
    # Type_Of_Leave = models.CharField(max_length=100, null=True, blank=True)
    Type_Of_Leave = models.JSONField(default=list, null=True, blank=True)
    Hr_Reason = models.CharField(max_length=100, null=True, blank=True)
    Leave_ID = models.CharField(max_length=100, null=True, blank=True)
    Division = models.CharField(max_length=100, null=True, blank=True)
    Month = models.CharField(max_length=100, null=True, blank=True)
    Year = models.CharField(max_length=100, null=True, blank=True)
    Lop_count = models.FloatField(null=True, blank=True)
    Leave_Type = models.JSONField(default=list)
    Given_C_Off = models.FloatField(default=0)
    Given_Paid_Leave = models.FloatField(default=0)
    Count_C_Off = models.FloatField(default=0)
    Count_Paid_Leave = models.FloatField(default=0)
    Half_Day = models.BooleanField(default=False)  # Field to indicate if it's a half-day leave
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    C_Off_Date = models.DateField(null=True, blank=True)
    Mj_Leaves=models.FloatField(default = 0)
    Previous_Mj_Leaves=models.FloatField(default = 0)
    Total_Mj_Leaves=models.FloatField(default = 0)
    Given_Mj = models.FloatField(default=0)
    Hr_Name=models.CharField(max_length=100,null=True,blank=True)
    HR_Escalation_status=models.CharField(max_length=100,default="Pending")
    Timestamp = models.CharField(max_length=100, null=True, blank=True)
    Completed_HR_Timestamp = models.CharField(max_length=100, null=True, blank=True)

    def save(self, *args, **kwargs):
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.pk:
            previous_instance = HR_Leaves.objects.get(pk=self.pk)
            if previous_instance.Leave_Status_From_HR != "approved" and self.Leave_Status_From_HR == "approved":
                self.Completed_HR_Timestamp=datetime.now(pytz.timezone('Asia/Kolkata'))
                self.HR_Escalation_status = "Done"
        if self.pk:
            previous_instance = HR_Leaves.objects.get(pk=self.pk)
            if previous_instance.Leave_Status_From_HR != "rejected" and self.Leave_Status_From_HR == "rejected":
                self.Completed_HR_Timestamp=datetime.now(pytz.timezone('Asia/Kolkata'))
                self.HR_Escalation_status = "Done"

        Hr_Info=EmployeeAuth.objects.filter(designation = 'Hr Head').last()
        if Hr_Info:
            self.Hr_Name=Hr_Info.name  
        hr_info=EmployeeAuth.objects.filter(designation = 'Hr Head').last()
        if hr_info:
            Emp_No=hr_info.emp_id
        
        try:
            latest_leave = HR_Leaves.objects.filter(Emp_No=self.Emp_No).latest('id')
            leave_type = {
                'Sick_Leave': latest_leave.Given_Sick,
                'Casual_Leave': latest_leave.Given_Casual,
                'Previous_Earned_Leaves': latest_leave.Given_Earned,
                'LOP': latest_leave.LOP
            }
            self.Leave_Type = leave_type
        except HR_Leaves.DoesNotExist:
            self.Leave_Type = {}

        # Correctly handle half-day leave
        if self.Half_Day:
            self.Days_Leaves = 0.5
        else:
            days_diff = (self.To_Date - self.From_Date).days
            self.Days_Leaves = days_diff + 1 if days_diff >= 0 else 1

        leaves_info = Leaves_Data.objects.filter(Emp_No=self.Emp_No).order_by('-id').first()
        if leaves_info:
            self.Casual_Leaves = leaves_info.Casual_Leaves
            self.Sick_Leaves = leaves_info.Sick_Leaves
            self.Earned_Leaves = leaves_info.Earned_Leaves
            self.Previous_Earned_Leaves = leaves_info.Previous_Earned_Leaves
            self.Total_Earned_Leaves = leaves_info.Total_Earned_Leaves
            self.Mj_Leaves=leaves_info.Mj_Leaves
            self.Previous_Mj_Leaves=leaves_info.Previous_Mj_Leaves
            self.Total_Mj_Leaves=leaves_info.Total_Mj_Leaves

        Leaves_Info = Leaves_Data.objects.filter(Emp_No=self.Emp_No).latest('id')
        if self.Leave_Status_From_HR == 'approved':
            
            # notification_create=Notifications.objects.create(
            #                 Emp_No=Emp_No,
            #                 Emp_Name=self.Hr_Name,
            #                 Assigned_Emp_No=self.Emp_No,
            #                 Assigned_Emp_Name=self.Name,
            #                 Table_Name='HR Leaves'  
            #             )
            # notification_create.save()
            
            if self.LOP is None:
                self.LOP = 0.0
            if self.Given_Casual:
                if Leaves_Info.Casual_Leaves < self.Given_Casual:
                    raise ValidationError("Given casual leaves exceed available casual leaves.")
                self.Casual_Leaves = Leaves_Info.Casual_Leaves - self.Given_Casual
            if self.Given_Earned:
                if leaves_info.Previous_Earned_Leaves + leaves_info.Earned_Leaves < self.Given_Earned:
                    raise ValidationError("Given Earned leaves exceed the available Earned leaves.")
                elif Leaves_Info.Earned_Leaves < self.Given_Earned:
                    self.Earned_Leaves = Leaves_Info.Earned_Leaves - self.Given_Earned
                    self.Previous_Earned_Leaves = self.Previous_Earned_Leaves + self.Earned_Leaves
                    self.Earned_Leaves = 0
                else:
                    self.Earned_Leaves = Leaves_Info.Earned_Leaves - self.Given_Earned
                    
            if self.Given_Sick:
                if Leaves_Info.Sick_Leaves < self.Given_Sick:
                    raise ValidationError("Given sick leaves exceed the available sick leaves.")
                # Update Sick_Leaves correctly
                self.Sick_Leaves = Leaves_Info.Sick_Leaves - self.Given_Sick
            
            if self.Given_Mj:
                if leaves_info.Previous_Mj_Leaves + leaves_info.Mj_Leaves < self.Given_Mj:
                    raise ValidationError("Given Mj leaves exceed the available Mj Leaves.")
                elif Leaves_Info.Mj_Leaves < self.Given_Mj:
                    self.Mj_Leaves = Leaves_Info.Mj_Leaves - self.Given_Mj
                    self.Previous_Mj_Leaves = self.Previous_Mj_Leaves + self.Mj_Leaves
                    self.Mj_Leaves = 0
                else:
                    self.Mj_Leaves = Leaves_Info.Mj_Leaves - self.Given_Mj

            self.Total_Earned_Leaves = self.Earned_Leaves + self.Previous_Earned_Leaves
            self.Total_Mj_Leaves = self.Mj_Leaves + self.Previous_Mj_Leaves

            # Adjust salary if LOP is applied
            if self.LOP:
                Current_date = datetime.now().date()
                days_in_current_month = calendar.monthrange(Current_date.year, Current_date.month)[1]
                per_day_salary = self.Salary / days_in_current_month
                self.Salary = round((self.Salary) - (self.LOP * per_day_salary), 2)

            # Calculate Total_Lop_Leaves
            total_lop_dict = defaultdict(float)
            exist_leave_records = HR_Leaves.objects.filter(
                Emp_No=self.Emp_No,
                Date_Of_Application__year=self.Date_Of_Application.year,
                Leave_Status_From_HR='approved'
            )
            for record in exist_leave_records:
                month_name = record.From_Date.strftime('%B')
                month_year = f"{month_name} {record.From_Date.year}"
                total_lop_dict[month_year] += record.LOP
            month_name = self.From_Date.strftime('%B')
            month_year = f"{month_name} {self.From_Date.year}"
            # total_lop_dict[month_year] = self.LOP
            total_lop_leaves_list = [{'month': month_year, 'lop_leaves': lop_leaves} for month_year, lop_leaves in total_lop_dict.items()]
            self.Total_Lop_Leaves = total_lop_leaves_list

            if self.Total_Lop_Leaves:
                for item in self.Total_Lop_Leaves:
                    month_year = item.get('month')
                    lop_leaves = item.get('lop_leaves')
                    if month_year:
                        month, year = month_year.split(' ')
                        self.Month = month
                        self.Year = year
                    if lop_leaves is not None:
                        self.Lop_count = lop_leaves

            # Calculate Total_Days_Leaves
            total_days_leaves_dict = defaultdict(float)
            existing_leave_records = HR_Leaves.objects.filter( 
                Emp_No=self.Emp_No,
                Date_Of_Application__year=self.Date_Of_Application.year,
                Leave_Status_From_HR='approved'
            )
            for record in existing_leave_records:
                month_name = record.From_Date.strftime('%B')
                month_year = f"{month_name} {record.From_Date.year}"
                total_days_leaves_dict[month_year] += record.Days_Leaves
            month_name = self.From_Date.strftime('%B')
            month_year = f"{month_name} {self.From_Date.year}"
            total_days_leaves_dict[month_year] = self.Days_Leaves
            total_days_leaves_list = [{'month': month_year, 'days_leave': days_leave} for month_year, days_leave in total_days_leaves_dict.items()]
            self.Total_Days_Leaves = total_days_leaves_list

            leave_types = []

            if self.Given_Casual > 0:
                leave_types.append('Casual Leaves')
            if self.Given_Sick > 0:
                leave_types.append('Sick Leaves')
            if self.Given_Earned > 0:
                leave_types.append('Earned Leaves')
            if self.LOP > 0:
                leave_types.append('LOP')
            if self.Given_C_Off >0:
                leave_types.append('C-Off')
            if self.Given_Paid_Leave>0:
                leave_types.append('Paid Leave')
            if self.Given_Mj>0:
                leave_types.append('Mj Leave')
            self.Type_Of_Leave = leave_types
            
            if self.Leave_Status_From_HR == 'approved' and not hasattr(self, '_notification_created'):
                Notifications.objects.create(
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=self.Hr_Name,
                    Emp_No=self.Emp_No,
                    Emp_Name=self.Name,
                    Is_Modified=self.Leave_Status_From_HR,
                    Table_Name='Leave From HR'
                )
                self._notification_created = True  
        elif self.HR_Escalation_status == 'Status not updated':
            Notifications.objects.create(
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=self.Hr_Name,
                    Emp_No=Emp_No,
                    Emp_Name=self.Hr_Name,
                    Table_Name='Leave approval pending at your end',
                    Message=self.HR_Escalation_status  
                )
  
        # elif self.Leave_Status_From_HR == 'rejected':
            # notification_create=Notifications.objects.create(
            #             Emp_No=Emp_No,
            #             Emp_Name=self.Hr_Name,
            #             Assigned_Emp_No=self.Emp_No, 
            #             Assigned_Emp_Name=self.Name,
            #             Table_Name='HR Leaves'  
            #         )
            # notification_create.save()
            
        elif self.Leave_Status_From_HR == 'rejected' and not hasattr(self, '_notification_created'):
            Notifications.objects.create(
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=self.Hr_Name,
                    Emp_No=self.Emp_No, 
                    Emp_Name=self.Name,
                    Is_Modified=self.Leave_Status_From_HR,
                    Table_Name='Leave From HR'  
                )
            self._notification_created = True
            
            # Set Type_Of_Leave to the list of leave types
            # self.Type_Of_Leave = leave_types
        super(HR_Leaves, self).save(*args, **kwargs)

class Leave_Status(models.Model):
    Emp_No = models.CharField(max_length=100)
    Name = models.CharField(max_length=100,null = True,blank = True)
    Salary=models.FloatField(null = True,blank = True)
    Designation = models.CharField(max_length=100,null = True,blank = True)
    Branch = models.CharField(max_length=100,null = True,blank = True)
    From_Date = models.DateField()
    To_Date = models.DateField()
    Reason_For_Leave = models.TextField(null = True,blank=True)
    Contact_Number = models.BigIntegerField(null = True,blank = True)
    Address = models.CharField(max_length=255,null = True,blank = True)
    Date_Of_Application = models.DateField(default=date.today)
    Casual_Leaves=models.FloatField(default = 0)
    Sick_Leaves=models.FloatField(default = 0)
    Earned_Leaves=models.FloatField(default = 0)
    Previous_Earned_Leaves=models.FloatField(default = 0)
    Total_Earned_Leaves=models.FloatField(default = 0)
    Leave_Status_From_DH = models.CharField(max_length=100)
    Remarks = models.CharField(max_length=100,null = True,blank=True)
    Given_Casual = models.FloatField(null = True,blank = True)
    Given_Sick = models.FloatField(null=True,blank=True)
    Given_Earned = models.FloatField(null = True,blank=True)
    Given_Previous_Leaves = models.FloatField(null = True,blank=True)
    LOP = models.FloatField(null = True,blank= True)
    Days_Leaves = models.FloatField(default = 0)
    Leave_Status_From_HR= models.CharField(max_length=100,null = True,blank=True)
    Total_Days_Leaves = models.JSONField(default=list,null = True,blank = True)
    Total_Lop_Leaves = models.JSONField(default=list,null = True,blank = True)
    Type_Of_Leave= models.CharField(max_length=100,null=True,blank=True)
    Hr_Reason=models.CharField(max_length=100,null=True,blank=True)
    Given_C_Off=models.FloatField(default=0)
    Given_Paid_Leave=models.FloatField(default=0)
    C_Off_Date = models.DateField(null=True, blank=True)
    Half_Day = models.BooleanField(default=False)
    Half_Day_Selection = models.CharField(max_length=10, choices=[('Morning', 'Morning'), ('Afternoon', 'Afternoon')], null=True, blank=True)
    Mj_Leaves=models.FloatField(default = 0)
    Previous_Mj_Leaves=models.FloatField(default = 0)
    Total_Mj_Leaves=models.FloatField(default = 0)

class Interview_Form(models.Model):
    Candidate_ID = models.CharField(max_length = 100)
    Interview_For_Position = models.CharField(max_length = 100, null = True,blank = True)
    Candidate_Name = models.CharField(max_length = 100)
    Desig_Deprt = models.CharField(max_length = 100,null = True,blank = True)
    Interview1_Date = models.DateTimeField(null = True)
    Interview2_Date = models.DateTimeField(null = True)
    # Interview1_Date = models.DateField(null = True)
    # Interview2_Date = models.DateField(null = True)
    Location = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Name1 = models.CharField(max_length = 100,null = True,blank = True)
    Desig_Deprt1 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Name2 = models.CharField(max_length = 100,null = True,blank = True)
    Desig_Deprt2 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Name3 = models.CharField(max_length = 100,null = True,blank = True)
    Desig_Deprt3 = models.CharField(max_length = 100,null = True,blank = True)
    Qualification_R = models.FloatField(default=0)
    Job_knowledge_R = models.FloatField(default=0)
    Experience_Profile_R = models.FloatField(default=0)
    Consistency_in_changing_jobs_R = models.FloatField(default=0)
    Functional_knowledge_R = models.FloatField(default=0)
    Attitude_towards_learning_R = models.FloatField(default=0)
    Confidence_level_R = models.FloatField(default=0)
    Clarity_of_thought_R = models.FloatField(default=0)
    Presentation_skills_R = models.FloatField(default=0)
    Communication_skills_R = models.FloatField(default=0)
    Analytical_skills_R =  models.FloatField(default=0)
    Logical_reasoning_R = models.FloatField(default=0)
    Openness_R = models.FloatField(default=0)
    Personality_apperance_R = models.FloatField(default=0)
    Overall_Rating_Avg = models.FloatField(null = True,blank = True)
    Joining_time_required = models.CharField(max_length = 100,blank = True)
    Present_CTC = models.CharField(max_length = 100,blank = True)
    Expected_CTC = models.CharField(max_length = 100,blank = True)
    Other_Comments_Any = models.CharField(max_length = 100,blank = True)
    Interview_Completed = models.CharField(max_length=100,default="no")
    Interview_Status = models.CharField(max_length=100,default="pending")
    Interview_Cancelled = models.BooleanField(default=False)
    Interviewer_Emp1 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Emp2 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Emp3 = models.CharField(max_length = 100,null = True,blank = True)


    # image = models.FileField(upload_to='pdfs/')
    # image_name = models.CharField(max_length=100)

    @classmethod
    def get_ratings(cls, candidate_id, interviewer_name=None):
        queryset = cls.objects.filter(Candidate_ID=candidate_id)
        result = []

        overall_qualification_avg = queryset.aggregate(avg_qualification=Avg('Qualification_R'))['avg_qualification']
        overall_job_knowledge_avg = queryset.aggregate(avg_job_knowledge=Avg('Job_knowledge_R'))['avg_job_knowledge']
        overall_experience_profile_avg = queryset.aggregate(avg_experience_profile=Avg('Experience_Profile_R'))['avg_experience_profile']
        overall_consistency_in_changing_jobs_avg = queryset.aggregate(avg_consistency_in_changing_jobs = Avg('Consistency_in_changing_jobs_R'))['avg_consistency_in_changing_jobs']
        overall_functional_knowledge= queryset.aggregate(avg_functional_knowledge = Avg('Functional_knowledge_R'))['avg_functional_knowledge']
        overall_attitude_towards_learning_avg = queryset.aggregate(avg_attitude_towards_learning = Avg('Attitude_towards_learning_R'))['avg_attitude_towards_learning']
        overall_confidence_level_avg = queryset.aggregate(avg_confidence_level = Avg('Confidence_level_R'))['avg_confidence_level']
        overall_clarity_of_thought = queryset.aggregate(avg_clarity_of_thought = Avg('Clarity_of_thought_R'))['avg_clarity_of_thought']
        overall_presentation_skills = queryset.aggregate(avg_presentation_skills = Avg('Presentation_skills_R'))['avg_presentation_skills']
        overall_communication_skills = queryset.aggregate(avg_communication_skills = Avg('Communication_skills_R'))['avg_communication_skills']
        overall_analytical_skills = queryset.aggregate(avg_analytical_skills = Avg('Analytical_skills_R'))['avg_analytical_skills']
        overall_logical_reasoning = queryset.aggregate(avg_logical_reasoning = Avg('Logical_reasoning_R'))['avg_logical_reasoning']
        overall_openness = queryset.aggregate(avg_openness = Avg('Openness_R'))['avg_openness']
        overall_personality_apperance = queryset.aggregate(avg_personality_apperance = Avg('Personality_apperance_R'))['avg_personality_apperance'] 
        if interviewer_name:
            # Filter by candidate_id and interviewer_name using Q objects
            queryset = queryset.filter(
                Q(Interviewer_Name1=interviewer_name) |
                Q(Interviewer_Name2=interviewer_name) |
                Q(Interviewer_Name3=interviewer_name)
            )

            # Extract the individual ratings provided by the specified interviewer
            for interview in queryset:
                overall_avg = interview.Overall_Rating_Avg
                interviewer_rating = getattr(interview, f'{interviewer_name}_R', None)
                result.append({
                    "Candidate_ID": interview.Candidate_ID,
                    "Interview_For_Position":interview.Interview_For_Position,
                    "Desig_Deprt":interview.Desig_Deprt,
                    "Candidate_Name": interview.Candidate_Name,
                    "Interview1_Date":interview.Interview1_Date,
                    "Interview2_Date":interview.Interview2_Date,
                    "Location":interview.Location,
                    "Interviewer_Name": interviewer_name,
                    "Desig_Deprt1":interview.Desig_Deprt1,
                    "Desig_Deprt2":interview.Desig_Deprt2,
                    "Desig_Deprt3":interview.Desig_Deprt3,
                    "Qualification_R":interview.Qualification_R,
                    "Job_knowledge_R":interview.Job_knowledge_R,
                    "Experience_Profile_R":interview.Experience_Profile_R,
                    "Consistency_in_changing_jobs_R":interview.Consistency_in_changing_jobs_R,
                    "Functional_knowledge_R":interview.Functional_knowledge_R,
                    "Attitude_towards_learning_R":interview.Attitude_towards_learning_R,
                    "Confidence_level_R":interview.Confidence_level_R,
                    "Clarity_of_thought_R":interview.Clarity_of_thought_R,
                    "Presentation_skills_R":interview.Presentation_skills_R,
                    "Communication_skills_R":interview.Communication_skills_R,
                    "Analytical_skills_R":interview.Analytical_skills_R,
                    "Logical_reasoning_R":interview.Logical_reasoning_R,
                    "Openness_R":interview.Openness_R,
                    "Personality_apperance_R":interview.Personality_apperance_R,
                    "Overall_Avg": overall_avg,
                    "Joining_time_required":interview.Joining_time_required,
                    "Present_CTC":interview.Present_CTC,
                    "Expected_CTC":interview.Expected_CTC,
                    "Other_Comments_Any":interview.Other_Comments_Any,
                    "Interview_Completed":interview.Interview_Completed,
                    "Interviewer_Emp1":interview.Interviewer_Emp1,
                    "Interviewer_Emp2":interview.Interviewer_Emp2,
                    "Interviewer_Emp3":interview.Interviewer_Emp3

                    # "Interviewer_Rating": interviewer_rating
                })
        else:
            # If interviewer_name is not provided, get individual and overall average ratings
            overall_avg = queryset.aggregate(overall_avg=Avg('Overall_Rating_Avg'))['overall_avg']
            result.append({
                "Candidate_ID": queryset.first().Candidate_ID,
                "Candidate_Name": queryset.first().Candidate_Name,
                "Interview_For_Position":queryset.first().Interview_For_Position,
                "Desig_Deprt":queryset.first().Desig_Deprt,
                "Location":queryset.first().Location,
                "Interview1_Date":queryset.first().Interview1_Date,
                "Interview2_Date":queryset.first().Interview2_Date,
                "Overall_Qualification_Avg": round(overall_qualification_avg,2),
                "Overall_Job_Knowledge_Avg": round(overall_job_knowledge_avg,2),
                "Overall_Experience_Profile_Avg": round(overall_experience_profile_avg,2),
                "Overall_Consistency_In_Changing_Jobs_Avg":round(overall_consistency_in_changing_jobs_avg,2),
                "Overall_Functional_Knowledge_Avg":round(overall_functional_knowledge,2),
                "Overall_Attitude_Towards_Learning_Avg":round(overall_attitude_towards_learning_avg,2),
                "Overall_Confidence_Level":round(overall_confidence_level_avg,2),
                "Overall_Clarity_Of_Thoughts_Avg":round(overall_clarity_of_thought,2),
                "Overall_Presenation_Skills_Avg":round(overall_presentation_skills,2),
                "Overall_Communication_Skills_Avg":round(overall_communication_skills,2),
                "Overall_Analytical_Skills_Avg":round(overall_analytical_skills,2),
                "Overall_Logical_Reasoning":round(overall_logical_reasoning,2),
                "Overall_Openness":round(overall_openness,2),
                "Overall_Personality_Apperance":round(overall_personality_apperance,2),
                "All_Members_Avg": round(overall_avg,2),
                "Interviewer_Emp1":queryset.first().Interviewer_Emp1,
                "Interviewer_Emp2":queryset.first().Interviewer_Emp2,
                "Interviewer_Emp3":queryset.first().Interviewer_Emp3
                
            })

            for interview in queryset:
                individual_ratings = {}
                for i in range(1, 4):
                    interviewer_name = getattr(interview, f'Interviewer_Name{i}', None)
                    if interviewer_name:
                        # Include the designation and department for each interviewer
                        desig_deprt = getattr(interview, f'Desig_Deprt{i}', None)
                        if desig_deprt:
                            individual_ratings["Interviewer_Name"] = interviewer_name
                            individual_ratings["Desig_Deprt"] = desig_deprt
                            break
                result.append({
                    "Candidate_ID": interview.Candidate_ID,
                    "Interview_For_Position":interview.Interview_For_Position,
                    "Desig_Deprt":interview.Desig_Deprt,
                    "Candidate_Name": interview.Candidate_Name,
                    **individual_ratings,
                    "Interview1_Date":interview.Interview1_Date,
                    "Interview2_Date":interview.Interview2_Date,
                    "Location":interview.Location,
                    "Qualification_R":interview.Qualification_R,
                    "Job_knowledge_R":interview.Job_knowledge_R,
                    "Experience_Profile_R":interview.Experience_Profile_R,
                    "Consistency_in_changing_jobs_R":interview.Consistency_in_changing_jobs_R,
                    "Functional_knowledge_R":interview.Functional_knowledge_R,
                    "Attitude_towards_learning_R":interview.Attitude_towards_learning_R,
                    "Confidence_level_R":interview.Confidence_level_R,
                    "Clarity_of_thought_R":interview.Clarity_of_thought_R,
                    "Presentation_skills_R":interview.Presentation_skills_R,
                    "Communication_skills_R":interview.Communication_skills_R,
                    "Analytical_skills_R":interview.Analytical_skills_R,
                    "Logical_reasoning_R":interview.Logical_reasoning_R,
                    "Openness_R":interview.Openness_R,
                    "Personality_apperance_R":interview.Personality_apperance_R,
                    "Overall_Avg": interview.Overall_Rating_Avg ,
                    "Joining_time_required":interview.Joining_time_required,
                    "Present_CTC":interview.Present_CTC,
                    "Expected_CTC":interview.Expected_CTC,
                    "Other_Comments_Any":interview.Other_Comments_Any,
                    "Interview_Completed":interview.Interview_Completed,
                    "Interviewer_Emp1":interview.Interviewer_Emp1,
                    "Interviewer_Emp2":interview.Interviewer_Emp2,
                    "Interviewer_Emp3":interview.Interviewer_Emp3
                })

        return result
    
    def save(self,*args,**kwargs):
        if self.Interview_Completed.lower() == "yes":
            self.Interview_Status = "completed"
        elif self.Interview_Cancelled:
            self.Interview_Status = "Cancelled"
        else:
            self.Interview_Status = "pending"
        # self.Interview2_Date=self.Interview1_Date
        ratings = [self.Qualification_R,self.Job_knowledge_R,self.Experience_Profile_R,self.Consistency_in_changing_jobs_R,self.Functional_knowledge_R,self.Logical_reasoning_R,self.Openness_R,
                   self.Attitude_towards_learning_R,self.Confidence_level_R,self.Clarity_of_thought_R,self.Presentation_skills_R,self.Communication_skills_R,self.Analytical_skills_R,self.Personality_apperance_R          
        ]
        ratings = [rating for rating in ratings if rating is not None]

        if ratings:
            overall_rating_avg = sum(ratings) / len(ratings)
            self.Overall_Rating_Avg = round(overall_rating_avg,2)
        else:
            self.Overall_Rating_Avg = None
        
        hr_info = EmployeeAuth.objects.filter(designation='Hr Head').last()
        if hr_info:
            Emp_Name = hr_info.name
            Emp_No = hr_info.emp_id
        
        # Retrieve employee numbers for interviewers
        assigned_emp_nos = []
        assigned_emp_names = []

        for interviewer_name in [self.Interviewer_Name1, self.Interviewer_Name2, self.Interviewer_Name3]:
            if interviewer_name:
                off_info = office_details_emp.objects.filter(Emp_Name=interviewer_name).exclude(Reporting_manager='SU').first()
                if off_info:
                    assigned_emp_nos.append(off_info.Emp_No)
                    assigned_emp_names.append(interviewer_name)
        
        # Create notifications for each assigned employee
        if self.Interview_Status == "pending":
            for emp_no, emp_name in zip(assigned_emp_nos, assigned_emp_names):
                notification_create = Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=emp_no,
                    Assigned_Emp_Name=emp_name,
                    Table_Name='Interviews'
                )
                notification_create.save()
        elif self.Interview_Status == "completed"and not hasattr(self, '_notification_created'):
            for emp_no, emp_name in zip(assigned_emp_nos, assigned_emp_names):
                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=emp_no,
                    Assigned_Emp_Name=emp_name,
                    Is_Modified=self.Interview_Status,
                    Table_Name='Interviews'
                )
                self._notification_created = True
        
        super(Interview_Form,self).save(*args,**kwargs)

class Interview_Final_Status(models.Model):
    Candidate_ID = models.CharField(max_length = 100,null = True,blank = True)
    Name = models.CharField(max_length=100,null = True,blank = True)
    Status = models.CharField(max_length=100,null = True,blank=True)
    Offer_Letter_Status = models.CharField(max_length=100,null = True,blank=True)

from django.db import models
from datetime import date

class Offer_Letter_Form(models.Model):
    Candidate_ID = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default=date.today)
    Title = models.CharField(max_length=100, null=True, blank=True)
    Name = models.CharField(max_length=100, null=True, blank=True)
    Designation = models.CharField(max_length=100, null=True, blank=True)
    Department = models.CharField(max_length=100, null=True, blank=True)
    Joining_Date = models.DateField(default=date.today)
    Place_Of_Posting = models.CharField(max_length=100, null=True, blank=True)
    Salary_Details = models.CharField(max_length=100, null=True, blank=True)
    Yours_Sincerely = models.CharField(max_length=100, null=True, blank=True)
    password = models.CharField(max_length=100, null=True, blank=True)
    Basic_Salary_Month = models.BigIntegerField(default=0)
    HRA_Month = models.BigIntegerField(default=0)
    Special_Allowance_Month = models.BigIntegerField(default=0)
    Gross_Month = models.BigIntegerField(default=0)
    PF_Deduct_Month = models.BigIntegerField(default=0)
    ESI_Deduct_Month = models.BigIntegerField(default=0)
    PT_Deduct_Month = models.BigIntegerField(default=0)
    Net_Pay_Month = models.BigIntegerField(default=0)
    Basic_Salary_Year = models.BigIntegerField(default=0)
    HRA_Year = models.BigIntegerField(default=0)
    Special_Allowance_Year = models.BigIntegerField(default=0)
    Gross_Year = models.BigIntegerField(default=0)
    PF_Deduct_Year = models.BigIntegerField(default=0)
    ESI_Deduct_Year = models.BigIntegerField(default=0)
    PT_Deduct_Year = models.BigIntegerField(default=0)
    Net_Pay_Year = models.BigIntegerField(default=0)
    Status = models.CharField(max_length=100, null=True, blank=True)
    Rolls = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if self.Rolls != 'Off_Rolls':
            # self.Gross_Month = self.Basic_Salary_Month + self.HRA_Month + self.Special_Allowance_Month
            self.Basic_Salary_Month=self.Gross_Month / 2.0
            self.HRA_Month = self.Basic_Salary_Month * 0.3
            self.Special_Allowance_Month=self.Gross_Month-self.Basic_Salary_Month-self.HRA_Month
            if self.Basic_Salary_Month < 15000:
                self.PF_Deduct_Month = self.Basic_Salary_Month * 0.12
            else:
                self.PF_Deduct_Month = 15000 * 0.12

            if self.Gross_Month <= 21000:
                self.ESI_Deduct_Month = self.Gross_Month * 0.0075
            else:
                self.ESI_Deduct_Month = 0

            if self.Gross_Month <= 15000:
                self.PT_Deduct_Month = 0
            elif self.Gross_Month <= 20000:
                self.PT_Deduct_Month = 150
            else:
                self.PT_Deduct_Month = 200

            self.Net_Pay_Month = self.Gross_Month - (self.PF_Deduct_Month + self.ESI_Deduct_Month + self.PT_Deduct_Month)
            self.Basic_Salary_Year = self.Basic_Salary_Month * 12
            self.HRA_Year = self.HRA_Month * 12
            self.Special_Allowance_Year = self.Special_Allowance_Month * 12
            self.Gross_Year = self.Gross_Month * 12
            self.PF_Deduct_Year = self.PF_Deduct_Month * 12
            self.ESI_Deduct_Year = self.ESI_Deduct_Month * 12
            self.PT_Deduct_Year = self.PT_Deduct_Month * 12
            self.Net_Pay_Year = self.Net_Pay_Month * 12
        else:
            self.Gross_Month = self.Gross_Month
            self.Basic_Salary_Month=0
            self.HRA_Month = 0
            self.Special_Allowance_Month = 0
            self.PF_Deduct_Month = 0
            self.ESI_Deduct_Month = 0
            self.PT_Deduct_Month = 0
            self.Net_Pay_Month = self.Gross_Month
            self.Basic_Salary_Year = 0
            self.HRA_Year = 0
            self.Special_Allowance_Year = 0
            self.Gross_Year = self.Gross_Month * 12
            self.PF_Deduct_Year = 0
            self.ESI_Deduct_Year = 0
            self.PT_Deduct_Year = 0
            self.Net_Pay_Year = self.Net_Pay_Month * 12

        self.password = self.Candidate_ID + "@password"

        if self.password:
            self.Status = "Generated"

        super().save(*args, **kwargs)

        # Create related Appointment_Letter_Form instance
        Appointment_Data = Appointment_Letter_Form.objects.create(
            Candidate_ID=self.Candidate_ID,
            Title=self.Title,
            Name=self.Name,
            Best_Regards=self.Yours_Sincerely,
            Basic_Salary_Month=self.Basic_Salary_Month,
            HRA_Month=self.HRA_Month,
            Special_Allowance_Month=self.Special_Allowance_Month,
            Gross_Month=self.Gross_Month,
            PF_Deduct_Month=self.PF_Deduct_Month,
            ESI_Deduct_Month=self.ESI_Deduct_Month,
            PT_Deduct_Month=self.PT_Deduct_Month,
            Net_Pay_Month=self.Net_Pay_Month,
            Basic_Salary_Year=self.Basic_Salary_Year,
            HRA_Year=self.HRA_Year,
            Special_Allowance_Year=self.Special_Allowance_Year,
            Gross_Year=self.Gross_Year,
            PF_Deduct_Year=self.PF_Deduct_Year,
            ESI_Deduct_Year=self.ESI_Deduct_Year,
            PT_Deduct_Year=self.PT_Deduct_Year,
            Net_Pay_Year=self.Net_Pay_Year,
            Designation=self.Designation,
            Department=self.Department,
            Joining_Date=self.Joining_Date,
            Place_Of_Posting=self.Place_Of_Posting
        )
        Appointment_Data.save()

        # Update related Interview_Final_Status instance
        interview_final_status = Interview_Final_Status.objects.filter(Candidate_ID=self.Candidate_ID).first()
        if interview_final_status:
            interview_final_status.Offer_Letter_Status = "Generated"
            interview_final_status.save()
class Appointment_Letter_Form(models.Model):
    Candidate_ID = models.CharField(max_length = 100,null = True,blank = True)
    Date = models.DateField(default=date.today)
    Title = models.CharField(max_length=100, null=True, blank=True)
    Name = models.CharField(max_length=100,null = True,blank = True)
    Address = models.CharField(max_length=100,null = True,blank = True)
    Best_Regards = models.CharField(max_length=100,null = True,blank = True)
    Basic_Salary_Month = models.BigIntegerField(default=0)
    HRA_Month = models.BigIntegerField(default=0)
    Special_Allowance_Month = models.BigIntegerField(default=0)
    Gross_Month = models.BigIntegerField(default=0)
    PF_Deduct_Month = models.BigIntegerField(default=0)
    ESI_Deduct_Month =models.BigIntegerField(default=0)
    PT_Deduct_Month = models.BigIntegerField(default=0)
    Net_Pay_Month = models.BigIntegerField(default=0)
    Basic_Salary_Year = models.BigIntegerField(default=0)
    HRA_Year = models.BigIntegerField(default=0)
    Special_Allowance_Year = models.BigIntegerField(default=0)
    Gross_Year = models.BigIntegerField(default=0)
    PF_Deduct_Year = models.BigIntegerField(default=0)
    ESI_Deduct_Year =models.BigIntegerField(default=0)
    PT_Deduct_Year = models.BigIntegerField(default=0)
    Net_Pay_Year= models.BigIntegerField(default=0)
    Designation = models.CharField(max_length=100,null = True,blank = True)
    Department = models.CharField(max_length=100,null = True,blank = True)
    Joining_Date = models.DateField(default=date.today)
    Place_Of_Posting = models.CharField(max_length=100,null = True,blank=True)
class Candidate_Login(models.Model):
    Candidate_ID = models.CharField(max_length = 100,null = True,blank = True)
    Name = models.CharField(max_length=100,null = True,blank = True)
    password=models.CharField(max_length=100,null=True,blank=True)
    Password_Dis=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default=date.today)
    Emp_Status=models.CharField(max_length=100,default="Active")
class Permissions(models.Model):
    Screen_Name = models.CharField(max_length=100, null=True, blank=True)
    Screen_Url = models.CharField(max_length=100, null=True, blank=True)
    Screen_Code = models.BigIntegerField(null=True, blank=True)

class permissions_on_the_methods(models.Model):
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Screen_Url = models.CharField(max_length=100,null=True,blank=True)
    Screen_Name=models.CharField(max_length=100,null=True,blank=True)
    update = models.BooleanField(default=False)
    View = models.BooleanField(default=False)
    Delete = models.BooleanField(default=False)
    Submit = models.BooleanField(default=False)
    Screen_Permission = models.BooleanField(default=False)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    All_View = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        try:
            if self.Emp_Name is None:
                off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
                self.Emp_Name=off_info.Emp_Name
                self.Division=off_info.Division
                self.Designation=off_info.Designation
        except:
            pass
        if self.update or self.View or self.Delete or self.Submit:
            self.Screen_Permission = True
        else:
            self.Screen_Permission = False
        super().save(*args, **kwargs)


class PaySheet(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.BigIntegerField(null=True,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Employee_Name=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Location=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    PF_No=models.CharField(max_length = 100,null=True,blank=True)
    UAN=models.CharField(max_length = 100,null=True,blank=True)
    ESI_No=models.CharField(max_length = 100,null=True,blank=True)
    # Previous_Gross=models.BigIntegerField()
    # Increment=models.BigIntegerField(default=0)
    Earning_Gross_Actual=models.BigIntegerField(default=0)
    Basic_Actual=models.BigIntegerField(default=0)
    HRA_Actual=models.BigIntegerField(default=0)
    Special_Allowance_Actual=models.BigIntegerField(default=0)
    Food_Allowance_Actual=models.BigIntegerField(default=0)
    Gross_Actual=models.BigIntegerField(default=0)
    # Arrears_Actual=models.BigIntegerField(default=0)
    Total_Gross_Actual=models.BigIntegerField(default=0)
    # Other_Reimbursments_Actual=models.BigIntegerField(default=0)
    PF_Actual=models.BigIntegerField(default=0)
    ESI_Actual=models.BigIntegerField(default=0)
    PT_Actual=models.BigIntegerField(default=0)
    # TDS_Acutal=models.BigIntegerField(default=0)
    # Salary_Advance_Loan_Actual=models.BigIntegerField(default=0)
    # House_Rent_Actual=models.BigIntegerField(default=0)
    # Other_Deductions_Actual=models.BigIntegerField(default=0)
    # CHK_TOT=models.BigIntegerField(default=0)
    Total_Days=models.BigIntegerField(default=0)
    Absent_LOP=models.FloatField(default=0)
    Net_Days=models.FloatField(default=0)
    Basic_Current=models.BigIntegerField(default=0)
    HRA_Current=models.BigIntegerField(default=0)
    Special_Allowance_Current=models.BigIntegerField(default=0)
    Food_Allowane_Current=models.BigIntegerField(default=0)
    Gross_Current=models.BigIntegerField(default=0)
    Arrears_Current=models.BigIntegerField(default=0)
    Arrears_Remarks = models.CharField(max_length = 100,null = True)
    Total_Gross_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current_Remarks = models.CharField(max_length = 100,null = True)
    # Earning_Gross_Current=models.BigIntegerField(default=0)
    PF_Current=models.BigIntegerField(default=0)
    ESI_Current=models.BigIntegerField(default=0)
    PT_Current=models.BigIntegerField(default=0)
    TDS_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current_Remarks=models.CharField(max_length = 100,null = True)
    # House_Rent_Current=models.BigIntegerField(default=0)
    Other_Deductions_Current=models.BigIntegerField(default=0)
    Other_Deductions_Current_Remarks = models.CharField(max_length = 100,null = True)
    Total_Earnings=models.BigIntegerField(default=0)
    Total_Deductions=models.BigIntegerField(default=0)
    # Other_Details=models.BigIntegerField(default=0)
    # Bonus=models.BigIntegerField(default=0)
    # Net_Payable=models.BigIntegerField(default=0)
    # Net_Payable_Before_Bonus=models.BigIntegerField(default=0)
    Net_Payable = models.BigIntegerField(default = 0)
    Status=models.CharField(max_length=100,default="pending")
    PF_Basic=models.BigIntegerField(default=0)
    PF_EE=models.BigIntegerField(default=0)
    Total_PF=models.BigIntegerField(default=0)
    EE_Gross=models.BigIntegerField(default=0)
    ESI_EE=models.BigIntegerField(default=0)
    ER=models.BigIntegerField(default=0)
    Total_EE_ER=models.BigIntegerField(default=0)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    Bank_Acc_No=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    PAN=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    PaySheet_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Month_Days = models.IntegerField(null=True,blank=True)
    Rolls=models.CharField(max_length=100,null=True,blank=True)
    Month_ID = models.CharField(max_length=100,null=True,blank=True)
    sequence = models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks_Post = models.CharField(max_length=100,null=True,blank=True)
    Bh_Status = models.CharField(max_length=100,default="pending")
    Send_To_Finance = models.CharField(max_length=100,null=True,blank=True)
    Finance_Release = models.CharField(max_length=100,default="pending")
    Payment_Status = models.CharField(max_length=100,default="open")
    Employee_Status = models.CharField(max_length=100, null=True, blank=True)
    Hold_Status=models.CharField(max_length=100, null=True, blank=True)
    Hold_Status_Date=models.DateField(null=True, blank=True)
    Hold_Status_Updated_By=models.CharField(max_length=100, null=True, blank=True)
    Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
    UTR_No= models.CharField(max_length=100,null=True,blank=True)
    uploaded_Date=models.DateField(null=True, blank=True)
    Released_Status=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if self.Status == "cancelled":
            Cancelled_PaySheet.objects.create(
                Emp_No=self.Emp_No,
                Month=self.Month,
                Year=self.Year,
                Division=self.Division,
                Employee_Name=self.Employee_Name,
                Department=self.Department,
                Designation=self.Designation,
                Location=self.Location,
                DOJ=self.DOJ,
                PF_No=self.PF_No,
                UAN=self.UAN,
                ESI_No=self.ESI_No,
                Earning_Gross_Actual=self.Earning_Gross_Actual,
                Basic_Actual=self.Basic_Actual,
                HRA_Actual=self.HRA_Actual,
                Special_Allowance_Actual=self.Special_Allowance_Actual,
                Food_Allowance_Actual=self.Food_Allowance_Actual,
                Gross_Actual=self.Gross_Actual,
                Total_Gross_Actual=self.Total_Gross_Actual,
                PF_Actual=self.PF_Actual,
                ESI_Actual=self.ESI_Actual,
                PT_Actual=self.PT_Actual,
                Total_Days=self.Total_Days,
                Absent_LOP=self.Absent_LOP,
                Net_Days=self.Net_Days,
                Basic_Current=self.Basic_Current,
                HRA_Current=self.HRA_Current,
                Special_Allowance_Current=self.Special_Allowance_Current,
                Food_Allowane_Current=self.Food_Allowane_Current,
                Gross_Current=self.Gross_Current,
                Arrears_Current=self.Arrears_Current,
                Arrears_Remarks=self.Arrears_Remarks,
                Total_Gross_Current=self.Total_Gross_Current,
                Other_Reimbursments_Current=self.Other_Reimbursments_Current,
                Other_Reimbursments_Current_Remarks=self.Other_Reimbursments_Current_Remarks,
                PF_Current=self.PF_Current,
                ESI_Current=self.ESI_Current,
                PT_Current=self.PT_Current,
                TDS_Current=self.TDS_Current,
                Salary_Advance_Loan_Current=self.Salary_Advance_Loan_Current,
                Salary_Advance_Loan_Current_Remarks=self.Salary_Advance_Loan_Current_Remarks,
                Other_Deductions_Current=self.Other_Deductions_Current,
                Other_Deductions_Current_Remarks=self.Other_Deductions_Current_Remarks,
                Total_Earnings=self.Total_Earnings,
                Total_Deductions=self.Total_Deductions,
                Net_Payable=self.Net_Payable,
                Status=self.Status,
                PF_Basic=self.PF_Basic,
                PF_EE=self.PF_EE,
                Total_PF=self.Total_PF,
                EE_Gross=self.EE_Gross,
                ESI_EE=self.ESI_EE,
                ER=self.ER,
                Total_EE_ER=self.Total_EE_ER,
                Bank_Name=self.Bank_Name,
                Bank_Branch=self.Bank_Branch,
                Bank_Acc_No=self.Bank_Acc_No,
                IFSC_Code=self.IFSC_Code,
                PAN=self.PAN,
                Branch=self.Branch,
                PaySheet_Remarks=self.PaySheet_Remarks,
                Month_Days=self.Month_Days,
                Rolls=self.Rolls,
                Month_ID=self.Month_ID,
                sequence=self.sequence,
                Send_To_Bh=self.Send_To_Bh,
                Bh_Remarks=self.Bh_Remarks,
                Bh_Status=self.Bh_Status,
                Bh_Remarks_Post=self.Bh_Remarks_Post,
                Send_To_Finance=self.Send_To_Finance,
                Finance_Release=self.Finance_Release,
                Payment_Status=self.Payment_Status
            )
            self.delete()
        else:
            super(PaySheet, self).save(*args, **kwargs)

class Cancelled_PaySheet(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.BigIntegerField(null=True,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Employee_Name=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Location=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    PF_No=models.CharField(max_length = 100,null=True,blank=True)
    UAN=models.CharField(max_length = 100,null=True,blank=True)
    ESI_No=models.CharField(max_length = 100,null=True,blank=True)
    # Previous_Gross=models.BigIntegerField()
    # Increment=models.BigIntegerField(default=0)
    Earning_Gross_Actual=models.BigIntegerField(default=0)
    Basic_Actual=models.BigIntegerField(default=0)
    HRA_Actual=models.BigIntegerField(default=0)
    Special_Allowance_Actual=models.BigIntegerField(default=0)
    Food_Allowance_Actual=models.BigIntegerField(default=0)
    Gross_Actual=models.BigIntegerField(default=0)
    # Arrears_Actual=models.BigIntegerField(default=0)
    Total_Gross_Actual=models.BigIntegerField(default=0)
    # Other_Reimbursments_Actual=models.BigIntegerField(default=0)
    PF_Actual=models.BigIntegerField(default=0)
    ESI_Actual=models.BigIntegerField(default=0)
    PT_Actual=models.BigIntegerField(default=0)
    # TDS_Acutal=models.BigIntegerField(default=0)
    # Salary_Advance_Loan_Actual=models.BigIntegerField(default=0)
    # House_Rent_Actual=models.BigIntegerField(default=0)
    # Other_Deductions_Actual=models.BigIntegerField(default=0)
    # CHK_TOT=models.BigIntegerField(default=0)
    Total_Days=models.BigIntegerField(default=0)
    Absent_LOP=models.BigIntegerField(default=0)
    Net_Days=models.BigIntegerField(default=0)
    Basic_Current=models.BigIntegerField(default=0)
    HRA_Current=models.BigIntegerField(default=0)
    Special_Allowance_Current=models.BigIntegerField(default=0)
    Food_Allowane_Current=models.BigIntegerField(default=0)
    Gross_Current=models.BigIntegerField(default=0)
    Arrears_Current=models.BigIntegerField(default=0)
    Arrears_Remarks = models.CharField(max_length = 100,null = True)
    Total_Gross_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current_Remarks = models.CharField(max_length = 100,null = True)
    # Earning_Gross_Current=models.BigIntegerField(default=0)
    PF_Current=models.BigIntegerField(default=0)
    ESI_Current=models.BigIntegerField(default=0)
    PT_Current=models.BigIntegerField(default=0)
    TDS_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current_Remarks=models.CharField(max_length = 100,null = True)
    # House_Rent_Current=models.BigIntegerField(default=0)
    Other_Deductions_Current=models.BigIntegerField(default=0)
    Other_Deductions_Current_Remarks = models.CharField(max_length = 100,null = True)
    Total_Earnings=models.BigIntegerField(default=0)
    Total_Deductions=models.BigIntegerField(default=0)
    # Other_Details=models.BigIntegerField(default=0)
    # Bonus=models.BigIntegerField(default=0)
    # Net_Payable=models.BigIntegerField(default=0)
    # Net_Payable_Before_Bonus=models.BigIntegerField(default=0)
    Net_Payable = models.BigIntegerField(default = 0)
    Status=models.CharField(max_length=100,blank=True)
    PF_Basic=models.BigIntegerField(default=0)
    PF_EE=models.BigIntegerField(default=0)
    Total_PF=models.BigIntegerField(default=0)
    EE_Gross=models.BigIntegerField(default=0)
    ESI_EE=models.BigIntegerField(default=0)
    ER=models.BigIntegerField(default=0)
    Total_EE_ER=models.BigIntegerField(default=0)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    Bank_Acc_No=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    PAN=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    PaySheet_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Month_Days = models.IntegerField(null=True,blank=True)
    Rolls=models.CharField(max_length=100,null=True,blank=True)
    Month_ID = models.CharField(max_length=100,null=True,blank=True)
    sequence = models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks = models.CharField(max_length=100,null=True,blank=True)
    Bh_Status = models.CharField(max_length=100,default="pending")
    Bh_Remarks_Post = models.CharField(max_length=100,null=True,blank=True)
    Send_To_Finance = models.CharField(max_length=100,null=True,blank=True)
    Finance_Release = models.CharField(max_length=100,null=True,blank=True)
    Payment_Status = models.CharField(max_length=100,default="open")

class Bonus(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    No_Of_Years=models.DecimalField(max_digits=10, decimal_places=4, null=True, blank=True)
    Basic=models.BigIntegerField(null=True,blank=True)
    No_Of_Days=models.BigIntegerField(null=True,blank=True)
    # Bonus=models.BigIntegerField(null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Payable_Bonus_Year=models.CharField(max_length=100,null=True,blank=True)
    Cut_Off_Date=models.DateField(null=True,blank=True)
    Eligible=models.CharField(max_length=100,null=True,blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Bonus=models.BigIntegerField(null=True,blank=True)
    Month=models.CharField(max_length=100,default=datetime.today().strftime('%B'))
    Name=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh=models.CharField(max_length=100,null=True,blank=True)
    Send_To_DR=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Finance=models.CharField(max_length=100,null=True,blank=True)
    Finance_Release=models.CharField(max_length=100,default="pending")
    sequence = models.CharField(max_length=100, null=True, blank=True)
    Emp_Status = models.CharField(max_length=100, null=True, blank=True)
    No_Of_Payable_Days=models.BigIntegerField(null=True,blank=True)
    DOR=models.DateField(null=True,blank=True)
    Timestamp=models.JSONField(null=True,blank=True)
    Created_At=models.CharField(max_length=100, null=True, blank=True)    
    class Meta:
        unique_together=('Emp_No', 'Cut_Off_Date', 'Payable_Bonus_Year')

    
    def save(self, *args, **kwargs):
        hr_head = EmployeeAuth.objects.filter(designation='HR Head').exclude(Emp_Status='In Active').last()
        if hr_head:
            emp_id=hr_head.emp_id
            name=hr_head.name
        office_details = office_details_emp.objects.filter(
            Division=self.Division,
            Designation='Business Head'
        ).exclude(Employee_Status='In Active').first()
        if office_details:
            Emp_No=office_details.Emp_No
            Emp_Name=office_details.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').exclude(Employee_Status='In Active').last()
        if office_info:
            Emp_Id=office_info.Emp_No
            Emp_name=office_info.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').exclude(Employee_Status='In Active').last()
        if office_info:
            Emp_Nos=office_info.Emp_No
            Emp_Names=office_info.Emp_Name
       
        existing_notifications= Notifications.objects.filter(
                Table_Name='HR Bonus',
                Division=self.Division,
                Month=self.Month,
        ).exists()
        if not existing_notifications:
            if self.Basic >0 and self.Send_To_Bh is not None:
                Notifications.objects.create(
                    Emp_No=emp_id,
                    Emp_Name=name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='HR Bonus',
                    Division=self.Division,
                    Month=self.Month,
                    
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='BH Bonus',
                Division=self.Division,
                Month=self.Month,
                
        ).exists()
        if not existing_notification:
            if self.Basic >0 and self.Send_To_DR is not None:
                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=Emp_Id,
                    Assigned_Emp_Name=Emp_name,
                    Table_Name='BH Bonus',
                    Division=self.Division,
                    Month=self.Month,
                    
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='DR Bonus',
                Division=self.Division,
                Month=self.Month,
                
        ).exists()
        if not existing_notification:
            if self.Basic >0 and self.Send_To_Finance is not None:
                Notifications.objects.create(
                    Emp_No=Emp_Id,
                    Emp_Name=Emp_name,
                    Assigned_Emp_No=Emp_Nos,
                    Assigned_Emp_Name=Emp_Names,
                    Table_Name='DR Bonus',
                    Division=self.Division,
                    Month=self.Month,
                )
        if self.Basic >0 and self.Finance_Release == 'Release':
            Notifications.objects.create(
                    Emp_No=Emp_Nos,
                    Emp_Name=Emp_Names,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Name,
                    Table_Name='Bonus',
                    Division=self.Division,
                    Month=self.Month,
                   
                )


        super(Bonus, self).save(*args,**kwargs)

        
class Other_Reimbursments(models.Model):
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Amount=models.BigIntegerField(default=0)
    Remarks=models.CharField(max_length=1000)
    Division=models.CharField(max_length=100,null=True,blank=True)
    sequence=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh=models.CharField(max_length=100,null=True,blank=True)
    Send_To_DR=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Finance=models.CharField(max_length=100,null=True,blank=True)
    Finance_Release=models.CharField(max_length=100,default="pending")
    def save(self, *args, **kwargs):
        hr_head = EmployeeAuth.objects.filter(designation='HR Head').exclude(Emp_Status='In Active').last()
        if hr_head:
            emp_id=hr_head.emp_id
            name=hr_head.name
        office_details = office_details_emp.objects.filter(
            Division=self.Division,
            Designation='Business Head'
        ).first()
        if office_details:
            Emp_No=office_details.Emp_No
            Emp_Name=office_details.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
        if office_info:
            Emp_Id=office_info.Emp_No
            Emp_name=office_info.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').last()
        if office_info:
            Emp_Nos=office_info.Emp_No
            Emp_Names=office_info.Emp_Name
       
        existing_notifications= Notifications.objects.filter(
                Table_Name='HR Other Reimbursments',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notifications:
            if self.Amount >0 and self.Send_To_Bh is not None:
                Notifications.objects.create(
                    Emp_No=emp_id,
                    Emp_Name=name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='HR Other Reimbursments',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='BH Other Reimbursments',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Amount >0 and self.Send_To_DR is not None:
                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=Emp_Id,
                    Assigned_Emp_Name=Emp_name,
                    Table_Name='BH Other Reimbursments',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='DR Other Reimbursments',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Amount >0 and self.Send_To_Finance is not None:
                Notifications.objects.create(
                    Emp_No=Emp_Id,
                    Emp_Name=Emp_name,
                    Assigned_Emp_No=Emp_Nos,
                    Assigned_Emp_Name=Emp_Names,
                    Table_Name='DR Other Reimbursments',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        if self.Amount >0 and self.Finance_Release == 'Release':
            Notifications.objects.create(
                    Emp_No=Emp_Nos,
                    Emp_Name=Emp_Names,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Emp_Name,
                    Table_Name='Other Reimbursments',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )


        super(Other_Reimbursments, self).save(*args,**kwargs)


class Other_Deductions(models.Model):
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Amount=models.BigIntegerField(default=0)
    Remarks=models.CharField(max_length=1000)
    Division=models.CharField(max_length=100,null=True,blank=True)
    sequence=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh=models.CharField(max_length=100,null=True,blank=True)
    Send_To_DR=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Finance=models.CharField(max_length=100,null=True,blank=True)
    Finance_Release=models.CharField(max_length=100,default="pending")
    def save(self, *args, **kwargs):
        hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
        if hr_head:
            emp_id=hr_head.emp_id
            name=hr_head.name
        office_details = office_details_emp.objects.filter(
            Division=self.Division,
            Designation='Business Head'
        ).first()
        if office_details:
            Emp_No=office_details.Emp_No
            Emp_Name=office_details.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
        if office_info:
            Emp_Id=office_info.Emp_No
            Emp_name=office_info.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').last()
        if office_info:
            Emp_Nos=office_info.Emp_No
            Emp_Names=office_info.Emp_Name
       
        existing_notifications= Notifications.objects.filter(
                Table_Name='HR Other Deductions',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notifications:
            if self.Amount >0 and self.Send_To_Bh is not None:
                Notifications.objects.create(
                    Emp_No=emp_id,
                    Emp_Name=name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='HR Other Deductions',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='BH Other Deductions',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Amount >0 and self.Send_To_DR is not None:
                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=Emp_Id,
                    Assigned_Emp_Name=Emp_name,
                    Table_Name='BH Other Deductions',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='DR Other Deductions',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Amount >0 and self.Send_To_Finance is not None:
                Notifications.objects.create(
                    Emp_No=Emp_Id,
                    Emp_Name=Emp_name,
                    Assigned_Emp_No=Emp_Nos,
                    Assigned_Emp_Name=Emp_Names,
                    Table_Name='DR Other Deductions',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        if self.Amount >0 and self.Finance_Release == 'Release':
            Notifications.objects.create(
                    Emp_No=Emp_Nos,
                    Emp_Name=Emp_Names,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Emp_Name,
                    Table_Name='Other Deductions',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )


        super(Other_Deductions, self).save(*args,**kwargs)




class Arrears(models.Model):
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Amount=models.BigIntegerField(default=0)
    Remarks=models.CharField(max_length=1000,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    sequence=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh=models.CharField(max_length=100,null=True,blank=True)
    Send_To_DR=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Finance=models.CharField(max_length=100,null=True,blank=True)
    Finance_Release=models.CharField(max_length=100,default="pending")
    def save(self, *args, **kwargs):
        hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
        if hr_head:
            emp_id=hr_head.emp_id
            name=hr_head.name
        office_details = office_details_emp.objects.filter(
            Division=self.Division,
            Designation='Business Head'
        ).first()
        if office_details:
            Emp_No=office_details.Emp_No
            Emp_Name=office_details.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
        if office_info:
            Emp_Id=office_info.Emp_No
            Emp_name=office_info.Emp_Name
        office_info=office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').last()
        if office_info:
            Emp_Nos=office_info.Emp_No
            Emp_Names=office_info.Emp_Name
       
        existing_notifications= Notifications.objects.filter(
                Table_Name='HR Arrears',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notifications:
            if self.Amount >0 and self.Send_To_Bh is not None:
                Notifications.objects.create(
                    Emp_No=emp_id,
                    Emp_Name=name,
                    Assigned_Emp_No=Emp_No,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='HR Arrears',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='BH Arrears',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Amount >0 and self.Send_To_DR is not None:
                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=Emp_Id,
                    Assigned_Emp_Name=Emp_name,
                    Table_Name='BH Arrears',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notification= Notifications.objects.filter(
                Table_Name='DR Arrears',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Amount >0 and self.Send_To_Finance is not None:
                Notifications.objects.create(
                    Emp_No=Emp_Id,
                    Emp_Name=Emp_name,
                    Assigned_Emp_No=Emp_Nos,
                    Assigned_Emp_Name=Emp_Names,
                    Table_Name='DR Arrears',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        if self.Amount >0 and self.Finance_Release == 'Release':
            Notifications.objects.create(
                    Emp_No=Emp_Nos,
                    Emp_Name=Emp_Names,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Emp_Name,
                    Table_Name='Arrears',
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )


        super(Arrears, self).save(*args,**kwargs)


class TDS(models.Model):
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    # Gross=models.BigIntegerField(null=True,blank=True)
    Eligible=models.CharField(max_length=100,default="Yes")
    TDS_Amount=models.BigIntegerField(default=0)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Total_Gross_Actual_Month=models.BigIntegerField(default=0)
    Total_Gross_Actual_Year=models.BigIntegerField(default=0)
    TDS_ID=models.CharField(max_length=100)
    sequence=models.CharField(max_length=100,null=True,blank=True)
    Rolls=models.CharField(max_length=100,null=True,blank=True)
    class Meta:
        unique_together = ('Emp_No', 'Month', 'Year', 'Division')
    def save(self, *args, **kwargs):
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).last()
        if off_info:
            self.Rolls=off_info.Rolls
        if self.TDS_Amount >0:
            hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
            if hr_head:
                    Notifications.objects.create(
                        Emp_No=hr_head.emp_id,
                        Emp_Name=hr_head.name,
                        Assigned_Emp_No=self.Emp_No,
                        Assigned_Emp_Name=self.Emp_Name,
                        Table_Name='TDS'
                    )
        super(TDS, self).save(*args,**kwargs)



class Salary_Advance(models.Model):
    Application_ID=models.CharField(max_length=100,null=True,blank=True)
    Applicant_Name=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100)
    Applicant_Designation=models.CharField(max_length=100,null=True,blank=True)
    Applicant_Department=models.CharField(max_length=100,null=True,blank=True)
    Applicant_Division=models.CharField(max_length=100,null=True,blank=True)
    Applicant_DOJ=models.DateField(null=True,blank=True)
    Application_Date=models.DateField(default=date.today)
    Applicant_Salary=models.BigIntegerField(null=True,blank=True)
    # Application_Status=models.BooleanField(default=False)
    Advance_Amount=models.BigIntegerField()
    Advance_Amount0=models.BigIntegerField()
    Purpose=models.CharField(max_length=100)
    No_Of_Months=models.IntegerField()
    Bank_Name=models.CharField(max_length=100)
    Cheque_Number=models.CharField(max_length=100)
    Guarantors_Division=models.CharField(max_length=100,null=True,blank=True)
    Guarantors_Emp_No=models.CharField(max_length=100)
    Guarantors_Name=models.CharField(max_length=100,null=True,blank=True)
    Guarantors_Designation=models.CharField(max_length=100,null=True,blank=True)
    Guarantors_Department=models.CharField(max_length=100,null=True,blank=True)
    Guarantors_DOJ=models.DateField(null=True,blank=True)
    Guarantors_Date=models.DateField(null=True,blank=True)
    Guarantors_Status=models.BooleanField(null=True,blank=True)
    Hr_Date=models.DateField(null=True,blank=True)
    Hr_Status=models.BooleanField(null=True,blank=True)
    Remarks=models.CharField(max_length=1000,null=True,blank=True)
    Business_Head=models.CharField(max_length=100,null=True,blank=True)
    Business_Head_Status=models.BooleanField(null=True,blank=True)
    Business_Head_Date=models.DateField(null=True,blank=True)
    Director_Status=models.BooleanField(null=True,blank=True)
    Director_Date=models.DateField(null=True,blank=True)
    Finance_Status=models.CharField(max_length=10,default="pending")
    Timestamp = models.CharField(max_length=100, null=True, blank=True)
    Guarantor_Escalation_status=models.CharField(max_length=100,default="Pending")
    Guarantor_Escalation_status_Emp=models.CharField(max_length=100,default="Pending")
    BH_Timestamp = models.CharField(max_length=100, null=True, blank=True)
    BH_Escalation_status=models.CharField(max_length=100,default="Pending")
    DR_Escalation_status_BH=models.CharField(max_length=100,default="Pending")
    DR_Timestamp = models.CharField(max_length=100, null=True, blank=True)
    DR_Escalation_status=models.CharField(max_length=100,default="Pending")
    HR_Escalation_status_DR=models.CharField(max_length=100,default="Pending")
    HR_Timestamp = models.CharField(max_length=100, null=True, blank=True)
    HR_Escalation_status=models.CharField(max_length=100,default="Pending")
    FN_Escalation_status_HR=models.CharField(max_length=100,default="Pending")
    FN_Timestamp = models.CharField(max_length=100, null=True, blank=True)
    FN_Escalation_status=models.CharField(max_length=100,default="Pending")
    Finance_Timestamp_completed= models.CharField(max_length=100, null=True, blank=True)

    def save(self,*args,**kwargs):
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.pk:
            previous_instance = Salary_Advance.objects.get(pk=self.pk)


            if previous_instance.Guarantors_Status is None and self.Guarantors_Status is not None:
                self.BH_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.Guarantor_Escalation_status = "Done"
                self.Guarantor_Escalation_status_Emp = "Done"


            if previous_instance.Business_Head_Status is None and self.Business_Head_Status is not None:
                self.DR_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.BH_Escalation_status = "Done"
                self.DR_Escalation_status_BH = "Done"


            if previous_instance.Director_Status is None and self.Director_Status is not None:
                self.HR_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.DR_Escalation_status = "Done"
                self.HR_Escalation_status_DR = "Done"


            if previous_instance.Hr_Status is None and self.Hr_Status is not None:
                self.FN_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.HR_Escalation_status = "Done"
                self.FN_Escalation_status_HR = "Done"


            if previous_instance.Finance_Status != 'Released' and self.Finance_Status == 'Released':
                self.Finance_Timestamp_completed = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.FN_Escalation_status = "Done"
 

        Emp_Salary=Pay_Details_Actual.objects.filter(Emp_No=self.Emp_No).latest('id')
        emp_ofc_details = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
        if emp_ofc_details:
            self.Applicant_Name = emp_ofc_details.Emp_Name
            self.Applicant_Designation = emp_ofc_details.Designation
            self.Applicant_Department = emp_ofc_details.Department
            self.Applicant_Division = emp_ofc_details.Division
            self.Applicant_DOJ = emp_ofc_details.DOJ
            bus_details = office_details_emp.objects.filter(Division=self.Applicant_Division, Designation="Business Head").first()
            if bus_details:
                self.Business_Head=bus_details.Emp_Name
        guarantor_ofc_details = office_details_emp.objects.filter(Emp_No = self.Guarantors_Emp_No).first()
        if guarantor_ofc_details:
            self.Guarantors_Name = guarantor_ofc_details.Emp_Name
            self.Guarantors_Designation = guarantor_ofc_details.Designation
            self.Guarantors_Department = guarantor_ofc_details.Department
            self.Guarantors_DOJ = guarantor_ofc_details.DOJ
            self.Guarantors_Division = guarantor_ofc_details.Division
        if Emp_Salary:
            self.Applicant_Salary=Emp_Salary.Total_Gross_Actual
        if not self.pk:
            count = Salary_Advance.objects.filter(Emp_No=self.Emp_No).count() +1
            self.Application_ID = f'{self.Emp_No}-Sal_Adv{count}'
        
        Buss_head = office_details_emp.objects.filter(Emp_Name=self.Business_Head).exclude(Reporting_manager='SU').last()
        Dir_head = office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
        Fn_head = office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').last()
        hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()

        
        if self.Guarantors_Status is None and self.Guarantor_Escalation_status =='Pending':
            Notifications.objects.create(
                    Emp_No=self.Emp_No,
                    Emp_Name=self.Applicant_Name,
                    Assigned_Emp_No=self.Guarantors_Emp_No,
                    Assigned_Emp_Name=self.Guarantors_Name,
                    Table_Name='Salary Advance'
                    )
        elif self.Guarantors_Status is True and self.Business_Head_Status is None and self.BH_Escalation_status=='Pending':
            Notifications.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.Applicant_Name,
                Assigned_Emp_No=Buss_head.Emp_No,
                Assigned_Emp_Name=self.Business_Head,
                Table_Name='Employee Salary Advance'
            )
        elif self.Guarantors_Status is False:
            Notifications.objects.create(
                Emp_No=self.Guarantors_Emp_No,
                Emp_Name=self.Guarantors_Name,
                Assigned_Emp_No=self.Emp_No,
                Assigned_Emp_Name=self.Applicant_Name,
                Table_Name='Salary Advance Rejected'
            )


        elif self.Business_Head_Status is True and self.Director_Status is None and self.DR_Escalation_status=='Pending' and not hasattr(self, '_notification_created'):
            Notifications.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.Applicant_Name,
                Assigned_Emp_No=Dir_head.Emp_No,
                Assigned_Emp_Name=Dir_head.Emp_Name,
                Table_Name='BH Salary Advance'
            )
            self._notification_created = True
           
        elif self.Director_Status is True and self.Hr_Status is None and self.HR_Escalation_status=='Pending' and not hasattr(self, '_notification_created'):
   
            Notifications.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.Applicant_Name,
                Assigned_Emp_No=hr_head.emp_id,
                Assigned_Emp_Name=hr_head.name,
                Table_Name='DIR Salary Advance'
            )
            self._notification_created = True


        elif self.Hr_Status is True and self.Finance_Status == 'pending' and self.FN_Escalation_status=='Pending' and not hasattr(self, '_notification_created'):
            Notifications.objects.create(
                Emp_No=hr_head.emp_id,
                Emp_Name=hr_head.name,
                Assigned_Emp_No=Fn_head.Emp_No,
                Assigned_Emp_Name=Fn_head.Emp_Name,
                Table_Name='HR Salary Advance'
            )
            self._notification_created = True


        elif self.Finance_Status == 'Released'and not hasattr(self, '_notification_created'):
            Notifications.objects.create(
                Emp_No=Fn_head.Emp_No,
                Emp_Name=Fn_head.Emp_Name,
                Assigned_Emp_No=self.Emp_No,
                Assigned_Emp_Name=self.Applicant_Name,
                Table_Name='FN Relesed Salary Advance'
            )
            Notifications.objects.create(
                Emp_No=Fn_head.Emp_No,
                Emp_Name=Fn_head.Emp_Name,
                Assigned_Emp_No=hr_head.emp_id,
                Assigned_Emp_Name=hr_head.name,
                Table_Name='Salary Advance Relesed'
            )
            self._notification_created = True
        elif  self.Guarantor_Escalation_status == 'Status not updated' and self.Guarantor_Escalation_status_Emp=='Status not updated':
            Notifications.objects.create(
                    Emp_No=self.Guarantors_Emp_No,
                    Emp_Name=self.Guarantors_Name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Applicant_Name,
                    Table_Name='Salary Advance Guarantor Not Responding'
                )
           
            Notifications.objects.create(
                    Emp_No=self.Guarantors_Emp_No,
                    Emp_Name=self.Guarantors_Name,
                    Assigned_Emp_No=self.Guarantors_Emp_No,
                    Assigned_Emp_Name=self.Guarantors_Name,
                    Table_Name='Salary Advance Pending',
                    Message=self.Guarantor_Escalation_status
                )
        elif  self.BH_Escalation_status == 'Status not updated' and self.DR_Escalation_status_BH=='Status not updated':
            Notifications.objects.create(
                    Emp_No=Buss_head.Emp_No,
                    Emp_Name=self.Business_Head,
                    Assigned_Emp_No=Dir_head.Emp_No,
                    Assigned_Emp_Name=Dir_head.Emp_Name,
                    Table_Name='Salary Advance Pending At BH'
                )
            Notifications.objects.create(
                    Emp_No=Buss_head.Emp_No,
                    Emp_Name=self.Business_Head,
                    Assigned_Emp_No=Buss_head.Emp_No,
                    Assigned_Emp_Name=self.Business_Head,
                    Table_Name='Pending Salary Advance',
                    Message=self.BH_Escalation_status
                )
        elif  self.DR_Escalation_status == 'Status not updated' and self.HR_Escalation_status_DR=='Status not updated':
            Notifications.objects.create(
                    Emp_No=Dir_head.Emp_No,
                    Emp_Name=Dir_head.Emp_Name,
                    Assigned_Emp_No=hr_head.emp_id,
                    Assigned_Emp_Name=hr_head.name,
                    Table_Name='Salary Advance Pending At DR'
                )
            Notifications.objects.create(
                    Emp_No=Dir_head.Emp_No,
                    Emp_Name=Dir_head.Emp_Name,
                    Assigned_Emp_No=Dir_head.Emp_No,
                    Assigned_Emp_Name=Dir_head.Emp_Name,
                    Table_Name='Salary Advance Pending At Your End',
                    Message=self.DR_Escalation_status
                )
        elif  self.HR_Escalation_status == 'Status not updated' and self.FN_Escalation_status_HR=='Status not updated':
            Notifications.objects.create(
                    Emp_No=hr_head.emp_id,
                    Emp_Name=hr_head.name,
                    Assigned_Emp_No=hr_head.emp_id,
                    Assigned_Emp_Name=hr_head.name,
                    Table_Name='Pending Salary Advance At Your End',
                    Message=self.HR_Escalation_status
                )
            Notifications.objects.create(
                    Emp_No=hr_head.emp_id,
                    Emp_Name=hr_head.name,
                    Assigned_Emp_No=Fn_head.Emp_No,
                    Assigned_Emp_Name=Fn_head.Emp_Name,
                    Table_Name='Salary Advance Pending At HR'
                )
        elif  self.FN_Escalation_status == 'Status not updated':
            Notifications.objects.create(
                    Emp_No=Fn_head.Emp_No,
                    Emp_Name=Fn_head.Emp_Name,
                    Assigned_Emp_No=Fn_head.Emp_No,
                    Assigned_Emp_Name=Fn_head.Emp_Name,
                    Table_Name='Salary Advance Release pending At Your End',
                    Message=self.FN_Escalation_status
                )  

        super().save(*args, **kwargs)

class Salary_Advance_Sheet(models.Model):
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Application_ID=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Applicant_Name=models.CharField(max_length=100,null=True,blank=True)
    Advance_Amount=models.BigIntegerField(null=True,blank=True)
    Applicant_Salary=models.BigIntegerField(null=True,blank=True)
    Previous_Remaining_Amount=models.BigIntegerField(null=True,blank=True)
    Amount=models.BigIntegerField(null=True,blank=True)
    After_Remaining_Amount=models.BigIntegerField(null=True,blank=True)
    Closing_Status=models.BooleanField(default=False)
    Remarks=models.CharField(max_length=1000,null=True,blank=True)
    class Meta:
        unique_together = ('Month', 'Year', 'Application_ID')
    def save(self, *args, **kwargs):
        hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
        if self.Amount>0:
                Notifications.objects.create(
                    Emp_No=hr_head.emp_id,
                    Emp_Name=hr_head.name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Applicant_Name,
                    Table_Name='Salary Advance Sheet'                  
                )
        super().save(*args, **kwargs)

class Task_list(models.Model):
    Task_Title = models.CharField(max_length=30)
    Task_ID = models.CharField(max_length=30,null=True,blank=True)
    Task_Description = models.TextField(max_length=200)
    Assigned_to_Emp_No=models.CharField(max_length=15)
    Assigned_to_Emp_Name=models.CharField(max_length=40)
    Due_Date = models.DateField()
    Task_Status = models.BooleanField(blank=True,null=True)
    Task_Priority = models.CharField(max_length=10)
    Task_Type = models.CharField(max_length=50,null=True,blank=True)
    Task_Remarks = models.CharField(max_length=200,null=True,blank=True)
    Task_Assigned_Date = models.DateField(default=date.today)
    Submitted_Date = models.DateField(null=True,blank=True)
    Task_Completion = models.IntegerField(null=True,blank=True)
    Assigned_by_Name=models.CharField(max_length=40)
    Assigned_by_No=models.CharField(max_length=15)
    def save(self,*args,**kwargs):
        if self.Task_Status is None:
            notification_create=Notifications.objects.create(
                    Emp_No=self.Assigned_by_No,
                    Emp_Name=self.Assigned_by_Name,
                    Assigned_Emp_No=self.Assigned_to_Emp_No,
                    Assigned_Emp_Name=self.Assigned_to_Emp_Name ,
                    Table_Name='Tasks'  
                    )
            notification_create.save()
        if self.Task_Status is not None and not hasattr(self, '_notification_created'):
            Notifications.objects.create(
                Emp_No=self.Assigned_by_No,
                Emp_Name=self.Assigned_by_Name,
                Assigned_Emp_No=self.Assigned_to_Emp_No,
                Assigned_Emp_Name=self.Assigned_to_Emp_Name,
                Is_Modified=self.Task_Completion,
                Table_Name='Tasks'
                )
            self._notification_created = True
        # if self.Task_Status is None:
        #     notification_create=Notifications.objects.create(
        #             Emp_No=self.Assigned_by_No,
        #             Emp_Name=self.Assigned_by_Name,
        #             Assigned_Emp_No=self.Assigned_to_Emp_No,
        #             Assigned_Emp_Name=self.Assigned_to_Emp_Name ,
        #             Table_Name='Tasks'  
        #             )
        #     notification_create.save()
        # if self.Task_Status is not None:
        #     notification=Notifications.objects.create(
        #         Emp_No=self.Assigned_to_Emp_No,
        #         Emp_Name=self.Assigned_to_Emp_Name,
        #         Assigned_Emp_No=self.Assigned_by_No,
        #         Assigned_Emp_Name=self.Assigned_by_Name,
        #         Table_Name='Tasks'
        #         )
        #     notification.save()
        
        if not self.pk:
            count = Task_list.objects.filter(Assigned_to_Emp_No=self.Assigned_to_Emp_No).count() +1
            self.Task_ID = f'{self.Assigned_to_Emp_No}-Task{count}'
        if self.Task_Completion is not None and self.Task_Completion == 100:
            self.Submitted_Date = date.today()
        if self.Task_Completion == 100:
            self.Task_Status = True
        super(Task_list,self).save(*args,**kwargs)

class Organization_Structure(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Mail_ID=models.EmailField(null=True,blank=True)
    Reporting_Manager=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Employee_Status = models.CharField(max_length=100, null=True, blank=True)

class Transfer_Letter(models.Model):
    Emp_Name=models.CharField(max_length=40)
    Transfered_Date=models.DateField(default = date.today)
    Transfered_As=models.CharField(max_length=100)
    Transfered_To=models.CharField(max_length=100)
    Transfered_From=models.CharField(max_length=100)
    Transfer_From_Date=models.DateField()
    Reporting_Manager=models.CharField(max_length=100)
    Company_Name=models.CharField(max_length=100)
    Transfer_by=models.CharField(max_length=100)
    Division=models.CharField(max_length=100)
    Is_Transfer=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=40)
    def save(self, *args, **kwargs):
        office_info=EmployeeAuth.objects.filter(name=self.Transfer_by).first()
        if office_info:
            Emp=office_info.emp_id
        off_info=office_details_emp.objects.filter(Emp_Name=self.Emp_Name).exclude(Rolls="Consultant").first()
        if off_info:
            Emp_No=off_info.Emp_No


            Notifications.objects.create(
                Emp_No=Emp,
                Emp_Name=self.Transfer_by,
                Assigned_Emp_No=Emp_No,
                Assigned_Emp_Name=self.Emp_Name,
                Table_Name='Transfer Letter',
                Date=self.Transfered_Date
            )
        super(Transfer_Letter, self).save(*args,**kwargs)


class Memo(models.Model):
    Emp_No=models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100)
    Company=models.CharField(max_length=100)
    Branch=models.CharField(max_length=100)
    Date=models.DateField(default = date.today)
    Signature=models.CharField(max_length=100)
    # Reasons=models.TextField(max_length=200)
    Reasons=models.TextField()
    Memo_Type=models.CharField(max_length=100)
    def save(self,*args,**kwargs):
        office_info=EmployeeAuth.objects.filter(name=self.Signature).last()
        if office_info:
            Emp_No=office_info.emp_id

        notification_create=Notifications.objects.create(
            Emp_No=Emp_No,
            Emp_Name=self.Signature,
            Assigned_Emp_No=self.Emp_No,
            Assigned_Emp_Name=self.Emp_Name,
            Table_Name='Memo',
            Date=self.Date
        )
        notification_create.save()
        super(Memo,self).save(*args,**kwargs)

class Termination_Letter(models.Model):
    Emp_No=models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100)
    Date=models.DateField(default = date.today)
    # Signature=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Designation=models.CharField(max_length=100)
    Company_Name=models.CharField(max_length=100)
    Months=models.IntegerField()
    Terminated_By_Name=models.CharField(max_length=100)
    def save(self,*args,**kwargs):
        office_info=EmployeeAuth.objects.filter(name=self.Terminated_By_Name).last()
        if office_info:
            Emp_No=office_info.emp_id

        notification_create=Notifications.objects.create(
            Emp_No=Emp_No,
            Emp_Name=self.Terminated_By_Name,
            Assigned_Emp_No=self.Emp_No,
            Assigned_Emp_Name=self.Emp_Name,
            Table_Name='Termination Letter',
            Date=self.Date
        )
        notification_create.save()
        super(Termination_Letter,self).save(*args,**kwargs)

class Exit_Form(models.Model):
    Emp_No=models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    DOJ=models.DateField(null=True,blank=True)
    # Designation_Department=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Reporting_Manager=models.CharField(max_length=100,null=True,blank=True)
    Date_of_Leave=models.DateField(null=True,blank=True)
    Reason_For_LeavingJob=models.TextField(max_length=200,null=True,blank=True)
    Circumstances_Prevented=models.TextField(max_length=200,null=True,blank=True)
    likeOnJob=models.TextField(max_length=200,null=True,blank=True)
    Not_Like_OnJob=models.TextField(max_length=200,null=True,blank=True)
    Consistently_Fair=models.CharField(max_length=100,null=True,blank=True)
    Recognition=models.CharField(max_length=100,null=True,blank=True)
    Resolved_Complaints=models.CharField(max_length=100,null=True,blank=True)
    Workplace=models.CharField(max_length=100,null=True,blank=True)
    Feedback_On_Performance=models.CharField(max_length=100,null=True,blank=True)
    Communication=models.CharField(max_length=100,null=True,blank=True)
    Cooperation_With_diviDep=models.TextField(max_length=30,null=True,blank=True)
    Cooperation_with_other_divisions=models.TextField(max_length=30,null=True,blank=True)
    Personal_job_training=models.TextField(max_length=100,null=True,blank=True)
    Performance_review_system=models.TextField(max_length=100,null=True,blank=True)
    New_employee_orientation=models.TextField(max_length=100,null=True,blank=True)
    Pay_for_your_job=models.TextField(max_length=30,null=True,blank=True)
    Career_development=models.TextField(max_length=100,null=True,blank=True)
    Physical_working_conditions=models.CharField(max_length=100,null=True,blank=True)
    Work_expected=models.CharField(max_length=30,null=True,blank=True)
    Facilities=models.CharField(max_length=100,null=True,blank=True)
    Workload=models.CharField(max_length=100,null=True,blank=True)
    Recommend=models.CharField(max_length=100,null=True,blank=True)
    Suggestions=models.TextField(max_length=200,null=True,blank=True)
    Hr_Modified_Date=models.DateField(max_length=200,null=True,blank=True)
    Hr_Status=models.BooleanField(null=True,blank=True)
    Hr_Name=models.CharField(max_length=100,null=True,blank=True)
    class Meta:
        unique_together = ['Emp_No']
    
    def save(self, *args, **kwargs):
        office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
        if office_info:
            self.Emp_Name=office_info.Emp_Name
            self.Company=office_info.Company
            self.Branch=office_info.Branch
            self.Designation=office_info.Designation
            self.Department=office_info.Department
            self.Reporting_Manager=office_info.Reporting_manager
            self.DOJ=office_info.DOJ
        super().save(*args, **kwargs)  # Save the Exit_Form instance
        if self.Hr_Status:
            # Check if a Relieving_Form already exists for this Emp_Name and Date
            if not Relieving_Form.objects.filter(Emp_Name=self.Emp_Name).exists():
                # Ref_No = Relieving_Form.objects.count() + 1  # Simple incremental Ref_No
                Relieving_Form.objects.create(
                    Emp_Name=self.Emp_Name,
                    Emp_No=self.Emp_No,
                    Date=self.Hr_Modified_Date,
                    # Ref_No=f"REF{Ref_No:04}",  # Format as REF0001, REF0002, etc.
                    Company=self.Company,
                    Designation=self.Designation,
                    Resignation_Date=self.Hr_Modified_Date,
                    Apply_on=self.Date,
                    Hr_Name=self.Hr_Name
                )
            if not Service_Certificate.objects.filter(Emp_Name=self.Emp_Name).exists():
                Service_Certificate.objects.create(
                    Emp_Name=self.Emp_Name,
                    Emp_No=self.Emp_No,
                    Company=self.Company,
                    Designation=self.Designation,
                    DOJ=self.DOJ,
                    DOR=self.Date,
                    Date=self.Hr_Modified_Date,
                    DORelieve=self.Hr_Modified_Date,
                    Hr_Name=self.Hr_Name
                )
# @receiver(pre_save, sender=Exit_Form)
# def update_dor(sender, instance, **kwargs):
#     if instance.Hr_Status:
#         office_details_emp.objects.filter(Emp_No=instance.Emp_No).update(DOR=instance.Hr_Modified_Date)

class Claims(models.Model):
    Date=models.DateField(default=date.today)
    Gratuity_Master_policy_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=40,null=True,blank=True)
    Lic_Member_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100, unique=True)
    DOB=models.DateField(null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    DOE=models.DateField(null=True,blank=True)
    Basicpay_DA=models.BigIntegerField(null=True,blank=True)
    Total_Gratuity=models.BigIntegerField(null=True,blank=True)
    Hr_Name=models.CharField(max_length=100,null=True,blank=True)
    class Meta:
        unique_together = ['Emp_No']

class Relieving_Form(models.Model):
    Emp_Name=models.CharField(max_length=50)
    # Date=models.DateField(default = date.today)
    Emp_No=models.CharField(max_length=50)
    Date=models.DateField(null=True,blank=True)
    Ref_No=models.CharField(max_length=30,null=True,blank=True)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Resignation_Date=models.DateField(null=True,blank=True)
    Apply_on=models.DateField(null=True,blank=True)
    Hr_Name=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Ref_No:
            # Generate a new numeric Ref_No
            last_ref = Relieving_Form.objects.all().order_by('id').last()
            if last_ref and last_ref.Ref_No.isdigit():
                last_ref_no = int(last_ref.Ref_No)
                self.Ref_No = f"{last_ref_no + 1:04}"
            else:
                self.Ref_No = "0001"
        super().save(*args, **kwargs)


class Service_Certificate(models.Model):
    Emp_Name=models.CharField(max_length=50)
    Emp_No=models.CharField(max_length=50)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    DOR=models.DateField(null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    DORelieve=models.DateField(null=True,blank=True)
    Hr_Name=models.CharField(max_length=100,null=True,blank=True)


class Incentive(models.Model):
    Emp_No = models.CharField(max_length = 100)
    Emp_Name = models.CharField(max_length = 100,null = True,blank = True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length = 100)
    Year = models.CharField(max_length = 100)   
    DOJ = models.DateField(null = True)
    Days = models.BigIntegerField(null = True)
    Division = models.CharField(max_length = 40,null = True,blank = True)
    Designation=models.CharField(max_length = 40,null = True,blank = True)
    Company=models.CharField(max_length = 40,null = True,blank = True)
    Previous_Actual = models.BigIntegerField(null = True,blank = True)
    Incentive = models.BigIntegerField()
    Remarks = models.CharField(max_length=300,null = True,blank = True)
    Incentives_By=models.CharField(max_length=100)
    sequence = models.CharField(max_length=300,null = True,blank = True)
    Send_To_DR=models.CharField(max_length=100,null=True,blank=True)
    Send_To_Finance=models.CharField(max_length=100,null=True,blank=True)
    Finance_Release=models.CharField(max_length=100,default="pending")
    class Meta:
        unique_together = ('Emp_No', 'Month', 'Year', 'Division')
    def save(self, *args, **kwargs):
        office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
        if office_info:
            self.DOJ = office_info.DOJ
            self.Designation=office_info.Designation
            self.Company=office_info.Company
        Current_date = datetime.now().date()
        # self.Days = (Current_date - self.DOJ).days
        if self.DOJ:
            self.Days = (Current_date - self.DOJ).days
        else:
            self.Days = 0  # or some other default value
        pay_details_info = Pay_Details_Actual.objects.filter(Emp_No = self.Emp_No).first()
        if pay_details_info:
            self.Previous_Actual = pay_details_info.Earning_Gross_Actual
        self.sequence = generate_sequence()
        existing_notification = Notifications.objects.filter(
                Table_Name='BH Incentive',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notification:
            if self.Send_To_DR is not None and self.Send_To_Finance is None:
                office_info=office_details_emp.objects.filter(Emp_Name=self.Incentives_By).exclude(Rolls="Consultant").first()
                if office_info:
                    Emp_No=office_info.Emp_No
                office_info=office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
                if office_info:
                    Emp_Id=office_info.Emp_No
                    Emp_Name=office_info.Emp_Name


                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=self.Incentives_By,
                    Assigned_Emp_No=Emp_Id,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='BH Incentive',
                    Date=self.Date,
                    Division=self.Division,
                    Month=self.Month,
                    Year=self.Year
                )
        existing_notifications= Notifications.objects.filter(
                Table_Name='DR Incentive',
                Division=self.Division,
                Month=self.Month,
                Year=self.Year
        ).exists()
        if not existing_notifications:
            if self.Send_To_Finance is not None and self.Finance_Release == 'pending':
                office_info=office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
                if office_info:
                    Emp_Id=office_info.Emp_No
                    Emp_Name=office_info.Emp_Name
                office_info=office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').last()
                if office_info:
                    Emp_No=office_info.Emp_No
                    Emp_name=office_info.Emp_Name
                Notifications.objects.create(
                        Emp_No=Emp_Id,
                        Emp_Name=Emp_Name,
                        Assigned_Emp_No=Emp_No,
                        Assigned_Emp_Name=Emp_name,
                        Table_Name='DR Incentive',
                        Date=self.Date,
                        Division=self.Division,
                        Month=self.Month,
                        Year=self.Year
                    )
        office_info=office_details_emp.objects.filter(Designation='Finance Head').exclude(Reporting_manager='SU').last()
        if office_info:
            Emp_No=office_info.Emp_No
            Emp_name=office_info.Emp_Name
        if self.Finance_Release == 'Release':
            Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=self.Emp_Name,
                    Table_Name='FN Incentive',
                    Date=self.Date
                   
                )

        super(Incentive, self).save(*args,**kwargs)

class Resignation_Form(models.Model):
    Emp_No = models.CharField(max_length = 100)
    Emp_Name = models.CharField(max_length = 100,null = True,blank = True)
    Date=models.DateField(default=date.today)
    company= models.CharField(max_length = 100,null = True,blank = True)
    Division=models.CharField(max_length = 30,null = True,blank = True)
    Designation=models.CharField(max_length = 40,null = True,blank = True)
    To_Head=models.CharField(max_length=100)
    To_Head_Name=models.CharField(max_length=100,null=True,blank=True)
    Resignation_Date=models.DateField()
    Subject=models.CharField(max_length = 100,null = True,blank = True)
    Content_Introduction=models.TextField(max_length=2000,null = True,blank = True)
    Content_Conclusion=models.TextField(max_length=2000,null = True,blank = True)
    # Content_Introduction=models.TextField()
    # Content_Conclusion=models.TextField()
    Head_Status=models.BooleanField(null=True,blank=True) 
    Modified_Resignation_Date=models.DateField(null=True,blank=True)
    Greeting=models.CharField(max_length=50,null=True,blank=True)
    Signature=models.CharField(max_length=1000,null=True,blank=True)
    Convo=models.JSONField(default=list)
    RM_Status=models.CharField(max_length=100,null=True,blank=True)
    BH_Status=models.CharField(max_length=100,null=True,blank=True)
    Send_To=models.CharField(max_length=100,null=True,blank=True)
    From_Head=models.CharField(max_length=100,null=True,blank=True)
    From_Head_Name=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
        if office_info:
            self.Designation=office_info.Designation
            self.company=office_info.Company
            self.Division=office_info.Division
            self.Emp_Name=office_info.Emp_Name
            if self.To_Head == "Hr Head":
                self.To_Head_Name = EmployeeAuth.objects.filter(designation = "Hr Head").last().name
            elif self.To_Head == "Business Head":
                bus_name = office_details_emp.objects.filter(Designation = "Business Head", Division=self.Division).first().Emp_Name
                if bus_name:
                    self.To_Head_Name = bus_name
            elif self.To_Head == "Reporting Manager":
                self.To_Head_Name = office_info.Reporting_manager
            elif self.To_Head == "Director":
                self.To_Head_Name = office_details_emp.objects.filter(Designation="Director").order_by('DOJ').first().Emp_Name
            if self.Head_Status is True and not NO_DUES_FORM.objects.filter(Emp_No=self.Emp_No).exists():
                NO_DUES_FORM.objects.create(
                    Emp_No=self.Emp_No,
                    Emp_Name=self.Emp_Name,
                    Division=self.Division,
                    Designation=self.Designation,
                    Date_of_Resignation=self.Resignation_Date,
                    Date_of_Relieving=self.Modified_Resignation_Date

                )

        super(Resignation_Form, self).save(*args,**kwargs)


class Grievance_Redressal(models.Model):
    Date=models.DateField(default=date.today)
    Emp_No=models.CharField(max_length = 100)
    Emp_Name = models.CharField(max_length = 100,null = True,blank = True)
    Division=models.CharField(max_length = 30,null = True,blank = True)
    Designation=models.CharField(max_length = 40,null = True,blank = True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Offender_Emp_No=models.CharField(max_length = 100)
    Offender_Emp_Name=models.CharField(max_length = 100,null = True,blank = True)
    Offender_Emp_Division=models.CharField(max_length = 100,null = True,blank = True)
    Offender_Emp_Designation=models.CharField(max_length = 100,null = True,blank = True)
    Offender_Emp_Department=models.CharField(max_length = 100,null = True,blank = True)
    Report_To=models.CharField(max_length = 100)
    Report_To_Name=models.CharField(max_length = 100,null = True,blank = True)
    Reasons=models.TextField(max_length = 500)
    Response=models.CharField(max_length=20,null=True,blank=True)
    Complaint_ID=models.CharField(max_length=20,null = True,blank = True)
    Remarks=models.CharField(max_length=200,null=True,blank=True)
    def save(self, *args, **kwargs):
        if self.Response is None:
            notification_create=Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=self.Emp_Name,
                        Assigned_Emp_No=self.Report_To,
                        Assigned_Emp_Name=self.Report_To_Name,
                        Table_Name='Grievance Redressal'  
                    )
            notification_create.save()
        elif self.Response is not None and not hasattr(self, '_notification_created'):
            Notifications.objects.create(
                Emp_No=self.Emp_No,
                Emp_Name=self.Emp_Name,
                Assigned_Emp_No=self.Report_To,
                Assigned_Emp_Name=self.Report_To_Name,
                Is_Modified=self.Response,
                Table_Name='Grievance Redressal'
            )
            self._notification_created = True
        
        office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
        if office_info:
            self.Emp_Name=office_info.Emp_Name
            self.Division=office_info.Division
            self.Designation=office_info.Designation
            self.Department=office_info.Department
        off_info = office_details_emp.objects.filter(Emp_No = self.Offender_Emp_No).first()
        if off_info:
            self.Offender_Emp_Name=off_info.Emp_Name
            self.Offender_Emp_Division=off_info.Division
            self.Offender_Emp_Designation=off_info.Designation
            self.Offender_Emp_Department=off_info.Department
        ofc_info = office_details_emp.objects.filter(Emp_No =self.Report_To).first()
        if ofc_info:
            self.Report_To_Name = ofc_info.Emp_Name
        if not self.Complaint_ID:
            last_complaint = Grievance_Redressal.objects.filter(Offender_Emp_No=self.Offender_Emp_No).order_by('-id').first()
            if last_complaint:
                count = int(last_complaint.Complaint_ID.split('-')[1]) + 1
            else:
                count = 1
            self.Complaint_ID = f"{self.Offender_Emp_No}-{count}"
        super(Grievance_Redressal, self).save(*args,**kwargs)

class ResumeModel(models.Model):
    image = models.FileField(upload_to='pdfs/')
    Can_ID = models.CharField(max_length=100)

    def __str__(self):
        return self.image_name
    
# class Paysheet_Requirments(models.Model):
#     Arrears = models.CharField(max_length=1000,null=True,blank=True)
#     Other_Reimbursments = models.CharField(max_length=1000,null=True,blank=True)
#     TDS = models.CharField(max_length=1000,null=True,blank=True)
#     Other_Deductions = models.CharField(max_length=1000,null=True,blank=True)
#     Salary_Advance = models.CharField(max_length=1000,null=True,blank=True)


class Paysheet_Requirments(models.Model):
    Arrears = models.CharField(max_length=1000,null=True,blank=True)
    Arrears_Sum = models.CharField(max_length=1000,null=True,blank=True)
    Other_Reimbursments = models.CharField(max_length=1000,null=True,blank=True)
    Other_Reimbursments_Sum = models.CharField(max_length=1000,null=True,blank=True)
    TDS = models.CharField(max_length=1000,null=True,blank=True)
    TDS_Sum = models.CharField(max_length=1000,null=True,blank=True)
    Other_Deductions = models.CharField(max_length=1000,null=True,blank=True)
    Other_Deductions_Sum = models.CharField(max_length=1000,null=True,blank=True)
    Salary_Advance = models.CharField(max_length=1000,null=True,blank=True)
    Salary_Advance_Sum = models.CharField(max_length=1000,null=True,blank=True)

class ToDo(models.Model):
    Emp_No = models.CharField(max_length=20)
    Task_ID = models.CharField(max_length=500,blank=True,null=True)
    Task = models.CharField(max_length=255)
    Status = models.BooleanField(default=False)
    Due_Date = models.DateField()

    def save(self, *args, **kwargs):
        if not self.Task_ID:
            emp_no_count = ToDo.objects.filter(Emp_No=self.Emp_No).count() + 1
            self.Task_ID = f"{self.Emp_No}-{emp_no_count}"
        super().save(*args, **kwargs)

class NO_DUES_FORM(models.Model):
    Date=models.DateField(default = date.today)
    Emp_No=models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    All_Status=models.BooleanField(default=False)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Rolls=models.CharField(max_length=100,null=True,blank=True)
    Date_of_Resignation=models.DateField(null=True,blank=True)
    Date_of_Relieving=models.DateField(null=True,blank=True)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Parent_Department_Status=models.BooleanField(null= True,blank=True)
    Parent_Department_Signature=models.CharField(max_length=50,null= True,blank=True)
    Job_handed=models.CharField(max_length=50,null= True,blank=True)
    Job_handed_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Documents_Status=models.CharField(max_length=50,null= True,blank=True)
    Documents_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Data_Transfer_Status=models.CharField(max_length=50,null= True,blank=True)
    Data_Transfer_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Mail_Forwarded=models.CharField(max_length=50,null= True,blank=True)
    Mail_Forwarded_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Deactivation_Mail_Status=models.CharField(max_length=50,null= True,blank=True)
    Deactivation_Mail_Status_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Information_Technology_Status=models.BooleanField(null= True,blank=True)
    Information_Technology_Signature=models.CharField(max_length=50,null= True,blank=True)
    Laptop_Related_accessories_Status=models.CharField(max_length=50,null= True,blank=True)
    Laptop_Related_accessories_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Data_card_Status=models.CharField(max_length=50,null= True,blank=True)
    Data_card_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Data_Status=models.CharField(max_length=50,null= True,blank=True)
    Data_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Mail_Forwarded_To=models.CharField(max_length=50,null= True,blank=True)
    Hr_Admin_Status=models.BooleanField(null= True,blank=True)
    Hr_Admin_Signature=models.CharField(max_length=50,null= True,blank=True)
    SIMCard_MobileInst_Status=models.CharField(max_length=50,null= True,blank=True)
    SIMCard_MobileInst_Remarks=models.CharField(max_length=200,null= True,blank=True)
    ID_card_Status=models.CharField(max_length=50,null= True,blank=True)
    ID_card_Remarks=models.CharField(max_length=200,null=True,blank=True)
    Business_Card_Status=models.CharField(max_length=50,null= True,blank=True)
    Business_Card_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Stationery_Items_Status=models.CharField(max_length=50,null= True,blank=True)
    Stationery_Items_Remarks=models.CharField(max_length=200,null= True,blank=True)
    Any_Other_Remarks=models.CharField(max_length=100,null= True,blank=True)
    Stores_Remarks=models.CharField(max_length=200,null=True,blank=True)
    Stores_Signature=models.CharField(max_length=100,null=True,blank=True)
    Accounts_Remarks=models.CharField(max_length=200,null=True,blank=True)
    Accounts_Signature=models.CharField(max_length=100,null=True,blank=True)
    Security_Remarks=models.CharField(max_length=200,null=True,blank=True)
    Security_Signature=models.CharField(max_length=100,null=True,blank=True)
    Address=models.TextField(max_length=200,null=True,blank=True)
    Stores_Status=models.BooleanField(null=True,blank=True)
    Accounts_Status=models.BooleanField(null=True,blank=True)
    Security_Status=models.BooleanField(null=True,blank=True)
    BH_Head=models.CharField(max_length=100,null=True,blank=True)
    IT_Head=models.CharField(max_length=100,null=True,blank=True)
    HR_Head=models.CharField(max_length=100,null=True,blank=True)
    Store_Head=models.CharField(max_length=100,null=True,blank=True)
    Finance_Head=models.CharField(max_length=100,null=True,blank=True)
    
    # def save(self, *args, **kwargs):
    #     office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
    #     if office_info:
    #         self.Rolls=office_info.Rolls
    #         self.DOJ=office_info.DOJ
    #         self.Department=office_info.Department
    #         self.Branch=office_info.Branch
    #     self.All_Status = all([
    #         self.Parent_Department_Status,
    #         self.Information_Technology_Status,
    #         self.Hr_Admin_Status,
    #         self.Accounts_Status,
    #         self.Stores_Status
    #     ])
    #     super().save(*args, **kwargs)
    def save(self, *args, **kwargs):
        office_info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if office_info:
            self.Rolls = office_info.Rolls
            self.DOJ = office_info.DOJ
            self.Department = office_info.Department
            self.Branch = office_info.Branch

        self.All_Status = all([
            self.Parent_Department_Status,
            self.Information_Technology_Status,
            self.Hr_Admin_Status,
            self.Accounts_Status,
            self.Stores_Status
        ])

        super().save(*args, **kwargs)
        if self.HR_Head:
            hr = EmployeeAuth.objects.filter(emp_id=self.HR_Head).exclude(Emp_Status='In Active').last()
            if hr:
                existing = Notifications.objects.filter(
                    Table_Name='HR NO DUES',
                    Emp_No=self.Emp_No,
                    Assigned_Emp_No=hr.emp_id
                    ).exists()
                if not existing:
                    Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=self.Emp_Name,
                        Assigned_Emp_No=hr.emp_id,
                        Assigned_Emp_Name=hr.name,
                        Table_Name='HR NO DUES',
                        Division=self.Division,
                        Date=self.Date,
                        Month=self.Date.strftime('%B'),
                        Year=str(self.Date.year),
                        Message="Review and Complete NO DUES Of"
                    )

        if self.BH_Head:
            bh = EmployeeAuth.objects.filter(emp_id=self.BH_Head).exclude(Emp_Status='In Active').last()
            if bh:
                existing = Notifications.objects.filter(
                    Table_Name='BH NO DUES',
                    Emp_No=self.Emp_No,
                    Assigned_Emp_No=bh.emp_id
                ).exists()

                if not existing:
                    Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=self.Emp_Name,
                        Assigned_Emp_No=bh.emp_id,
                        Assigned_Emp_Name=bh.name,
                        Table_Name='BH NO DUES',
                        Division=self.Division,
                        Date=self.Date,
                        Month=self.Date.strftime('%B'),
                        Year=str(self.Date.year),
                        Message="Review and Complete NO DUES Of"
                    )

        if self.IT_Head:
            it = EmployeeAuth.objects.filter(emp_id=self.IT_Head).exclude(Emp_Status='In Active').last()
            if it:
                existing = Notifications.objects.filter(
                    Table_Name='IT NO DUES',
                    Emp_No=self.Emp_No,
                    Assigned_Emp_No=it.emp_id
                ).exists()

                if not existing:
                    Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=self.Emp_Name,
                        Assigned_Emp_No=it.emp_id,
                        Assigned_Emp_Name=it.name,
                        Table_Name='IT NO DUES',
                        Division=self.Division,
                        Date=self.Date,
                        Month=self.Date.strftime('%B'),
                        Year=str(self.Date.year),
                        Message="Check and Complete IT Clearance Of"
                    )

        if self.Store_Head:
            store = EmployeeAuth.objects.filter(emp_id=self.Store_Head).exclude(Emp_Status='In Active').last()
            if store:
                existing = Notifications.objects.filter(
                    Table_Name='Store NO DUES',
                    Emp_No=self.Emp_No,
                    Assigned_Emp_No=store.emp_id
                ).exists()

                if not existing:
                    Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=self.Emp_Name,
                        Assigned_Emp_No=store.emp_id,
                        Assigned_Emp_Name=store.name,
                        Table_Name='Store NO DUES',
                        Division=self.Division,
                        Date=self.Date,
                        Month=self.Date.strftime('%B'),
                        Year=str(self.Date.year),
                        Message="Check and Complete Stores Clearance Of"
                    )

        if self.Finance_Head:
            finance = EmployeeAuth.objects.filter(emp_id=self.Finance_Head).exclude(Emp_Status='In Active').last()
            if finance:
                existing = Notifications.objects.filter(
                    Table_Name='Finance NO DUES',
                    Emp_No=self.Emp_No,
                    Assigned_Emp_No=finance.emp_id
                ).exists()

                if not existing:
                    Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=self.Emp_Name,
                        Assigned_Emp_No=finance.emp_id,
                        Assigned_Emp_Name=finance.name,
                        Table_Name='Finance NO DUES',
                        Division=self.Division,
                        Date=self.Date,
                        Month=self.Date.strftime('%B'),
                        Year=str(self.Date.year),
                        Message="Check and Complete Finance Clearance Of"
                    )
                    super(NO_DUES_FORM, self).save(*args, **kwargs)

class OtherClaims(models.Model):
    Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Company = models.CharField(max_length=100, null=True, blank=True)
    Company_Address = models.CharField(max_length=100, null=True, blank=True)
    Claim_Type = models.CharField(max_length=100, default="Journal Type")
    Division = models.CharField(max_length=100, default=default_office_Division)
    Voucher_No = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default=date.today)
    Debit_Description = models.CharField(max_length=255, null=True, blank=True)
    Debit_Amount = models.BigIntegerField(null=True, blank=True)
    Paid_By = models.CharField(max_length=100, null=True, blank=True)
    Cash_Cheque_No = models.CharField(max_length=100, null=True, blank=True)
    Rupees = models.CharField(max_length=100, null=True, blank=True)
    Total_Rupees = models.BigIntegerField(null=True, blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Level1_Name=models.CharField(max_length=100, null=True, blank=True)
    Level2_Name=models.CharField(max_length=100, null=True, blank=True)
    Level3_Name=models.CharField(max_length=100, null=True, blank=True)
    Level4_Name=models.CharField(max_length=100, null=True, blank=True)
    Level1_Status=models.CharField(max_length=100, null=True, blank=True)
    Level2_Status=models.CharField(max_length=100, null=True, blank=True)
    Level3_Status=models.CharField(max_length=100, null=True, blank=True)
    Level4_Status=models.CharField(max_length=100, null=True, blank=True)
    Branch=models.CharField(max_length=100, null=True, blank=True)
    Other_Claim_image = models.FileField(upload_to='ClaimsImages/')
    Level_Amount_Changes = models.JSONField(default=list)
    Level_Remarks = models.JSONField(default=list)
    Approvals_Timelines=models.JSONField(null=True,blank=True)
    Payment_Type=models.CharField(max_length=100, null=True, blank=True)
    Paid_To=models.CharField(max_length=100, null=True, blank=True)
    Transfer_Names=models.CharField(max_length=100, null=True, blank=True)
    OtherClaims_Voucher_No = models.CharField(max_length=100,null=True,blank=True)
    OtherClaims_Voucher_Date= models.DateField(null=True,blank=True)
    Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
    UTR_No= models.CharField(max_length=100,null=True,blank=True)
    Statement=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.CharField(max_length=100,null=True,blank=True)

    def save(self, *args, **kwargs):            
        if self.Date.month >= 4:
            self.Academic_Year = int(f'{self.Date.year % 100}{(self.Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Date.year - 1) % 100}{self.Date.year % 100}')

        Type = "JC" if self.Claim_Type == "Journal Type" else ""
        branch_codes=Master_Branch.objects.filter(Branch_Name=self.Branch).first()
        if branch_codes:
            Brnh = branch_codes.Branch
        else:
            Brnh = ""
        # branch_codes = {
        #     "Hyderabad South":"HYS","Hyderabad North":"HYN","Uppal":"UPL",
        #     "Pedda Amberpet":"PAB","Khammam":"KHM","Karimnagar":"KRM","Nizambad":"NZB",
        #     "Vijayawada":"VJA","Chimakurthy":"CMK","Kakinada":"KKD","Rajamahendravaram":"RJY",
        #     "Kadapa":"KDP","Anantapur":"ATP","Warangal":"WGL","Balanagar":"BLN","Visakhapatnam":"VSP",
        #     "Nellore":"NLR","Hyderabad":"HYD","Barkatpura":"BKP"
        # }
        # Brnh = branch_codes.get(self.Branch,"")

        # Determine the division code
        company_division = Master_Company_Division.objects.filter(Company_Division=self.Division).first()
        if company_division:
            Div = company_division.Division_Code
            self.Company=company_division.Company_Name
        else:
            Div = ""
            self.Company=""
        # division_codes = list(Master_Company_Division.objects.values_list('Division_Code', flat=True))
        # # division_codes = {
        # #     "Epiroc": "EI", "Acil": "AC", "Shell": "SH", "LNT": "LT",
        # #     "Komatsu": "KM", "OM": "OM", "IT": "IT", "Almanord": "AL",
        # #     "Tanishq": "TA", "Cummins": "CU"
        # # }
        # Div = division_codes.get(self.Division, "")
        if not self.pk:
            count = OtherClaims.objects.count() + 1
            formatted_count = f'{count:04}'
            self.Voucher_No = f'{Type}{Div}{Brnh}{self.Academic_Year}{formatted_count}'
        if self.Level1_Name is None:
            otherclaims_approval = Master_Approvals.objects.filter(Emp_No=self.Emp_No).first()
            # print(otherclaims_approval)
            if otherclaims_approval:
                    if otherclaims_approval.Otherclaims_Approval:
                        level1_approval = Master_Approvals.objects.filter(
                            Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level1"),
                            Status='Active'
                        ).first()
                        # print(level1_approval)
                        self.Level1_Name = level1_approval.Emp_Name if level1_approval else None
                    if not self.Level1_Name:
                        self.Level1_Name = "NA"
                        self.Level1_Status = "NA"
                    if self.Level1_Name == "NA":
                        if otherclaims_approval.Otherclaims_Approval:
                            level2_approval = Master_Approvals.objects.filter(
                                Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level2"),
                                Status='Active'
                            ).first()
                            self.Level2_Name = level2_approval.Emp_Name if level2_approval else None
                        if not self.Level2_Name:
                            self.Level2_Name = "NA"
                            self.Level2_Status = "NA"
                    if self.Level2_Name == "NA":
                        if otherclaims_approval.Otherclaims_Approval:
                            level3_approval = Master_Approvals.objects.filter(
                                Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level3"),
                                Status='Active'
                            ).first()
                            self.Level3_Name = level3_approval.Emp_Name if level3_approval else None
                        if not self.Level3_Name:
                            self.Level3_Name = "NA"
                            self.Level3_Status = "NA"
                    if self.Level3_Name == "NA":
                        if otherclaims_approval.Otherclaims_Approval:
                            level4_approval = Master_Approvals.objects.filter(
                                Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level4"),
                                Status='Active'
                            ).first()
                            self.Level4_Name = level4_approval.Emp_Name if level4_approval else None
                        if not self.Level4_Name:
                            self.Level4_Name = "NA"
                            self.Level4_Status = "NA"
            else:
                pass
        super().save(*args, **kwargs)




class Notifications(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Assigned_Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Assigned_Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Table_Name=models.CharField(max_length=100,null=True,blank=True)
    Is_Modified=models.CharField(max_length=100,null=True,blank=True)
    Time=models.DateTimeField(auto_now_add=True)
    Emp_View=models.BooleanField(default=False)
    Assigned_Emp_View=models.BooleanField(default=True)
    Notification_Id = models.CharField(max_length=6, unique=True)
    Date=models.DateField(null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Data=models.CharField(max_length=100,null=True,blank=True)
    Modified = models.IntegerField(null=True, blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Message=models.TextField(null=True,blank=True)
    Remarks = models.CharField(max_length=500,null=True, blank=True)
    
    def _str_(self):
        return f"Notification for {self.Emp_Name} on {self.Table_Name}"
    def save(self, *args, **kwargs):
        if not self.Notification_Id:
            last_notification = Notifications.objects.all().order_by('-Notification_Id').first()
            if last_notification:
                # Increment the last notification ID
                last_id = int(last_notification.Notification_Id)
                self.Notification_Id = str(last_id + 1).zfill(6)
            
            elif not self.Notification_Id:
                self.Notification_Id = str(Notifications.objects.count() + 1).zfill(6)
        super().save(*args, **kwargs)

@receiver(post_save, sender=Notifications)
def update_views(sender, instance, created, **kwargs):
    if instance.Is_Modified and created:
        Notifications.objects.filter(pk=instance.pk).update(Emp_View=True, Assigned_Emp_View=False)

# @receiver(post_save, sender=Task_list)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     if instance.Task_Status is not None:
#         Notifications.objects.create(
#             Emp_No=instance.Assigned_by_No,
#             Emp_Name=instance.Assigned_by_Name,
#             Assigned_Emp_No=instance.Assigned_to_Emp_No,
#             Assigned_Emp_Name=instance.Assigned_to_Emp_Name,
#             Is_Modified=instance.Task_Completion,
#             Table_Name='Tasks',
#             Date=instance.Due_Date
#         )

# @receiver(post_save, sender=Grievance_Redressal)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     Notifications.objects.create(
#         Emp_No=instance.Emp_No,
#         Emp_Name=instance.Emp_Name,
#         Assigned_Emp_No=instance.Report_To,
#         Assigned_Emp_Name=instance.Report_To_Name,
#         Is_Modified=instance.Response,
#         Table_Name='Grievance Redressal',
#         Date=instance.Date
#     )


# @receiver(post_save, sender=Interview_Form)
# def create_or_update_notification(sender, instance, created, **kwargs): 
#     office_info=EmployeeAuth.objects.filter(designation='HR Head').last()
#     if office_info:
#         Emp_No=office_info.emp_id
#     off_info=EmployeeAuth.objects.filter(designation='HR Head').last()
#     if off_info:
#         Emp_Name=off_info.name
#     office_data = office_details_emp.objects.filter(Emp_Name=instance.Interviewer_Name1).exclude(Rolls="Consultant").first()
#     if office_data:
#         Notifications.objects.filter(
#             Assigned_Emp_No=office_data.Emp_No,
#             Emp_No=Emp_No,
#             Table_Name='Interviews'
#         )
    
#     interviewer_names = [instance.Interviewer_Name1]
#     if instance.Interviewer_Name2:
#         interviewer_names.append(instance.Interviewer_Name2)
#     if instance.Interviewer_Name3:
#         interviewer_names.append(instance.Interviewer_Name3)
    
#     assigned_emp_names = []
#     assigned_emp_nos = []
#     for interviewer_name in interviewer_names:
#         office_data = office_details_emp.objects.filter(Emp_Name=interviewer_name).exclude(Rolls="Consultant").first()
#         if office_data:
#             assigned_emp_names.append(interviewer_name)
#             assigned_emp_nos.append(office_data.Emp_No)

#     if instance.Interview_Status == "pending":
#         is_modified = None
#     else:
#         is_modified = instance.Interview_Status
    
#     if instance.Interview_Status == "completed":

#         Notifications.objects.create(
#             Emp_No=Emp_No,
#             Emp_Name=Emp_Name,
#             Assigned_Emp_No=','.join(map(str, assigned_emp_nos)),
#             Assigned_Emp_Name=','.join(assigned_emp_names),
#             # Is_Modified=instance.Interview_Status,
#             Is_Modified=is_modified,
#             Table_Name='Interviews',
#             Date=instance.Interview1_Date
#         )

@receiver(post_save, sender=Resignation_Form)
def create_or_update_notification(sender, instance, created, **kwargs):
    # office_details = EmployeeAuth.objects.filter(
    #     # Division=instance.Division,
    #     designation=instance.To_Head
    # ).last()
    filters = {
        'designation': instance.To_Head
    }

    if instance.To_Head == "Business Head":
        filters['division'] = instance.Division

    office_details = EmployeeAuth.objects.filter(**filters).last()
    if office_details:
        Assigned_Emp_No = office_details.emp_id
        Assigned_Emp_Name = office_details.name
    else:
        Assigned_Emp_No = None
        Assigned_Emp_Name = None

    Notifications.objects.create(
        Emp_No=instance.Emp_No,
        Emp_Name=instance.Emp_Name,
        Assigned_Emp_No=Assigned_Emp_No,
        Assigned_Emp_Name=Assigned_Emp_Name,
        Is_Modified=instance.Head_Status,
        Table_Name='Resignation Form',
        Date=instance.Date
    )

# @receiver(post_save, sender=Termination_Letter)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     # Delete previous notification if it exists
#     office_info=office_details_emp.objects.filter(Emp_Name=instance.Terminated_By_Name).exclude(Rolls="Consultant").first()
#     if office_info:
#         Emp_No=office_info.Emp_No

#     Notifications.objects.create(
#         Emp_No=Emp_No,
#         Emp_Name=instance.Terminated_By_Name,
#         Assigned_Emp_No=instance.Emp_No,
#         Assigned_Emp_Name=instance.Emp_Name,
#         Table_Name='Termination Letter',
#         Date=instance.Date
#     )

# @receiver(post_save, sender=Memo)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     # Delete previous notification if it exists
#     office_info=EmployeeAuth.objects.filter(name=instance.Signature).first()
#     if office_info:
#         Emp_No=office_info.emp_id

#     Notifications.objects.create(
#         Emp_No=Emp_No,
#         Emp_Name=instance.Signature,
#         Assigned_Emp_No=instance.Emp_No,
#         Assigned_Emp_Name=instance.Emp_Name,
#         Table_Name='Memo',
#         Date=instance.Date
#     )

@receiver(post_save, sender=Exit_Form)
def create_or_update_notification(sender, instance, created, **kwargs):
    office_info=EmployeeAuth.objects.filter(designation='HR Head').last()
    if office_info:
        Emp_No=office_info.emp_id
    off_info=EmployeeAuth.objects.filter(designation='HR Head').last()
    if off_info:
        Emp_Name=off_info.name

    Notifications.objects.create(
        Emp_No=instance.Emp_No,
        Emp_Name=instance.Emp_Name,
        Assigned_Emp_No=Emp_No,
        Assigned_Emp_Name=Emp_Name,
        Table_Name='Exit Form',
        Is_Modified=instance.Hr_Status,
        Date=instance.Date
    )

# @receiver(post_save, sender=Incentive)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     office_info=office_details_emp.objects.filter(Emp_Name=instance.Incentives_By).exclude(Rolls="Consultant").first()
#     if office_info:
#         Emp_No=office_info.Emp_No

#         Notifications.objects.create(
#             Emp_No=Emp_No,
#             Emp_Name=instance.Incentives_By,
#             Assigned_Emp_No=instance.Emp_No,
#             Assigned_Emp_Name=instance.Emp_Name,
#             Table_Name='Incentive',
#             Date=instance.Date
#         )

# @receiver(post_save, sender=Transfer_Letter)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     office_info=EmployeeAuth.objects.filter(name=instance.Transfer_by).first()
#     if office_info:
#         Emp=office_info.Emp_No
#     off_info=office_details_emp.objects.filter(Emp_Name=instance.Emp_Name).exclude(Rolls="Consultant").first()
#     if off_info:
#         Emp_No=off_info.Emp_No

#         Notifications.objects.create(
#             Emp_No=Emp,
#             Emp_Name=instance.Transfer_by,
#             Assigned_Emp_No=Emp_No,
#             Assigned_Emp_Name=instance.Emp_Name,
#             Table_Name='Transfer Letter',
#             Date=instance.Transfered_Date
#         )

# @receiver(post_save, sender=Reporting_Manager_Leaves)
# def create_or_update_notification(sender, instance, created, **kwargs): 
#     if created:
#         office_details = office_details_emp.objects.filter(Emp_Name=instance.RM_Name).first()
#         if office_details:
#             Assig_Emp_No=office_details.Emp_No
#             Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Name,
#                     Assigned_Emp_No=Assig_Emp_No,
#                     Assigned_Emp_Name=instance.RM_Name,
#                     Table_Name='Reporting Manager'
#                 )

# @receiver(post_save, sender=Depart_Head_Leaves)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     if created:  
#         office_details = office_details_emp.objects.filter(
#             Division=instance.Division,
#             Designation='Business Head'
#         ).first()
#         if office_details:
#             Assig_Emp_No=office_details.Emp_No
#         office_details = office_details_emp.objects.filter(
#             Division=instance.Division,
#             Designation='Business Head'
#         ).first()
#         if office_details:
#             Assig_Emp_Name=office_details.Emp_Name
#         Notifications.objects.create(
#                 Emp_No=instance.Emp_No,
#                 Emp_Name=instance.Name,
#                 Assigned_Emp_No=Assig_Emp_No,
#                 Assigned_Emp_Name=Assig_Emp_Name,
#                 Table_Name='Business Head'
#             )

# @receiver(post_save, sender=HR_Leaves)
# def create_or_update_notification(sender, instance, **kwargs):
#     instance.notification_created = getattr(instance, 'notification_created', False)
#     if not instance.notification_created:
#         office_info=EmployeeAuth.objects.filter(designation='HR Head').last()
#         if office_info:
#             Emp_No=office_info.emp_id
#             Emp_Name=office_info.name
#             Notifications.objects.create(
#                 Emp_No=instance.Emp_No,
#                 Emp_Name=instance.Name,
#                 Assigned_Emp_No=Emp_No,
#                 Assigned_Emp_Name=Emp_Name,
#                 Table_Name='HR Leaves',
#                 Is_Modified=instance.Leave_Status_From_HR
#             )
#         instance.notification_created = True
#         instance.save()

# @receiver(post_save, sender=Salary_Advance)
# def create_or_update_salary_advance_notification(sender, instance, created, **kwargs):
#         if created:
#             Notifications.objects.create(
#                 Emp_No=instance.Emp_No,
#                 Emp_Name=instance.Applicant_Name,
#                 Assigned_Emp_No=instance.Guarantors_Emp_No,
#                 Assigned_Emp_Name=instance.Guarantors_Name,
#                 Table_Name='Salary Advance'
#                 )
#         if instance.Hr_Status:
#             instance.notification_created = getattr(instance, 'notification_created', False)
#             if not instance.notification_created:
#                 hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#                 if hr_head:
#                         Notifications.objects.create(
#                             Emp_No=hr_head.emp_id,
#                             Emp_Name=hr_head.name,
#                             Assigned_Emp_No=instance.Emp_No,
#                             Assigned_Emp_Name=instance.Applicant_Name,
#                             Table_Name='Salary Advance'
#                         )
#                 instance.notification_created = True
#                 instance.save()
#         if not created and instance.Director_Status:
#             instance.notification_created = getattr(instance, 'notification_created', False)
#             if not instance.notification_created:
#                 hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#                 if hr_head:
#                     Notifications.objects.create(
#                         Emp_No=instance.Emp_No,
#                         Emp_Name=instance.Applicant_Name,
#                         Assigned_Emp_No=hr_head.emp_id,
#                         Assigned_Emp_Name=hr_head.name,
#                         Table_Name='HR Salary Advance'
#                     )
#                 instance.notification_created = True
#                 instance.save()
#         if not created and instance.Business_Head_Status:
#             instance.notification_created = getattr(instance, 'notification_created', False)
#             if not instance.notification_created:
#                 Dir_head = office_details_emp.objects.filter(Designation='Director').last()
#                 if Dir_head:
#                         Notifications.objects.create(
#                             Emp_No=instance.Emp_No,
#                             Emp_Name=instance.Applicant_Name,
#                             Assigned_Emp_No=Dir_head.Emp_No,
#                             Assigned_Emp_Name=Dir_head.Emp_Name,
#                             Table_Name='DIR Salary Advance'
#                         )
#                 instance.notification_created = True
#                 instance.save()

#         if not created and instance.Guarantors_Status:
#             instance.notification_created = getattr(instance, 'notification_created', False)
#             if not instance.notification_created:
#                 Buss_head = office_details_emp.objects.filter(Emp_Name=instance.Business_Head).last()
#                 if Buss_head:
#                     Notifications.objects.create(
#                         Emp_No=instance.Emp_No,
#                         Emp_Name=instance.Applicant_Name,
#                         Assigned_Emp_No=Buss_head.Emp_No,
#                         Assigned_Emp_Name=instance.Business_Head,
#                         Table_Name='BH Salary Advance',
#                     )
#                 instance.notification_created = True
#                 instance.save()
#         elif not created and not instance.Guarantors_Status:
#                 Notifications.objects.create(
#                     Emp_No=instance.Guarantors_Emp_No,
#                     Emp_Name=instance.Guarantors_Name,
#                     Assigned_Emp_No=instance.Emp_No,
#                     Assigned_Emp_Name=instance.Applicant_Name,
#                     Table_Name='Salary Advance'
#                 )

# @receiver(post_save, sender=Salary_Advance_Sheet)
# def create_or_update_salary_advance_notification(sender, instance, created, **kwargs):
#         hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#         if hr_head:
#                 Notifications.objects.create(
#                     Emp_No=hr_head.emp_id,
#                     Emp_Name=hr_head.name,
#                     Assigned_Emp_No=instance.Emp_No,
#                     Assigned_Emp_Name=instance.Applicant_Name,
#                     Table_Name='Salary Advance Sheet'                   
#                 )

# @receiver(post_save, sender=TDS)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     if instance.TDS_Amount >0:
#         hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#         if hr_head:
#                 Notifications.objects.create(
#                     Emp_No=hr_head.emp_id, 
#                     Emp_Name=hr_head.name,
#                     Assigned_Emp_No=instance.Emp_No,
#                     Assigned_Emp_Name=instance.Emp_Name,
#                     Table_Name='TDS',

#                 )

# @receiver(post_save, sender=Arrears)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     if instance.Amount >0:
#         hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#         if hr_head:
#                 Notifications.objects.create(
#                     Emp_No=hr_head.emp_id, 
#                     Emp_Name=hr_head.name,
#                     Assigned_Emp_No=instance.Emp_No,
#                     Assigned_Emp_Name=instance.Emp_Name,
#                     Table_Name='Arrears',

#                 )
# @receiver(post_save, sender=Other_Deductions)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     if instance.Amount >0:
#         hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#         if hr_head:
#                 Notifications.objects.create(
#                     Emp_No=hr_head.emp_id, 
#                     Emp_Name=hr_head.name,
#                     Assigned_Emp_No=instance.Emp_No,
#                     Assigned_Emp_Name=instance.Emp_Name,
#                     Table_Name='Other Deductions',
#                 )
# @receiver(post_save, sender=Other_Reimbursments)
# def create_or_update_notification(sender, instance, created, **kwargs):
#     if instance.Amount >0:
#         hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
#         if hr_head:
#                 Notifications.objects.create(
#                     Emp_No=hr_head.emp_id, 
#                     Emp_Name=hr_head.name,
#                     Assigned_Emp_No=instance.Emp_No,
#                     Assigned_Emp_Name=instance.Emp_Name,
#                     Table_Name='Other Reimbursments',
#                 )
@receiver(post_save, sender=Increment)
def create_or_update_salary_advance_notification(sender, instance, created, **kwargs):
    if instance.Authorized_Signature is not None and instance.Increment is not None:
        business_head = office_details_emp.objects.filter(
            Division=instance.Division,
            Designation='Business Head'
        ).first()

        if business_head:
            office_details = office_details_emp.objects.filter(
                Emp_No=business_head.Emp_No,
                Emp_Name=business_head.Emp_Name
            ).first()
            
            # Check if a notification already exists for this division
            existing_notification = Notifications.objects.filter(
                Table_Name='BH Increment',
                Division=instance.Division,
                Month=instance.Month,
                Year=instance.Year
            ).first()

            if existing_notification:
                # If a notification already exists, update it
                existing_notification.Modified += instance.Increment
                existing_notification.save()
            else:
                # If no notification exists, create a new one
                off_info = EmployeeAuth.objects.filter(name=instance.Authorized_Signature).last()
                if off_info:
                    Notifications.objects.create(
                        Emp_No=off_info.emp_id,
                        Emp_Name=instance.Authorized_Signature,
                        Assigned_Emp_No=office_details.Emp_No,
                        Assigned_Emp_Name=office_details.Emp_Name,
                        Table_Name='BH Increment',
                        Modified=instance.Increment,
                        Division=instance.Division,
                        Date=instance.Date,
                        Month=instance.Month,
                        Year=instance.Year
                    )
    if not created and instance.Hr_Amount_Status:
            instance.notification_created = getattr(instance, 'notification_created', False)
            if not instance.notification_created:
                hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
                if hr_head:
                    Emp_No=hr_head.emp_id
                    Emp_Name=hr_head.name
                    Notifications.objects.create(
                        Emp_No=Emp_No,
                        Emp_Name=Emp_Name,
                        Assigned_Emp_No=instance.Emp_No,
                        Assigned_Emp_Name=instance.Emp_Name,
                        Table_Name='Increment',
                    )
                instance.notification_created = True
                instance.save()
    if not created and instance.Finance_Status == 'approved':
            instance.notification_created = getattr(instance, 'notification_created', False)
            if not instance.notification_created:
                hr_head = EmployeeAuth.objects.filter(designation='Finance Head').last()
                if hr_head:
                    Emp_No=hr_head.emp_id
                    Emp_Name=hr_head.name
                Buss_head = EmployeeAuth.objects.filter(Designation='HR Head').last()
                if Buss_head:
                    Notifications.objects.create(
                        Emp_No=Emp_No,
                        Emp_Name=Emp_Name,
                        Assigned_Emp_No=Buss_head.Emp_No,
                        Assigned_Emp_Name=Buss_head.Emp_Name,
                        Table_Name='HR Increment',
                    )
                instance.notification_created = True
                instance.save()

    if not created and instance.Director_Status:
            instance.notification_created = getattr(instance, 'notification_created', False)
            if not instance.notification_created:
                hr_head = EmployeeAuth.objects.filter(designation='Finance Head').last()
                if hr_head:
                    Emp_No=hr_head.emp_id
                    Emp_Name=hr_head.name
                Buss_head = office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
                # Buss_head = office_details_emp.objects.filter(Designation='Director').last()
                if Buss_head:
                    Notifications.objects.create(
                        Emp_No=Buss_head.Emp_No,
                        Emp_Name=Buss_head.Emp_Name,
                        Assigned_Emp_No=Emp_No,
                        Assigned_Emp_Name=Emp_Name,
                        Table_Name='HR Increment',
                    )
                instance.notification_created = True
                instance.save()

    # if not created and instance.Director_Status:
    #         instance.notification_created = getattr(instance, 'notification_created', False)
    #         if not instance.notification_created:
    #             hr_head = EmployeeAuth.objects.filter(designation='HR Head').last()
    #             if hr_head:
    #                 Emp_No=hr_head.emp_id
    #                 Emp_Name=hr_head.name
    #             Buss_head = office_details_emp.objects.filter(Designation='Director').last()
    #             if Buss_head:
    #                 Notifications.objects.create(
    #                     Emp_No=Buss_head.Emp_No,
    #                     Emp_Name=Buss_head.Emp_Name,
    #                     Assigned_Emp_No=Emp_No,
    #                     Assigned_Emp_Name=Emp_Name,
    #                     Table_Name='HR Increment',
    #                 )
    #             instance.notification_created = True
    #             instance.save()

    if not created and instance.Buss_Head:
            instance.notification_created = getattr(instance, 'notification_created', False)
            if not instance.notification_created:
                business_head = office_details_emp.objects.filter(
                    Division=instance.Division,
                    Designation='Business Head'
                ).first()

                if business_head:
                    office_details = office_details_emp.objects.filter(
                        Emp_No=business_head.Emp_No,
                        Emp_Name=business_head.Emp_Name
                    ).first()
                Buss_head = office_details_emp.objects.filter(Designation='Director',Reporting_manager='SU1').last()
                # Buss_head = office_details_emp.objects.filter(Designation='Director').last()
                if Buss_head:
                    Notifications.objects.create(
                        Emp_No=office_details.Emp_No,
                        Emp_Name=office_details.Emp_Name,
                        Assigned_Emp_No=Buss_head.Emp_No,
                        Assigned_Emp_Name=Buss_head.Emp_Name,
                        Table_Name='DIR Increment',
                    )
                instance.notification_created = True
                instance.save()

@receiver(post_save, sender=PaySheet)
def create_or_update_Paysheeeet_notification(sender, instance, created, **kwargs):
    if instance.Send_To_Bh is not None:
        business_head = office_details_emp.objects.filter(
            Division=instance.Division,
            Designation='Business Head'
        ).first()

        if business_head:
            office_details = office_details_emp.objects.filter(
                Emp_No=business_head.Emp_No,
                Emp_Name=business_head.Emp_Name
            ).first()
            
            existing_notification = Notifications.objects.filter(
                Table_Name='Paysheet BH',
                Division=instance.Division,
                Month=instance.Month,
                Year=instance.Year
            ).exists()
            if not existing_notification:
                off_info = EmployeeAuth.objects.filter(designation='Hr Head').last()
                if off_info:
                    Notifications.objects.create(
                        Emp_No=off_info.emp_id,
                        Emp_Name=off_info.name,
                        Assigned_Emp_No=office_details.Emp_No,
                        Assigned_Emp_Name=office_details.Emp_Name,
                        Table_Name='Paysheet BH',
                        Division=instance.Division,
                        Month=instance.Month,
                        Year=instance.Year

                    )
    if instance.Bh_Remarks_Post is not None or instance.Bh_Status == 'approved':
        business_head = office_details_emp.objects.filter(
            Division=instance.Division,
            Designation='Business Head'
        ).first()

        if business_head:
            office_details = office_details_emp.objects.filter(
                Emp_No=business_head.Emp_No,
                Emp_Name=business_head.Emp_Name
            ).first()

            off_info = EmployeeAuth.objects.filter(designation='Hr Head').last()
            if off_info:
                # Check if a notification has already been sent for the same division
                existing_notification = Notifications.objects.filter(
                    Table_Name='Paysheet HR',
                    Division=instance.Division,
                    Month=instance.Month,
                    Year=instance.Year,
                    Assigned_Emp_No=off_info.emp_id,
                    Assigned_Emp_Name=off_info.name,
                    Data=instance.Bh_Remarks_Post
                ).first()

                if not existing_notification:
                    # Create a new notification if one does not exist
                    Notifications.objects.create(
                        Emp_No=office_details.Emp_No,
                        Emp_Name=office_details.Emp_Name,
                        Assigned_Emp_No=off_info.emp_id,
                        Assigned_Emp_Name=off_info.name,
                        Table_Name='Paysheet HR',
                        Division=instance.Division,
                        Month=instance.Month,
                        Year=instance.Year,
                        Data=instance.Bh_Remarks_Post
                    )
    if instance.Status == 'approved':
        business_heads = Paysheet_Accountant.objects.filter(
            Division=instance.Division


        )


        off_info = EmployeeAuth.objects.filter(designation='Hr Head').last()
        if off_info:
            for business_head in business_heads:
                existing_notification = Notifications.objects.filter(
                    Table_Name='Paysheet ACC',
                    Division=instance.Division,
                    Month=instance.Month,
                    Year=instance.Year,
                    Assigned_Emp_No=business_head.Emp_No,
                    Data=instance.Status
                ).first()


                if not existing_notification:
                    Notifications.objects.create(
                        Emp_No=off_info.emp_id,
                        Emp_Name=off_info.name,
                        Assigned_Emp_No=business_head.Emp_No,
                        Assigned_Emp_Name=business_head.Emp_Name,
                        Table_Name='Paysheet ACC',
                        Division=instance.Division,
                        Month=instance.Month,
                        Year=instance.Year,
                        Data=instance.Status
                    )
    if instance.Send_To_Finance is not None:
        business_heads = Paysheet_Accountant.objects.filter(
            Division=instance.Division


        )


        off_info = EmployeeAuth.objects.filter(designation='Finance Head').last()
        if off_info:
            for business_head in business_heads:
                existing_notification = Notifications.objects.filter(
                    Table_Name='Paysheet Finance',
                    Division=instance.Division,
                    Month=instance.Month,
                    Year=instance.Year,
                    Assigned_Emp_No=off_info.emp_id,
                    Assigned_Emp_Name=off_info.name,
                    Data=instance.Send_To_Finance
                ).first()


                if not existing_notification:
                    Notifications.objects.create(
                        Emp_No=business_head.Emp_No,
                        Emp_Name=business_head.Emp_Name,
                        Assigned_Emp_No=off_info.emp_id,
                        Assigned_Emp_Name=off_info.name,
                        Table_Name='Paysheet Finance',
                        Division=instance.Division,
                        Month=instance.Month,
                        Year=instance.Year,
                        Data=instance.Send_To_Finance
                    )


    # if instance.Status == 'approved':
    #     business_heads = Paysheet_Accountant.objects.all()

    #     off_info = EmployeeAuth.objects.filter(designation='Hr Head').last()
    #     if off_info:
    #         for business_head in business_heads:
    #             existing_notification = Notifications.objects.filter(
    #                 Table_Name='Paysheet ACC',
    #                 Division=instance.Division,
    #                 Month=instance.Month,
    #                 Year=instance.Year,
    #                 Assigned_Emp_No=business_head.Emp_No,
    #                 Data=instance.Status
    #             ).first()

    #             if not existing_notification:
    #                 Notifications.objects.create(
    #                     Emp_No=off_info.emp_id,
    #                     Emp_Name=off_info.name,
    #                     Assigned_Emp_No=business_head.Emp_No,
    #                     Table_Name='Paysheet ACC',
    #                     Division=instance.Division,
    #                     Month=instance.Month,
    #                     Year=instance.Year,
    #                     Data=instance.Status
    #                 )
    # if instance.Send_To_Finance is not None:
    #     business_heads = Paysheet_Accountant.objects.all()

    #     off_info = EmployeeAuth.objects.filter(designation='Finance Head').last()
    #     if off_info:
    #         for business_head in business_heads:
    #             existing_notification = Notifications.objects.filter(
    #                 Table_Name='Paysheet Finance',
    #                 Division=instance.Division,
    #                 Month=instance.Month,
    #                 Year=instance.Year,
    #                 Assigned_Emp_No=off_info.emp_id,
    #                 Assigned_Emp_Name=off_info.name,
    #                 Data=instance.Send_To_Finance
    #             ).first()

    #             if not existing_notification:
    #                 Notifications.objects.create(
    #                     Emp_No=business_head.Emp_No,
    #                     # Emp_Name=off_info.name,
    #                     Assigned_Emp_No=off_info.emp_id,
    #                     Assigned_Emp_Name=off_info.name,
    #                     Table_Name='Paysheet Finance',
    #                     Division=instance.Division,
    #                     Month=instance.Month,
    #                     Year=instance.Year,
    #                     Data=instance.Send_To_Finance
    #                 )

@receiver(post_save, sender=TR_Data)
def create_tr_notification(sender, instance, created, **kwargs):
    if created:
        return  
    existing_notifications= Notifications.objects.filter(
            Table_Name='TR Data',
            Remarks=instance.Tr_Id,
    ).exists()
    if not existing_notifications:
        if instance.Level1_Name != "NA" and instance.Level1_Status is None:
            emp_level1 = EmployeeAuth.objects.filter(name=instance.Level1_Name).exclude(Emp_Status='In Active').last()
            if emp_level1:
                Notifications.objects.create(
                    Emp_No=instance.Emp_No,
                    Emp_Name=instance.Emp_Name,
                    Assigned_Emp_Name=instance.Level1_Name,
                    Assigned_Emp_No=emp_level1.emp_id,
                    Table_Name="TR Data",
                    Message="New TR From",
                    Remarks=instance.Tr_Id
                )
    if instance.Level1_Status == "Rejected":
        emp_level1_rej = EmployeeAuth.objects.filter(name=instance.Level1_Name).exclude(Emp_Status='In Active').last()
        if emp_level1_rej:
            Notifications.objects.create(
                Emp_No=emp_level1_rej.emp_id,           
                Emp_Name=instance.Level1_Name,       
                Assigned_Emp_Name=instance.Emp_Name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="TR Leavel1",
                Message="Has Been Rejectes You TR"
                )
        return

    if instance.Level2_Name != "NA" and instance.Level2_Status is None:
        emp_level2 = EmployeeAuth.objects.filter(name=instance.Level2_Name).exclude(Emp_Status='In Active').last()
        if emp_level2:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=instance.Emp_Name,
                Assigned_Emp_Name=instance.Level2_Name,
                Assigned_Emp_No=emp_level2.emp_id,
                Table_Name="Employee TR",
                Message="New TR From"
            )
    if instance.Level2_Status == "Rejected": 
        emp_level2_rej = EmployeeAuth.objects.filter(name=instance.Level2_Name).exclude(Emp_Status='In Active').last()
        if emp_level2_rej:
            Notifications.objects.create(
                Emp_No=emp_level2_rej.emp_id,           
                Emp_Name=instance.Level2_Name,       
                Assigned_Emp_Name=instance.Emp_Name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="TR Level2",
                Message="Has Been Rejectes You TR"
                )
        return

    if instance.Level3_Name != "NA" and instance.Level3_Status is None:
        emp_level3 = EmployeeAuth.objects.filter(name=instance.Level3_Name).exclude(Emp_Status='In Active').last()
        if emp_level3:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=instance.Emp_Name,
                Assigned_Emp_Name=instance.Level3_Name,
                Assigned_Emp_No=emp_level3.emp_id,
                Table_Name="Employees TR",
                Message="New TR From"
            )
    if instance.Level3_Status == "Rejected":
        emp_level3_rej = EmployeeAuth.objects.filter(name=instance.Level3_Name).exclude(Emp_Status='In Active').last()
        if emp_level3_rej:
            Notifications.objects.create(
                Emp_No=emp_level3_rej.emp_id,           
                Emp_Name=instance.Level3_Name,       
                Assigned_Emp_Name=instance.Emp_Name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="TR Level3",
                Message="Has Been Rejectes You TR"
                )
        return

    if instance.Level4_Name != "NA" and instance.Level4_Status is None:
        emp_level4 = EmployeeAuth.objects.filter(name=instance.Level4_Name).exclude(Emp_Status='In Active').last()
        if emp_level4:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=instance.Emp_Name,
                Assigned_Emp_Name=instance.Level4_Name,
                Assigned_Emp_No=emp_level4.emp_id,
                Table_Name="Employee Tr",
                Message="New TR From"
            )
    if instance.Level4_Status == "Rejected": 
        emp_level4_rej = EmployeeAuth.objects.filter(name=instance.Level4_Name).exclude(Emp_Status='In Active').last()
        if emp_level4_rej:
            Notifications.objects.create(
                Emp_No=emp_level4_rej.emp_id,           
                Emp_Name=instance.Level4_Name,       
                Assigned_Emp_Name=instance.Emp_Name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="TR Level4",
                Message="Has Been Rejectes You TR"
                )
        return
    if instance.Level5_Name != "NA" and instance.Level5_Status is None:
        emp_level5 = EmployeeAuth.objects.filter(name=instance.Level5_Name).exclude(Emp_Status='In Active').last()
        if emp_level5:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=instance.Emp_Name,
                Assigned_Emp_Name=instance.Level5_Name,
                Assigned_Emp_No=emp_level5.emp_id,
                Table_Name="Employees Tr",
                Message="New TR From"
            )
    if instance.Level5_Status == "Rejected":
        emp_level5_rej = EmployeeAuth.objects.filter(name=instance.Level5_Name).exclude(Emp_Status='In Active').last()
        if emp_level5_rej:
            Notifications.objects.create(
                Emp_No=emp_level5_rej.emp_id,           
                Emp_Name=instance.Level5_Name,              
                Assigned_Emp_Name=instance.Emp_Name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="TR Level5",
                Message="Has Been Rejectes You TR"
                )
    
    if instance.Level5_Status == "Released":
        emp = EmployeeAuth.objects.filter(name=instance.Level5_Name).exclude(Emp_Status='In Active').last()
        if emp:
            Notifications.objects.create(
                Emp_No=emp.emp_id,                
                Emp_Name=instance.Level5_Name,
                Assigned_Emp_Name=instance.Emp_Name, 
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="TR Released",
                Message="Has Been Released Your TR"
            )
        return

# @receiver(post_save, sender=Bonus)
# def create_or_update_bonus_notification(sender, instance, created, **kwargs):
#     if instance.Send_To_Bh:
#         bh = office_details_emp.objects.filter(
#             Division=instance.Division,
#             Designation='Business Head'
#         ).last()
#         if bh:
#             hr_head = EmployeeAuth.objects.filter(designation='Hr Head').last()
#             if hr_head:
#                 existing_notification = Notifications.objects.filter(
#                     Table_Name='Bonus',
#                     Division=instance.Division,
#                     Month=instance.Month,
#                     #Year=instance.Year,
#                 ).exists()
#                 if not existing_notification:
#                     Notifications.objects.create(
#                         Emp_No=hr_head.emp_id,
#                         Emp_Name=hr_head.name,
#                         Assigned_Emp_No=bh.Emp_No,
#                         Assigned_Emp_Name=bh.Emp_Name,
#                         Table_Name='Bonus',
#                         Division=instance.Division,
#                         Month=instance.Month,
#                        # Year=instance.Year,                       #datetime.today().year,
#                         Data=f"Bonus of {instance.Bonus} for {instance.Payable_Bonus_Year}"
#                     )

#     if instance.Send_To_DR:
#         dr_head = EmployeeAuth.objects.filter(designation='Hr Head').last()  
#         if dr_head:
#             existing_notification = Notifications.objects.filter(
#                 Table_Name='Bonus',
#                 Division=instance.Division,
#                 Month=instance.Month,
#                 Year= datetime.today().year,
#                 Assigned_Emp_No=dr_head.emp_id,
#                 Assigned_Emp_Name=dr_head.name,
#                 Data=instance.Send_To_DR
#             ).first()
#             if not existing_notification:
#                 bh = office_details_emp.objects.filter(
#                     Division=instance.Division,
#                     Designation='Business Head'
#                 ).first()
#                 if bh:
#                     Notifications.objects.create(
#                         Emp_No=bh.Emp_No,
#                         Emp_Name=bh.Emp_Name,
#                         Assigned_Emp_No=dr_head.emp_id,
#                         Assigned_Emp_Name=dr_head.name,
#                         Table_Name='Bonus',
#                         Division=instance.Division,
#                         Month=instance.Month,
#                         Year=instance.Year, 
#                         Data=instance.Send_To_DR
#                     )

#     if instance.Send_To_Finance or instance.Finance_Release != 'pending':
#         finance_head = EmployeeAuth.objects.filter(designation='Finance Head').last()
#         if finance_head:
#             existing_notification = Notifications.objects.filter(
#                 Table_Name='Bonus',
#                 Division=instance.Division,
#                 Month=instance.Month,
#                 Year=datetime.today().year,
#                 Assigned_Emp_No=finance_head.emp_id,
#                 Assigned_Emp_Name=finance_head.name,
#                 Data=instance.Send_To_Finance or instance.Finance_Release
#             ).first()
#             if not existing_notification:
#                 Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Name or instance.Emp_No,
#                     Assigned_Emp_No=finance_head.emp_id,
#                     Assigned_Emp_Name=finance_head.name,
#                     Table_Name='Bonus',
#                     Division=instance.Division,
#                     Month=instance.Month,
#                     Year=instance.Year, 
#                     Data=f"Bonus of {instance.Bonus} for {instance.Payable_Bonus_Year}"
#                 )


@receiver(post_save, sender=OtherClaims)
def create_otherclaims_notification(sender, instance, created, **kwargs):
    if created:
        return  
    employee = EmployeeAuth.objects.filter(emp_id=instance.Emp_No).exclude(Emp_Status='In Active').first()
    existing_notifications= Notifications.objects.filter(
            Table_Name='Employee OtherClaim',
            Remarks=instance.Voucher_No,
    ).exists()
    if not existing_notifications:
        if instance.Level1_Name != "NA" and instance.Level1_Status is None:
            emp_level1 = EmployeeAuth.objects.filter(name=instance.Level1_Name).exclude(Emp_Status='In Active').first()
            if emp_level1:
                Notifications.objects.create(
                    Emp_No=instance.Emp_No,
                    Emp_Name=employee.name,
                    Assigned_Emp_Name=instance.Level1_Name,
                    Assigned_Emp_No=emp_level1.emp_id,
                    Table_Name="Employee OtherClaim",
                    Message="OtherClaim From",
                    Remarks=instance.Voucher_No
                )
    if instance.Level1_Status == "Rejected":
        emp_level1_rej = EmployeeAuth.objects.filter(name=instance.Level1_Name).exclude(Emp_Status='In Active').first()
        
        if emp_level1_rej:
            Notifications.objects.create(
                Emp_No=emp_level1_rej.emp_id,           
                Emp_Name=instance.Level1_Name,       
                Assigned_Emp_Name=employee.name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="OtherClaim Level1",
                Message="Has Been Rejected Your OtherClaim"
                )
        return

    if instance.Level2_Name != "NA" and instance.Level2_Status is None:
        emp_level2 = EmployeeAuth.objects.filter(name=instance.Level2_Name).exclude(Emp_Status='In Active').first()
        if emp_level2:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=employee.name,
                Assigned_Emp_Name=instance.Level2_Name,
                Assigned_Emp_No=emp_level2.emp_id,
                Table_Name="OtherClaims",
                Message="OtherClaim From"
            )
    if instance.Level2_Status == "Rejected":
        emp_level2_rej = EmployeeAuth.objects.filter(name=instance.Level2_Name).exclude(Emp_Status='In Active').first()
        if emp_level2_rej:
            Notifications.objects.create(
                Emp_No=emp_level2_rej.emp_id,           
                Emp_Name=instance.Level2_Name,       
                Assigned_Emp_Name=employee.name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="OtherClaim Level2",
                Message="Has Been Rejected Your OtherClaim"
                )
        return

    if instance.Level3_Name != "NA" and instance.Level3_Status is None:
        emp_level3 = EmployeeAuth.objects.filter(name=instance.Level3_Name).exclude(Emp_Status='In Active').first()
        if emp_level3:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=employee.name,
                Assigned_Emp_Name=instance.Level3_Name,
                Assigned_Emp_No=emp_level3.emp_id,
                Table_Name="OtherClaim",
                Message="OtherClaim From"
            )
    if instance.Level3_Status == "Rejected":
        emp_level3_rej = EmployeeAuth.objects.filter(name=instance.Level3_Name).exclude(Emp_Status='In Active').first()
        if emp_level3_rej:
            Notifications.objects.create(
                Emp_No=emp_level3_rej.emp_id,           
                Emp_Name=instance.Level3_Name,       
                Assigned_Emp_Name=employee.name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="OtherClaim Level3",
                Message="Has Been Rejected Your OtherClaim"
                )
        return

    if instance.Level4_Name != "NA" and instance.Level4_Status is None:
        emp_level4 = EmployeeAuth.objects.filter(name=instance.Level4_Name).exclude(Emp_Status='In Active').first()
        if emp_level4:
            Notifications.objects.create(
                Emp_No=instance.Emp_No,
                Emp_Name=employee.name,
                Assigned_Emp_Name=instance.Level4_Name,
                Assigned_Emp_No=emp_level4.emp_id,
                Table_Name="Claims",
                Message="OtherClaim From"
            )
    if instance.Level4_Status == "Rejected":
        emp_level4_rej = EmployeeAuth.objects.filter(name=instance.Level4_Name).exclude(Emp_Status='In Active').first()
        if emp_level4_rej:
            Notifications.objects.create(
                Emp_No=emp_level4_rej.emp_id,           
                Emp_Name=instance.Level4_Name,       
                Assigned_Emp_Name=employee.name,   
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="OtherClaim Level4",
                Message="Has Been Rejected Your OtherClaim"
                )
        return
    
    if instance.Level4_Status == "Released":
        emp = EmployeeAuth.objects.filter(name=instance.Level4_Name).exclude(Emp_Status='In Active').first()
        if emp:
            Notifications.objects.create(
                Emp_No=emp.emp_id,                
                Emp_Name=instance.Level4_Name,
                Assigned_Emp_Name=employee.name, 
                Assigned_Emp_No=instance.Emp_No,
                Table_Name="Employee OtherClaims",
                Message="Has Been Released Your OtherClaim"
            )
        return

# @receiver(post_save, sender=NO_DUES_FORM)
# def create_nodues_notification(sender, instance, created, **kwargs):
#     if created:
#         return  

#     existing_notifications = Notifications.objects.filter(
#         Table_Name='NO_DUES_FORM',
#         Emp_No=instance.Emp_No
#     ).exists()

#     if not existing_notifications:

#         if instance.HR_Head:
#             hr = EmployeeAuth.objects.filter(emp_id=instance.HR_Head).last()
#             if hr:
#                 Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Emp_Name,
#                     Assigned_Emp_No=hr.emp_id,
#                     Assigned_Emp_Name=hr.name,
#                     Table_Name='NO_DUES_FORM',
#                     Division=instance.Division,
#                     Month=instance.Date.strftime('%B'),
#                     Year=str(instance.Date.year),
#                     Message="NO DUES HR approval"
#                 )

#         if instance.BH_Head:
#             bh = EmployeeAuth.objects.filter(emp_id=instance.BH_Head).last()
#             if bh:
#                 Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Emp_Name,
#                     Assigned_Emp_No=bh.emp_id,
#                     Assigned_Emp_Name=bh.name,
#                     Table_Name='NO_DUES_FORM',
#                     Division=instance.Division,
#                     Month=instance.Date.strftime('%B'),
#                     Year=str(instance.Date.year),
#                     Message="NO DUES Parent Department approval"
#                 )
#         if instance.IT_Head:
#             it = EmployeeAuth.objects.filter(emp_id=instance.IT_Head).last()
#             if it:
#                 Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Emp_Name,
#                     Assigned_Emp_No=it.emp_id,
#                     Assigned_Emp_Name=it.name,
#                     Table_Name='NO_DUES_FORM',
#                     Division=instance.Division,
#                     Month=instance.Date.strftime('%B'),
#                     Year=str(instance.Date.year),
#                     Message="NO DUES IT approval"
#                 )

#         if instance.Store_Head:
#             store = EmployeeAuth.objects.filter(emp_id=instance.Store_Head).last()
#             if store:
#                 Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Emp_Name,
#                     Assigned_Emp_No=store.emp_id,
#                     Assigned_Emp_Name=store.name,
#                     Table_Name='NO_DUES_FORM',
#                     Division=instance.Division,
#                     Month=instance.Date.strftime('%B'),
#                     Year=str(instance.Date.year),
#                     Message="NO DUES Stores approval"
#                 )

#         if instance.Finance_Head:
#             finance = EmployeeAuth.objects.filter(emp_id=instance.Finance_Head).last()
#             if finance:
#                 Notifications.objects.create(
#                     Emp_No=instance.Emp_No,
#                     Emp_Name=instance.Emp_Name,
#                     Assigned_Emp_No=finance.emp_id,
#                     Assigned_Emp_Name=finance.name,
#                     Table_Name='NO_DUES_FORM',
#                     Division=instance.Division,
#                     Month=instance.Date.strftime('%B'),
#                     Year=str(instance.Date.year),
#                     Message="NO DUES Finance/Accounts approval"
#                 )



class Other_Claims(models.Model):
    Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Company = models.CharField(max_length=100, null=True, blank=True)
    Company_Address = models.CharField(max_length=100, null=True, blank=True)
    Claim_Type = models.CharField(max_length=100, default="Journal Type")
    Division = models.CharField(max_length=100, default=default_office_Division)
    Voucher_No = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default=date.today)
    Debit_Description = models.CharField(max_length=100, null=True, blank=True)
    Debit_Amount = models.BigIntegerField(null=True, blank=True)
    Paid_By = models.CharField(max_length=100, null=True, blank=True)
    Cash_Cheque_No = models.CharField(max_length=100, null=True, blank=True)
    Rupees = models.CharField(max_length=100, null=True, blank=True)
    Total_Rupees = models.BigIntegerField(null=True, blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Timestamp = models.TimeField(auto_now_add=True, null=True)
    BH_Escalation_status=models.CharField(max_length=100,default="Pending")
    # Current=models.CharField(max_length=100,null=True,blank=True)
    image = models.ImageField(upload_to='images/',null=True)
    def save(self, *args, **kwargs):
        # Set the academic year based on the date
        if self.Date.month >= 4:
            self.Academic_Year = int(f'{self.Date.year % 100}{(self.Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Date.year - 1) % 100}{self.Date.year % 100}')

        # Determine the type code
        Type = "JC" if self.Claim_Type == "Journal Type" else ""

        # Determine the division code
        division_codes = {
            "Epiroc": "EI", "Acil": "AC", "Shell": "SH", "LNT": "LT",
            "Komatsu": "KM", "OM": "OM", "IT": "IT", "Almanord": "AL",
            "Tanishq": "TA", "Cummins": "CU"
        }
        Div = division_codes.get(self.Division, "")

        # Generate the voucher number if not already set
        if not self.pk:
            count = Other_Claims.objects.count() + 1
            formatted_count = f'{count:04}'
            self.Voucher_No = f'{Type}{Div}{formatted_count}'
        # Set the branch based on the employee number and master branch
        Office_Data = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if Office_Data:
            branch = Office_Data.Branch.upper()
            if branch == Master_Branch.Branch:
                self.Branch = Master_Branch.Branch
        super().save(*args, **kwargs)
        if self.BH_Escalation_status == "Pending":
            # Start a timer to update the status after 2 minutes (120 seconds)
            threading.Timer(3600, self.update_status).start()

    def update_status(self):
        # Update the status if it is still "Pending"
        if self.BH_Escalation_status == "Pending":
            self.BH_Escalation_status = "Delay"
            self.save(update_fields=['BH_Escalation_status'])

class Paysheet_Accountant(models.Model):
    Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,null=True,blank=True)

from django.db import models
from datetime import date


class Other_Claims(models.Model):
    Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Company = models.CharField(max_length=100, null=True, blank=True)
    Company_Address = models.CharField(max_length=100, null=True, blank=True)
    Claim_Type = models.CharField(max_length=100, default="Journal Type")
    Division = models.CharField(max_length=100, default=default_office_Division)
    Voucher_No = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(default=date.today)
    Debit_Description = models.CharField(max_length=100, null=True, blank=True)
    Debit_Amount = models.BigIntegerField(null=True, blank=True)
    Paid_By = models.CharField(max_length=100, null=True, blank=True)
    Cash_Cheque_No = models.CharField(max_length=100, null=True, blank=True)
    Rupees = models.CharField(max_length=100, null=True, blank=True)
    Total_Rupees = models.BigIntegerField(null=True, blank=True)
    Academic_Year = models.BigIntegerField(null=True, blank=True)
    Timestamp = models.CharField(max_length=100, null=True, blank=True)
    Hr_Timestamp = models.CharField(max_length=100, null=True, blank=True)
    BH_Escalation_status=models.CharField(max_length=100,default="Pending")
    HR_Escalation_status=models.CharField(max_length=100,default="Pending")
    HR_Escalation_status_BH=models.CharField(max_length=100,default="Pending")
    Finance_Escalation_status=models.CharField(max_length=100,default="Pending")
    Finance_Escalation_status_Hr=models.CharField(max_length=100,default="Pending")
    Bh_Status=models.CharField(max_length=100,default="Pending")
    Bh_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Hr_Status=models.CharField(max_length=100,default="Pending")
    Branch=models.CharField(max_length=100, null=True, blank=True)
    Finance_Status= models.CharField(max_length=100,default="Pending")
    Finance_Timestamp= models.CharField(max_length=100, null=True, blank=True)
    Finance_Timestamp_completed= models.CharField(max_length=100, null=True, blank=True)
    
    def save(self, *args, **kwargs):
        # Set the academic year based on the date
        if self.Date.month >= 4:
            self.Academic_Year = int(f'{self.Date.year % 100}{(self.Date.year + 1) % 100}')
        else:
            self.Academic_Year = int(f'{(self.Date.year - 1) % 100}{self.Date.year % 100}')




        # Determine the type code
        Type = "JC" if self.Claim_Type == "Journal Type" else ""
        branch_codes = {
            "Hyderabad South":"HYS","Hyderabad North":"HYN","Uppal":"UPL",
            "Pedda Amberpet":"PAB","Khammam":"KHM","Karimnagar":"KRM","Nizambad":"NZB",
            "Vijayawada":"VJA","Chimakurthy":"CMK","Kakinada":"KKD","Rajamahendravaram":"RJY",
            "Kadapa":"KDP","Anantapur":"ATP","Warangal":"WGL","Balanagar":"BLN","Visakhapatnam":"VSP",
            "Nellore":"NLR","Hyderabad":"HYD","Barkatpura":"BKP"
        }
        Brnh = branch_codes.get(self.Branch,"")




        # Determine the division code
        division_codes = {
            "Epiroc": "EI", "Acil": "AC", "Shell": "SH", "LNT": "LT",
            "Komatsu": "KM", "OM": "OM", "IT": "IT", "Almanord": "AL",
            "Tanishq": "TA", "Cummins": "CU"
        }
        Div = division_codes.get(self.Division, "")




        # Generate the voucher number if not already set
        if not self.pk:
            count = Other_Claims.objects.count() + 1
            formatted_count = f'{count:04}'
            self.Voucher_No = f'{Type}{Div}{Brnh}{self.Academic_Year}{formatted_count}'
        self.Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
        if self.pk:
            previous_instance = Other_Claims.objects.get(pk=self.pk)




            if previous_instance.Bh_Status != "approved" and self.Bh_Status == "approved":
                self.Hr_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.BH_Escalation_status = "Done"
                self.HR_Escalation_status_BH = "Done"




            if previous_instance.Hr_Status != "approved" and self.Hr_Status == "approved":
                self.Finance_Timestamp = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.HR_Escalation_status = "Done"
                self.Finance_Escalation_status_Hr = "Done"




            if previous_instance.Finance_Status != "Released" and self.Finance_Status == "Released":
                self.Finance_Timestamp_completed = datetime.now(pytz.timezone('Asia/Kolkata'))
                self.Finance_Escalation_status = "Done"
        Hr_Info=EmployeeAuth.objects.filter(designation = 'Hr Head').last()
        if Hr_Info:
            Hr_Name=Hr_Info.name
            Hr_No=Hr_Info.emp_id
        Hr_Info=EmployeeAuth.objects.filter(designation = 'Finance Head').last()
        if Hr_Info:
            Fn_Name=Hr_Info.name
            Fn_No=Hr_Info.emp_id
        Notifi_Info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if Notifi_Info:
            Emp_Name=Notifi_Info.Emp_Name  
       
        business_head = office_details_emp.objects.filter(
            Division=self.Division,
            Designation='Business Head'
        ).first()


        if self.BH_Escalation_status == 'Pending' and self.Bh_Status == "Pending":
            Notifications.objects.create(
                        Emp_No=self.Emp_No,
                        Emp_Name=Emp_Name,
                        Assigned_Emp_No=business_head.Emp_No,
                        Assigned_Emp_Name=business_head.Emp_Name,
                        Table_Name='Other Claims Employee'  
                    )


        elif self.Bh_Status == 'approved' and self.Hr_Status == 'Pending' and self.HR_Escalation_status== 'Pending' :
            Notifications.objects.create(
                    Emp_No=business_head.Emp_No,
                    Emp_Name=business_head.Emp_Name,
                    Assigned_Emp_No=Hr_No,
                    Assigned_Emp_Name=Hr_Name,
                    Table_Name='BH Other Claims'  
                    )
        elif self.Bh_Status == 'rejected':
            Notifications.objects.create(
                    Emp_No=business_head.Emp_No,
                    Emp_Name=business_head.Emp_Name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='Other Claims'  
                    )


        elif self.Hr_Status == 'approved' and self.Finance_Status == 'Pending' and self.Finance_Escalation_status== 'Pending' :
            Notifications.objects.create(
                    Emp_No=Hr_No,
                    Emp_Name=Hr_Name,
                    Assigned_Emp_No=Fn_No,
                    Assigned_Emp_Name=Fn_Name,
                    Table_Name='Hr Other Claims'  
                    )
        elif self.Hr_Status == 'rejected':
            Notifications.objects.create(
                    Emp_No=Hr_No,
                    Emp_Name=Hr_Name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=Emp_Name,
                    Table_Name='Other Claims'  
                    )


        elif self.Finance_Status == 'Released':
            Notifications.objects.create(
                    Emp_No=Fn_No,
                    Emp_Name=Fn_Name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=business_head.Emp_Name,
                    Table_Name='Other Claims'
                    )
        elif self.Finance_Status == 'rejected' :
            Notifications.objects.create(
                    Emp_No=Fn_No,
                    Emp_Name=Fn_Name,
                    Assigned_Emp_No=self.Emp_No,
                    Assigned_Emp_Name=business_head.Emp_Name,
                    Table_Name='Other Claims'  
                    )
        elif self.BH_Escalation_status == 'Status not updated' and self.HR_Escalation_status_BH == 'Status not updated':


            Notifications.objects.create(
                Emp_No=business_head.Emp_No,
                Emp_Name=business_head.Emp_Name,
                Assigned_Emp_No=Hr_No,
                Assigned_Emp_Name=Hr_Name,
                Table_Name='Other claims pending BH',
            )


            Notifications.objects.create(
                Emp_No=business_head.Emp_No,
                Emp_Name=business_head.Emp_Name,
                Assigned_Emp_No=business_head.Emp_No,
                Assigned_Emp_Name=business_head.Emp_Name,
                Table_Name='Other claims pending',
                Message=self.BH_Escalation_status
            )
        elif self.Bh_Status == 'approved' and self.HR_Escalation_status == 'Status not updated' and self.Finance_Escalation_status_Hr == 'Status not updated':
            Notifications.objects.create(
                    Emp_No=Hr_No,
                    Emp_Name=Hr_Name,
                    Assigned_Emp_No=Fn_No,
                    Assigned_Emp_Name=Fn_Name,
                    Table_Name='Other claims pending HR'  
                    )
            Notifications.objects.create(
                    Emp_No=Hr_No,
                    Emp_Name=Hr_Name,
                    Assigned_Emp_No=Hr_No,
                    Assigned_Emp_Name=Hr_Name,
                    Table_Name='Pending other claims',
                    Message=self.HR_Escalation_status  
                    )
        elif self.Hr_Status == 'approved' and self.Finance_Escalation_status == 'Status not updated':
            Notifications.objects.create(
                    Emp_No=Fn_No,
                    Emp_Name=Fn_Name,
                    Assigned_Emp_No=Fn_No,
                    Assigned_Emp_Name=Fn_Name,
                    Table_Name='Pending other claims at your end'  
                    )
            Notifications.objects.create(
                    Emp_No=Fn_No,
                    Emp_Name=Fn_Name,
                    Assigned_Emp_No=Hr_No,
                    Assigned_Emp_Name=Hr_Name,
                    Table_Name='Pending other claims at FN'  
                    )


        super().save(*args, **kwargs)

# from django.db import models
# from datetime import date

# class Other_Claims(models.Model):
#     Emp_No = models.CharField(max_length=100, null=True, blank=True)
#     Company = models.CharField(max_length=100, null=True, blank=True)
#     Company_Address = models.CharField(max_length=100, null=True, blank=True)
#     Claim_Type = models.CharField(max_length=100, default="Journal Type")
#     Division = models.CharField(max_length=100, default=default_office_Division)
#     Voucher_No = models.CharField(max_length=100, null=True, blank=True)
#     Date = models.DateField(default=date.today)
#     Debit_Description = models.CharField(max_length=100, null=True, blank=True)
#     Debit_Amount = models.BigIntegerField(null=True, blank=True)
#     Paid_By = models.CharField(max_length=100, null=True, blank=True)
#     Cash_Cheque_No = models.CharField(max_length=100, null=True, blank=True)
#     Rupees = models.CharField(max_length=100, null=True, blank=True)
#     Total_Rupees = models.BigIntegerField(null=True, blank=True)
#     Academic_Year = models.BigIntegerField(null=True, blank=True)
#     Timestamp = models.DateTimeField(auto_now_add=True, null=True)
#     Hr_Timestamp = models.DateTimeField(null=True, blank=True)
#     BH_Escalation_status=models.CharField(max_length=100,default="Pending")
#     HR_Escalation_status=models.CharField(max_length=100,default="Pending")
#     HR_Escalation_status_BH=models.CharField(max_length=100,default="Pending")
#     Finance_Escalation_status=models.CharField(max_length=100,default="Pending")
#     Finance_Escalation_status_Hr=models.CharField(max_length=100,default="Pending")
#     Bh_Status=models.CharField(max_length=100,default="Pending")
#     Bh_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Hr_Status=models.CharField(max_length=100,default="Pending")
#     Branch=models.CharField(max_length=100, null=True, blank=True)
#     Finance_Status= models.CharField(max_length=100,default="Pending")
#     Finance_Timestamp= models.DateTimeField(null=True, blank=True)
#     Finance_Timestamp_completed= models.DateTimeField(null=True, blank=True)
#     def save(self, *args, **kwargs):
#         # Set the academic year based on the date
#         if self.Date.month >= 4:
#             self.Academic_Year = int(f'{self.Date.year % 100}{(self.Date.year + 1) % 100}')
#         else:
#             self.Academic_Year = int(f'{(self.Date.year - 1) % 100}{self.Date.year % 100}')


#         # Determine the type code
#         Type = "JC" if self.Claim_Type == "Journal Type" else ""
#         branch_codes = {
#             "Hyderabad South":"HYS","Hyderabad North":"HYN","Uppal":"UPL",
#             "Pedda Amberpet":"PAB","Khammam":"KHM","Karimnagar":"KRM","Nizambad":"NZB",
#             "Vijayawada":"VJA","Chimakurthy":"CMK","Kakinada":"KKD","Rajamahendravaram":"RJY",
#             "Kadapa":"KDP","Anantapur":"ATP","Warangal":"WGL","Balanagar":"BLN","Visakhapatnam":"VSP",
#             "Nellore":"NLR","Hyderabad":"HYD","Barkatpura":"BKP"
#         }
#         Brnh = branch_codes.get(self.Branch,"")


#         # Determine the division code
#         division_codes = {
#             "Epiroc": "EI", "Acil": "AC", "Shell": "SH", "LNT": "LT",
#             "Komatsu": "KM", "OM": "OM", "IT": "IT", "Almanord": "AL",
#             "Tanishq": "TA", "Cummins": "CU"
#         }
#         Div = division_codes.get(self.Division, "")


#         # Generate the voucher number if not already set
#         if not self.pk:
#             count = Other_Claims.objects.count() + 1
#             formatted_count = f'{count:04}'
#             self.Voucher_No = f'{Type}{Div}{Brnh}{self.Academic_Year}{formatted_count}'

#         if self.pk:
#             previous_instance = Other_Claims.objects.get(pk=self.pk)


#             if previous_instance.Bh_Status != "approved" and self.Bh_Status == "approved":
#                 self.Hr_Timestamp = timezone.now()
#                 self.BH_Escalation_status = "Done"
#                 self.HR_Escalation_status_BH = "Done"


#             if previous_instance.Hr_Status != "approved" and self.Hr_Status == "approved":
#                 self.Finance_Timestamp = timezone.now()
#                 self.HR_Escalation_status = "Done"
#                 self.Finance_Escalation_status_Hr = "Done"


#             if previous_instance.Finance_Status != "Released" and self.Finance_Status == "Released":
#                 self.Finance_Timestamp_completed = timezone.now()
#                 self.Finance_Escalation_status = "Done"
#         Hr_Info=EmployeeAuth.objects.filter(designation = 'Hr Head').last()
#         if Hr_Info:
#             Hr_Name=Hr_Info.name 
#             Hr_No=Hr_Info.emp_id
#         Hr_Info=EmployeeAuth.objects.filter(designation = 'Finance Head').last()
#         if Hr_Info:
#             Fn_Name=Hr_Info.name 
#             Fn_No=Hr_Info.emp_id
#         Notifi_Info = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         if Notifi_Info:
#             Emp_Name=Notifi_Info.Emp_Name   
       
#         business_head = office_details_emp.objects.filter(
#             Division=self.Division,
#             Designation='Business Head'
#         ).first() 

#         if self.BH_Escalation_status == 'Pending' and self.Bh_Status == "Pending":
#             Notifications.objects.create(
#                         Emp_No=self.Emp_No, 
#                         Emp_Name=Emp_Name,
#                         Assigned_Emp_No=business_head.Emp_No,
#                         Assigned_Emp_Name=business_head.Emp_Name,
#                         Table_Name='Other Claims Employee'  
#                     )
            
#         elif self.Bh_Status == 'approved' and self.Hr_Status == 'Pending' and self.HR_Escalation_status== 'Pending' :
#         # elif self.Bh_Status == 'approved' and self.Hr_Status == 'Pending' :
#             Notifications.objects.create(
#                     Emp_No=business_head.Emp_No, 
#                     Emp_Name=business_head.Emp_Name,
#                     Assigned_Emp_No=Hr_No,
#                     Assigned_Emp_Name=Hr_Name,
#                     Table_Name='BH Other Claims'  
#                     )
#         elif self.Bh_Status == 'rejected':
#             Notifications.objects.create(
#                     Emp_No=business_head.Emp_No, 
#                     Emp_Name=business_head.Emp_Name,
#                     Assigned_Emp_No=self.Emp_No,
#                     Assigned_Emp_Name=Emp_Name,
#                     Table_Name='Other Claims'  
#                     )

#         # elif self.Hr_Status == 'approved' and self.Finance_Status == 'Pending':
#         elif self.Hr_Status == 'approved' and self.Finance_Status == 'Pending' and self.Finance_Escalation_status== 'Pending' :
#             Notifications.objects.create(
#                     Emp_No=Hr_No, 
#                     Emp_Name=Hr_Name,
#                     Assigned_Emp_No=Fn_No,
#                     Assigned_Emp_Name=Fn_Name,
#                     Table_Name='Hr Other Claims'  
#                     )
#         elif self.Hr_Status == 'rejected':
#             Notifications.objects.create(
#                     Emp_No=Hr_No, 
#                     Emp_Name=Hr_Name,
#                     Assigned_Emp_No=self.Emp_No,
#                     Assigned_Emp_Name=Emp_Name,
#                     Table_Name='Other Claims'  
#                     )

#         elif self.Finance_Status == 'Released':
#             Notifications.objects.create(
#                     Emp_No=Fn_No, 
#                     Emp_Name=Fn_Name,
#                     Assigned_Emp_No=self.Emp_No,
#                     Assigned_Emp_Name=business_head.Emp_Name,
#                     Table_Name='Other Claims'  
#                     )
#         elif self.Finance_Status == 'rejected' :
#             Notifications.objects.create(
#                     Emp_No=Fn_No, 
#                     Emp_Name=Fn_Name,
#                     Assigned_Emp_No=self.Emp_No,
#                     Assigned_Emp_Name=business_head.Emp_Name,
#                     Table_Name='Other Claims'  
#                     )
#         elif self.BH_Escalation_status == 'Status not updated' and self.HR_Escalation_status_BH == 'Status not updated':

#             Notifications.objects.create(
#                 Emp_No=business_head.Emp_No, 
#                 Emp_Name=business_head.Emp_Name,
#                 Assigned_Emp_No=Hr_No,
#                 Assigned_Emp_Name=Hr_Name,
#                 Table_Name='Other Claims pending BH', 
#             )

#             Notifications.objects.create(
#                 Emp_No=business_head.Emp_No, 
#                 Emp_Name=business_head.Emp_Name,
#                 Assigned_Emp_No=business_head.Emp_No,
#                 Assigned_Emp_Name=business_head.Emp_Name,
#                 Table_Name='Other Claims pending',
#                 Message=self.BH_Escalation_status 
#             )
#         elif self.Bh_Status == 'approved' and self.HR_Escalation_status == 'Status not updated' and self.Finance_Escalation_status_Hr == 'Status not updated':
#             Notifications.objects.create(
#                     Emp_No=Hr_No, 
#                     Emp_Name=Hr_Name,
#                     Assigned_Emp_No=Fn_No,
#                     Assigned_Emp_Name=Fn_Name,
#                     Table_Name='Other Claims pending HR'  
#                     )
#             Notifications.objects.create(
#                     Emp_No=Hr_No, 
#                     Emp_Name=Hr_Name,
#                     Assigned_Emp_No=Hr_No,
#                     Assigned_Emp_Name=Hr_Name,
#                     Table_Name='pending Other Claims',
#                     Message=self.BH_Escalation_status  
#                     )
#         elif self.Hr_Status == 'approved' and self.Finance_Escalation_status == 'Status not updated':
#             Notifications.objects.create(
#                     Emp_No=Fn_No, 
#                     Emp_Name=Fn_Name,
#                     Assigned_Emp_No=Fn_No,
#                     Assigned_Emp_Name=Fn_Name,
#                     Table_Name='pending Other Claims At You'  
#                     )

#         super().save(*args, **kwargs)

# class Other_Claims(models.Model):
#     Emp_No = models.CharField(max_length=100, null=True, blank=True)
#     Company = models.CharField(max_length=100, null=True, blank=True)
#     Company_Address = models.CharField(max_length=100, null=True, blank=True)
#     Claim_Type = models.CharField(max_length=100, default="Journal Type")
#     Division = models.CharField(max_length=100, default=default_office_Division)
#     Voucher_No = models.CharField(max_length=100, null=True, blank=True)
#     Date = models.DateField(default=date.today)
#     Debit_Description = models.CharField(max_length=100, null=True, blank=True)
#     Debit_Amount = models.BigIntegerField(null=True, blank=True)
#     Paid_By = models.CharField(max_length=100, null=True, blank=True)
#     Cash_Cheque_No = models.CharField(max_length=100, null=True, blank=True)
#     Rupees = models.CharField(max_length=100, null=True, blank=True)
#     Total_Rupees = models.BigIntegerField(null=True, blank=True)
#     Academic_Year = models.BigIntegerField(null=True, blank=True)
#     Timestamp = models.TimeField(auto_now_add=True, null=True)
#     BH_Escalation_status=models.CharField(max_length=100,default="Pending")
#     Bh_Status=models.CharField(max_length=100,default="Pending")
#     Bh_Remarks=models.CharField(max_length=100,null=True,blank=True)
#     Hr_Status=models.CharField(max_length=100,default="Pending")
#     Branch=models.CharField(max_length=100, null=True, blank=True)
#     Finance_Status= models.CharField(max_length=100,default="Pending")
#     # Current=models.CharField(max_length=100,null=True,blank=True)
#     # image = models.ImageField(upload_to='images/',null=True)
#     def save(self, *args, **kwargs):
#         # Set the academic year based on the date
#         if self.Date.month >= 4:
#             self.Academic_Year = int(f'{self.Date.year % 100}{(self.Date.year + 1) % 100}')
#         else:
#             self.Academic_Year = int(f'{(self.Date.year - 1) % 100}{self.Date.year % 100}')

#         # Determine the type code
#         Type = "JC" if self.Claim_Type == "Journal Type" else ""
#         branch_codes = {
#             "Hyderabad South":"HYS","Hyderabad North":"HYN","Uppal":"UPL",
#             "Pedda Amberpet":"PAB","Khammam":"KHM","Karimnagar":"KRM","Nizambad":"NZB",
#             "Vijayawada":"VJA","Chimakurthy":"CMK","Kakinada":"KKD","Rajamahendravaram":"RJY",
#             "Kadapa":"KDP","Anantapur":"ATP","Warangal":"WGL","Balanagar":"BLN","Visakhapatnam":"VSP",
#             "Nellore":"NLR","Hyderabad":"HYD","Barkatpura":"BKP"
#         }
#         Brnh = branch_codes.get(self.Branch,"")

#         # Determine the division code
#         division_codes = {
#             "Epiroc": "EI", "Acil": "AC", "Shell": "SH", "LNT": "LT",
#             "Komatsu": "KM", "OM": "OM", "IT": "IT", "Almanord": "AL",
#             "Tanishq": "TA", "Cummins": "CU"
#         }
#         Div = division_codes.get(self.Division, "")

#         # Generate the voucher number if not already set
#         if not self.pk:
#             count = Other_Claims.objects.count() + 1
#             formatted_count = f'{count:04}'
#             self.Voucher_No = f'{Type}{Div}{Brnh}{self.Academic_Year}{formatted_count}'
#         # Set the branch based on the employee number and master branch
#         # Office_Data = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         # if Office_Data:
#         #     branch = Office_Data.Branch.upper()
#         #     if branch == Master_Branch.Branch:
#         #         self.Branch = Master_Branch.Branch
#         super().save(*args, **kwargs)

class Other_Claims_Image(models.Model):
    Other_Claim_image = models.ImageField(upload_to='images/')
    Voucher_No = models.CharField(max_length=100)

class Master_Branch_Hrm(models.Model):
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Voucher_Type = models.CharField(max_length=100,null=True,blank=True)
    Permitted_Branches = models.JSONField(default=list)
    Non_Permitted_Branches = models.JSONField(default=list)
@receiver(post_save, sender=Master_Branch)
def add_branch_to_non_permitted(sender, instance, created, **kwargs):
    if created:
        branch_name = instance.Branch_Name
        if not branch_name:
            return
        master_branch_hrms = Master_Branch_Hrm.objects.all()
        for master_branch_hrm in master_branch_hrms:
            existing = master_branch_hrm.Non_Permitted_Branches or ""
            branch_list = [b.strip() for b in existing.split(',') if b.strip()]
            if branch_name not in branch_list:
                branch_list.append(branch_name)
            master_branch_hrm.Non_Permitted_Branches = ','.join(branch_list)
            master_branch_hrm.save()
    
# @receiver(post_save, sender=Master_Branch)
# def add_branch_to_non_permitted(sender, instance, created, **kwargs):
#     if created:  
#         branch_name = instance.Branch_Name
#         if not branch_name: 
#             return
#         master_branch_hrms = Master_Branch_Hrm.objects.all()
#         for master_branch_hrm in master_branch_hrms:
#             non_permitted_branches = master_branch_hrm.Non_Permitted_Branches or []
#             if branch_name not in non_permitted_branches:
#                 non_permitted_branches.append(branch_name)
#             master_branch_hrm.Non_Permitted_Branches = non_permitted_branches
#             master_branch_hrm.save()

class User_Profile(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Profile_Pic=models.ImageField(upload_to='user_img/')
    
class DivisionGroup(models.Model):
    group_name = models.CharField(max_length=50)
    division_name = models.CharField(max_length=50)
    base_number = models.IntegerField()


    class Meta:
        unique_together = ('group_name', 'division_name')


    def __str__(self):
        return f"{self.group_name} - {self.division_name}"



# class NO_DUES_FORM(models.Model):
#     Date=models.DateField(default = date.today)
#     Emp_No=models.CharField(max_length=100)
#     Emp_Name=models.CharField(max_length=100,null=True,blank=True)
#     DOJ=models.DateField(null=True,blank=True)
#     Division=models.CharField(max_length=100,null=True,blank=True)
#     All_Status=models.BooleanField(default=False)
#     Designation=models.CharField(max_length=100,null=True,blank=True)
#     Department=models.CharField(max_length=100,null=True,blank=True)
#     Branch=models.CharField(max_length=100,null=True,blank=True)
#     Rolls=models.CharField(max_length=100,null=True,blank=True)
#     Date_of_Resignation=models.DateField(null=True,blank=True)
#     Date_of_Relieving=models.DateField(null=True,blank=True)
#     Company=models.CharField(max_length=100,null=True,blank=True)
#     Parent_Department_Status=models.BooleanField(null= True,blank=True)
#     Parent_Department_Signature=models.CharField(max_length=50,null= True,blank=True)
#     Job_handed=models.CharField(max_length=50,null= True,blank=True)
#     Job_handed_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Documents_Status=models.CharField(max_length=50,null= True,blank=True)
#     Documents_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Data_Transfer_Status=models.CharField(max_length=50,null= True,blank=True)
#     Data_Transfer_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Mail_Forwarded=models.CharField(max_length=50,null= True,blank=True)
#     Mail_Forwarded_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Deactivation_Mail_Status=models.CharField(max_length=50,null= True,blank=True)
#     Deactivation_Mail_Status_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Information_Technology_Status=models.BooleanField(null= True,blank=True)
#     Information_Technology_Signature=models.CharField(max_length=50,null= True,blank=True)
#     Laptop_Related_accessories_Status=models.CharField(max_length=50,null= True,blank=True)
#     Laptop_Related_accessories_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Data_card_Status=models.CharField(max_length=50,null= True,blank=True)
#     Data_card_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Data_Status=models.CharField(max_length=50,null= True,blank=True)
#     Data_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Mail_Forwarded_To=models.CharField(max_length=50,null= True,blank=True)
#     Hr_Admin_Status=models.BooleanField(null= True,blank=True)
#     Hr_Admin_Signature=models.CharField(max_length=50,null= True,blank=True)
#     SIMCard_MobileInst_Status=models.CharField(max_length=50,null= True,blank=True)
#     SIMCard_MobileInst_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     ID_card_Status=models.CharField(max_length=50,null= True,blank=True)
#     ID_card_Remarks=models.CharField(max_length=200,null=True,blank=True)
#     Business_Card_Status=models.CharField(max_length=50,null= True,blank=True)
#     Business_Card_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Stationery_Items_Status=models.CharField(max_length=50,null= True,blank=True)
#     Stationery_Items_Remarks=models.CharField(max_length=200,null= True,blank=True)
#     Any_Other_Remarks=models.CharField(max_length=100,null= True,blank=True)
#     Stores_Remarks=models.CharField(max_length=200,null=True,blank=True)
#     Stores_Signature=models.CharField(max_length=100,null=True,blank=True)
#     Accounts_Remarks=models.CharField(max_length=200,null=True,blank=True)
#     Accounts_Signature=models.CharField(max_length=100,null=True,blank=True)
#     Security_Remarks=models.CharField(max_length=200,null=True,blank=True)
#     Security_Signature=models.CharField(max_length=100,null=True,blank=True)
#     Address=models.TextField(max_length=200,null=True,blank=True)
#     Stores_Status=models.BooleanField(null=True,blank=True)
#     Accounts_Status=models.BooleanField(null=True,blank=True)
#     Security_Status=models.BooleanField(null=True,blank=True)
#     BH_Head=models.CharField(max_length=100,null=True,blank=True)
#     IT_Head=models.CharField(max_length=100,null=True,blank=True)
#     HR_Head=models.CharField(max_length=100,null=True,blank=True)
#     Store_Head=models.CharField(max_length=100,null=True,blank=True)
#     Finance_Head=models.CharField(max_length=100,null=True,blank=True)
#     def save(self, *args, **kwargs):
#         office_info = office_details_emp.objects.filter(Emp_No = self.Emp_No).first()
#         if office_info:
#             self.Rolls=office_info.Rolls
#             self.DOJ=office_info.DOJ
#             self.Department=office_info.Department
#             self.Branch=office_info.Branch
#         self.All_Status = all([
#             self.Parent_Department_Status,
#             self.Information_Technology_Status,
#             self.Hr_Admin_Status,
#             self.Accounts_Status,
#             self.Stores_Status
#         ])
#         super().save(*args, **kwargs)
        
class Esacalation_Info(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Report_From=models.CharField(max_length=100,null=True,blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Response=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        off_info=EmployeeAuth.objects.filter(emp_id= self.Report_From).last()
        if self.Response is None:
            Notifications.objects.create(
                Emp_No=self.Report_From,
                Emp_Name=off_info.name,
                Assigned_Emp_No=self.Emp_No,
                Assigned_Emp_Name=self.Emp_Name,
                Remarks=self.Remarks,
                Table_Name='Escalation'


            )
        elif self.Response is not None:
            Notifications.objects.create(
                Assigned_Emp_No=self.Report_From,
                Assigned_Emp_Name=off_info.name,
                Emp_No=self.Emp_No,
                Emp_Name=self.Emp_Name,
                Remarks=self.Response,
                Table_Name='Escalation Response'


            )
    # def save(self, *args, **kwargs):
    #     off_info=office_details_emp.objects.filter(Emp_Name= self.Report_From).exclude(Reporting_manager='SU').first()
    #     if self.Response is None:
    #         Notifications.objects.create(
    #             Emp_No=off_info.Emp_No,
    #             Emp_Name=self.Report_From,
    #             Assigned_Emp_No=self.Emp_No,
    #             Assigned_Emp_Name=self.Emp_Name,
    #             Remarks=self.Remarks,
    #             Table_Name='Escalation'


    #         )
    #     elif self.Response is not None:
    #         Notifications.objects.create(
    #             Assigned_Emp_No=off_info.Emp_No,
    #             Assigned_Emp_Name=self.Report_From,
    #             Emp_No=self.Emp_No,
    #             Emp_Name=self.Emp_Name,
    #             Remarks=self.Response,
    #             Table_Name='Escalation Response'


    #         )
           
        super().save(*args, **kwargs)
        
class Insurance(models.Model):
    Member_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)  
    DOB=models.DateField(null=True,blank=True)
    Relation=models.CharField(max_length=100,null=True,blank=True)
    Gender=models.CharField(max_length=100,null=True,blank=True)
    Policy_No=models.CharField(max_length=100,null=True,blank=True)
    Policy_Period=models.CharField(max_length=100,null=True,blank=True)
    Scheme_SI=models.BigIntegerField(null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Emp_Contribution=models.IntegerField(null=True,blank=True)


class Default_Permissions(models.Model):
    Screen_Code = models.IntegerField(null=True, blank=True)
    update = models.BooleanField(default=False)
    View = models.BooleanField(default=False)
    Delete = models.BooleanField(default=False)
    Submit = models.BooleanField(default=False) 

class Priority_Employees(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True) 
    Emp_Status=models.CharField(max_length=100,null=True,blank=True)
    

class Assistant(models.Model):
    Sender = models.CharField(max_length=100,null=True,blank=True)
    Receiver = models.CharField(max_length=100,null=True,blank=True)
    Convo=models.JSONField(default=list)
    def save(self, *args, **kwargs):
            if self.Convo:
                last_message = self.Convo[-1]
                if 'timestamp' not in last_message:
                    last_message['timestamp'] = timezone.now().isoformat()


                message_sender = last_message.get('Sender')
                message_senders = last_message.get('Receiver')


                off_info_sender = EmployeeAuth.objects.filter(emp_id=message_sender).last()
                off_info_receiver = EmployeeAuth.objects.filter(emp_id=message_senders).last()


                Notifications.objects.create(
                Emp_No=message_sender,
                Emp_Name=off_info_sender.name,
                Assigned_Emp_No=message_senders,
                Assigned_Emp_Name=off_info_receiver.name,
                Table_Name='Chatapp'
            )


            super().save(*args, **kwargs)

    
    


class  Self_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Communication_with_peers = models.CharField(max_length=100,null=True,blank=True)  
    Communication_with_managers = models.CharField(max_length=100,null=True,blank=True)
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_challenges_and_solutions = models.TextField(null=True,blank=True)
    Improvement_suggestions = models.TextField(null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    def save (self,*args,**kargs):
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year
        off_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info:
            self.Department = off_info.Department
        super ().save(*args,**kargs)




class Peer_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    Communication = models.FloatField(default=0)  
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_challenges_faced = models.TextField(null=True,blank=True)  
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    def save (self, *args,**kargs):
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year


        off_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info:
            self.Department = off_info.Department
        super ().save(*args,**kargs)




class Superior_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    Communication = models.FloatField(default=0)  
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_challenges_faced = models.TextField(null=True,blank=True)  
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)


    def save (self, *args,**kargs):
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year


        off_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info:
            self.Department = off_info.Department
        super ().save(*args,**kargs)




class Subordinate_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    Communication = models.FloatField(default=0)  
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_challenges_faced = models.TextField(null=True,blank=True)  
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    def save (self, *args,**kargs):
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year


        off_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info:
            self.Department = off_info.Department
        super ().save(*args,**kargs)









from datetime import datetime, timedelta, time


class OT_Cal(models.Model):
    Emp_No = models.CharField(max_length=100, null=True, blank=True)
    Login_Time = models.DateTimeField(null=True, blank=True)
    Login_Out = models.DateTimeField(null=True, blank=True)
    Time_Difference = models.CharField(max_length=100, null=True, blank=True)
    Month = models.CharField(max_length=100, null=True, blank=True)
    Year = models.CharField(max_length=100, null=True, blank=True)
    Total_time_Difference = models.CharField(max_length=100, null=True, blank=True)
    OT_Amount = models.CharField(max_length=100, null=True, blank=True)
    Shift_Name = models.CharField(max_length=100, null=True, blank=True)
    Loss_Time = models.CharField(max_length=100, null=True, blank=True)
    Total_Loss_Time = models.CharField(max_length=100, null=True, blank=True)
    Loss_Amount = models.CharField(max_length=100, null=True, blank=True)
    Late_Time= models.CharField(max_length=100, null=True, blank=True)
    Date=models.DateField(null=True, blank=True)
    
    
    def save(self, *args, **kwargs):
        if self.Login_Time:
            self.Date = self.Login_Time.date()
        if self.Emp_No is not None and self.Date is not None:
            if not self.Shift_Name:
                info = Employee_Shifts.objects.filter(
                    Emp_No=self.Emp_No,
                    Start_Date__lte=self.Date,
                    End_Date__gte=self.Date
                ).first()

                if info:
                    self.Shift_Name = info.Shift_Name
                else:
                    # If not found, get the current ongoing shift (End_Date is null)
                    info_data = Employee_Shifts.objects.filter(
                        Emp_No=self.Emp_No,
                        End_Date__isnull=True
                    ).first()
                    
                    if info_data:
                        self.Shift_Name = info_data.Shift_Name
                    else:
                        self.Shift_Name = None        

        if self.Login_Time and self.Login_Out:
            login_time = self.Login_Time.time()

            shift_info = Master_Shifts.objects.get(Shift_Name=self.Shift_Name)
            
            # Convert shift times from string to datetime.time
            shift_start = datetime.strptime(str(shift_info.Start_Time), "%H:%M:%S").time()
            shift_end = datetime.strptime(str(shift_info.End_Time), "%H:%M:%S").time()

            # Calculate late time
            if login_time > shift_end:
                self.Late_Time = (datetime.combine(datetime.today(), login_time) - 
                                datetime.combine(datetime.today(), shift_end)).seconds
            elif login_time > shift_start:
                self.Late_Time = (datetime.combine(datetime.today(), login_time) - 
                                datetime.combine(datetime.today(), shift_start)).seconds
            else:
                self.Late_Time = None

            if self.Late_Time is not None:
                self.Late_Time = timedelta(seconds=self.Late_Time)

            # Calculate total worked time
            time_diff = self.Login_Out - self.Login_Time
            eight_hours = timedelta(hours=8)


        if time_diff < eight_hours:
            # Less than 8 hours worked, so record loss
            self.Loss_Time = str(eight_hours - time_diff)
            self.Time_Difference = "00:00:00"  # No overtime
        else:
            # Calculate overtime by subtracting 8 hours
            remaining_time = time_diff - eight_hours
            self.Time_Difference = str(remaining_time)
            self.Loss_Time = "00:00:00"  # No loss as more than 8 hours worked


        # Set the month and year based on Login_Time
        self.Month = self.Login_Time.strftime("%B")
        self.Year = str(self.Login_Time.year)


        # Convert today's time difference into hours if overtime exists
        if time_diff >= eight_hours:
            overtime_hours_today = remaining_time.total_seconds() / 3600  # Convert timedelta to hours
        else:
            overtime_hours_today = 0


        # Fetch previous entries for the employee in the same month and year
        previous_entries = OT_Cal.objects.filter(Emp_No=self.Emp_No, Month=self.Month, Year=self.Year)


        # Sum all Time_Difference values for the employee in the same month and year
        total_time_difference_hours = sum(
            (timedelta(hours=float(entry.Time_Difference.split(':')[0]),  # Hours
                       minutes=float(entry.Time_Difference.split(':')[1])  # Minutes
            ).total_seconds() / 3600 for entry in previous_entries), 0
        )


        # Add today's overtime to the total
        total_time_difference_hours += overtime_hours_today


        # Convert total hours to a timedelta and store as a string in 'HH:MM:SS' format
        total_time_difference = timedelta(hours=total_time_difference_hours)
        self.Total_time_Difference = str(total_time_difference)


        # Fetch pay details for overtime calculation
        pay_detail = Pay_Details_Actual.objects.filter(Emp_No=self.Emp_No).latest('id')
        monthly_salary = pay_detail.Total_Gross_Actual
        month_days = 30
        daily_salary = monthly_salary / month_days
        hourly_salary = daily_salary / 8  # Assuming 8 hours of work per day
        # print({'hourly_salary',hourly_salary})
        minute_salary = hourly_salary / 60  # Salary per minute
        # print({'minute_salary',minute_salary})


        if self.Total_time_Difference:
            # Split the total time difference into hours and minutes
            time_diff_parts = self.Total_time_Difference.split(':')
            ot_hours = float(time_diff_parts[0])  # Hours as a float
            ot_minutes = float(time_diff_parts[1])  # Minutes as a float
           
            # Calculate OT amount based on hours and minutes
            ot_amount = (ot_hours * hourly_salary) + (ot_minutes * minute_salary)
            self.OT_Amount = int(ot_amount)  # Store OT amount as an integer


        # Calculate the total loss time in a similar way as the total time difference
        if self.Loss_Time:
            loss_hours_today = timedelta(
                hours=float(self.Loss_Time.split(':')[0]),
                minutes=float(self.Loss_Time.split(':')[1])
            ).total_seconds() / 3600  # Convert to hours


            total_loss_time_hours = sum(
                (timedelta(hours=float(entry.Loss_Time.split(':')[0]),
                           minutes=float(entry.Loss_Time.split(':')[1])
                ).total_seconds() / 3600 for entry in previous_entries), 0
            )


            total_loss_time_hours += loss_hours_today


            # Convert total loss hours to a timedelta and store as a string in 'HH:MM:SS' format
            total_loss_time = timedelta(hours=total_loss_time_hours)
            self.Total_Loss_Time = str(total_loss_time)
        if self.Total_Loss_Time:
            # Split the total time difference into hours and minutes
            time_diff_part = self.Total_Loss_Time.split(':')
            loss_hours = float(time_diff_part[0])  
            loss_minutes = float(time_diff_part[1])
            loss_amount = (loss_hours * hourly_salary) + (loss_minutes * minute_salary)
            self.Loss_Amount = int(loss_amount)


        super().save(*args, **kwargs)


    # def save(self, *args, **kwargs):
    #     if self.Login_Time:
    #         self.Date = self.Login_Time.date()
    #     if self.Login_Time and self.Login_Out:
    #         login_time_str = self.Login_Time.time()
    #         # logout_time_str = self.Login_Out.time()


    #         login_time = self.Login_Time.time()


    #         cutoff_morning = time(7, 0, 0)  
    #         cutoff_late_general = time(10, 0, 0)
    #         cutoff_evening = time(19, 0, 0)  


    #         if login_time > cutoff_evening:
    #             self.Late_Time = (datetime.combine(datetime.today(), login_time) - datetime.combine(datetime.today(), cutoff_evening)).seconds
    #         elif login_time > cutoff_late_general and login_time < cutoff_evening and login_time < cutoff_morning :
    #             self.Late_Time = (datetime.combine(datetime.today(), login_time) - datetime.combine(datetime.today(), cutoff_late_general)).seconds
    #         elif login_time > cutoff_morning and login_time < cutoff_late_general  :
    #             self.Late_Time = (datetime.combine(datetime.today(), login_time) - datetime.combine(datetime.today(), cutoff_morning)).seconds
    #         else:
    #             self.Late_Time = None
               
    #         if self.Late_Time is not None:
    #             self.Late_Time = timedelta(seconds=self.Late_Time)


    #         # Check if Login_Time is 18:00:00 or later
    #         night_shift_time = time(18, 0, 0)  
    #         mrng_shift_time = time(6, 0, 0)  # 18:00:00
    #         general_shift_time = time(9, 0, 0)  # 18:00:00
           
    #         if login_time_str >= night_shift_time:
    #             self.Shift_Name = "Night Shift"
    #         elif login_time_str >= general_shift_time:
    #             self.Shift_Name = "General Shift"
    #         elif login_time_str >= mrng_shift_time:
    #             self.Shift_Name = "Morning Shift"


    #     if self.Login_Time and self.Login_Out:
    #         # Calculate the current day's time difference
    #         time_diff = self.Login_Out - self.Login_Time
    #     eight_hours = timedelta(hours=8)


    #     if time_diff < eight_hours:
    #         # Less than 8 hours worked, so record loss
    #         self.Loss_Time = str(eight_hours - time_diff)
    #         self.Time_Difference = "00:00:00"  # No overtime
    #     else:
    #         # Calculate overtime by subtracting 8 hours
    #         remaining_time = time_diff - eight_hours
    #         self.Time_Difference = str(remaining_time)
    #         self.Loss_Time = "00:00:00"  # No loss as more than 8 hours worked


    #     # Set the month and year based on Login_Time
    #     self.Month = self.Login_Time.strftime("%B")
    #     self.Year = str(self.Login_Time.year)


    #     # Convert today's time difference into hours if overtime exists
    #     if time_diff >= eight_hours:
    #         overtime_hours_today = remaining_time.total_seconds() / 3600  # Convert timedelta to hours
    #     else:
    #         overtime_hours_today = 0


    #     # Fetch previous entries for the employee in the same month and year
    #     previous_entries = OT_Cal.objects.filter(Emp_No=self.Emp_No, Month=self.Month, Year=self.Year)


    #     # Sum all Time_Difference values for the employee in the same month and year
    #     total_time_difference_hours = sum(
    #         (timedelta(hours=float(entry.Time_Difference.split(':')[0]),  # Hours
    #                    minutes=float(entry.Time_Difference.split(':')[1])  # Minutes
    #         ).total_seconds() / 3600 for entry in previous_entries), 0
    #     )


    #     # Add today's overtime to the total
    #     total_time_difference_hours += overtime_hours_today


    #     # Convert total hours to a timedelta and store as a string in 'HH:MM:SS' format
    #     total_time_difference = timedelta(hours=total_time_difference_hours)
    #     self.Total_time_Difference = str(total_time_difference)


    #     # Fetch pay details for overtime calculation
    #     pay_detail = Pay_Details_Actual.objects.filter(Emp_No=self.Emp_No).latest('id')
    #     monthly_salary = pay_detail.Total_Gross_Actual
    #     month_days = 30
    #     daily_salary = monthly_salary / month_days
    #     hourly_salary = daily_salary / 8  # Assuming 8 hours of work per day
    #     # print({'hourly_salary',hourly_salary})
    #     minute_salary = hourly_salary / 60  # Salary per minute
    #     # print({'minute_salary',minute_salary})


    #     if self.Total_time_Difference:
    #         # Split the total time difference into hours and minutes
    #         time_diff_parts = self.Total_time_Difference.split(':')
    #         ot_hours = float(time_diff_parts[0])  # Hours as a float
    #         ot_minutes = float(time_diff_parts[1])  # Minutes as a float
           
    #         # Calculate OT amount based on hours and minutes
    #         ot_amount = (ot_hours * hourly_salary) + (ot_minutes * minute_salary)
    #         self.OT_Amount = int(ot_amount)  # Store OT amount as an integer


    #     # Calculate the total loss time in a similar way as the total time difference
    #     if self.Loss_Time:
    #         loss_hours_today = timedelta(
    #             hours=float(self.Loss_Time.split(':')[0]),
    #             minutes=float(self.Loss_Time.split(':')[1])
    #         ).total_seconds() / 3600  # Convert to hours


    #         total_loss_time_hours = sum(
    #             (timedelta(hours=float(entry.Loss_Time.split(':')[0]),
    #                        minutes=float(entry.Loss_Time.split(':')[1])
    #             ).total_seconds() / 3600 for entry in previous_entries), 0
    #         )


    #         total_loss_time_hours += loss_hours_today


    #         # Convert total loss hours to a timedelta and store as a string in 'HH:MM:SS' format
    #         total_loss_time = timedelta(hours=total_loss_time_hours)
    #         self.Total_Loss_Time = str(total_loss_time)
    #     if self.Total_Loss_Time:
    #         # Split the total time difference into hours and minutes
    #         time_diff_part = self.Total_Loss_Time.split(':')
    #         loss_hours = float(time_diff_part[0])  # Hours as a float
    #         loss_minutes = float(time_diff_part[1])
    #         loss_amount = (loss_hours * hourly_salary) + (loss_minutes * minute_salary)
    #         self.Loss_Amount = int(loss_amount)


    #     super().save(*args, **kwargs)


# class Skill_Evaluation_Superior(models.Model):
#     Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
#     Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Understanding_Job_Description_Score = models.FloatField(default=0)
#     Experience_Score = models.FloatField(default=0)
#     Presence_Required_Skills_Score = models.FloatField(default=0)
#     Work_Knowledge_Total = models.FloatField(default=0)
#     Problem_On_Site_Score = models.FloatField(default=0)
#     Timely_Sloving_Score = models.FloatField(default=0)
#     Problem_Solving_Score = models.FloatField(default=0)
#     Problem_Solving_Total = models.FloatField(default=0)
#     Communication_Customers_Score = models.FloatField(default=0)
#     Heeding_to_peers_Score = models.FloatField(default=0)
#     Heeding_to_Subordinates = models.FloatField(default=0)
#     Expressing_Of_Ideas_Score = models.FloatField(default=0)
#     Ideas_management_Score = models.FloatField(default=0)
#     Communication_Total = models.FloatField(default=0)
#     Lower_Budget_Score = models.FloatField(default=0)
#     Controls_Budeget_Score = models.FloatField(default=0)
#     Expense_Management_Total = models.FloatField(default=0)
#     Accept_New_Peers_Score = models.FloatField(default=0)
#     Accept_New_Subordinates_Score = models.FloatField(default=0)
#     Accept_New_Methods_Score = models.FloatField(default=0)
#     Adapting_Change_Total = models.FloatField(default=0)
#     Saftey_Shoes_Score = models.FloatField(default=0)
#     Saftey_gloves_Score = models.FloatField(default=0)
#     Saftey_Helmet_Score = models.FloatField(default=0)
#     Saftey_Clothing_Score = models.FloatField(default=0)
#     Saftey_Awarness_Score = models.FloatField(default=0)
#     Workspace_Score = models.FloatField(default=0)
#     Saftey_Total = models.FloatField(default=0)
#     Assignments_Effectively_Score = models.FloatField(default=0)
#     Assignments_On_Time_Score = models.FloatField(default=0)
#     Challenging_Situations_Score = models.FloatField(default=0)
#     Coordinate_Effectively_Score = models.FloatField(default=0)
#     Together_And_Inculate_Score = models.FloatField(default=0)
#     Accept_New_Innovations_Score = models.FloatField(default=0)
#     Leadership_qualities_Total = models.FloatField(default=0)
#     Effectiveness_In_Planning_Score = models.FloatField(default=0)
#     Effectiveness_in_organizing_Score = models.FloatField(default=0)
#     Handling_Activities_Score = models.FloatField(default=0)
#     Eliminate_Unnecessary_Activities_Score = models.FloatField(default=0)
#     Planning_Organizing_Total = models.FloatField(default=0)
#     getting_along_with_peers_Score = models.FloatField(default=0)
#     getting_along_with_subordinates_Score = models.FloatField(default=0)
#     getting_along_with_managers_business_head_Score = models.FloatField(default=0)
#     getting_along_with_principals_Score = models.FloatField(default=0)
#     Respecting_Other_Employee_Score = models.FloatField(default=0)
#     Team_Along_Score = models.FloatField(default=0)
#     Teamwork_Score_Total = models.FloatField(default=0)
#     Selection_Of_Qualified_People_Score = models.FloatField(default=0)
#     Providing_Constructive_Feedback_Score = models.FloatField(default=0)
#     unsatisfactory_performers_Score = models.FloatField(default=0)
#     Subordinates_Performance_Score = models.FloatField(default=0)
#     Trainings_To_Subordinates_Score = models.FloatField(default=0)
#     Resource_Management_Score_Total = models.FloatField(default=0)
#     Communication = models.FloatField(default=0)  
#     Team_player = models.CharField(max_length=100,null=True,blank=True)
#     Frequently_late = models.CharField(max_length=100,null=True,blank=True)
#     Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
#     Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
#     Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
#     Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
#     Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
#     Biggest_achievements = models.TextField(null=True,blank=True)
#     Biggest_challenges_faced = models.TextField(null=True,blank=True)  
#     Improvement_suggestions = models.TextField(null=True,blank=True)  
#     Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
#     Required_trainings = models.TextField(null=True,blank=True)
#     Behavioural_Pattern_Total = models.FloatField(default=0) 
#     Total = models.FloatField(default=0)
#     Other_Comments = models.TextField(null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Designation = models.CharField(max_length=100,default="Superior")
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     ASSESSMENT_MAPPING = {
#         "Never": 0.0,
#         "Rarely": 1.25,
#         "Sometimes": 2.50,
#         "Often": 3.75,
#         "Always": 5.0
#     }
#     def save(self,*args,**kwargs):
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Team_player = self.ASSESSMENT_MAPPING.get(self.Team_player, self.Team_player)
#         self.Frequently_late = self.ASSESSMENT_MAPPING.get(self.Frequently_late,self.Frequently_late)
#         self.Frequently_absent = self.ASSESSMENT_MAPPING.get(self.Frequently_absent,self.Frequently_absent)
#         self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
#         self.Well_disciplined = self.ASSESSMENT_MAPPING.get(self.Well_disciplined,self.Well_disciplined)
#         self.Work_completed_on_time = self.ASSESSMENT_MAPPING.get(self.Work_completed_on_time,self.Work_completed_on_time)
#         self.Missed_deadlines = self.ASSESSMENT_MAPPING.get(self.Missed_deadlines,self.Missed_deadlines)
#         self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
#         self.Required_trainings = self.ASSESSMENT_MAPPING.get(self.Required_trainings,self.Required_trainings)
#         self.Period = self.Year+"-"+self.Quarter
#         self.Work_Knowledge_Total=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score)
#         self.Problem_Solving_Total=(self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score)
#         self.Communication_Total=(self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+
#                                   self.Expressing_Of_Ideas_Score+self.Ideas_management_Score)
#         self.Expense_Management_Total=(self.Lower_Budget_Score+self.Controls_Budeget_Score)
#         self.Adapting_Change_Total=(self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score)
#         self.Saftey_Total=(self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score)
#         self.Leadership_qualities_Total=(self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score
#                                          +self.Accept_New_Innovations_Score)
#         self.Planning_Organizing_Total=(self.Effectiveness_In_Planning_Score+self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score)
#         self.Teamwork_Score_Total=(self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+self.getting_along_with_managers_business_head_Score+
#                                    self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score)
#         self.Resource_Management_Score_Total=(self.Selection_Of_Qualified_People_Score+self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+
#                                               self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
#         self.Behavioural_Pattern_Total=(self.Team_player+self.Frequently_late+self.Communication+self.Frequently_absent+self.Productivity_behavior_impact+self.Well_disciplined+self.Work_completed_on_time+self.Missed_deadlines+self.Verbally_abusive_to_colleagues+self.Required_trainings)
#         self.Total=(self.Work_Knowledge_Total+self.Problem_Solving_Total+self.Communication_Total+self.Expense_Management_Total+self.Adapting_Change_Total+self.Saftey_Total+self.Leadership_qualities_Total+self.Planning_Organizing_Total+self.Teamwork_Score_Total+self.Resource_Management_Score_Total+self.Behavioural_Pattern_Total)
#         super(Skill_Evaluation_Superior,self).save(*args,**kwargs)



# class Skill_Evaluation_Bh(models.Model):
#     Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
#     Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Understanding_Job_Description_Score = models.FloatField(default=0)
#     Experience_Score = models.FloatField(default=0)
#     Presence_Required_Skills_Score = models.FloatField(default=0)
#     Work_Knowledge_Total = models.FloatField(default=0)
#     Problem_On_Site_Score = models.FloatField(default=0)
#     Timely_Sloving_Score = models.FloatField(default=0)
#     Problem_Solving_Score = models.FloatField(default=0)
#     Problem_Solving_Total = models.FloatField(default=0)
#     Communication_Customers_Score = models.FloatField(default=0)
#     Heeding_to_peers_Score = models.FloatField(default=0)
#     Heeding_to_Subordinates = models.FloatField(default=0)
#     Expressing_Of_Ideas_Score = models.FloatField(default=0)
#     Ideas_management_Score = models.FloatField(default=0)
#     Communication_Total = models.FloatField(default=0)
#     Lower_Budget_Score = models.FloatField(default=0)
#     Controls_Budeget_Score = models.FloatField(default=0)
#     Expense_Management_Total = models.FloatField(default=0)
#     Accept_New_Peers_Score = models.FloatField(default=0)
#     Accept_New_Subordinates_Score = models.FloatField(default=0)
#     Accept_New_Methods_Score = models.FloatField(default=0)
#     Adapting_Change_Total = models.FloatField(default=0)
#     Saftey_Shoes_Score = models.FloatField(default=0)
#     Saftey_gloves_Score = models.FloatField(default=0)
#     Saftey_Helmet_Score = models.FloatField(default=0)
#     Saftey_Clothing_Score = models.FloatField(default=0)
#     Saftey_Awarness_Score = models.FloatField(default=0)
#     Workspace_Score = models.FloatField(default=0)
#     Saftey_Total = models.FloatField(default=0)
#     Assignments_Effectively_Score = models.FloatField(default=0)
#     Assignments_On_Time_Score = models.FloatField(default=0)
#     Challenging_Situations_Score = models.FloatField(default=0)
#     Coordinate_Effectively_Score = models.FloatField(default=0)
#     Together_And_Inculate_Score = models.FloatField(default=0)
#     Accept_New_Innovations_Score = models.FloatField(default=0)
#     Leadership_qualities_Total = models.FloatField(default=0)
#     Effectiveness_In_Planning_Score = models.FloatField(default=0)
#     Effectiveness_in_organizing_Score = models.FloatField(default=0)
#     Handling_Activities_Score = models.FloatField(default=0)
#     Eliminate_Unnecessary_Activities_Score = models.FloatField(default=0)
#     Planning_Organizing_Total = models.FloatField(default=0)
#     getting_along_with_peers_Score = models.FloatField(default=0)
#     getting_along_with_subordinates_Score = models.FloatField(default=0)
#     getting_along_with_managers_business_head_Score = models.FloatField(default=0)
#     getting_along_with_principals_Score = models.FloatField(default=0)
#     Respecting_Other_Employee_Score = models.FloatField(default=0)
#     Team_Along_Score = models.FloatField(default=0)
#     Teamwork_Score_Total = models.FloatField(default=0)
#     Selection_Of_Qualified_People_Score = models.FloatField(default=0)
#     Providing_Constructive_Feedback_Score = models.FloatField(default=0)
#     unsatisfactory_performers_Score = models.FloatField(default=0)
#     Subordinates_Performance_Score = models.FloatField(default=0)
#     Trainings_To_Subordinates_Score = models.FloatField(default=0)
#     Resource_Management_Score_Total = models.FloatField(default=0)
#     Communication = models.FloatField(default=0)  
#     Team_player = models.CharField(max_length=100,null=True,blank=True)
#     Frequently_late = models.CharField(max_length=100,null=True,blank=True)
#     Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
#     Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
#     Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
#     Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
#     Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
#     Biggest_achievements = models.TextField(null=True,blank=True)
#     Biggest_challenges_faced = models.TextField(null=True,blank=True)  
#     Improvement_suggestions = models.TextField(null=True,blank=True)  
#     Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
#     Required_trainings = models.TextField(null=True,blank=True)
#     Behavioural_Pattern_Total = models.FloatField(default=0) 
#     Total = models.FloatField(default=0)
#     Other_Comments = models.TextField(null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Designation = models.CharField(max_length=100,default="Business Head")
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     ASSESSMENT_MAPPING = {
#         "Never": 0.0,
#         "Rarely": 1.25,
#         "Sometimes": 2.50,
#         "Often": 3.75,
#         "Always": 5.0
#     }
#     def save(self,*args,**kwargs):
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Team_player = self.ASSESSMENT_MAPPING.get(self.Team_player, self.Team_player)
#         self.Frequently_late = self.ASSESSMENT_MAPPING.get(self.Frequently_late,self.Frequently_late)
#         self.Frequently_absent = self.ASSESSMENT_MAPPING.get(self.Frequently_absent,self.Frequently_absent)
#         self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
#         self.Well_disciplined = self.ASSESSMENT_MAPPING.get(self.Well_disciplined,self.Well_disciplined)
#         self.Work_completed_on_time = self.ASSESSMENT_MAPPING.get(self.Work_completed_on_time,self.Work_completed_on_time)
#         self.Missed_deadlines = self.ASSESSMENT_MAPPING.get(self.Missed_deadlines,self.Missed_deadlines)
#         self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
#         self.Required_trainings = self.ASSESSMENT_MAPPING.get(self.Required_trainings,self.Required_trainings)
#         self.Period = self.Year+"-"+self.Quarter
#         self.Work_Knowledge_Total=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score)
#         self.Problem_Solving_Total=(self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score)
#         self.Communication_Total=(self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+
#                                   self.Expressing_Of_Ideas_Score+self.Ideas_management_Score)
#         self.Expense_Management_Total=(self.Lower_Budget_Score+self.Controls_Budeget_Score)
#         self.Adapting_Change_Total=(self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score)
#         self.Saftey_Total=(self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score)
#         self.Leadership_qualities_Total=(self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score
#                                          +self.Accept_New_Innovations_Score)
#         self.Planning_Organizing_Total=(self.Effectiveness_In_Planning_Score+self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score)
#         self.Teamwork_Score_Total=(self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+self.getting_along_with_managers_business_head_Score+
#                                    self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score)
#         self.Resource_Management_Score_Total=(self.Selection_Of_Qualified_People_Score+self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+
#                                               self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
#         self.Behavioural_Pattern_Total=(self.Team_player+self.Frequently_late+self.Communication+self.Frequently_absent+self.Productivity_behavior_impact+self.Well_disciplined+self.Work_completed_on_time+self.Missed_deadlines+self.Verbally_abusive_to_colleagues+self.Required_trainings)
#         self.Total=(self.Work_Knowledge_Total+self.Problem_Solving_Total+self.Communication_Total+self.Expense_Management_Total+self.Adapting_Change_Total+self.Saftey_Total+self.Leadership_qualities_Total+self.Planning_Organizing_Total+self.Teamwork_Score_Total+self.Resource_Management_Score_Total+self.Behavioural_Pattern_Total)
#         super(Skill_Evaluation_Bh,self).save(*args,**kwargs)

# class Skill_Evaluation_Hr(models.Model):
#     Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
#     Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Understanding_Job_Description_Score = models.FloatField(default=0)
#     Experience_Score = models.FloatField(default=0)
#     Presence_Required_Skills_Score = models.FloatField(default=0)
#     Work_Knowledge_Total = models.FloatField(default=0)
#     Problem_On_Site_Score = models.FloatField(default=0)
#     Timely_Sloving_Score = models.FloatField(default=0)
#     Problem_Solving_Score = models.FloatField(default=0)
#     Problem_Solving_Total = models.FloatField(default=0)
#     Communication_Customers_Score = models.FloatField(default=0)
#     Heeding_to_peers_Score = models.FloatField(default=0)
#     Heeding_to_Subordinates = models.FloatField(default=0)
#     Expressing_Of_Ideas_Score = models.FloatField(default=0)
#     Ideas_management_Score = models.FloatField(default=0)
#     Communication_Total = models.FloatField(default=0)
#     Lower_Budget_Score = models.FloatField(default=0)
#     Controls_Budeget_Score = models.FloatField(default=0)
#     Expense_Management_Total = models.FloatField(default=0)
#     Accept_New_Peers_Score = models.FloatField(default=0)
#     Accept_New_Subordinates_Score = models.FloatField(default=0)
#     Accept_New_Methods_Score = models.FloatField(default=0)
#     Adapting_Change_Total = models.FloatField(default=0)
#     Saftey_Shoes_Score = models.FloatField(default=0)
#     Saftey_gloves_Score = models.FloatField(default=0)
#     Saftey_Helmet_Score = models.FloatField(default=0)
#     Saftey_Clothing_Score = models.FloatField(default=0)
#     Saftey_Awarness_Score = models.FloatField(default=0)
#     Workspace_Score = models.FloatField(default=0)
#     Saftey_Total = models.FloatField(default=0)
#     Assignments_Effectively_Score = models.FloatField(default=0)
#     Assignments_On_Time_Score = models.FloatField(default=0)
#     Challenging_Situations_Score = models.FloatField(default=0)
#     Coordinate_Effectively_Score = models.FloatField(default=0)
#     Together_And_Inculate_Score = models.FloatField(default=0)
#     Accept_New_Innovations_Score = models.FloatField(default=0)
#     Leadership_qualities_Total = models.FloatField(default=0)
#     Effectiveness_In_Planning_Score = models.FloatField(default=0)
#     Effectiveness_in_organizing_Score = models.FloatField(default=0)
#     Handling_Activities_Score = models.FloatField(default=0)
#     Eliminate_Unnecessary_Activities_Score = models.FloatField(default=0)
#     Planning_Organizing_Total = models.FloatField(default=0)
#     getting_along_with_peers_Score = models.FloatField(default=0)
#     getting_along_with_subordinates_Score = models.FloatField(default=0)
#     getting_along_with_managers_business_head_Score = models.FloatField(default=0)
#     getting_along_with_principals_Score = models.FloatField(default=0)
#     Respecting_Other_Employee_Score = models.FloatField(default=0)
#     Team_Along_Score = models.FloatField(default=0)
#     Teamwork_Score_Total = models.FloatField(default=0)
#     Selection_Of_Qualified_People_Score = models.FloatField(default=0)
#     Providing_Constructive_Feedback_Score = models.FloatField(default=0)
#     unsatisfactory_performers_Score = models.FloatField(default=0)
#     Subordinates_Performance_Score = models.FloatField(default=0)
#     Trainings_To_Subordinates_Score = models.FloatField(default=0)
#     Resource_Management_Score_Total = models.FloatField(default=0)
#     Communication = models.FloatField(default=0)  
#     Team_player = models.CharField(max_length=100,null=True,blank=True)
#     Frequently_late = models.CharField(max_length=100,null=True,blank=True)
#     Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
#     Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
#     Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
#     Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
#     Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
#     Biggest_achievements = models.TextField(null=True,blank=True)
#     Biggest_challenges_faced = models.TextField(null=True,blank=True)  
#     Improvement_suggestions = models.TextField(null=True,blank=True)  
#     Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
#     Required_trainings = models.TextField(null=True,blank=True)
#     Behavioural_Pattern_Total = models.FloatField(default=0) 
#     Total = models.FloatField(default=0)
#     Other_Comments = models.TextField(null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Designation = models.CharField(max_length=100,default="Hr")
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     ASSESSMENT_MAPPING = {
#         "Never": 0.0,
#         "Rarely": 1.25,
#         "Sometimes": 2.50,
#         "Often": 3.75,
#         "Always": 5.0
#     }
#     def save(self,*args,**kwargs):
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Team_player = self.ASSESSMENT_MAPPING.get(self.Team_player, self.Team_player)
#         self.Frequently_late = self.ASSESSMENT_MAPPING.get(self.Frequently_late,self.Frequently_late)
#         self.Frequently_absent = self.ASSESSMENT_MAPPING.get(self.Frequently_absent,self.Frequently_absent)
#         self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
#         self.Well_disciplined = self.ASSESSMENT_MAPPING.get(self.Well_disciplined,self.Well_disciplined)
#         self.Work_completed_on_time = self.ASSESSMENT_MAPPING.get(self.Work_completed_on_time,self.Work_completed_on_time)
#         self.Missed_deadlines = self.ASSESSMENT_MAPPING.get(self.Missed_deadlines,self.Missed_deadlines)
#         self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
#         self.Required_trainings = self.ASSESSMENT_MAPPING.get(self.Required_trainings,self.Required_trainings)
#         self.Period = self.Year+"-"+self.Quarter
#         self.Work_Knowledge_Total=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score)
#         self.Problem_Solving_Total=(self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score)
#         self.Communication_Total=(self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+
#                                   self.Expressing_Of_Ideas_Score+self.Ideas_management_Score)
#         self.Expense_Management_Total=(self.Lower_Budget_Score+self.Controls_Budeget_Score)
#         self.Adapting_Change_Total=(self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score)
#         self.Saftey_Total=(self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score)
#         self.Leadership_qualities_Total=(self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score
#                                          +self.Accept_New_Innovations_Score)
#         self.Planning_Organizing_Total=(self.Effectiveness_In_Planning_Score+self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score)
#         self.Teamwork_Score_Total=(self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+self.getting_along_with_managers_business_head_Score+
#                                    self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score)
#         self.Resource_Management_Score_Total=(self.Selection_Of_Qualified_People_Score+self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+
#                                               self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
#         self.Behavioural_Pattern_Total=(self.Team_player+self.Frequently_late+self.Communication+self.Frequently_absent+self.Productivity_behavior_impact+self.Well_disciplined+self.Work_completed_on_time+self.Missed_deadlines+self.Verbally_abusive_to_colleagues+self.Required_trainings)
#         self.Total=(self.Work_Knowledge_Total+self.Problem_Solving_Total+self.Communication_Total+self.Expense_Management_Total+self.Adapting_Change_Total+self.Saftey_Total+self.Leadership_qualities_Total+self.Planning_Organizing_Total+self.Teamwork_Score_Total+self.Resource_Management_Score_Total+self.Behavioural_Pattern_Total)
#         super(Skill_Evaluation_Hr,self).save(*args,**kwargs)


class Skill_Evaluation_Superior(models.Model):
    Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
    Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Understanding_Job_Description_Score = models.FloatField(default=0)
    Experience_Score = models.FloatField(default=0)
    Presence_Required_Skills_Score = models.FloatField(default=0)
    Work_Knowledge_Total = models.FloatField(default=0)
    Problem_On_Site_Score = models.FloatField(default=0)
    Timely_Sloving_Score = models.FloatField(default=0)
    Problem_Solving_Score = models.FloatField(default=0)
    Problem_Solving_Total = models.FloatField(default=0)
    Communication_Customers_Score = models.FloatField(default=0)
    Heeding_to_peers_Score = models.FloatField(default=0)
    Heeding_to_Subordinates = models.FloatField(default=0)
    Expressing_Of_Ideas_Score = models.FloatField(default=0)
    Ideas_management_Score = models.FloatField(default=0)
    Communication_Total = models.FloatField(default=0)
    Lower_Budget_Score = models.FloatField(default=0)
    Controls_Budeget_Score = models.FloatField(default=0)
    Expense_Management_Total = models.FloatField(default=0)
    Accept_New_Peers_Score = models.FloatField(default=0)
    Accept_New_Subordinates_Score = models.FloatField(default=0)
    Accept_New_Methods_Score = models.FloatField(default=0)
    Adapting_Change_Total = models.FloatField(default=0)
    Saftey_Shoes_Score = models.FloatField(default=0)
    Saftey_gloves_Score = models.FloatField(default=0)
    Saftey_Helmet_Score = models.FloatField(default=0)
    Saftey_Clothing_Score = models.FloatField(default=0)
    Saftey_Awarness_Score = models.FloatField(default=0)
    Workspace_Score = models.FloatField(default=0)
    Saftey_Total = models.FloatField(default=0)
    Assignments_Effectively_Score = models.FloatField(default=0)
    Assignments_On_Time_Score = models.FloatField(default=0)
    Challenging_Situations_Score = models.FloatField(default=0)
    Coordinate_Effectively_Score = models.FloatField(default=0)
    Together_And_Inculate_Score = models.FloatField(default=0)
    Accept_New_Innovations_Score = models.FloatField(default=0)
    Leadership_qualities_Total = models.FloatField(default=0)
    Effectiveness_In_Planning_Score = models.FloatField(default=0)
    Effectiveness_in_organizing_Score = models.FloatField(default=0)
    Handling_Activities_Score = models.FloatField(default=0)
    Eliminate_Unnecessary_Activities_Score = models.FloatField(default=0)
    Planning_Organizing_Total = models.FloatField(default=0)
    getting_along_with_peers_Score = models.FloatField(default=0)
    getting_along_with_subordinates_Score = models.FloatField(default=0)
    getting_along_with_managers_business_head_Score = models.FloatField(default=0)
    getting_along_with_principals_Score = models.FloatField(default=0)
    Respecting_Other_Employee_Score = models.FloatField(default=0)
    Team_Along_Score = models.FloatField(default=0)
    Teamwork_Score_Total = models.FloatField(default=0)
    Selection_Of_Qualified_People_Score = models.FloatField(default=0)
    Providing_Constructive_Feedback_Score = models.FloatField(default=0)
    unsatisfactory_performers_Score = models.FloatField(default=0)
    Subordinates_Performance_Score = models.FloatField(default=0)
    Trainings_To_Subordinates_Score = models.FloatField(default=0)
    Resource_Management_Score_Total = models.FloatField(default=0)
    Communication = models.FloatField(default=0)  
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_achievements_Score = models.FloatField(default=0) 
    Biggest_challenges_faced = models.TextField(null=True,blank=True) 
    Biggest_challenges_faced_Score = models.FloatField(default=0)  
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Behavioural_Pattern_Total = models.FloatField(default=0) 
    Total = models.FloatField(default=0)
    Other_Comments = models.TextField(null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Designation = models.CharField(max_length=100,default="Superior")
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    ASSESSMENT_MAPPING = {
        "Never": 0.0,
        "Rarely": 1.25,
        "Sometimes": 2.50,
        "Often": 3.75,
        "Always": 5.0
    }
    def save(self,*args,**kwargs):
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Team_player = self.ASSESSMENT_MAPPING.get(self.Team_player, self.Team_player)
        self.Frequently_late = self.ASSESSMENT_MAPPING.get(self.Frequently_late,self.Frequently_late)
        self.Frequently_absent = self.ASSESSMENT_MAPPING.get(self.Frequently_absent,self.Frequently_absent)
        self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
        self.Well_disciplined = self.ASSESSMENT_MAPPING.get(self.Well_disciplined,self.Well_disciplined)
        self.Work_completed_on_time = self.ASSESSMENT_MAPPING.get(self.Work_completed_on_time,self.Work_completed_on_time)
        self.Missed_deadlines = self.ASSESSMENT_MAPPING.get(self.Missed_deadlines,self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
        self.Required_trainings = self.ASSESSMENT_MAPPING.get(self.Required_trainings,self.Required_trainings)
        self.Period = self.Year+"-"+self.Quarter
        self.Work_Knowledge_Total=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score)
        self.Problem_Solving_Total=(self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score)
        self.Communication_Total=(self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+
                                  self.Expressing_Of_Ideas_Score+self.Ideas_management_Score)
        self.Expense_Management_Total=(self.Lower_Budget_Score+self.Controls_Budeget_Score)
        self.Adapting_Change_Total=(self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score)
        self.Saftey_Total=(self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score)
        self.Leadership_qualities_Total=(self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score
                                         +self.Accept_New_Innovations_Score)
        self.Planning_Organizing_Total=(self.Effectiveness_In_Planning_Score+self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score)
        self.Teamwork_Score_Total=(self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+self.getting_along_with_managers_business_head_Score+
                                   self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score)
        self.Resource_Management_Score_Total=(self.Selection_Of_Qualified_People_Score+self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+
                                              self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
        self.Behavioural_Pattern_Total=(self.Team_player+self.Frequently_late+self.Communication+self.Frequently_absent+self.Productivity_behavior_impact+self.Well_disciplined+self.Work_completed_on_time+self.Missed_deadlines+self.Verbally_abusive_to_colleagues+self.Biggest_achievements_Score+self.Biggest_challenges_faced_Score)
        self.Total=(self.Work_Knowledge_Total+self.Problem_Solving_Total+self.Communication_Total+self.Expense_Management_Total+self.Adapting_Change_Total+self.Saftey_Total+self.Leadership_qualities_Total+self.Planning_Organizing_Total+self.Teamwork_Score_Total+self.Resource_Management_Score_Total+self.Behavioural_Pattern_Total)
        super(Skill_Evaluation_Superior,self).save(*args,**kwargs)



class Skill_Evaluation_Bh(models.Model):
    Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
    Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Understanding_Job_Description_Score = models.FloatField(default=0)
    Experience_Score = models.FloatField(default=0)
    Presence_Required_Skills_Score = models.FloatField(default=0)
    Work_Knowledge_Total = models.FloatField(default=0)
    Problem_On_Site_Score = models.FloatField(default=0)
    Timely_Sloving_Score = models.FloatField(default=0)
    Problem_Solving_Score = models.FloatField(default=0)
    Problem_Solving_Total = models.FloatField(default=0)
    Communication_Customers_Score = models.FloatField(default=0)
    Heeding_to_peers_Score = models.FloatField(default=0)
    Heeding_to_Subordinates = models.FloatField(default=0)
    Expressing_Of_Ideas_Score = models.FloatField(default=0)
    Ideas_management_Score = models.FloatField(default=0)
    Communication_Total = models.FloatField(default=0)
    Lower_Budget_Score = models.FloatField(default=0)
    Controls_Budeget_Score = models.FloatField(default=0)
    Expense_Management_Total = models.FloatField(default=0)
    Accept_New_Peers_Score = models.FloatField(default=0)
    Accept_New_Subordinates_Score = models.FloatField(default=0)
    Accept_New_Methods_Score = models.FloatField(default=0)
    Adapting_Change_Total = models.FloatField(default=0)
    Saftey_Shoes_Score = models.FloatField(default=0)
    Saftey_gloves_Score = models.FloatField(default=0)
    Saftey_Helmet_Score = models.FloatField(default=0)
    Saftey_Clothing_Score = models.FloatField(default=0)
    Saftey_Awarness_Score = models.FloatField(default=0)
    Workspace_Score = models.FloatField(default=0)
    Saftey_Total = models.FloatField(default=0)
    Assignments_Effectively_Score = models.FloatField(default=0)
    Assignments_On_Time_Score = models.FloatField(default=0)
    Challenging_Situations_Score = models.FloatField(default=0)
    Coordinate_Effectively_Score = models.FloatField(default=0)
    Together_And_Inculate_Score = models.FloatField(default=0)
    Accept_New_Innovations_Score = models.FloatField(default=0)
    Leadership_qualities_Total = models.FloatField(default=0)
    Effectiveness_In_Planning_Score = models.FloatField(default=0)
    Effectiveness_in_organizing_Score = models.FloatField(default=0)
    Handling_Activities_Score = models.FloatField(default=0)
    Eliminate_Unnecessary_Activities_Score = models.FloatField(default=0)
    Planning_Organizing_Total = models.FloatField(default=0)
    getting_along_with_peers_Score = models.FloatField(default=0)
    getting_along_with_subordinates_Score = models.FloatField(default=0)
    getting_along_with_managers_business_head_Score = models.FloatField(default=0)
    getting_along_with_principals_Score = models.FloatField(default=0)
    Respecting_Other_Employee_Score = models.FloatField(default=0)
    Team_Along_Score = models.FloatField(default=0)
    Teamwork_Score_Total = models.FloatField(default=0)
    Selection_Of_Qualified_People_Score = models.FloatField(default=0)
    Providing_Constructive_Feedback_Score = models.FloatField(default=0)
    unsatisfactory_performers_Score = models.FloatField(default=0)
    Subordinates_Performance_Score = models.FloatField(default=0)
    Trainings_To_Subordinates_Score = models.FloatField(default=0)
    Resource_Management_Score_Total = models.FloatField(default=0)
    Communication = models.FloatField(default=0)  
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_achievements_Score = models.FloatField(default=0)
    Biggest_challenges_faced = models.TextField(null=True,blank=True)
    Biggest_challenges_faced_Score = models.FloatField(default=0)  
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Behavioural_Pattern_Total = models.FloatField(default=0) 
    Total = models.FloatField(default=0)
    Other_Comments = models.TextField(null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Designation = models.CharField(max_length=100,default="Business Head")
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    ASSESSMENT_MAPPING = {
        "Never": 0.0,
        "Rarely": 1.25,
        "Sometimes": 2.50,
        "Often": 3.75,
        "Always": 5.0
    }
    def save(self,*args,**kwargs):
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Team_player = self.ASSESSMENT_MAPPING.get(self.Team_player, self.Team_player)
        self.Frequently_late = self.ASSESSMENT_MAPPING.get(self.Frequently_late,self.Frequently_late)
        self.Frequently_absent = self.ASSESSMENT_MAPPING.get(self.Frequently_absent,self.Frequently_absent)
        self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
        self.Well_disciplined = self.ASSESSMENT_MAPPING.get(self.Well_disciplined,self.Well_disciplined)
        self.Work_completed_on_time = self.ASSESSMENT_MAPPING.get(self.Work_completed_on_time,self.Work_completed_on_time)
        self.Missed_deadlines = self.ASSESSMENT_MAPPING.get(self.Missed_deadlines,self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
        self.Required_trainings = self.ASSESSMENT_MAPPING.get(self.Required_trainings,self.Required_trainings)
        self.Period = self.Year+"-"+self.Quarter
        self.Work_Knowledge_Total=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score)
        self.Problem_Solving_Total=(self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score)
        self.Communication_Total=(self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+
                                  self.Expressing_Of_Ideas_Score+self.Ideas_management_Score)
        self.Expense_Management_Total=(self.Lower_Budget_Score+self.Controls_Budeget_Score)
        self.Adapting_Change_Total=(self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score)
        self.Saftey_Total=(self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score)
        self.Leadership_qualities_Total=(self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score
                                         +self.Accept_New_Innovations_Score)
        self.Planning_Organizing_Total=(self.Effectiveness_In_Planning_Score+self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score)
        self.Teamwork_Score_Total=(self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+self.getting_along_with_managers_business_head_Score+
                                   self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score)
        self.Resource_Management_Score_Total=(self.Selection_Of_Qualified_People_Score+self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+
                                              self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
        self.Behavioural_Pattern_Total=(self.Team_player+self.Frequently_late+self.Communication+self.Frequently_absent+self.Productivity_behavior_impact+self.Well_disciplined+self.Work_completed_on_time+self.Missed_deadlines+self.Verbally_abusive_to_colleagues+self.Biggest_achievements_Score+self.Biggest_challenges_faced_Score)
        self.Total=(self.Work_Knowledge_Total+self.Problem_Solving_Total+self.Communication_Total+self.Expense_Management_Total+self.Adapting_Change_Total+self.Saftey_Total+self.Leadership_qualities_Total+self.Planning_Organizing_Total+self.Teamwork_Score_Total+self.Resource_Management_Score_Total+self.Behavioural_Pattern_Total)
        super(Skill_Evaluation_Bh,self).save(*args,**kwargs)

class Skill_Evaluation_Hr(models.Model):
    Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
    Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Understanding_Job_Description_Score = models.FloatField(default=0)
    Experience_Score = models.FloatField(default=0)
    Presence_Required_Skills_Score = models.FloatField(default=0)
    Work_Knowledge_Total = models.FloatField(default=0)
    Problem_On_Site_Score = models.FloatField(default=0)
    Timely_Sloving_Score = models.FloatField(default=0)
    Problem_Solving_Score = models.FloatField(default=0)
    Problem_Solving_Total = models.FloatField(default=0)
    Communication_Customers_Score = models.FloatField(default=0)
    Heeding_to_peers_Score = models.FloatField(default=0)
    Heeding_to_Subordinates = models.FloatField(default=0)
    Expressing_Of_Ideas_Score = models.FloatField(default=0)
    Ideas_management_Score = models.FloatField(default=0)
    Communication_Total = models.FloatField(default=0)
    Lower_Budget_Score = models.FloatField(default=0)
    Controls_Budeget_Score = models.FloatField(default=0)
    Expense_Management_Total = models.FloatField(default=0)
    Accept_New_Peers_Score = models.FloatField(default=0)
    Accept_New_Subordinates_Score = models.FloatField(default=0)
    Accept_New_Methods_Score = models.FloatField(default=0)
    Adapting_Change_Total = models.FloatField(default=0)
    Saftey_Shoes_Score = models.FloatField(default=0)
    Saftey_gloves_Score = models.FloatField(default=0)
    Saftey_Helmet_Score = models.FloatField(default=0)
    Saftey_Clothing_Score = models.FloatField(default=0)
    Saftey_Awarness_Score = models.FloatField(default=0)
    Workspace_Score = models.FloatField(default=0)
    Saftey_Total = models.FloatField(default=0)
    Assignments_Effectively_Score = models.FloatField(default=0)
    Assignments_On_Time_Score = models.FloatField(default=0)
    Challenging_Situations_Score = models.FloatField(default=0)
    Coordinate_Effectively_Score = models.FloatField(default=0)
    Together_And_Inculate_Score = models.FloatField(default=0)
    Accept_New_Innovations_Score = models.FloatField(default=0)
    Leadership_qualities_Total = models.FloatField(default=0)
    Effectiveness_In_Planning_Score = models.FloatField(default=0)
    Effectiveness_in_organizing_Score = models.FloatField(default=0)
    Handling_Activities_Score = models.FloatField(default=0)
    Eliminate_Unnecessary_Activities_Score = models.FloatField(default=0)
    Planning_Organizing_Total = models.FloatField(default=0)
    getting_along_with_peers_Score = models.FloatField(default=0)
    getting_along_with_subordinates_Score = models.FloatField(default=0)
    getting_along_with_managers_business_head_Score = models.FloatField(default=0)
    getting_along_with_principals_Score = models.FloatField(default=0)
    Respecting_Other_Employee_Score = models.FloatField(default=0)
    Team_Along_Score = models.FloatField(default=0)
    Teamwork_Score_Total = models.FloatField(default=0)
    Selection_Of_Qualified_People_Score = models.FloatField(default=0)
    Providing_Constructive_Feedback_Score = models.FloatField(default=0)
    unsatisfactory_performers_Score = models.FloatField(default=0)
    Subordinates_Performance_Score = models.FloatField(default=0)
    Trainings_To_Subordinates_Score = models.FloatField(default=0)
    Resource_Management_Score_Total = models.FloatField(default=0)
    Communication = models.FloatField(default=0)  
    Team_player = models.CharField(max_length=100,null=True,blank=True)
    Frequently_late = models.CharField(max_length=100,null=True,blank=True)
    Frequently_absent = models.CharField(max_length=100,null=True,blank=True)
    Productivity_behavior_impact = models.CharField(max_length=100,null=True,blank=True)
    Well_disciplined = models.CharField(max_length=100,null=True,blank=True)
    Work_completed_on_time = models.CharField(max_length=100,null=True,blank=True)
    Missed_deadlines = models.CharField(max_length=100,null=True,blank=True)
    Biggest_achievements = models.TextField(null=True,blank=True)
    Biggest_achievements_Score = models.FloatField(default=0)
    Biggest_challenges_faced = models.TextField(null=True,blank=True) 
    Biggest_challenges_faced_Score = models.FloatField(default=0)  
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Behavioural_Pattern_Total = models.FloatField(default=0) 
    Total = models.FloatField(default=0)
    Other_Comments = models.TextField(null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Designation = models.CharField(max_length=100,default="Hr")
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    ASSESSMENT_MAPPING = {
        "Never": 0.0,
        "Rarely": 1.25,
        "Sometimes": 2.50,
        "Often": 3.75,
        "Always": 5.0
    }
    def save(self,*args,**kwargs):
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Team_player = self.ASSESSMENT_MAPPING.get(self.Team_player, self.Team_player)
        self.Frequently_late = self.ASSESSMENT_MAPPING.get(self.Frequently_late,self.Frequently_late)
        self.Frequently_absent = self.ASSESSMENT_MAPPING.get(self.Frequently_absent,self.Frequently_absent)
        self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
        self.Well_disciplined = self.ASSESSMENT_MAPPING.get(self.Well_disciplined,self.Well_disciplined)
        self.Work_completed_on_time = self.ASSESSMENT_MAPPING.get(self.Work_completed_on_time,self.Work_completed_on_time)
        self.Missed_deadlines = self.ASSESSMENT_MAPPING.get(self.Missed_deadlines,self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
        self.Required_trainings = self.ASSESSMENT_MAPPING.get(self.Required_trainings,self.Required_trainings)
        self.Period = self.Year+"-"+self.Quarter
        self.Work_Knowledge_Total=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score)
        self.Problem_Solving_Total=(self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score)
        self.Communication_Total=(self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+
                                  self.Expressing_Of_Ideas_Score+self.Ideas_management_Score)
        self.Expense_Management_Total=(self.Lower_Budget_Score+self.Controls_Budeget_Score)
        self.Adapting_Change_Total=(self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score)
        self.Saftey_Total=(self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score)
        self.Leadership_qualities_Total=(self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score
                                         +self.Accept_New_Innovations_Score)
        self.Planning_Organizing_Total=(self.Effectiveness_In_Planning_Score+self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score)
        self.Teamwork_Score_Total=(self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+self.getting_along_with_managers_business_head_Score+
                                   self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score)
        self.Resource_Management_Score_Total=(self.Selection_Of_Qualified_People_Score+self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+
                                              self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
        self.Behavioural_Pattern_Total=(self.Team_player+self.Frequently_late+self.Communication+self.Frequently_absent+self.Productivity_behavior_impact+self.Well_disciplined+self.Work_completed_on_time+self.Missed_deadlines+self.Verbally_abusive_to_colleagues+self.Biggest_achievements_Score+self.Biggest_challenges_faced_Score)
        self.Total=(self.Work_Knowledge_Total+self.Problem_Solving_Total+self.Communication_Total+self.Expense_Management_Total+self.Adapting_Change_Total+self.Saftey_Total+self.Leadership_qualities_Total+self.Planning_Organizing_Total+self.Teamwork_Score_Total+self.Resource_Management_Score_Total+self.Behavioural_Pattern_Total)
        super(Skill_Evaluation_Hr,self).save(*args,**kwargs)


# class ServiceAssessmentSelf(models.Model):
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
#     Calls_In_Month = models.FloatField(default=0)
#     Redo_Jobs = models.FloatField(default=0)
#     Customer_Satisfaction = models.FloatField(default=0)
#     Reports_Submission = models.FloatField(default=0)
#     Technical_Knowledge = models.FloatField(default=0)
#     Parts_recommendation = models.FloatField(default=0)
#     Equipment_Enquiries = models.FloatField(default=0)
#     Revenue = models.FloatField(default=0)
#     Branch_Profitability = models.FloatField(default=0)
#     Collections_Outstandings = models.FloatField(default=0)
#     Inventory = models.FloatField(default=0)
#     Paid_Services_Issues = models.FloatField(default=0)
#     Major_Component = models.FloatField(default=0)
#     Total_Expenses_Incurred = models.FloatField(default=0)
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         score_fields=[
#             self.Calls_In_Month, self.Redo_Jobs, self.Customer_Satisfaction,
#             self.Reports_Submission, self.Technical_Knowledge,self.Parts_recommendation,self.Equipment_Enquiries,
#             self.Revenue, self.Branch_Profitability, self.Collections_Outstandings,self.Inventory,
#             self.Paid_Services_Issues,self.Major_Component,self.Total_Expenses_Incurred
#         ]
#         self.Avg_Score = sum(score_fields)/len(score_fields)
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Period = self.Year+"-"+self.Quarter
#         super(ServiceAssessmentSelf,self).save(*args,**kwargs)




# class ServiceAssessmentManager(models.Model):
#     Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
#     Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
#     Calls_In_Month = models.FloatField(default=0)
#     Redo_Jobs = models.FloatField(default=0)
#     Customer_Satisfaction = models.FloatField(default=0)
#     Reports_Submission = models.FloatField(default=0)
#     Technical_Knowledge = models.FloatField(default=0)
#     Parts_recommendation = models.FloatField(default=0)
#     Equipment_Enquiries = models.FloatField(default=0)
#     Revenue = models.FloatField(default=0)
#     Branch_Profitability = models.FloatField(default=0)
#     Collections_Outstandings = models.FloatField(default=0)
#     Inventory = models.FloatField(default=0)
#     Paid_Services_Issues = models.FloatField(default=0)
#     Major_Component = models.FloatField(default=0)
#     Total_Expenses_Incurred = models.FloatField(default=0)
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         score_fields=[
#             self.Calls_In_Month, self.Redo_Jobs, self.Customer_Satisfaction,
#             self.Reports_Submission, self.Technical_Knowledge,self.Parts_recommendation,self.Equipment_Enquiries,
#             self.Revenue, self.Branch_Profitability, self.Collections_Outstandings,self.Inventory,
#             self.Paid_Services_Issues,self.Major_Component,self.Total_Expenses_Incurred
#         ]
#         self.Avg_Score = sum(score_fields)/len(score_fields)
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Period = self.Year+"-"+self.Quarter
#         super(ServiceAssessmentManager,self).save(*args,**kwargs)


# class PartsAssessmentSelf(models.Model):
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
#     Calls_In_Month = models.FloatField(default=0)
#     Quotations = models.FloatField(default=0)
#     Unit_Sales = models.FloatField(default=0)
#     Order_Loss_Report = models.FloatField(default=0)
#     Coverage = models.FloatField(default=0)
#     Product_Knowledge = models.FloatField(default=0)
#     Synergy_Sales = models.FloatField(default=0)
#     Service_Parts_Business = models.FloatField(default=0)
#     Marketing_Activities = models.FloatField(default=0)
#     Google_Sheet_Updation = models.FloatField(default=0)
#     Revenue = models.FloatField(default=0)
#     Collections = models.FloatField(default=0)
#     Inventory = models.FloatField(default=0)
#     Customer_Retention = models.FloatField(default=0)
#     Total_Expenses_Incurred = models.FloatField(default=0)
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         score_fields=[
#             self.Calls_In_Month, self.Quotations, self.Unit_Sales,
#             self.Order_Loss_Report, self.Coverage,self.Product_Knowledge,self.Synergy_Sales,
#             self.Service_Parts_Business, self.Marketing_Activities, self.Google_Sheet_Updation,self.Revenue,
#             self.Collections,self.Inventory,self.Customer_Retention,self.Total_Expenses_Incurred
#         ]
#         self.Avg_Score = sum(score_fields)/len(score_fields)
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Period = self.Year+"-"+self.Quarter
#         super(PartsAssessmentSelf,self).save(*args,**kwargs)


# class PartsAssessmentManager(models.Model):
#     Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
#     Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
#     Calls_In_Month = models.FloatField(default=0)
#     Quotations = models.FloatField(default=0)
#     Unit_Sales = models.FloatField(default=0)
#     Order_Loss_Report = models.FloatField(default=0)
#     Coverage = models.FloatField(default=0)
#     Product_Knowledge = models.FloatField(default=0)
#     Synergy_Sales = models.FloatField(default=0)
#     Service_Parts_Business = models.FloatField(default=0)
#     Marketing_Activities = models.FloatField(default=0)
#     Google_Sheet_Updation = models.FloatField(default=0)
#     Revenue = models.FloatField(default=0)
#     Collections = models.FloatField(default=0)
#     Inventory = models.FloatField(default=0)
#     Customer_Retention = models.FloatField(default=0)
#     Total_Expenses_Incurred = models.FloatField(default=0)
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         score_fields=[
#             self.Calls_In_Month, self.Quotations, self.Unit_Sales,
#             self.Order_Loss_Report, self.Coverage,self.Product_Knowledge,self.Synergy_Sales,
#             self.Service_Parts_Business, self.Marketing_Activities, self.Google_Sheet_Updation,self.Revenue,
#             self.Collections,self.Inventory,self.Customer_Retention,self.Total_Expenses_Incurred
#         ]
#         self.Avg_Score = sum(score_fields)/len(score_fields)
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Period = self.Year+"-"+self.Quarter
#         super(PartsAssessmentManager,self).save(*args,**kwargs)


# class SalesAssessmentSelf(models.Model):
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
#     Calls_In_Month = models.FloatField(default=0)
#     Quotations = models.FloatField(default=0)
#     Unit_Sales = models.FloatField(default=0)
#     Order_Loss_Report = models.FloatField(default=0)
#     Coverage = models.FloatField(default=0)
#     Product_knowledge = models.FloatField(default=0)
#     Synergy_Sales = models.FloatField(default=0)
#     Service_Parts_Business = models.FloatField(default=0)
#     Marketing_Activities = models.FloatField(default=0)
#     New_Customers = models.FloatField(default=0)
#     Quotation_Conversion = models.FloatField(default=0)
#     Google_Sheet_Updation = models.FloatField(default=0)
#     Revenue = models.FloatField(default=0)
#     Collections = models.FloatField(default=0)
#     Inventory = models.FloatField(default=0)
#     Customer_Retention = models.FloatField(default=0)
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         score_fields=[
#             self.Calls_In_Month, self.Quotations, self.Unit_Sales,
#             self.Order_Loss_Report, self.Coverage,self.Product_knowledge,self.Synergy_Sales,
#             self.Service_Parts_Business, self.Marketing_Activities, self.New_Customers,self.Quotation_Conversion,
#             self.Google_Sheet_Updation,self.Revenue,self.Collections,self.Inventory,
#             self.Customer_Retention
#         ]
#         self.Avg_Score = sum(score_fields)/len(score_fields)
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Period = self.Year+"-"+self.Quarter
#         super(SalesAssessmentSelf,self).save(*args,**kwargs)


# class SalesAssessmentManager(models.Model):
#     Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
#     Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Employee_Name = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default = date.today)
#     Month = models.CharField(max_length=100,null=True,blank=True)
#     Year = models.BigIntegerField(null=True,blank=True)
#     Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
#     Calls_In_Month = models.FloatField(default=0)
#     Quotations = models.FloatField(default=0)
#     Unit_Sales = models.FloatField(default=0)
#     Order_Loss_Report = models.FloatField(default=0)
#     Coverage = models.FloatField(default=0)
#     Product_knowledge = models.FloatField(default=0)
#     Synergy_Sales = models.FloatField(default=0)
#     Service_Parts_Business = models.FloatField(default=0)
#     Marketing_Activities = models.FloatField(default=0)
#     New_Customers = models.FloatField(default=0)
#     Quotation_Conversion = models.FloatField(default=0)
#     Google_Sheet_Updation = models.FloatField(default=0)
#     Revenue = models.FloatField(default=0)
#     Collections = models.FloatField(default=0)
#     Inventory = models.FloatField(default=0)
#     Customer_Retention = models.FloatField(default=0)
#     Quarter = models.CharField(max_length=100,null=True,blank=True)
#     Period = models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         score_fields=[
#             self.Calls_In_Month, self.Quotations, self.Unit_Sales,
#             self.Order_Loss_Report, self.Coverage,self.Product_knowledge,self.Synergy_Sales,
#             self.Service_Parts_Business, self.Marketing_Activities, self.New_Customers,self.Quotation_Conversion,
#             self.Google_Sheet_Updation,self.Revenue,self.Collections,self.Inventory,
#             self.Customer_Retention
#         ]
#         self.Avg_Score = sum(score_fields)/len(score_fields)
#         if self.Date:
#             self.Month = self.Date.strftime('%B')
#             self.Year = self.Date.strftime('%Y')
#         if self.Month == "January"or"February"or"March":
#             self.Quarter = "Q1"
#         if self.Month == "April" or  "May" or "June":
#             self.Quarter = "Q2"
#         if self.Month == "July" or  "August" or "June":
#             self.Quarter = "Q3"
#         if self.Month == "October" or  "November" or "December":
#             self.Quarter = "Q4"
#         self.Period = self.Year+"-"+self.Quarter
#         super(SalesAssessmentManager,self).save(*args,**kwargs)

class ServiceAssessmentSelf(models.Model):
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Calls_In_Month = models.FloatField(default=0)
    Redo_Jobs = models.FloatField(default=0)
    Customer_Satisfaction = models.FloatField(default=0)
    Reports_Submission = models.FloatField(default=0)
    Technical_Knowledge = models.FloatField(default=0)
    Parts_recommendation = models.FloatField(default=0)
    Equipment_Enquiries = models.FloatField(default=0)
    AMCs_OH_Paidservices_PSD = models.FloatField(default=0)
    Claims_Per_Month = models.FloatField(default=0)
    Expenditure_Per_Month = models.FloatField(default=0)
    Google_Sheet_Updation = models.FloatField(default=0)
    Revenue = models.FloatField(default=0)
    Branch_Profitability = models.FloatField(default=0)
    Collections_Outstandings = models.FloatField(default=0)
    Inventory = models.FloatField(default=0)
    Paid_Services_Issues = models.FloatField(default=0)
    Major_Component = models.FloatField(default=0)
    Total_Expenses_Incurred = models.FloatField(default=0)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Total = models.FloatField(default=0)
    def save(self,*args,**kwargs):
        score_fields=[
            self.Calls_In_Month, self.Redo_Jobs, self.Customer_Satisfaction,
            self.Reports_Submission, self.Technical_Knowledge,self.Parts_recommendation,self.Equipment_Enquiries,
            self.Revenue, self.Branch_Profitability, self.Collections_Outstandings,self.Inventory,
            self.Paid_Services_Issues,self.Major_Component,self.Total_Expenses_Incurred,self.Google_Sheet_Updation,self.AMCs_OH_Paidservices_PSD,
            self.Claims_Per_Month,self.Expenditure_Per_Month
        ]
        self.Avg_Score = sum(score_fields)/len(score_fields)
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Period = self.Year+"-"+self.Quarter
        self.Total = (self.Customer_Satisfaction+self.Reports_Submission+self.Technical_Knowledge+self.Parts_recommendation+
        self.AMCs_OH_Paidservices_PSD+self.Google_Sheet_Updation+self.Revenue+self.Collections_Outstandings+self.Paid_Services_Issues)
        super(ServiceAssessmentSelf,self).save(*args,**kwargs)




class ServiceAssessmentManager(models.Model):
    Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
    Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Calls_In_Month = models.FloatField(default=0)
    Redo_Jobs = models.FloatField(default=0)
    Customer_Satisfaction = models.FloatField(default=0)
    Reports_Submission = models.FloatField(default=0)
    Technical_Knowledge = models.FloatField(default=0)
    Parts_recommendation = models.FloatField(default=0)
    Equipment_Enquiries = models.FloatField(default=0)
    AMCs_OH_Paidservices_PSD = models.FloatField(default=0)
    Claims_Per_Month = models.FloatField(default=0)
    Expenditure_Per_Month = models.FloatField(default=0)
    Google_Sheet_Updation = models.FloatField(default=0)
    Revenue = models.FloatField(default=0)
    Branch_Profitability = models.FloatField(default=0)
    Collections_Outstandings = models.FloatField(default=0)
    Inventory = models.FloatField(default=0)
    Paid_Services_Issues = models.FloatField(default=0)
    Major_Component = models.FloatField(default=0)
    Total_Expenses_Incurred = models.FloatField(default=0)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Total = models.FloatField(default=0)
    def save(self,*args,**kwargs):
        score_fields=[
            self.Calls_In_Month, self.Redo_Jobs, self.Customer_Satisfaction,
            self.Reports_Submission, self.Technical_Knowledge,self.Parts_recommendation,self.Equipment_Enquiries,
            self.Revenue, self.Branch_Profitability, self.Collections_Outstandings,self.Inventory,
            self.Paid_Services_Issues,self.Major_Component,self.Total_Expenses_Incurred,self.Google_Sheet_Updation,self.AMCs_OH_Paidservices_PSD,
            self.Claims_Per_Month,self.Expenditure_Per_Month
        ]
        self.Avg_Score = sum(score_fields)/len(score_fields)
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Period = self.Year+"-"+self.Quarter
        self.Total = (self.Customer_Satisfaction+self.Reports_Submission+self.Technical_Knowledge+self.Parts_recommendation+
        self.AMCs_OH_Paidservices_PSD+self.Google_Sheet_Updation+self.Revenue+self.Collections_Outstandings+self.Paid_Services_Issues)
        super(ServiceAssessmentManager,self).save(*args,**kwargs)


class PartsAssessmentSelf(models.Model):
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Calls_In_Month = models.FloatField(default=0)
    Quotations = models.FloatField(default=0)
    Unit_Sales = models.FloatField(default=0)
    Order_Loss_Report = models.FloatField(default=0)
    Coverage = models.FloatField(default=0)
    Product_Knowledge = models.FloatField(default=0)
    Synergy_Sales = models.FloatField(default=0)
    Service_Parts_Business = models.FloatField(default=0)
    Marketing_Activities = models.FloatField(default=0)
    Google_Sheet_Updation = models.FloatField(default=0)
    Revenue = models.FloatField(default=0)
    Collections = models.FloatField(default=0)
    Inventory = models.FloatField(default=0)
    Customer_Retention = models.FloatField(default=0)
    Total_Expenses_Incurred = models.FloatField(default=0)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Total = models.FloatField(default=0)
    def save(self,*args,**kwargs):
        score_fields=[
            self.Calls_In_Month, self.Quotations, self.Unit_Sales,
            self.Order_Loss_Report, self.Coverage,self.Product_Knowledge,self.Synergy_Sales,
            self.Service_Parts_Business, self.Marketing_Activities, self.Google_Sheet_Updation,self.Revenue,
            self.Collections,self.Inventory,self.Customer_Retention,self.Total_Expenses_Incurred
        ]
        self.Avg_Score = sum(score_fields)/len(score_fields)
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Period = self.Year+"-"+self.Quarter
        self.Total=(self.Order_Loss_Report+self.Product_Knowledge+self.Synergy_Sales+self.Service_Parts_Business+
                    self.Marketing_Activities+self.Google_Sheet_Updation+self.Revenue+self.Collections+self.Customer_Retention)
        super(PartsAssessmentSelf,self).save(*args,**kwargs)


class PartsAssessmentManager(models.Model):
    Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
    Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Calls_In_Month = models.FloatField(default=0)
    Quotations = models.FloatField(default=0)
    Unit_Sales = models.FloatField(default=0)
    Order_Loss_Report = models.FloatField(default=0)
    Coverage = models.FloatField(default=0)
    Product_Knowledge = models.FloatField(default=0)
    Synergy_Sales = models.FloatField(default=0)
    Service_Parts_Business = models.FloatField(default=0)
    Marketing_Activities = models.FloatField(default=0)
    Google_Sheet_Updation = models.FloatField(default=0)
    Revenue = models.FloatField(default=0)
    Collections = models.FloatField(default=0)
    Inventory = models.FloatField(default=0)
    Customer_Retention = models.FloatField(default=0)
    Total_Expenses_Incurred = models.FloatField(default=0)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Total = models.FloatField(default=0)
    def save(self,*args,**kwargs):
        score_fields=[
            self.Calls_In_Month, self.Quotations, self.Unit_Sales,
            self.Order_Loss_Report, self.Coverage,self.Product_Knowledge,self.Synergy_Sales,
            self.Service_Parts_Business, self.Marketing_Activities, self.Google_Sheet_Updation,self.Revenue,
            self.Collections,self.Inventory,self.Customer_Retention,self.Total_Expenses_Incurred
        ]
        self.Avg_Score = sum(score_fields)/len(score_fields)
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Period = self.Year+"-"+self.Quarter
        self.Total=(self.Order_Loss_Report+self.Product_Knowledge+self.Synergy_Sales+self.Service_Parts_Business+
                    self.Marketing_Activities+self.Google_Sheet_Updation+self.Revenue+self.Collections+self.Customer_Retention)
        super(PartsAssessmentManager,self).save(*args,**kwargs)


class SalesAssessmentSelf(models.Model):
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Calls_In_Month = models.FloatField(default=0)
    Quotations = models.FloatField(default=0)
    Unit_Sales = models.FloatField(default=0)
    Order_Loss_Report = models.FloatField(default=0)
    Coverage = models.FloatField(default=0)
    Product_knowledge = models.FloatField(default=0)
    Synergy_Sales = models.FloatField(default=0)
    Service_Parts_Business = models.FloatField(default=0)
    Marketing_Activities = models.FloatField(default=0)
    New_Customers = models.FloatField(default=0)
    Quotation_Conversion = models.FloatField(default=0)
    Google_Sheet_Updation = models.FloatField(default=0)
    Revenue = models.FloatField(default=0)
    Collections = models.FloatField(default=0)
    Inventory = models.FloatField(default=0)
    Customer_Retention = models.FloatField(default=0)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Total_Expenses_Incurred = models.FloatField(default=0)
    Total = models.FloatField(default=0)
    def save(self,*args,**kwargs):
        score_fields=[
            self.Calls_In_Month, self.Quotations, self.Unit_Sales,
            self.Order_Loss_Report, self.Coverage,self.Product_knowledge,self.Synergy_Sales,
            self.Service_Parts_Business, self.Marketing_Activities, self.New_Customers,self.Quotation_Conversion,
            self.Google_Sheet_Updation,self.Revenue,self.Collections,self.Inventory,
            self.Customer_Retention
        ]
        self.Avg_Score = sum(score_fields)/len(score_fields)
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Period = self.Year+"-"+self.Quarter
        self.Total = (self.Order_Loss_Report+self.Product_knowledge+self.Synergy_Sales+self.Marketing_Activities+
                      self.New_Customers+self.Google_Sheet_Updation+self.Revenue+self.Collections+self.Customer_Retention)
        super(SalesAssessmentSelf,self).save(*args,**kwargs)


class SalesAssessmentManager(models.Model):
    Selected_Employee = models.CharField(max_length=100,null=True,blank=True)
    Selected_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Employee_Name = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Avg_Score = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    Calls_In_Month = models.FloatField(default=0)
    Quotations = models.FloatField(default=0)
    Unit_Sales = models.FloatField(default=0)
    Order_Loss_Report = models.FloatField(default=0)
    Coverage = models.FloatField(default=0)
    Product_knowledge = models.FloatField(default=0)
    Synergy_Sales = models.FloatField(default=0)
    Service_Parts_Business = models.FloatField(default=0)
    Marketing_Activities = models.FloatField(default=0)
    New_Customers = models.FloatField(default=0)
    Quotation_Conversion = models.FloatField(default=0)
    Google_Sheet_Updation = models.FloatField(default=0)
    Revenue = models.FloatField(default=0)
    Collections = models.FloatField(default=0)
    Inventory = models.FloatField(default=0)
    Customer_Retention = models.FloatField(default=0)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Total_Expenses_Incurred = models.FloatField(default=0)
    Total = models.FloatField(default=0)
    def save(self,*args,**kwargs):
        score_fields=[
            self.Calls_In_Month, self.Quotations, self.Unit_Sales,
            self.Order_Loss_Report, self.Coverage,self.Product_knowledge,self.Synergy_Sales,
            self.Service_Parts_Business, self.Marketing_Activities, self.New_Customers,self.Quotation_Conversion,
            self.Google_Sheet_Updation,self.Revenue,self.Collections,self.Inventory,
            self.Customer_Retention
        ]
        self.Avg_Score = sum(score_fields)/len(score_fields)
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.strftime('%Y')
        if self.Month == "January"or"February"or"March":
            self.Quarter = "Q1"
        if self.Month == "April" or  "May" or "June":
            self.Quarter = "Q2"
        if self.Month == "July" or  "August" or "June":
            self.Quarter = "Q3"
        if self.Month == "October" or  "November" or "December":
            self.Quarter = "Q4"
        self.Period = self.Year+"-"+self.Quarter
        self.Total = (self.Order_Loss_Report+self.Product_knowledge+self.Synergy_Sales+self.Marketing_Activities+
                      self.New_Customers+self.Google_Sheet_Updation+self.Revenue+self.Collections+self.Customer_Retention)
        super(SalesAssessmentManager,self).save(*args,**kwargs)


class Master_BH_Details(models.Model):
    Division = models.CharField(max_length=100)
    Branch = models.JSONField(default=list)
    Business_Head_Name = models.CharField(max_length=100)
    Business_Head_No = models.CharField(max_length=100)



import uuid

class Notices(models.Model):
    Notice_ID = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    Date = models.DateTimeField(auto_now_add=True)
    Title = models.CharField(max_length=100, null=True, blank=True)
    Description = models.TextField()
    Status = models.CharField(max_length=100, default='Active')
    Holder= models.CharField(max_length=100, null=True, blank=True)
    def save(self, *args, **kwargs):
        office_info = EmployeeAuth.objects.filter(emp_id=self.Holder).last()
        if self.Status == 'Active':
            employees = EmployeeAuth.objects.all().exclude(emp_id=self.Holder).exclude(Emp_Status='In Active')
            for employee in employees:
                notification = Notifications(
                    Emp_No=office_info.emp_id,  
                    Emp_Name=office_info.name,  
                    Assigned_Emp_No=employee.emp_id,  
                    Assigned_Emp_Name=employee.name,  
                    Table_Name='Notices',
                    Remarks= self.Title  
                )
                notification.save()  
                
        super().save(*args, **kwargs)


class Assistant_Group(models.Model):
    Create_by = models.CharField(max_length=100,null=True,blank=True)
    Members = models.JSONField(default=list)
    Convo=models.JSONField(default=list)
    Group_Name= models.CharField(max_length=100,null=True,blank=True)
    Group_id= models.CharField(max_length=100,null=True,blank=True)
    def add_message(self, sender_id, message_content):
        message = {
            'sender': sender_id,
            'message': message_content,
            'timestamp': timezone.now().isoformat()  # Store the timestamp
        }
        self.Convo.append(message)
        self.save()
        
    def save(self, *args, **kwargs):
        is_new = not self.pk
        if self.Convo:
            last_message = self.Convo[-1]
            if 'timestamp' not in last_message:
                last_message['timestamp'] = timezone.now().isoformat()


            message_sender = last_message.get('sender')


        if is_new and not self.Convo:
            # Send notifications to all members except Create_by
            for member in self.Members:
                if member != self.Create_by:
                    off_info_member = EmployeeAuth.objects.filter(emp_id=member).last()
                    off_info_creator = EmployeeAuth.objects.filter(emp_id=self.Create_by).last()
                   
                    Notifications.objects.create(
                        Emp_No=self.Create_by,
                        Emp_Name=off_info_creator.name,
                        Assigned_Emp_No=member,
                        Assigned_Emp_Name=off_info_member.name,
                        Table_Name='Chatapp'
                    )
        elif self.Convo:
            # Send notifications to all members except the sender
            for member in self.Members:
                if member != message_sender:
                    off_info_member = EmployeeAuth.objects.filter(emp_id=member).last()
                    off_info_sender = EmployeeAuth.objects.filter(emp_id=message_sender).last()
                   
                    Notifications.objects.create(
                        Emp_No=message_sender,
                        Emp_Name=off_info_sender.name,
                        Assigned_Emp_No=member,
                        Assigned_Emp_Name=off_info_member.name,
                        Table_Name=self.Group_Name
                    )
        super().save(*args, **kwargs)


class Master_Lead_From(models.Model):
    Lead_From=models.CharField(max_length=100,null=True,blank=True)
    

class Home_Images(models.Model):
    Image_Type = models.CharField(max_length=100,null=True,blank=True)
    Image = models.ImageField(upload_to='Homeimages/',null=True)


# class Sspl_Visit(models.Model):
#     Visit_Date = models.DateField(null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Visit_No = models.CharField(max_length=100,null=True,blank=True)
#     Cummins_ID = models.CharField(max_length=100,null=True,blank=True)
#     Se_Name = models.CharField(max_length=100,null=True,blank=True)
#     ESN_Alternator = models.CharField(max_length=100,null=True,blank=True)
#     Customer_Name = models.CharField(max_length=100,null=True,blank=True)
#     SON = models.CharField(max_length=100,null=True,blank=True)
#     Appointment_Number = models.CharField(max_length=100,null=True,blank=True)
#     SON_Date_Open = models.DateField(null=True,blank=True)
#     SON_Date_Close = models.DateField(null=True,blank=True)
#     SR_Type = models.CharField(max_length=100,null=True,blank=True)
#     Distance = models.BigIntegerField(null=True,blank=True)
#     Longitude = models.CharField(max_length=100,null=True,blank=True)
#     Latitude = models.CharField(max_length=100,null=True,blank=True)
#     Lead_Type = models.CharField(max_length=100,null=True,blank=True)
#     Lead_If_Yes = models.CharField(max_length=100,null=True,blank=True)
#     Claim_Number = models.CharField(max_length=100,null=True,blank=True)
#     Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
#     Credit_Note = models.CharField(max_length=100,null=True,blank=True)
#     Type_Of_Complaints = models.CharField(max_length=100,null=True,blank=True)
#     Attachment = models.ImageField(upload_to='SSplimages/',null=True,blank=True)
#     visit_marker = models.CharField(max_length=100,null=True,blank=True)
#     Initial_Latitude = models.CharField(max_length=100,null=True,blank=True)
#     Initial_Longitude = models.CharField(max_length=100,null=True,blank=True)
#     class Meta:
#         unique_together = ('Emp_No', 'Visit_Date', 'SON')
#     def save(self,*args,**kwargs):
#         if self.Visit_Date and self.Se_Name:
#             count=Sspl_Visit.objects.filter(Visit_Date=self.Visit_Date,Se_Name=self.Se_Name).count()
#             self.Visit_No = f'{self.Se_Name}-v{count+1}'
#         if 'v1' in self.Visit_No:
#             self.visit_marker=1
#         else:
#             self.visit_marker=0
#         if self.visit_marker == 1:
#             self.Initial_Latitude = 17.436866
#             self.Initial_Longitude = 78.446416
#         else:
#             previous_visit = Sspl_Visit.objects.filter(Se_Name=self.Se_Name, Visit_Date=self.Visit_Date).exclude(id=self.id).order_by('-id').first()
#             if previous_visit:
#                 self.Initial_Latitude = previous_visit.Latitude if previous_visit.Latitude else '17.436866'
#                 self.Initial_Longitude = previous_visit.Longitude if previous_visit.Longitude else '78.446416'
#         super().save(*args,**kwargs)

# class Sspl_Visit(models.Model):
#     Visit_Date = models.DateField(null=True,blank=True)
#     visit = models.CharField(max_length=100,null=True,blank=True)
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Visit_No = models.CharField(max_length=100,null=True,blank=True)
#     Cummins_ID = models.CharField(max_length=100,null=True,blank=True)
#     Se_Name = models.CharField(max_length=100,null=True,blank=True)
#     ESN_Alternator = models.CharField(max_length=100,null=True,blank=True)
#     Customer_Name = models.CharField(max_length=100,null=True,blank=True)
#     SON = models.CharField(max_length=100,null=True,blank=True)
#     Appointment_Number = models.CharField(max_length=100,null=True,blank=True)
#     SON_Date_Open = models.DateField(null=True,blank=True)
#     SON_Date_Close = models.DateField(null=True,blank=True)
#     SR_Type = models.CharField(max_length=100,null=True,blank=True)
#     Distance = models.BigIntegerField(null=True,blank=True)
#     Longitude = models.CharField(max_length=100,null=True,blank=True)
#     Latitude = models.CharField(max_length=100,null=True,blank=True)
#     Lead_Type = models.CharField(max_length=100,null=True,blank=True)
#     Lead_If_Yes = models.CharField(max_length=100,null=True,blank=True)
#     Claim_Number = models.CharField(max_length=100,null=True,blank=True)
#     Claim_Amount = models.BigIntegerField(null=True,blank=True)
#     Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
#     Invoice_Amount = models.BigIntegerField(null=True,blank=True)
#     Credit_Note = models.CharField(max_length=100,null=True,blank=True)
#     Credit_Note_Amount = models.BigIntegerField(null=True,blank=True)
#     Type_Of_Complaints = models.CharField(max_length=100,null=True,blank=True)
#     Attachment1 = models.ImageField(upload_to='SSplimages/',null=True,blank=True)
#     Attachment2 = models.ImageField(upload_to='SSplimages/',null=True,blank=True)
#     Attachment3 = models.ImageField(upload_to='SSplimages/',null=True,blank=True)
#     Attachment1_Name = models.CharField(max_length=100,null=True,blank=True)
#     Attachment2_Name = models.CharField(max_length=100,null=True,blank=True)
#     Attachment3_Name = models.CharField(max_length=100,null=True,blank=True)
#     visit_marker = models.CharField(max_length=100,null=True,blank=True)
#     Initial_Latitude = models.CharField(max_length=100,null=True,blank=True)
#     Initial_Longitude = models.CharField(max_length=100,null=True,blank=True)
#     class Meta:
#         unique_together = ('Emp_No', 'Visit_Date', 'SON')
#     def save(self,*args,**kwargs):
#         if self.Visit_Date and self.Se_Name:
#             count=Sspl_Visit.objects.filter(Visit_Date=self.Visit_Date,Se_Name=self.Se_Name).count()
#             self.Visit_No = f'{self.Se_Name}-v{count+1}'
#         if 'v1' in self.Visit_No:
#             self.visit_marker=1
#         else:
#             self.visit_marker=0
#         if self.visit_marker == 1:
#             self.Initial_Latitude = 17.436866
#             self.Initial_Longitude = 78.446416
#         else:
#             previous_visit = Sspl_Visit.objects.filter(Se_Name=self.Se_Name, Visit_Date=self.Visit_Date).exclude(id=self.id).order_by('-id').first()
#             if previous_visit:
#                 self.Initial_Latitude = previous_visit.Latitude if previous_visit.Latitude else '17.436866'
#                 self.Initial_Longitude = previous_visit.Longitude if previous_visit.Longitude else '78.446416'
#         if not self.visit:
#             latest_sales = Sspl_Visit.objects.filter(Emp_No=self.Emp_No).order_by('-visit').first()
#             if latest_sales and '-' in latest_sales.visit:
#                 visit_parts = latest_sales.visit.split('-')
#                 if len(visit_parts) == 3:
#                     last_visit_year, last_visit_month, last_visit_number = visit_parts
#                     last_visit_number = int(last_visit_number) + 1
#                 else:
#                     last_visit_number = 1
#             else:
#                 last_visit_number = 1
#         visit_year = self.Visit_Date.year
#         visit_month = self.Visit_Date.month
#         self.visit = f"v{visit_year}-{visit_month:02}-{last_visit_number:04}"
#         super().save(*args,**kwargs)

#import mpu

class Sspl_Visit(models.Model):
    Visit_Date = models.DateTimeField(null=True,blank=True)
    visit = models.CharField(max_length=100,null=True,blank=True)
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Visit_No = models.CharField(max_length=100,null=True,blank=True)
    Cummins_ID = models.CharField(max_length=100,null=True,blank=True)
    Se_Name = models.CharField(max_length=100,null=True,blank=True)
    ESN_Alternator = models.CharField(max_length=100,null=True,blank=True)
    Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    SON = models.CharField(max_length=100,null=True,blank=True)
    Appointment_Number = models.CharField(max_length=100,null=True,blank=True)
    SON_Date_Open = models.DateTimeField(null=True,blank=True)
    SON_Date_Close = models.DateTimeField(null=True,blank=True)
    SR_Type = models.CharField(max_length=100,null=True,blank=True)
    Distance = models.FloatField(null=True, blank=True)
    Manual_Distance = models.FloatField(null=True,blank=True)
    Longitude = models.CharField(max_length=100,null=True,blank=True)
    Latitude = models.CharField(max_length=100,null=True,blank=True)
    Lead_Type = models.CharField(max_length=100,null=True,blank=True)
    Lead_If_Yes = models.JSONField(default=list)
    # Claim_Number = models.CharField(max_length=100,null=True,blank=True)
    # Claim_Amount = models.BigIntegerField(null=True,blank=True)
    # Invoice_Number = models.CharField(max_length=100,null=True,blank=True)
    # Invoice_Amount = models.BigIntegerField(null=True,blank=True)
    # Credit_Note = models.CharField(max_length=100,null=True,blank=True)
    # Credit_Note_Amount = models.BigIntegerField(null=True,blank=True)
    Type_Of_Complaints = models.CharField(max_length=100,null=True,blank=True)
    Attachment1 = models.FileField(upload_to='SSplimages/',null=True,blank=True)
    Attachment2 = models.FileField(upload_to='SSplimages/',null=True,blank=True)
    Attachment3 = models.FileField(upload_to='SSplimages/',null=True,blank=True)
    Attachment1_Name = models.CharField(max_length=100,null=True,blank=True)
    Attachment2_Name = models.CharField(max_length=100,null=True,blank=True)
    Attachment3_Name = models.CharField(max_length=100,null=True,blank=True)
    visit_marker = models.CharField(max_length=100,null=True,blank=True)
    Initial_Latitude = models.CharField(max_length=100,null=True,blank=True)
    Initial_Longitude = models.CharField(max_length=100,null=True,blank=True)
    Machine_Model= models.CharField(max_length=100,null=True,blank=True) 
    Operator_Remarks= models.CharField(max_length=100,null=True,blank=True)
    class Meta:
        unique_together = ('Emp_No', 'Visit_Date', 'SON')
    def save(self, *args, **kwargs):
        is_update = self.pk is not None
        
        if not is_update:  
            if self.Visit_Date and self.Se_Name:
                count = Sspl_Visit.objects.filter(Visit_Date=self.Visit_Date, Se_Name=self.Se_Name).count()
                self.Visit_No = f'{self.Se_Name}-v{count + 1}'
            
            # if 'v1' in self.Visit_No:
            #     self.visit_marker = 1
            # else:
            self.visit_marker = 0
            if self.visit_marker == 1:
                if not self.Initial_Latitude:
                    self.Initial_Latitude = '17.436866'
                if not self.Initial_Longitude:
                    self.Initial_Longitude = '78.446416'
            else:
                if not self.Initial_Latitude or not self.Initial_Longitude:
                    previous_visit = Sspl_Visit.objects.filter(Se_Name=self.Se_Name, Visit_Date=self.Visit_Date).exclude(id=self.id).order_by('-id').first()
                    if previous_visit:
                        self.Initial_Latitude = self.Initial_Latitude or previous_visit.Latitude or '17.436866'
                        self.Initial_Longitude = self.Initial_Longitude or previous_visit.Longitude or '78.446416'
            
            last_visit_number = 1  
            if not self.visit:
                latest_sales = Sspl_Visit.objects.filter(Emp_No=self.Emp_No).order_by('-visit').first()
                if latest_sales and '-' in latest_sales.visit:
                    visit_parts = latest_sales.visit.split('-')
                    if len(visit_parts) == 3:
                        last_visit_year, last_visit_month, last_visit_number = visit_parts
                        last_visit_number = int(last_visit_number) + 1
                    else:
                        last_visit_number = 1

            visit_year = self.Visit_Date.year
            visit_month = self.Visit_Date.month
            self.visit = f"v{visit_year}-{visit_month:02}-{last_visit_number:04}"

        
        if self.Latitude and self.Longitude and self.Initial_Latitude and self.Initial_Longitude:
            lat1 = float(self.Initial_Latitude)
            lon1 = float(self.Initial_Longitude)
            lat2 = float(self.Latitude)
            lon2 = float(self.Longitude)

            dist = mpu.haversine_distance((lat1, lon1), (lat2, lon2))
            self.Distance = round(dist, 2)
            self.Distance += round(self.Distance * 0.20, 2)
        
        super().save(*args, **kwargs)


class Master_Type_Of_Complaints(models.Model):
    Type_Of_Complaints = models.CharField(max_length=100,null=True,blank=True)
class Master_Sr_Type(models.Model):
    Sr_Type = models.CharField(max_length=100,null=True,blank=True)
class Master_Lead_Type_SSPL(models.Model):
    Lead_Type = models.CharField(max_length=100,null=True,blank=True)
class Master_Lead_If_Yes(models.Model):
    Lead_If_Yes = models.CharField(max_length=100,null=True,blank=True)   


class Interview_Temp(models.Model):
    Interview_For_Position = models.CharField(max_length = 100, null = True,blank = True)
    Candidate_Name = models.CharField(max_length = 100)
    Desig_Deprt = models.CharField(max_length = 100,null = True,blank = True)
    Interview1_Date = models.JSONField(null = True)
    Interview2_Date = models.JSONField( null=True)
    Location = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer1_Names = models.JSONField( null=True)
    Desig_Deprt1 = models.JSONField( null=True)
    Interviewer2_Names =models.JSONField( null=True)
    Desig_Deprt2 =models.JSONField( null=True)
    Interview1_Times =models.JSONField( null=True)
    Interview2_Times =models.JSONField( null=True)
    Interviewer1_Ava_Dates =models.JSONField( null=True)
    Interviewer2_Ava_Dates =models.JSONField( null=True)
    Interviewer1_Emp_No = models.JSONField( null=True)
    Interviewer2_Emp_No = models.JSONField( null=True)
    Status=models.CharField(max_length = 100,null = True,blank = True)
    Date=models.DateField(default=date.today)
    Can_ID=models.CharField(max_length = 100,null = True,blank = True)
    
    
# class OtherClaims(models.Model):
#     Emp_No = models.CharField(max_length=100, null=True, blank=True)
#     Company = models.CharField(max_length=100, null=True, blank=True)
#     Company_Address = models.CharField(max_length=100, null=True, blank=True)
#     Claim_Type = models.CharField(max_length=100, default="Journal Type")
#     Division = models.CharField(max_length=100, default=default_office_Division)
#     Voucher_No = models.CharField(max_length=100, null=True, blank=True)
#     Date = models.DateField(default=date.today)
#     Debit_Description = models.CharField(max_length=255, null=True, blank=True)
#     Debit_Amount = models.BigIntegerField(null=True, blank=True)
#     Paid_By = models.CharField(max_length=100, null=True, blank=True)
#     Cash_Cheque_No = models.CharField(max_length=100, null=True, blank=True)
#     Rupees = models.CharField(max_length=100, null=True, blank=True)
#     Total_Rupees = models.BigIntegerField(null=True, blank=True)
#     Academic_Year = models.BigIntegerField(null=True, blank=True)
#     Level1_Name=models.CharField(max_length=100, null=True, blank=True)
#     Level2_Name=models.CharField(max_length=100, null=True, blank=True)
#     Level3_Name=models.CharField(max_length=100, null=True, blank=True)
#     Level4_Name=models.CharField(max_length=100, null=True, blank=True)
#     Level1_Status=models.CharField(max_length=100, null=True, blank=True)
#     Level2_Status=models.CharField(max_length=100, null=True, blank=True)
#     Level3_Status=models.CharField(max_length=100, null=True, blank=True)
#     Level4_Status=models.CharField(max_length=100, null=True, blank=True)
#     Branch=models.CharField(max_length=100, null=True, blank=True)
#     Other_Claim_image = models.FileField(upload_to='ClaimsImages/')
#     Level_Amount_Changes = models.JSONField(default=list)
#     Level_Remarks = models.JSONField(default=list)
#     Approvals_Timelines=models.JSONField(null=True,blank=True)
#     Payment_Type=models.CharField(max_length=100, null=True, blank=True)
#     Paid_To=models.CharField(max_length=100, null=True, blank=True)
#     Transfer_Names=models.CharField(max_length=100, null=True, blank=True)
#     OtherClaims_Voucher_No = models.CharField(max_length=100,null=True,blank=True)
#     OtherClaims_Voucher_Date= models.DateField(null=True,blank=True)
#     Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
#     UTR_No= models.CharField(max_length=100,null=True,blank=True)
#     Statement=models.CharField(max_length=100,null=True,blank=True)
#     Created_At=models.CharField(max_length=100,null=True,blank=True)

#     def save(self, *args, **kwargs):            
#         if self.Date.month >= 4:
#             self.Academic_Year = int(f'{self.Date.year % 100}{(self.Date.year + 1) % 100}')
#         else:
#             self.Academic_Year = int(f'{(self.Date.year - 1) % 100}{self.Date.year % 100}')

#         Type = "JC" if self.Claim_Type == "Journal Type" else ""
#         branch_codes=Master_Branch.objects.filter(Branch_Name=self.Branch).first()
#         if branch_codes:
#             Brnh = branch_codes.Branch
#         else:
#             Brnh = ""
#         # branch_codes = {
#         #     "Hyderabad South":"HYS","Hyderabad North":"HYN","Uppal":"UPL",
#         #     "Pedda Amberpet":"PAB","Khammam":"KHM","Karimnagar":"KRM","Nizambad":"NZB",
#         #     "Vijayawada":"VJA","Chimakurthy":"CMK","Kakinada":"KKD","Rajamahendravaram":"RJY",
#         #     "Kadapa":"KDP","Anantapur":"ATP","Warangal":"WGL","Balanagar":"BLN","Visakhapatnam":"VSP",
#         #     "Nellore":"NLR","Hyderabad":"HYD","Barkatpura":"BKP"
#         # }
#         # Brnh = branch_codes.get(self.Branch,"")

#         # Determine the division code
#         company_division = Master_Company_Division.objects.filter(Company_Division=self.Division).first()
#         if company_division:
#             Div = company_division.Division_Code
#             self.Company=company_division.Company_Name
#         else:
#             Div = ""
#             self.Company=""
#         # division_codes = list(Master_Company_Division.objects.values_list('Division_Code', flat=True))
#         # # division_codes = {
#         # #     "Epiroc": "EI", "Acil": "AC", "Shell": "SH", "LNT": "LT",
#         # #     "Komatsu": "KM", "OM": "OM", "IT": "IT", "Almanord": "AL",
#         # #     "Tanishq": "TA", "Cummins": "CU"
#         # # }
#         # Div = division_codes.get(self.Division, "")
#         if not self.pk:
#             count = OtherClaims.objects.count() + 1
#             formatted_count = f'{count:04}'
#             self.Voucher_No = f'{Type}{Div}{Brnh}{self.Academic_Year}{formatted_count}'
#         if self.Level1_Name is None:
#             otherclaims_approval = Master_Approvals.objects.filter(Emp_No=self.Emp_No).first()
#             # print(otherclaims_approval)
#             if otherclaims_approval:
#                     if otherclaims_approval.Otherclaims_Approval:
#                         level1_approval = Master_Approvals.objects.filter(
#                             Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level1"),
#                             Status='Active'
#                         ).first()
#                         # print(level1_approval)
#                         self.Level1_Name = level1_approval.Emp_Name if level1_approval else None
#                     if not self.Level1_Name:
#                         self.Level1_Name = "NA"
#                         self.Level1_Status = "NA"
#                     if self.Level1_Name == "NA":
#                         if otherclaims_approval.Otherclaims_Approval:
#                             level2_approval = Master_Approvals.objects.filter(
#                                 Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level2"),
#                                 Status='Active'
#                             ).first()
#                             self.Level2_Name = level2_approval.Emp_Name if level2_approval else None
#                         if not self.Level2_Name:
#                             self.Level2_Name = "NA"
#                             self.Level2_Status = "NA"
#                     if self.Level2_Name == "NA":
#                         if otherclaims_approval.Otherclaims_Approval:
#                             level3_approval = Master_Approvals.objects.filter(
#                                 Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level3"),
#                                 Status='Active'
#                             ).first()
#                             self.Level3_Name = level3_approval.Emp_Name if level3_approval else None
#                         if not self.Level3_Name:
#                             self.Level3_Name = "NA"
#                             self.Level3_Status = "NA"
#                     if self.Level3_Name == "NA":
#                         if otherclaims_approval.Otherclaims_Approval:
#                             level4_approval = Master_Approvals.objects.filter(
#                                 Emp_Name=otherclaims_approval.Otherclaims_Approval.get("Level4"),
#                                 Status='Active'
#                             ).first()
#                             self.Level4_Name = level4_approval.Emp_Name if level4_approval else None
#                         if not self.Level4_Name:
#                             self.Level4_Name = "NA"
#                             self.Level4_Status = "NA"
#             else:
#                 pass
#         super().save(*args, **kwargs)

class Master_Claim_Levels(models.Model):
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Level = models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.JSONField(default=list)
    Company=models.CharField(max_length=100,null=True,blank=True)



class Interview_Form1(models.Model):
    Candidate_ID = models.CharField(max_length = 100)
    Interview_For_Position = models.CharField(max_length = 100, null = True,blank = True)
    Candidate_Name = models.CharField(max_length = 100)
    Desig_Deprt = models.CharField(max_length = 100,null = True,blank = True)
    Interview1_Date = models.DateTimeField(null = True)
    Interview2_Date = models.DateTimeField( null=True)
    Location = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Name1 = models.CharField(max_length = 100,null = True,blank = True)
    Desig_Deprt1 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Name2 = models.CharField(max_length = 100,null = True,blank = True)
    Desig_Deprt2 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Name3 = models.CharField(max_length = 100,null = True,blank = True)
    Desig_Deprt3 = models.CharField(max_length = 100,null = True,blank = True)
    Qualification_R = models.FloatField(default=0)
    Job_knowledge_R = models.FloatField(default=0)
    Experience_Profile_R = models.FloatField(default=0)
    Consistency_in_changing_jobs_R = models.FloatField(default=0)
    Functional_knowledge_R = models.FloatField(default=0)
    Attitude_towards_learning_R = models.FloatField(default=0)
    Confidence_level_R = models.FloatField(default=0)
    Clarity_of_thought_R = models.FloatField(default=0)
    Presentation_skills_R = models.FloatField(default=0)
    Communication_skills_R = models.FloatField(default=0)
    Analytical_skills_R =  models.FloatField(default=0)
    Logical_reasoning_R = models.FloatField(default=0)
    Openness_R = models.FloatField(default=0)
    Personality_apperance_R = models.FloatField(default=0)
    Overall_Rating_Avg = models.FloatField(null = True,blank = True)
    Joining_time_required = models.CharField(max_length = 100,blank = True)
    Present_CTC = models.CharField(max_length = 100,blank = True)
    Expected_CTC = models.CharField(max_length = 100,blank = True)
    Other_Comments_Any = models.CharField(max_length = 100,blank = True)
    Interview_Completed = models.CharField(max_length=100,default="no")
    Interview_Status = models.CharField(max_length=100,default="pending")
    Interview_Cancelled = models.BooleanField(default=False)
    Interviewer_Emp1 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Emp2 = models.CharField(max_length = 100,null = True,blank = True)
    Interviewer_Emp3 = models.CharField(max_length = 100,null = True,blank = True)
    
    @classmethod
    def get_ratings(cls, candidate_id, interviewer_name=None):
        queryset = cls.objects.filter(Candidate_ID=candidate_id)
        result = []

        overall_qualification_avg = queryset.aggregate(avg_qualification=Avg('Qualification_R'))['avg_qualification']
        overall_job_knowledge_avg = queryset.aggregate(avg_job_knowledge=Avg('Job_knowledge_R'))['avg_job_knowledge']
        overall_experience_profile_avg = queryset.aggregate(avg_experience_profile=Avg('Experience_Profile_R'))['avg_experience_profile']
        overall_consistency_in_changing_jobs_avg = queryset.aggregate(avg_consistency_in_changing_jobs = Avg('Consistency_in_changing_jobs_R'))['avg_consistency_in_changing_jobs']
        overall_functional_knowledge= queryset.aggregate(avg_functional_knowledge = Avg('Functional_knowledge_R'))['avg_functional_knowledge']
        overall_attitude_towards_learning_avg = queryset.aggregate(avg_attitude_towards_learning = Avg('Attitude_towards_learning_R'))['avg_attitude_towards_learning']
        overall_confidence_level_avg = queryset.aggregate(avg_confidence_level = Avg('Confidence_level_R'))['avg_confidence_level']
        overall_clarity_of_thought = queryset.aggregate(avg_clarity_of_thought = Avg('Clarity_of_thought_R'))['avg_clarity_of_thought']
        overall_presentation_skills = queryset.aggregate(avg_presentation_skills = Avg('Presentation_skills_R'))['avg_presentation_skills']
        overall_communication_skills = queryset.aggregate(avg_communication_skills = Avg('Communication_skills_R'))['avg_communication_skills']
        overall_analytical_skills = queryset.aggregate(avg_analytical_skills = Avg('Analytical_skills_R'))['avg_analytical_skills']
        overall_logical_reasoning = queryset.aggregate(avg_logical_reasoning = Avg('Logical_reasoning_R'))['avg_logical_reasoning']
        overall_openness = queryset.aggregate(avg_openness = Avg('Openness_R'))['avg_openness']
        overall_personality_apperance = queryset.aggregate(avg_personality_apperance = Avg('Personality_apperance_R'))['avg_personality_apperance'] 
        if interviewer_name:
            # Filter by candidate_id and interviewer_name using Q objects
            queryset = queryset.filter(
                Q(Interviewer_Name1=interviewer_name) |
                Q(Interviewer_Name2=interviewer_name) |
                Q(Interviewer_Name3=interviewer_name)
            )

            # Extract the individual ratings provided by the specified interviewer
            for interview in queryset:
                overall_avg = interview.Overall_Rating_Avg
                interviewer_rating = getattr(interview, f'{interviewer_name}_R', None)
                result.append({
                    "Candidate_ID": interview.Candidate_ID,
                    "Interview_For_Position":interview.Interview_For_Position,
                    "Desig_Deprt":interview.Desig_Deprt,
                    "Candidate_Name": interview.Candidate_Name,
                    "Interview1_Date":interview.Interview1_Date,
                    "Interview2_Date":interview.Interview2_Date,
                    "Location":interview.Location,
                    "Interviewer_Name": interviewer_name,
                    "Desig_Deprt1":interview.Desig_Deprt1,
                    "Desig_Deprt2":interview.Desig_Deprt2,
                    "Desig_Deprt3":interview.Desig_Deprt3,
                    "Qualification_R":interview.Qualification_R,
                    "Job_knowledge_R":interview.Job_knowledge_R,
                    "Experience_Profile_R":interview.Experience_Profile_R,
                    "Consistency_in_changing_jobs_R":interview.Consistency_in_changing_jobs_R,
                    "Functional_knowledge_R":interview.Functional_knowledge_R,
                    "Attitude_towards_learning_R":interview.Attitude_towards_learning_R,
                    "Confidence_level_R":interview.Confidence_level_R,
                    "Clarity_of_thought_R":interview.Clarity_of_thought_R,
                    "Presentation_skills_R":interview.Presentation_skills_R,
                    "Communication_skills_R":interview.Communication_skills_R,
                    "Analytical_skills_R":interview.Analytical_skills_R,
                    "Logical_reasoning_R":interview.Logical_reasoning_R,
                    "Openness_R":interview.Openness_R,
                    "Personality_apperance_R":interview.Personality_apperance_R,
                    "Overall_Avg": overall_avg,
                    "Joining_time_required":interview.Joining_time_required,
                    "Present_CTC":interview.Present_CTC,
                    "Expected_CTC":interview.Expected_CTC,
                    "Other_Comments_Any":interview.Other_Comments_Any,
                    "Interview_Completed":interview.Interview_Completed,
                    "Interviewer_Emp1":interview.Interviewer_Emp1,
                    "Interviewer_Emp2":interview.Interviewer_Emp2,
                    "Interviewer_Emp3":interview.Interviewer_Emp3
                })
        else:
            overall_avg = queryset.aggregate(overall_avg=Avg('Overall_Rating_Avg'))['overall_avg']
            result.append({
                "Candidate_ID": queryset.first().Candidate_ID,
                "Candidate_Name": queryset.first().Candidate_Name,
                "Interview_For_Position":queryset.first().Interview_For_Position,
                "Desig_Deprt":queryset.first().Desig_Deprt,
                "Location":queryset.first().Location,
                "Interview1_Date":queryset.first().Interview1_Date,
                "Interview2_Date":queryset.first().Interview2_Date,
                "Overall_Qualification_Avg": round(overall_qualification_avg,2),
                "Overall_Job_Knowledge_Avg": round(overall_job_knowledge_avg,2),
                "Overall_Experience_Profile_Avg": round(overall_experience_profile_avg,2),
                "Overall_Consistency_In_Changing_Jobs_Avg":round(overall_consistency_in_changing_jobs_avg,2),
                "Overall_Functional_Knowledge_Avg":round(overall_functional_knowledge,2),
                "Overall_Attitude_Towards_Learning_Avg":round(overall_attitude_towards_learning_avg,2),
                "Overall_Confidence_Level":round(overall_confidence_level_avg,2),
                "Overall_Clarity_Of_Thoughts_Avg":round(overall_clarity_of_thought,2),
                "Overall_Presenation_Skills_Avg":round(overall_presentation_skills,2),
                "Overall_Communication_Skills_Avg":round(overall_communication_skills,2),
                "Overall_Analytical_Skills_Avg":round(overall_analytical_skills,2),
                "Overall_Logical_Reasoning":round(overall_logical_reasoning,2),
                "Overall_Openness":round(overall_openness,2),
                "Overall_Personality_Apperance":round(overall_personality_apperance,2),
                "All_Members_Avg": round(overall_avg,2),
                "Interviewer_Emp1":queryset.first().Interviewer_Emp1,
                "Interviewer_Emp2":queryset.first().Interviewer_Emp2,
                "Interviewer_Emp3":queryset.first().Interviewer_Emp3
                
            })

            for interview in queryset:
                individual_ratings = {}
                for i in range(1, 4):
                    interviewer_name = getattr(interview, f'Interviewer_Name{i}', None)
                    if interviewer_name:
                        # Include the designation and department for each interviewer
                        desig_deprt = getattr(interview, f'Desig_Deprt{i}', None)
                        if desig_deprt:
                            individual_ratings["Interviewer_Name"] = interviewer_name
                            individual_ratings["Desig_Deprt"] = desig_deprt
                            break
                result.append({
                    "Candidate_ID": interview.Candidate_ID,
                    "Interview_For_Position":interview.Interview_For_Position,
                    "Desig_Deprt":interview.Desig_Deprt,
                    "Candidate_Name": interview.Candidate_Name,
                    **individual_ratings,
                    "Interview1_Date":interview.Interview1_Date,
                    "Interview2_Date":interview.Interview2_Date,
                    "Location":interview.Location,
                    "Qualification_R":interview.Qualification_R,
                    "Job_knowledge_R":interview.Job_knowledge_R,
                    "Experience_Profile_R":interview.Experience_Profile_R,
                    "Consistency_in_changing_jobs_R":interview.Consistency_in_changing_jobs_R,
                    "Functional_knowledge_R":interview.Functional_knowledge_R,
                    "Attitude_towards_learning_R":interview.Attitude_towards_learning_R,
                    "Confidence_level_R":interview.Confidence_level_R,
                    "Clarity_of_thought_R":interview.Clarity_of_thought_R,
                    "Presentation_skills_R":interview.Presentation_skills_R,
                    "Communication_skills_R":interview.Communication_skills_R,
                    "Analytical_skills_R":interview.Analytical_skills_R,
                    "Logical_reasoning_R":interview.Logical_reasoning_R,
                    "Openness_R":interview.Openness_R,
                    "Personality_apperance_R":interview.Personality_apperance_R,
                    "Overall_Avg": interview.Overall_Rating_Avg ,
                    "Joining_time_required":interview.Joining_time_required,
                    "Present_CTC":interview.Present_CTC,
                    "Expected_CTC":interview.Expected_CTC,
                    "Other_Comments_Any":interview.Other_Comments_Any,
                    "Interview_Completed":interview.Interview_Completed,
                    "Interviewer_Emp1":interview.Interviewer_Emp1,
                    "Interviewer_Emp2":interview.Interviewer_Emp2,
                    "Interviewer_Emp3":interview.Interviewer_Emp3
                })

        return result
    
    def save(self,*args,**kwargs):
        if self.Interview_Completed.lower() == "yes":
            self.Interview_Status = "completed"
        elif self.Interview_Cancelled:
            self.Interview_Status = "Cancelled"
        else:
            self.Interview_Status = "pending"
        # self.Interview2_Date=self.Interview1_Date
        ratings = [self.Qualification_R,self.Job_knowledge_R,self.Experience_Profile_R,self.Consistency_in_changing_jobs_R,self.Functional_knowledge_R,self.Logical_reasoning_R,self.Openness_R,
                   self.Attitude_towards_learning_R,self.Confidence_level_R,self.Clarity_of_thought_R,self.Presentation_skills_R,self.Communication_skills_R,self.Analytical_skills_R,self.Personality_apperance_R          
        ]
        ratings = [rating for rating in ratings if rating is not None]

        if ratings:
            overall_rating_avg = sum(ratings) / len(ratings)
            self.Overall_Rating_Avg = round(overall_rating_avg,2)
        else:
            self.Overall_Rating_Avg = None
        
        hr_info = EmployeeAuth.objects.filter(designation='Hr Head').last()
        if hr_info:
            Emp_Name = hr_info.name
            Emp_No = hr_info.emp_id
        
        # Retrieve employee numbers for interviewers
        assigned_emp_nos = []
        assigned_emp_names = []

        for interviewer_name in [self.Interviewer_Name1, self.Interviewer_Name2, self.Interviewer_Name3]:
            if interviewer_name:
                off_info = office_details_emp.objects.filter(Emp_Name=interviewer_name).exclude(Reporting_manager='SU').first()
                if off_info:
                    assigned_emp_nos.append(off_info.Emp_No)
                    assigned_emp_names.append(interviewer_name)
        
        # Create notifications for each assigned employee
        if self.Interview_Status == "pending":
            for emp_no, emp_name in zip(assigned_emp_nos, assigned_emp_names):
                notification_create = Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=emp_no,
                    Assigned_Emp_Name=emp_name,
                    Table_Name='Interviews'
                )
                notification_create.save()
        elif self.Interview_Status == "completed"and not hasattr(self, '_notification_created'):
            for emp_no, emp_name in zip(assigned_emp_nos, assigned_emp_names):
                Notifications.objects.create(
                    Emp_No=Emp_No,
                    Emp_Name=Emp_Name,
                    Assigned_Emp_No=emp_no,
                    Assigned_Emp_Name=emp_name,
                    Is_Modified=self.Interview_Status,
                    Table_Name='Interviews'
                )
                self._notification_created = True
        
        super(Interview_Form1,self).save(*args,**kwargs)

class Holidays(models.Model):
    Date = models.DateField()
    Name_Of_The_Festival = models.CharField(max_length=100,null=True,blank=True)
    Day_Of_Week=models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Optional_Holiday=models.CharField(max_length=100,null=True,blank=True)
    
    
class Master_Machine(models.Model):
    LNT = models.CharField(max_length=100,null=True,blank=True)
    OM = models.CharField(max_length=100,null=True,blank=True)
    EPIROC = models.CharField(max_length=100,null=True,blank=True)
    ACIL = models.CharField(max_length=100,null=True,blank=True)
    SHELL = models.CharField(max_length=100,null=True,blank=True)
    ALMONARD = models.CharField(max_length=100,null=True,blank=True)
    EXIDE = models.CharField(max_length=100,null=True,blank=True)
    ION_EXCHANGE = models.CharField(max_length=100,null=True,blank=True)
    DHRUVA = models.CharField(max_length=100,null=True,blank=True)


# class Service_Visit(models.Model):
#     Emp_No = models.CharField(max_length=100,null=True,blank=True)
#     Emp_Name = models.CharField(max_length=100,null=True,blank=True)
#     Call_No=models.CharField(max_length=100,null=True,blank=True)
#     Call_Type=models.CharField(max_length=100,null=True,blank=True)
#     Customer_Name=models.CharField(max_length=100,null=True,blank=True)
#     Machine_Model=models.CharField(max_length=100,null=True,blank=True)
#     Machine_Serial_No=models.CharField(max_length=100,null=True,blank=True)
#     HMR=models.CharField(max_length=100,null=True,blank=True)
#     Complaint=models.TextField(null=True,blank=True)
#     Type_Of_Service=models.CharField(max_length=100,null=True,blank=True)
#     Machine_Location=models.CharField(max_length=250,null=True,blank=True)
#     Contact_Person_No=models.CharField(max_length=100,null=True,blank=True)
#     Contact_Person_Name=models.CharField(max_length=100,null=True,blank=True)
#     Operator_Name=models.CharField(max_length=100,null=True,blank=True)
#     Operator_No=models.CharField(max_length=100,null=True,blank=True)
#     Call_Status=models.CharField(max_length=100,null=True,blank=True)
#     Distance_Travelled=models.BigIntegerField(null=True,blank=True)
#     Parts_Lead=models.TextField(null=True,blank=True)
#     Lead=models.CharField(max_length=100,null=True,blank=True)
#     Created_At=models.DateField(default=date.today)
#     Visit_Date = models.DateField(null=True,blank=True)
#     Visit_No = models.CharField(max_length=100,null=True,blank=True)
#     Call_No_Date_Open=models.DateField(null=True,blank=True)
#     Call_No_Date_Close=models.DateField(null=True,blank=True)
#     Attachment1=models.FileField(upload_to='service_visit_attachments/',null=True,blank=True)
#     Attachment2=models.FileField(upload_to='service_visit_attachments/',null=True,blank=True)
#     Form_Name = models.CharField(max_length=100,default="Service")
#     Machine_Status=models.CharField(max_length=250,null=True,blank=True)
#     Start_From=models.CharField(max_length=250,null=True,blank=True)
#     End_At=models.CharField(max_length=250,null=True,blank=True)
#     Branch=models.CharField(max_length=100,null=True,blank=True)
#     Division=models.CharField(max_length=100,null=True,blank=True)
#     Company=models.CharField(max_length=100,null=True,blank=True)
#     Month=models.CharField(max_length=100,null=True,blank=True)
#     Year=models.CharField(max_length=100,null=True,blank=True)
#     Timestamp = models.DateTimeField(auto_now_add=True)
#     class Meta:
#         unique_together = ('Emp_No', 'Visit_Date', 'Call_No')
#     def save(self, *args, **kwargs):
#         if self.Visit_Date:
#             self.Month = self.Visit_Date.strftime('%B')
#             self.Year = self.Visit_Date.strftime('%Y')
#         emp_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         if emp_info:
#             master_branch = Master_Branch.objects.filter(Branch_Name=emp_info.Branch).first()
#             if master_branch:
#                 self.Branch = master_branch.Branch
#             # self.Branch=emp_info.Branch
#             self.Division=emp_info.Division
#             self.Company=emp_info.Company
#         is_update = self.pk is not None 
#         if not is_update: 
#             last_visit_number = 1  
#             if not self.Visit_No:
#                 latest_sales = Service_Visit.objects.filter(Emp_No=self.Emp_No).order_by('-Visit_No').first()
#                 if latest_sales and '-' in latest_sales.Visit_No:
#                     visit_parts = latest_sales.Visit_No.split('-')
#                     if len(visit_parts) == 3:
#                         last_visit_year, last_visit_month, last_visit_number = visit_parts
#                         last_visit_number = int(last_visit_number) + 1
#                     else:
#                         last_visit_number = 1
#             visit_year = self.Visit_Date.year
#             visit_month = self.Visit_Date.month
#             self.Visit_No = f"vs{visit_year}-{visit_month:02}-{last_visit_number:04}"
#         if self.Call_No_Date_Close is not None:
#             self.Call_Status = "Closed"
#         else:
#             self.Call_Status = "Open"
#         tr_data_exists = TR_Data.objects.filter(Emp_No=self.Emp_No, Visit=self.Visit_No).exists()
#         if not tr_data_exists:
#             TR_Data.objects.create(
#                 Emp_No=self.Emp_No,
#                 Visit=self.Visit_No,
#                 Form_Name=self.Form_Name,
#                 Site_Distance_Travelled=self.Distance_Travelled,
#             )
#         super(Service_Visit, self).save(*args, **kwargs)

class Service_Visit(models.Model):
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Call_No=models.CharField(max_length=100,null=True,blank=True)
    Call_Type=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Machine_Model=models.CharField(max_length=100,null=True,blank=True)
    Machine_Serial_No=models.CharField(max_length=100,null=True,blank=True)
    HMR=models.CharField(max_length=100,null=True,blank=True)
    Complaint=models.TextField(null=True,blank=True)
    Type_Of_Service=models.CharField(max_length=100,null=True,blank=True)
    Machine_Location=models.CharField(max_length=250,null=True,blank=True)
    Contact_Person_No=models.CharField(max_length=100,null=True,blank=True)
    Contact_Person_Name=models.CharField(max_length=100,null=True,blank=True)
    Operator_Name=models.CharField(max_length=100,null=True,blank=True)
    Operator_No=models.CharField(max_length=100,null=True,blank=True)
    Call_Status=models.CharField(max_length=100,null=True,blank=True)
    Distance_Travelled=models.BigIntegerField(null=True,blank=True)
    Parts_Lead=models.TextField(null=True,blank=True)
    Lead=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateField(default=date.today)
    Visit_Date = models.DateField(null=True,blank=True)
    Visit_No = models.CharField(max_length=100,null=True,blank=True)
    Call_No_Date_Open=models.DateField(null=True,blank=True)
    Call_No_Date_Close=models.DateField(null=True,blank=True)
    Attachment1=models.FileField(upload_to='service_visit_attachments/',null=True,blank=True)
    Attachment2=models.FileField(upload_to='service_visit_attachments/',null=True,blank=True)
    Form_Name = models.CharField(max_length=100,default="Service")
    Machine_Status=models.CharField(max_length=250,null=True,blank=True)
    Start_From=models.CharField(max_length=250,null=True,blank=True)
    End_At=models.CharField(max_length=250,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Timestamp = models.DateTimeField(auto_now_add=True)
    # Tr_Status=models.CharField(max_length=100,default="No")
    Attachmnet1_Description=models.TextField(null=True,blank=True)
    Lattitude=models.CharField(max_length=100,null=True,blank=True)
    Longitude=models.CharField(max_length=100,null=True,blank=True)
    Status_Tr=models.BooleanField(max_length=100,default="False")
    Ticket_No=models.CharField(max_length=100,null=True,blank=True)
    Loc_Start_From=models.CharField(max_length=250,null=True,blank=True)
    Loc_End_At=models.CharField(max_length=250,null=True,blank=True)
    Loc_Start_From_Time=models.DateTimeField(null=True,blank=True)
    Loc_End_At_Time=models.DateTimeField(null=True,blank=True)
    Worked_Hours=models.CharField(max_length=100, blank=True, null=True)
    Service_Status=models.CharField(max_length=100,blank=True,null=True)
    Observation_Summary=models.TextField(null=True,blank=True)
    SR_Type = models.CharField(max_length=100,null=True,blank=True)
    # class Meta:
    #     unique_together = ('Emp_No', 'Visit_Date', 'Call_No')
    def save(self, *args, **kwargs):
        if self.Call_Status == 'Closed':
            info = Service_Ticket.objects.filter(Ticket_No=self.Ticket_No,Emp_No=self.Emp_No).first()  # Get the first matching record
            if info: 
                info.Call_Status = 'Closed'
                info.Call_Closed_Date = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                info.save()
        # if self.Visit_Date and self.Emp_No:
        #     visit_info = Visits_Info.objects.filter(Date=self.Visit_Date, Emp_No=self.Emp_No).first()
        #     if visit_info:  
        #         visit_info.Emp_Status = "Filled"
        #         visit_info.save()
        if self.Visit_Date:
            self.Month = self.Visit_Date.strftime('%B')
            self.Year = self.Visit_Date.strftime('%Y')
        emp_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if emp_info:
            master_branch = Master_Branch.objects.filter(Branch_Name=emp_info.Branch).first()
            if master_branch:
                self.Branch = master_branch.Branch
            # self.Branch=emp_info.Branch
            self.Division=emp_info.Division
            self.Company=emp_info.Company
        is_update = self.pk is not None 
        if not is_update: 
            last_visit_number = 1  
            if not self.Visit_No:
                latest_sales = Service_Visit.objects.filter(Emp_No=self.Emp_No).order_by('-Visit_No').first()
                if latest_sales and '-' in latest_sales.Visit_No:
                    visit_parts = latest_sales.Visit_No.split('-')
                    if len(visit_parts) == 4:
                        last_visit_year, last_visit_month,Last_Emp_No, last_visit_number = visit_parts
                        last_visit_number = int(last_visit_number) + 1
                    else:
                        last_visit_number = 1
            visit_year = self.Visit_Date.year
            visit_month = self.Visit_Date.month
            self.Visit_No = f"vs{visit_year}-{visit_month:02}-{self.Emp_No}-{last_visit_number:04}"
        if self.Call_No_Date_Close is not None:
            self.Call_Status = "Closed"
        else:
            self.Call_Status = "Open"
        tr_data_exists = TR_Data.objects.filter(Emp_No=self.Emp_No, Visit=self.Visit_No).exists()
        emp_details = office_details_emp.objects.get(Emp_No=self.Emp_No)
        # if self.Tr_Status == "Yes":
        if self.Status_Tr is True:
            if not tr_data_exists:
                TR_Data.objects.create(
                    Emp_No=self.Emp_No,
                    Visit=self.Visit_No,
                    Form_Name=self.Form_Name,
                    Site_Distance_Travelled=self.Distance_Travelled,
                    Employee_division=self.Division,
                    Employee_department=emp_details.Department,
                    Employee_designation=emp_details.Designation,
                    Emp_Name=self.Emp_Name,
                    Customer_Name=self.Customer_Name,
                    Start_From=self.Start_From,
                    Branch=emp_details.Branch,
                    End_At=self.End_At,
                    Visit_Date=self.Visit_Date
                )
        super(Service_Visit, self).save(*args, **kwargs)
@receiver(post_save, sender=Service_Visit)
def capture_updated_visit_info(sender, instance, **kwargs):
    visit_infos = Visits_Info.objects.filter(Emp_No=instance.Emp_No)

    for visit_info in visit_infos:
        sales_exists = Service_Visit.objects.filter(
            Visit_Date=visit_info.Date,
            Emp_No=visit_info.Emp_No
        ).exists()

        if sales_exists and visit_info.Emp_Status != "Filled":
            visit_info.Emp_Status = "Filled"
            visit_info.save()


# class Office_Visits(models.Model):
#     Emp_No=models.CharField(max_length=100,null=True,blank=True)
#     Emp_Name=models.CharField(max_length=100,null=True,blank=True)
#     Visit_Branch=models.CharField(max_length=100,null=True,blank=True)
#     Form_Type=models.CharField(max_length=100,null=True,blank=True)
#     Descirption=models.TextField(null=True,blank=True)
#     Date=models.DateField(null=True,blank=True)
#     Created_At=models.DateField(default=date.today)
#     def save(self,*args,**kwargs):
#         off_visit=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
#         if off_visit:
#             self.Emp_Name=off_visit.name
#         super().save(*args,**kwargs)

class Office_Visits(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Visit_Branch=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Form_Type=models.CharField(max_length=100,null=True,blank=True)
    Descirption=models.TextField(null=True,blank=True)
    Date=models.DateField(null=True,blank=True)
    Created_At=models.DateField(default=date.today)
    Form=models.CharField(max_length=100,null=True,blank=True)
    Visit_Status=models.CharField(max_length=100,default="No")
    Division = models.CharField(max_length=100,null=True,blank=True)
    Ofc_Visit_Id=models.CharField(max_length=100,null=True,blank=True)
    Site_distance_travelled=models.BigIntegerField(null=True,blank=True)
    Timestamp = models.DateTimeField(auto_now_add=True)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.CharField(max_length=100,null=True,blank=True)
    # class Meta:
    #     unique_together = ('Emp_No','Visit_Branch','Date')
    def save(self,*args,**kwargs):
        # if self.Date and self.Emp_No:
        #     visit_info = Visits_Info.objects.filter(Date=self.Date, Emp_No=self.Emp_No).first()
        #     if visit_info: 
        #         visit_info.Emp_Status = "Filled"
        #         visit_info.save()
        self.Month = self.Date.strftime('%B')
        self.Year = self.Date.strftime('%Y')
        off_visit=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        ofc_data = office_details_emp.objects.get(Emp_No=self.Emp_No)
        if ofc_data:
            self.Branch=ofc_data.Branch
        if off_visit:
            self.Emp_Name=off_visit.name
            self.Division=off_visit.division
        if self.Visit_Status=="Yes":
            if not self.Ofc_Visit_Id:
                latest_Ofc = Office_Visits.objects.filter(Emp_No=self.Emp_No).order_by('-Ofc_Visit_Id').first()
                last_Ofc_number = 1
                if latest_Ofc:
                    if latest_Ofc.Ofc_Visit_Id and '-' in latest_Ofc.Ofc_Visit_Id:
                        Ofc_parts = latest_Ofc.Ofc_Visit_Id.split('-')
                        if len(Ofc_parts) == 4:
                            _, _,_, last_Ofc_number = Ofc_parts
                            last_Ofc_number = int(last_Ofc_number) + 1
                Ofc_year = self.Created_At.year
                Ofc_month = self.Created_At.month
                if Ofc_month >= 4 and latest_Ofc and latest_Ofc.Created_At and latest_Ofc.Created_At.month == 3:
                    last_Ofc_number = 1
                self.Ofc_Visit_Id = f"VO{Ofc_year}-{Ofc_month:02}-{self.Emp_No}-{last_Ofc_number:04}"
            self.Form=f"Non-{self.Form_Type}"
        if self.Ofc_Visit_Id:
            emp_details = office_details_emp.objects.get(Emp_No=self.Emp_No)
            try:
                data = TR_Data.objects.create(
                    Emp_No=self.Emp_No,
                    Visit=self.Ofc_Visit_Id,
                    Form_Name=self.Form,
                    Employee_division=self.Division,
                    Employee_department=emp_details.Department,
                    Employee_designation=emp_details.Designation,
                    Branch=self.Branch,
                    Emp_Name=emp_details.Emp_Name,
                    Visit_Date=self.Date,
                    Start_From=self.Branch,
                    End_At=self.Visit_Branch,
                    Site_Distance_Travelled=self.Site_distance_travelled
                )
                print(f"TR_Data instance created: {data}")
            except Exception as e:
                print(f"Error creating TR_Data: {e}")
        
        super().save(*args,**kwargs)
@receiver(post_save, sender=Office_Visits)
def capture_updated_visit_info(sender, instance, **kwargs):
    visit_infos = Visits_Info.objects.filter(Emp_No=instance.Emp_No)

    for visit_info in visit_infos:
        sales_exists = Office_Visits.objects.filter(
            Date=visit_info.Date,
            Emp_No=visit_info.Emp_No
        ).exists()

        if sales_exists and visit_info.Emp_Status != "Filled":
            visit_info.Emp_Status = "Filled"
            visit_info.save()

class Master_Tracker(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Company=models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Level=models.CharField(max_length=100,null=True,blank=True)
    
    
class Master_Prospect_Status(models.Model):
    Prospect = models.CharField(max_length=100,null=True,blank=True)
    Division = models.JSONField(blank=True, default=list)


class Master_Mode_Of_Travel(models.Model):
    Travel_Mode = models.CharField(max_length=100,null=True,blank=True)

class Master_Tr_Purpose(models.Model):
    Purpose = models.CharField(max_length=100,null=True,blank=True)    




class Master_Approvals(models.Model):
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Tr_Update=models.CharField(max_length=100,null=True,blank=True)
    # Sale_Tr_Approval=models.CharField(max_length=100,null=True,blank=True)
    Tr_Approval=models.JSONField(null=True,blank=True)
    Sales_Over_All=models.CharField(max_length=100,null=True,blank=True)
    Service_Over_All=models.CharField(max_length=100,null=True,blank=True)
    TimeLine=models.JSONField(null=True,blank=True)
    Service_Sales_Branch=models.JSONField(null=True,blank=True)
    Otherclaims_Approval=models.JSONField(null=True,blank=True)
    
    def save(self, *args, **kwargs):
        if not self.TimeLine:
            self.TimeLine = []

        if self.Emp_No:
            try:
                ofc_data = office_details_emp.objects.get(Emp_No=self.Emp_No)
                self.Branch = ofc_data.Branch if self.Branch is None else self.Branch
                self.Division = ofc_data.Division if self.Division is None else self.Division
                self.Department = ofc_data.Department if self.Department is None else self.Department
                self.Emp_Name = ofc_data.Emp_Name if self.Emp_Name is None else self.Emp_Name
                self.Designation = ofc_data.Designation if self.Designation is None else self.Designation
                self.Status = ofc_data.Employee_Status if self.Status is None else self.Status
            except office_details_emp.DoesNotExist:
                pass

        current_time = timezone.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if not self.pk:  # New instance
            self.TimeLine.append({
                "action": "created",
                "timestamp": current_time,
                "changes": "Initial creation",
                "modified_by": getattr(self, '_current_modifier', None)
            })

        super().save(*args, **kwargs)


class Master_Tr_Price(models.Model):
    Division = models.CharField(max_length=100,null=True,blank=True)
    Category = models.CharField(max_length=100,null=True,blank=True)
    Km_Range = models.CharField(max_length=100,null=True,blank=True)
    Price_Km = models.CharField(max_length=100,null=True,blank=True)
    From_Date = models.DateField(null=True,blank=True)
    To_Date = models.DateField(null=True,blank=True)
    Status = models.CharField(max_length=100,null=True,blank=True)
    Update_Status = models.CharField(max_length=100,null=True,blank=True)
    
    
class Master_Tr_Restrict_Dates(models.Model):
    Allow_Restrict_Date = models.CharField(max_length=100,null=True,blank=True)
    Start_Date = models.DateField(null=True,blank=True)
    End_Date =  models.DateField(null=True,blank=True)    

class Statutory(models.Model):
    Company = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Category = models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    State=models.CharField(max_length=100,null=True,blank=True)
    Descirption=models.TextField(null=True,blank=True)
    From_Date = models.DateField(null=True,blank=True)
    To_Date = models.DateField(null=True,blank=True)
    Status = models.CharField(max_length=100,null=True,blank=True)
    Update_Status = models.CharField(max_length=100,null=True,blank=True)
    Renewed_Date = models.CharField(max_length=100,null=True,blank=True)
    TimeStamp = models.DateTimeField(auto_now_add=True)
    Statutory_Attachment=models.FileField(upload_to='statutory/',null=True,blank=True)


class Old_TR_Data(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Employee_division=models.CharField(max_length=100,null=True,blank=True)
    Employee_department=models.CharField(max_length=100,null=True,blank=True)
    Employee_designation=models.CharField(max_length=100,null=True,blank=True)
    Visit=models.CharField(max_length=100,null=True,blank=True)
    Form_Name=models.CharField(max_length=100,null=True,blank=True)
    Attachment1=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment1_Amount=models.BigIntegerField(default=0)
    Attachment1_Status=models.CharField(max_length=100,null=True,blank=True)
    Attachment2=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment2_Amount=models.BigIntegerField(default=0)
    Attachment3=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment3_Amount=models.BigIntegerField(default=0)
    Attachment4=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment4_Amount=models.BigIntegerField(default=0)
    Attachment5=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment5_Amount=models.BigIntegerField(default=0)
    Attachment6=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment6_Amount=models.BigIntegerField(default=0)
    Attachment7=models.FileField(upload_to=visit_file_path,null=True,blank=True)
    Attachment7_Amount=models.BigIntegerField(default=0)
    Attachment1_Name=models.CharField(max_length=100,blank=True)
    Attachment2_Name=models.CharField(max_length=100,blank=True)
    Attachment3_Name=models.CharField(max_length=100,blank=True)
    Attachment4_Name=models.CharField(max_length=100,blank=True)
    Attachment5_Name=models.CharField(max_length=100,blank=True)
    Attachment6_Name=models.CharField(max_length=100,blank=True)
    Attachment7_Name=models.CharField(max_length=100,blank=True)
    Attachment1_Remark=models.TextField(null=True,blank=True)
    Attachment2_Remark=models.TextField(null=True,blank=True)
    Attachment3_Remark=models.TextField(null=True,blank=True)
    Attachment4_Remark=models.TextField(null=True,blank=True)
    Attachment5_Remark=models.TextField(null=True,blank=True)
    Attachment6_Remark=models.TextField(null=True,blank=True)
    Attachment7_Remark=models.TextField(null=True,blank=True)
    Daily_Allowance=models.BigIntegerField(default=0)
    Site_Distance_Travelled=models.BigIntegerField(null=True,blank=True)
    Distance_Amount=models.BigIntegerField(default=0)
    Total_Tr_Amount=models.BigIntegerField(default=0)
    Tr_Date = models.DateField(default=date.today)
    Status = models.CharField(max_length=100,default="No")
    Update_Status = models.CharField(max_length=100,blank=True)
    Tr_Id = models.CharField(max_length=100,blank=True)
    Level1_Name = models.CharField(max_length=100,null=True,blank=True)
    Branch = models.CharField(max_length=100,null=True,blank=True)
    Level2_Name = models.CharField(max_length=100,null=True,blank=True)
    Level3_Name = models.CharField(max_length=100,null=True,blank=True)
    Level4_Name = models.CharField(max_length=100,null=True,blank=True)
    Level5_Name = models.CharField(max_length=100,null=True,blank=True)
    Level1_Status = models.CharField(max_length=100,null=True,blank=True)
    Level2_Status = models.CharField(max_length=100,null=True,blank=True)
    Level3_Status = models.CharField(max_length=100,null=True,blank=True)
    Level4_Status = models.CharField(max_length=100,null=True,blank=True)
    Level5_Status = models.CharField(max_length=100,null=True,blank=True)
    Updated_Total_Amount1 = models.BigIntegerField(null=True,blank=True)
    Updated_Total_Amount2 = models.BigIntegerField(null=True,blank=True)
    Updated_Total_Amount3 = models.BigIntegerField(null=True,blank=True)
    Updated_Total_Amount4 = models.BigIntegerField(null=True,blank=True)
    Remarks1 = models.TextField(null=True,blank=True)
    Remarks2 = models.TextField(null=True,blank=True)
    Remarks3 = models.TextField(null=True,blank=True)
    Remarks4 = models.TextField(null=True,blank=True)
    Remarks5 = models.TextField(null=True,blank=True)
    Transfer_Names = models.JSONField(default=list,null=True,blank=True)
    Total_Amount = models.BigIntegerField(null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Customer_Name=models.CharField(max_length=100,null=True,blank=True)
    Start_From=models.CharField(max_length=250,null=True,blank=True)
    End_At=models.CharField(max_length=250,null=True,blank=True)
    Visit_Date = models.DateField(null=True,blank=True)
    Submit = models.CharField(max_length=100,null=True,blank=True)
    Approvals_Timelines=models.JSONField(null=True,blank=True)


# class StockEntry(models.Model):
#     Category = models.CharField(max_length=255,null=True, blank=True)
#     Counter_Name = models.CharField(max_length=255,null=True, blank=True)
#     Emp_No = models.CharField(max_length=255,null=True, blank=True)
#     Emp_Name = models.CharField(max_length=255,null=True, blank=True)
#     When = models.CharField(max_length=255,null=True, blank=True)
#     Gold_Plain = models.IntegerField(default=0)
#     Gold_Studded = models.IntegerField(default=0)
#     Platinum_Plain = models.IntegerField(default=0)
#     Platinum_Studded = models.IntegerField(default=0)
#     Plain_Jewellery_With_Stones = models.IntegerField(default=0)
#     Studded_Color_Stones = models.IntegerField(default=0)
#     MIA_Studded = models.IntegerField(default=0)
#     MIA_Plain = models.IntegerField(default=0)
#     CZ_Jewellery = models.IntegerField(default=0)
#     Silver = models.IntegerField(default=0)
#     # Gold_Coins = models.IntegerField(default=0)
#     MIA_Color_Stones = models.IntegerField(default=0)
#     Date = models.DateField(default=date.today)
#     Timestamp = models.TimeField(null=True, blank=True)
#     Emp_Request = models.CharField(max_length=255,null=True, blank=True)
#     Head_Status = models.CharField(max_length=255,null=True, blank=True)
#     patched = models.CharField(max_length=255,null=True, blank=True)
#     Raised_Request = models.CharField(max_length=255,null=True, blank=True) 
#     Request_When = models.CharField(max_length=255,null=True, blank=True)
#     def save(self, *args, **kwargs):
#         off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         self.Emp_Name = off_info.Emp_Name
#         try:
#             if self.Counter_Name is None:
#                 master_counter_name = Master_Counter_Name.objects.filter(Emp_No=self.Emp_No).latest('id')
#                 self.Counter_Name = master_counter_name.Counter_Name
#         except Master_Counter_Name.DoesNotExist:
#             self.Counter_Name = ""
        
#         super().save(*args, **kwargs)



# class Master_Counter_Name(models.Model):
#     Emp_No=models.CharField(max_length=100,null=True,blank=True)
#     Emp_Name=models.CharField(max_length=100,null=True,blank=True)
#     Counter_Name = models.CharField(max_length=100,null=True,blank=True)
#     From_Date =models.DateField(null=True,blank=True) 
#     To_Date = models.DateField(null=True,blank=True) 
#     Status = models.CharField(max_length=100,null=True,blank=True)
#     Counter_Counter_Incharge = models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default=date.today)
#     def save(self,*args,**kwargs):
#         if self.Emp_No: 
#             self.Status='Active'
#             Master_Counter_Name.objects.filter(Emp_No=self.Emp_No, Status="Active").update(Status="In Active")
#         super().save(*args, **kwargs)



# class Master_Counter_Category(models.Model):
#     Counter_Name=models.CharField(max_length=100,null=True,blank=True)
#     Category=models.JSONField(null=True,blank=True)
#     class Meta:
#         unique_together = ['Counter_Name']


class Master_Company_Directors(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Emp_Status=models.CharField(max_length=100,null=True,blank=True)
    Company_Status=models.CharField(max_length=100,null=True,blank=True)
    Company_Name=models.CharField(max_length=100,null=True,blank=True)

# class Ticket_For_Stock(models.Model):
#     Emp_No=models.CharField(max_length=100)
#     Emp_Name=models.CharField(max_length=100,null=True,blank=True)
#     Reason=models.CharField(max_length=100,null=True,blank=True)
#     Date=models.DateField(null=True,blank=True)
#     Timestamp=models.TimeField(null=True,blank=True)
#     Status=models.CharField(max_length=100,null=True,blank=True)
#     Head_Name=models.CharField(max_length=100,null=True,blank=True)
#     Head_No=models.CharField(max_length=100,null=True,blank=True)
#     Ticket_ID=models.CharField(max_length=100,null=True,blank=True)
#     When=models.CharField(max_length=100,null=True,blank=True)
#     def save(self,*args,**kwargs):
#         if not self.Ticket_ID:
#             year = self.Date.year if self.Date else datetime.now().year
#             last_ticket = Ticket_For_Stock.objects.filter(Ticket_ID__startswith=f"stk-{year}-").order_by('-id').first()
#             if last_ticket and last_ticket.Ticket_ID:
#                 last_sequence = int(last_ticket.Ticket_ID.split('-')[-1])
#                 new_sequence = last_sequence + 1
#             else:
#                 new_sequence = 1
#             self.Ticket_ID = f"stk-{year}-{new_sequence:04d}"

#         stock_entries = StockEntry.objects.filter(
#             Emp_No=self.Emp_No,
#             Date=self.Date
#         ).order_by('-id')

#         for stock_entry in stock_entries:
#             stock_entry.Emp_Request = self.Status
#             stock_entry.Raised_Request = 'Request'
#             stock_entry.Request_When = self.When
#             stock_entry.save()
#         stock_entrie = Coins.objects.filter(
#             Emp_No=self.Emp_No,
#             Date=self.Date
#         ).order_by('-id')

#         for stock_entry in stock_entrie:
#             stock_entry.Emp_Request = self.Status
#             stock_entry.Request_When = self.When
#             stock_entry.Raised_Request = 'Request'
#             stock_entry.save()
#         off_info=office_details_emp.objects.filter(Designation='Senior RSO').first()
#         if off_info:
#             self.Head_Name=off_info.Emp_Name
#             self.Head_No=off_info.Emp_No
#         off_in=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         if off_in:
#             self.Emp_Name=off_in.Emp_Name
#         super().save(*args, **kwargs)


# class Coins(models.Model):
#     Emp_No=models.CharField(max_length=100)
#     Emp_Name=models.CharField(max_length=100,null=True,blank=True)
#     When=models.CharField(max_length=100,null=True,blank=True)
#     Category=models.CharField(max_length=100,null=True,blank=True)
#     Counter_Name=models.CharField(max_length=100,null=True,blank=True)
#     One_gms=models.CharField(max_length=100,null=True,blank=True)
#     Two_gms=models.CharField(max_length=100,null=True,blank=True)
#     Four_gms=models.CharField(max_length=100,null=True,blank=True)
#     Five_gms=models.CharField(max_length=100,null=True,blank=True)
#     Eight_gms=models.CharField(max_length=100,null=True,blank=True)
#     Ten_gms=models.CharField(max_length=100,null=True,blank=True)
#     Twenty_gms=models.CharField(max_length=100,null=True,blank=True)
#     Twenty_Five_gms=models.CharField(max_length=100,null=True,blank=True)
#     Fifty_gms=models.CharField(max_length=100,null=True,blank=True)
#     Hunder_gms=models.CharField(max_length=100,null=True,blank=True)
#     Date = models.DateField(default=date.today)
#     Timestamp = models.TimeField(null=True, blank=True)
#     Emp_Request = models.CharField(max_length=255,null=True, blank=True)
#     Head_Status = models.CharField(max_length=255,null=True, blank=True)
#     patched = models.CharField(max_length=255,null=True, blank=True)
#     Raised_Request = models.CharField(max_length=255,null=True, blank=True)
#     Request_When = models.CharField(max_length=255,null=True, blank=True)
#     def save(self, *args, **kwargs):
#         off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
#         self.Emp_Name = off_info.Emp_Name
#         try:
#             if self.Counter_Name is None:
#                 master_counter_name = Master_Counter_Name.objects.filter(Emp_No=self.Emp_No).latest('id')
#                 self.Counter_Name = master_counter_name.Counter_Name
#         except Master_Counter_Name.DoesNotExist:
#             self.Counter_Name = ""
        
#         super().save(*args, **kwargs)


class Master_Cost_Center(models.Model):
    name = models.CharField(max_length=255,null=True,blank=True)
    code = models.CharField(max_length=50)
    group = models.CharField(max_length=100,null=True,blank=True)
    sub_group = models.CharField(max_length=100,null=True,blank=True)
    Alias = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Active")
    In_Active_Date = models.DateField(null=True,blank=True)
    Re_Active_Date = models.DateField(null=True,blank=True)
    def save(self, *args, **kwargs):
        if self.pk:
            original = Master_Cost_Center.objects.get(pk=self.pk)
            if original.Status != self.Status:
                if self.Status == 'In Active' and original.Status != 'In Active':
                    self.In_Active_Date = date.today()
                elif self.Status == 'Active' and original.Status != 'Active':
                    self.Re_Active_Date = date.today()
        super(Master_Cost_Center, self).save(*args, **kwargs)
        

class Master_Ware_House(models.Model):
    Group = models.CharField(max_length=100,null=True,blank=True)
    Sub_Group = models.CharField(max_length=100,null=True,blank=True)
    WareHouse = models.CharField(max_length=100,null=True,blank=True)
    Alias = models.CharField(max_length=100,null=True,blank=True)
    Code = models.CharField(max_length=100,null=True,blank=True)
    Region = models.CharField(max_length=100,null=True,blank=True)
    State = models.CharField(max_length=100,null=True,blank=True)


class Master_Machine_Population(models.Model):
    Company = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Machine_Sl_No = models.CharField(max_length=100,null=True,blank=True)
    Model = models.CharField(max_length=100,null=True,blank=True)
    Model_Group = models.CharField(max_length=100,null=True,blank=True)
    Model_Sub_Group = models.CharField(max_length=100,null=True,blank=True)
    Customer_Code =  models.CharField(max_length=100,null=True,blank=True)
    Customer_Name =  models.CharField(max_length=100,null=True,blank=True)
    Address_Line1 =  models.CharField(max_length=100,null=True,blank=True)
    City =  models.CharField(max_length=100,null=True,blank=True)
    State =  models.CharField(max_length=100,null=True,blank=True)
    Installation_Date = models.DateField(null=True,blank=True)
    Warranty_End_Date = models.DateField(null=True,blank=True)
    Machine_Location = models.CharField(max_length=100,null=True,blank=True)
    Machine_Status = models.CharField(max_length=100,null=True,blank=True)
    Contact = models.CharField(max_length=100,null=True,blank=True)
    Contact_No = models.CharField(max_length=100,null=True,blank=True)
    Customer_Id =  models.CharField(max_length=100,null=True,blank=True)


class Master_Bin(models.Model):
    Group = models.CharField(max_length=100,null=True,blank=True)
    Sub_Group = models.CharField(max_length=100,null=True,blank=True)
    WareHouse = models.CharField(max_length=100,null=True,blank=True)
    Bin = models.CharField(max_length=100,null=True,blank=True)
    Alias = models.CharField(max_length=100,null=True,blank=True)
    Code = models.CharField(max_length=100,null=True,blank=True)
    
class Master_Kit(models.Model):
    Kit_Part_No=models.CharField(max_length=100,null=True,blank=True)
    Kit_Qty=models.BigIntegerField(null=True,blank=True)
    Child_Parts_Data=models.JSONField(null=True,blank=True)



class Master_Voucher_Type(models.Model):
    Voucher_Type = models.CharField(max_length=255,null=True,blank=True)

class Monthly_Target_Entry(models.Model):
    Emp_No = models.CharField(max_length=100)
    Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(null=True, blank=True)
    Month = models.CharField(max_length=100, null=True, blank=True)
    Year = models.CharField(max_length=100, null=True, blank=True)
    Timestamp = models.TimeField(null=True, blank=True)
    Monthly_Target_Amount = models.IntegerField(null=True, blank=True)
    Day_Target_Amount = models.IntegerField(null=True, blank=True)
    Plain_Target_Amount = models.IntegerField(null=True, blank=True)
    Plain_Day_Target_Amount = models.IntegerField(null=True, blank=True)
    Stud_Target_Amount = models.IntegerField(null=True, blank=True)
    Stud_Day_Target_Amount = models.IntegerField(null=True, blank=True)
    Coin_Target_Amount = models.IntegerField(null=True, blank=True)
    Coin_Day_Target_Amount = models.IntegerField(null=True, blank=True)

    def save(self, *args, **kwargs):
        off_in = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_in:
            self.Emp_Name = off_in.Emp_Name

        month_mapping = {
            "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
            "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12
        }

        if self.Month and self.Year:
            try:
                if self.Month.isdigit():
                    month = int(self.Month)  # If already numeric
                else:
                    month = month_mapping.get(self.Month.capitalize())  # Convert name to number
                    if not month:
                        raise ValueError(f"Invalid Month name: {self.Month}")

                year = int(self.Year)

                # Validate month range and year
                if not (1 <= month <= 12):
                    raise ValueError(f"Invalid Month value: {self.Month}. Must be between 01 and 12.")
                if year < 1:
                    raise ValueError(f"Invalid Year value: {self.Year}. Must be a positive integer.")

                # Get the number of days in the month
                _, days_in_month = calendar.monthrange(year, month)

                # Calculate daily target amounts
                if self.Plain_Target_Amount:
                    self.Plain_Day_Target_Amount = self.Plain_Target_Amount // days_in_month

                if self.Stud_Target_Amount:
                    self.Stud_Day_Target_Amount = self.Stud_Target_Amount // days_in_month

                if self.Coin_Target_Amount:
                    self.Coin_Day_Target_Amount = self.Coin_Target_Amount // days_in_month

                # Calculate Monthly_Target_Amount
                self.Monthly_Target_Amount = (
                    (self.Plain_Target_Amount or 0) +
                    (self.Stud_Target_Amount or 0) +
                    (self.Coin_Target_Amount or 0)
                )

                # Calculate overall Day_Target_Amount
                self.Day_Target_Amount = self.Monthly_Target_Amount // days_in_month

            except ValueError as e:
                # Log and re-raise the error
                print(f"Error in save method: {e}")
                raise ValueError(f"Invalid Month or Year: {e}")

        super().save(*args, **kwargs)
class Daily_Target_Entry(models.Model):
    Emp_No = models.CharField(max_length=100)
    Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Date = models.DateField(null=True, blank=True)
    Timestamp = models.TimeField(null=True, blank=True)
    Month = models.CharField(max_length=100, null=True, blank=True)
    Year = models.CharField(max_length=100, null=True, blank=True)
    Plain_Target_Amount = models.IntegerField(null=True, blank=True)
    Plain_Day_Target_Amount = models.IntegerField(null=True, blank=True)
    Stud_Target_Amount = models.IntegerField(null=True, blank=True)
    Stud_Day_Target_Amount = models.IntegerField(null=True, blank=True)
    Coin_Target_Amount = models.IntegerField(null=True, blank=True)
    Coin_Day_Target_Amount = models.IntegerField(null=True, blank=True)
    Total_Amount=models.IntegerField(null=True,blank=True)

    def save(self, *args, **kwargs):
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year

        # Get employee details from the related office details table
        off_in = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_in:
            self.Emp_Name = off_in.Emp_Name

        # Get the corresponding monthly target entry
        monthly_target = Monthly_Target_Entry.objects.filter(
            Emp_No=self.Emp_No, Month=self.Month, Year=self.Year
        ).latest('id')
        if monthly_target:
            self.Plain_Target_Amount = monthly_target.Plain_Day_Target_Amount
            self.Stud_Target_Amount = monthly_target.Stud_Day_Target_Amount
            self.Coin_Target_Amount = monthly_target.Coin_Day_Target_Amount
        self.Total_Amount = (
                    (self.Plain_Day_Target_Amount or 0) +
                    (self.Stud_Day_Target_Amount or 0) +
                    (self.Coin_Day_Target_Amount or 0)
                )
        super().save(*args, **kwargs)


class Standard_Data_Year(models.Model):
    Name=models.CharField(max_length=100,null=True,blank=True)
    Amount = models.BigIntegerField(null=True, blank=True)
    Financial_Year=models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)

class Yearly_Savings(models.Model):
    Emp_No = models.CharField(max_length=100)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Financial_Year=models.CharField(max_length=100,null=True,blank=True)
    Amount = models.BigIntegerField(null=True, blank=True)
    Savings_Attachment=models.FileField(upload_to='Savings/',null=True,blank=True)
    
    

# class Master_Parts_Data(models.Model):
#     Part_No = models.CharField(max_length=100,null=True,blank=True)
#     Part_Desc = models.CharField(max_length=100,null=True,blank=True)
#     Alias = models.CharField(max_length=100,null=True,blank=True)
#     ltrs = models.FloatField(null=True,blank=True)
#     Category = models.CharField(max_length=100,null=True,blank=True)
#     Category1 = models.CharField(max_length=100,null=True,blank=True)
#     Type = models.CharField(max_length=100,null=True,blank=True)
#     Basic_Unit = models.CharField(max_length=100,null=True,blank=True)
#     HSN_Code = models.IntegerField(null=True,blank=True)
#     Description = models.CharField(max_length=100,null=True,blank=True)
#     With_Effect_From = models.DateField(null=True,blank=True)
#     From_Date = models.DateField(null=True,blank=True)
#     To_Date = models.DateField(null=True,blank=True)
#     CGST = models.FloatField(null=True,blank=True)
#     SGST = models.FloatField(null=True,blank=True)
#     IGST = models.FloatField(null=True,blank=True)
#     Purchase_Price = models.FloatField(null=True,blank=True)
#     Selling_Price = models.FloatField(null=True,blank=True)
#     Cess = models.FloatField(default=0)


class Service_Checklist_Documents(models.Model):
    Documents=models.FileField(upload_to='tr_document/',null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    File_Name=models.CharField(max_length=100,null=True,blank=True)
    Upload_Date=models.DateField(default = date.today)
    

# class Master_Audit(models.Model):
#     Names=models.CharField(max_length=100,null=True,blank=True)

# class Audit_Assign_Details(models.Model):
#     Assign_By=models.CharField(max_length=100,null=True,blank=True)
#     Assign_By_Name=models.CharField(max_length=100,null=True,blank=True)
#     Assign_To=models.CharField(max_length=100,null=True,blank=True)
#     Assign_To_Name=models.CharField(max_length=100,null=True,blank=True)
#     Counter_Name=models.CharField(max_length=100,null=True,blank=True)
#     Assistant_No=models.CharField(max_length=100,null=True,blank=True)
#     Assistant_Name=models.CharField(max_length=100,null=True,blank=True)
#     Postpone=models.CharField(max_length=100,null=True,blank=True)
#     Postpone_Date=models.DateField(null=True,blank=True)
#     Create_Date=models.DateField(default = date.today)
#     Audit_Date=models.DateField(null=True,blank=True)
#     Audit_Time=models.TimeField(null=True,blank=True)
#     Audit_ID=models.CharField(max_length=100,null=True,blank=True)
#     Modified=models.CharField(max_length=500,null=True,blank=True)
#     def save(self, *args, **kwargs):
#         self.Assign_By_Name = office_details_emp.objects.filter(Emp_No=self.Assign_By).first()
#         self.Assign_By_Name = self.Assign_By_Name.Emp_Name if self.Assign_By_Name else None

#         self.Assign_To_Name = office_details_emp.objects.filter(Emp_No=self.Assign_To).first()
#         self.Assign_To_Name = self.Assign_To_Name.Emp_Name if self.Assign_To_Name else None

#         self.Assistant_Name = office_details_emp.objects.filter(Emp_No=self.Assistant_No).first()
#         self.Assistant_Name = self.Assistant_Name.Emp_Name if self.Assistant_Name else None
#         if not self.Audit_ID:
#             count = Audit_Assign_Details.objects.filter(Assign_To=self.Assign_To).count() + 1
#             self.Audit_ID = f"Assign{count}-{self.Assign_To}"

#         if self.Postpone is not None:
#             Notifications.objects.create(
#                             Emp_No=self.Assign_By,
#                             Emp_Name=self.Assign_By_Name,
#                             Assigned_Emp_No=self.Assign_To,
#                             Assigned_Emp_Name=self.Assign_To_Name,
#                             Table_Name='Audit_Assign',
#                             Date=self.Postpone_Date
#                         )
    
#         super().save(*args, **kwargs)

# import random
# import requests

# def get_holidays(year):
#     url = f"https://date.nager.at/api/v3/PublicHolidays/{year}/IN"
#     response = requests.get(url)
#     if response.status_code == 200:
#         holidays = {date.fromisoformat(holiday["date"]) for holiday in response.json()}
#         return holidays
#     return set()

# HOLIDAYS = get_holidays(date.today().year)

# def get_next_working_day(start_date):
#     next_date = start_date + timedelta(days=1)  # Start from the next day
#     while next_date.weekday() in {5, 6} or next_date in HOLIDAYS:  # Skip weekends & holidays
#         next_date += timedelta(days=1)
#     return next_date

# class Audit_Info(models.Model):
#     Audit_Date = models.DateField(null=True, blank=True)
#     Auditer_Name = models.CharField(max_length=100, null=True, blank=True)
#     Auditer_No = models.CharField(max_length=100, null=True, blank=True)
#     Issues = models.JSONField(null=True, blank=True)
#     Audit_ID = models.CharField(max_length=100, null=True, blank=True)
#     Auditer_Status = models.CharField(max_length=100, null=True, blank=True)
#     Status = models.CharField(max_length=100, null=True, blank=True)
#     Counter_Name = models.CharField(max_length=100, null=True, blank=True)
#     Status_Date = models.DateField(null=True, blank=True)
#     Timeline = models.TimeField(null=True, blank=True)
#     Remarks = models.CharField(max_length=100, null=True, blank=True)

#     def save(self, *args, **kwargs):

#         if self.Status == "Verified":
#             self.Status_Date= date.today()

#             assigned_employees = set(Audit_Assign_Details.objects.values_list('Assign_To', flat=True))
#             all_employees = set(EmployeeAuth.objects.filter(division='Tanishq',Emp_Status='Active',designation__icontains='RSO').values_list('emp_id', flat=True))
#             unassigned_employees = list(all_employees - assigned_employees)

#             if not unassigned_employees:
#                 unassigned_employees = list(all_employees)  

#             new_assign_to = random.choice(unassigned_employees)

#             assign_by=EmployeeAuth.objects.filter(designation='FLOOR MANAGER').last()
#             assigned_counters = set(Audit_Assign_Details.objects.values_list('Counter_Name', flat=True))
#             all_counters = set(Master_Counter_Category.objects.exclude(Counter_Name='Coin').values_list('Counter_Name', flat=True))
#             unassigned_counters = list(all_counters - assigned_counters)

#             if not unassigned_counters:
#                 unassigned_counters = list(all_counters)  

#             new_counter_name = random.choice(unassigned_counters)
#             audit_date = get_next_working_day(date.today())
            
#             Audit_Assign_Details.objects.create(
#                 Assign_By=assign_by.emp_id,
#                 Assign_By_Name=None,
#                 Assign_To=new_assign_to,
#                 Assign_To_Name=None,  
#                 Counter_Name=new_counter_name,
#                 Create_Date=date.today(),
#                 Audit_Date=audit_date,
#                 Audit_Time=None,
#                 Audit_ID=None
#             )

#         self.Auditer_Name = office_details_emp.objects.filter(Emp_No=self.Auditer_No).first()
#         self.Auditer_Name = self.Auditer_Name.Emp_Name if self.Auditer_Name else None
#         if self.Status is not None:
#             assign_by=EmployeeAuth.objects.filter(designation='FLOOR MANAGER').last()
#             Notifications.objects.create(
#                                 Emp_No=self.Auditer_No,
#                                 Emp_Name=self.Auditer_Name,
#                                 Assigned_Emp_No=assign_by.emp_id,
#                                 Assigned_Emp_Name=assign_by.name,
#                                 Table_Name='Audit_Info',
#                                 Date=self.Audit_Date
#                             )

#         super().save(*args, **kwargs)

class Master_Academic_Years(models.Model):
    Year = models.CharField(max_length=100,null=True,blank=True)
    Academic_Year = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Active")


class Master_Vehicles(models.Model):
    Vehicle_Name=models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No=models.CharField(max_length=100,null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)


class Vehicles_Info(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Vehicle_Name=models.CharField(max_length=100,null=True,blank=True)
    Vehicle_No=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateField(default = date.today)
    Timeline=models.TimeField(null=True,blank=True)
    Start_Time=models.TimeField(null=True,blank=True)
    From_Date=models.DateField(null=True,blank=True)
    To_Date=models.DateField(null=True,blank=True)
    Place=models.CharField(max_length=100,null=True,blank=True)
    Purpose=models.TextField(null=True,blank=True)
    Attachment=models.FileField(upload_to='Vehicle/',null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Status_By=models.CharField(max_length=100,null=True,blank=True)
    Status_Timeline=models.TimeField(null=True,blank=True)
    Request_Id=models.CharField(max_length=100,null=True,blank=True)
    Remarks=models.CharField(max_length=100,null=True,blank=True)
    Log_Supporter = models.CharField(max_length=100,null=True,blank=True)
    From=models.CharField(max_length=100,null=True,blank=True)
    To=models.CharField(max_length=100,null=True,blank=True)
    To_Status=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    To_Remarks=models.CharField(max_length=100,null=True,blank=True)

    def save(self, *args, **KWargs):
        emp_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if emp_info:
            self.Emp_Name=emp_info.name
            self.Division=emp_info.division
            self.Designation=emp_info.designation
        if not self.Request_Id:
            count = Vehicles_Info.objects.filter(Emp_No=self.Emp_No).count() + 1
            self.Request_Id = f"{self.Vehicle_No}-{count}-{self.Emp_No}"
        if self.From =='HR':
            info=office_details_emp.objects.filter(Division=self.Division,Designation='Business Head').first()
            self.To=info.Emp_No
        if self.From == 'Employee':
            designation_entry = Master_Designation.objects.filter(Designation=self.Designation).first()
            if designation_entry and designation_entry.Range > 10:
                info = office_details_emp.objects.filter(Division=self.Division, Designation='Business Head').first()
                if info:
                    self.To = info.Emp_No
                else:
                    self.To = None
            else:
                self.To = None
        info=EmployeeAuth.objects.filter(designation='Hr Head').last()
        if self.Status is None:
            Notifications.objects.create(
                                    Emp_No=self.Emp_No,
                                    Emp_Name=self.Emp_Name,
                                    Assigned_Emp_No=info.emp_id,
                                    Assigned_Emp_Name=info.name,
                                    Table_Name='Vehicles_Info'
                                )
        elif self.Status is not None:
            Notifications.objects.create(
                                    Emp_No=info.emp_id,
                                    Emp_Name=info.name,
                                    Assigned_Emp_No=self.Emp_No,
                                    Assigned_Emp_Name=self.Emp_Name,
                                    Table_Name='Vehicles_Info_Response'
                                )

        super().save(*args, **KWargs)

class Master_Accounts(models.Model):
    Account = models.CharField(max_length=100,null=True,blank=True)

class Master_Type_Of_Tax_Payer(models.Model):
    Type_Of_Tax_Payer = models.CharField(max_length=100,null=True,blank=True)


class Master_Business_Type(models.Model):
    Business_Type = models.CharField(max_length=100,null=True,blank=True)
    
    
class Visits_Info(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Division=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(null=True,blank=True)
    RM_Name=models.CharField(max_length=100,null=True,blank=True)
    RM_No=models.CharField(max_length=100,null=True,blank=True)
    RM_Remarks=models.CharField(max_length=100,null=True,blank=True)
    BH_Name=models.CharField(max_length=100,null=True,blank=True)
    BH_No=models.CharField(max_length=100,null=True,blank=True)
    BH_Remarks=models.CharField(max_length=100,null=True,blank=True)
    RM_Leave_Status=models.CharField(max_length=100,null=True,blank=True)
    BH_Leave_Status=models.CharField(max_length=100,null=True,blank=True)
    Emp_Status=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args,**kwargs):
        emp_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if emp_info:
            self.RM_Name=emp_info.Reporting_manager
            if self.RM_Name:
                info = office_details_emp.objects.filter(Emp_Name=self.RM_Name).exclude(Employee_Status='In Active').first()
                if info:  # Avoid AttributeError if no result found
                    self.RM_No = info.Emp_No
        off_info=office_details_emp.objects.filter(Division=self.Division,Designation ='Business Head').exclude(Employee_Status='In Active').first()
        if off_info:
            self.BH_No=off_info.Emp_No
            self.BH_Name=off_info.Emp_Name
        
        existing_rm_notification = Notifications.objects.filter(Assigned_Emp_No=self.RM_No, Table_Name='Visits_Info').exists()
        existing_bh_notification = Notifications.objects.filter(Assigned_Emp_No=self.BH_No, Table_Name='Visits_Info').exists()

        # Create only if notification does NOT already exist
        if self.RM_No and not existing_rm_notification:
            Notifications.objects.create(
                Emp_No='Auto',
                Emp_Name='Auto',
                Assigned_Emp_No=self.RM_No,
                Assigned_Emp_Name=self.RM_Name,
                Table_Name='Visits_Info'
            )

        if self.BH_No and not existing_bh_notification:
            Notifications.objects.create(
                Emp_No='Auto',
                Emp_Name='Auto',
                Assigned_Emp_No=self.BH_No,
                Assigned_Emp_Name=self.BH_Name,
                Table_Name='Visits_Info'
            )
        super().save(*args, **kwargs)
        
class other_claims_statements(models.Model):
    Attachement=models.FileField(upload_to='otherclaims/',null=True,blank=True)
    Statement=models.CharField(max_length=100,null=True,blank=True)
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default=date.today)


class Contracter_Details(models.Model):
    Con_Name=models.CharField(max_length=100,null=True,blank=True)
    Con_ID=models.CharField(max_length=100,null=True,blank=True)
    Con_Phone=models.CharField(max_length=20)
    Con_Address=models.JSONField(null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Con_ID and self.Con_Name:  
            unique_id = uuid.uuid4().hex[:6]  
            self.Con_ID = f"{slugify(self.Con_Name)}-{unique_id}"
        super().save(*args, **kwargs)

class Daily_Details_Contractor(models.Model):
    Con_Name=models.CharField(max_length=100,null=True,blank=True)
    Con_ID=models.CharField(max_length=100,null=True,blank=True)
    Category=models.CharField(max_length=100,null=True,blank=True)
    Category_Amount=models.CharField(max_length=100,null=True,blank=True)
    Members=models.CharField(max_length=100)
    Created_At=models.DateTimeField(null=True,blank=True)
    Date=models.DateField()
    class Meta:
        unique_together = ('Con_ID', 'Date','Category_Amount')

class PaySheet_Contractor(models.Model):
    Con_Name=models.CharField(max_length=100,null=True,blank=True)
    Con_ID=models.CharField(max_length=100,null=True,blank=True)
    Amount=models.CharField(max_length=100,null=True,blank=True)
    Members=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)
    PaySheet_Mode=models.CharField(max_length=50,null=True,blank=True)
    Date_Range = models.CharField(max_length=100,null=True,blank=True) 
    def save(self, *args, **kwargs):
        con_det=Contracter_Details.objects.filter(Con_Name=self.Con_Name).first()
        if con_det:
            self.Con_ID=con_det.Con_ID
        super().save(*args, **kwargs)
        

class Employee(models.Model):
    emp_no = models.CharField(max_length=20, unique=True)
    emp_name = models.CharField(max_length=100)
    division = models.CharField(max_length=100,null=True,blank=True)
    branch = models.CharField(max_length=100,null=True,blank=True)
    face_image = models.ImageField(upload_to="face_images/", null=True, blank=True)
    fixed_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    fixed_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    Check=models.CharField(max_length=50)
    
    def save (self, *args, **kwargs):
        emp_info=EmployeeAuth.objects.filter(emp_id=self.emp_no).last()
        if emp_info:
            self.division=emp_info.division
        off_info=office_details_emp.objects.filter(Emp_No=self.emp_no).first()
        if off_info:
            self.branch=off_info.Branch
        
        branch=Master_Branch.objects.filter(Branch_Name=self.branch).first()
        if branch:
            self.fixed_latitude=branch.fixed_latitude
            self.fixed_longitude=branch.fixed_longitude
        super().save(*args, **kwargs)


class Attendance(models.Model):
    employee = models.CharField(max_length=20)
    emp_name = models.CharField(max_length=100)
    division = models.CharField(max_length=100,null=True,blank=True)
    date = models.DateField(default=now)
    check_in_time = models.CharField(max_length=50,null=True, blank=True)
    check_in_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_in_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_in_address = models.TextField(null=True, blank=True)
    check_in_attendance = models.CharField(max_length=50,null=True, blank=True)
    check_in_matched = models.CharField(max_length=50,null=True, blank=True)
    check_in_status= models.CharField(max_length=50,null=True, blank=True)
    check_in_status_By= models.CharField(max_length=50,null=True, blank=True)
    check_in_timestamp_approval=models.JSONField(null=True,blank=True)  
    check_in_remarks= models.CharField(max_length=50,null=True, blank=True)
    check_out_time = models.CharField(max_length=50,null=True, blank=True)
    check_out_latitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_out_longitude = models.DecimalField(max_digits=10, decimal_places=7, null=True, blank=True)
    check_out_address = models.TextField(null=True, blank=True)
    check_out_attendance = models.CharField(max_length=50,null=True, blank=True)
    check_out_matched= models.CharField(max_length=50,null=True, blank=True)
    def save (self, *args, **kwargs):
        employee=Employee.objects.filter(emp_no=self.employee).first()
        if employee:
            self.emp_name=employee.emp_name
            self.division=employee.division
        if self.check_in_matched == 'miss match' and not self.check_in_status_By:
            emp_info=office_details_emp.objects.filter(Emp_No=self.employee,).first()
            if emp_info:
                RM_Name=emp_info.Reporting_manager
                info = office_details_emp.objects.filter(Emp_Name=RM_Name,Division=self.division).exclude(Employee_Status='In Active').first()
                infos = office_details_emp.objects.filter(Emp_Name=RM_Name).exclude(Employee_Status='In Active').first()
                if info:
                    self.check_in_status_By=info.Emp_No
                elif infos:
                    self.check_in_status_By=infos.orginal_Emp_No

        super().save(*args, **kwargs)

class Permission_History(models.Model):
    Emp_No = models.CharField(max_length=100)
    Screen_Name = models.CharField(max_length=100)
    Designation = models.CharField(max_length=100, null=True, blank=True)
    Screen_Url = models.CharField(max_length=255, null=True, blank=True)
    Division = models.CharField(max_length=100, null=True, blank=True)
    Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    update = models.BooleanField(default=False)
    View = models.BooleanField(default=False)
    Delete = models.BooleanField(default=False)
    Submit = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(auto_now_add=True)  
    deleted_by= models.CharField(max_length=100, null=True, blank=True) 



class MasterApprovalHistory(models.Model):
    Emp_No = models.CharField(max_length=100)
    Field_Changed = models.CharField(max_length=100)
    Old_Value = models.TextField(null=True, blank=True)
    New_Value = models.TextField(null=True, blank=True)
    Changed_By = models.CharField(max_length=100) 
    Changed_At = models.DateTimeField(auto_now_add=True)


from django.utils.timezone import make_aware,is_aware
class Service_Ticket(models.Model):
    Call=models.CharField(max_length=100, blank=True, null=True)
    Call_Category=models.CharField(max_length=100, blank=True, null=True)
    Call_Type=models.CharField(max_length=100, blank=True, null=True)
    Call_Status=models.CharField(max_length=100, blank=True, null=True)
    Dealer=models.CharField(max_length=100, blank=True, null=True)
    Promblem_Summary=models.TextField(null=True,blank=True)
    Create_By=models.CharField(max_length=100, blank=True, null=True)
    Create_By_No=models.CharField(max_length=100, blank=True, null=True)
    Emp_No=models.CharField(max_length=100, blank=True, null=True)
    Emp_Name=models.CharField(max_length=100, blank=True, null=True)
    Ticket_No=models.CharField(max_length=100, blank=True, null=True)
    Customer_Name=models.CharField(max_length=100, blank=True, null=True)
    Contact_Person_Name=models.CharField(max_length=100, blank=True, null=True)
    Contact_Person_Number=models.CharField(max_length=100, blank=True, null=True)
    Customer_Email=models.CharField(max_length=100, blank=True, null=True)
    Customer_Company_Name=models.CharField(max_length=100, blank=True, null=True)
    State=models.CharField(max_length=100, blank=True, null=True)
    District_Location=models.CharField(max_length=100, blank=True, null=True)
    Emp_Status=models.CharField(max_length=100, blank=True, null=True)
    Remarks=models.CharField(max_length=100, blank=True, null=True)
    Visit_Date=models.DateField(blank=True, null=True)
    Start_From=models.CharField(max_length=250,null=True,blank=True)
    End_At=models.CharField(max_length=250,null=True,blank=True)
    Start_From_Time=models.DateTimeField(null=True,blank=True)
    End_At_Time=models.DateTimeField(null=True,blank=True)
    Worked_Hours=models.CharField(max_length=100, blank=True, null=True)
    Lal_Lon=models.JSONField(blank=True, null=True)
    Timestamp=models.JSONField(null=True,blank=True)
    Assist=models.CharField(max_length=100, blank=True, null=True)
    Division=models.CharField(max_length=100, blank=True, null=True)
    Call_Opened_Date=models.DateTimeField(null=True,blank=True)
    Call_Closed_Date=models.DateTimeField(null=True,blank=True)
    Call_Sub_Closed_Date=models.DateTimeField(null=True,blank=True)
    Hours=models.CharField(max_length=100, blank=True, null=True)
    Call_Sub_Status=models.CharField(max_length=100, blank=True, null=True)
    Machine_Model=models.CharField(max_length=100,null=True,blank=True)
    Machine_Status=models.CharField(max_length=250,null=True,blank=True)
    Machine_S_No=models.CharField(max_length=100, blank=True, null=True)
    Machine_Descrption=models.CharField(max_length=250, blank=True, null=True)
    Commission_Date=models.DateField(null=True,blank=True)
    Address=models.TextField(null=True,blank=True)
    Recommendation=models.CharField(max_length=100, blank=True, null=True)
    Timeline=models.JSONField(null=True,blank=True)
    Created_AT=models.DateTimeField(null=True,blank=True)
    Site_Location=models.CharField(max_length=250,blank=True,null=True)

    def save (self, *args, **kwargs):
        data=EmployeeAuth.objects.filter(name=self.Emp_No).exclude(Emp_Status='In Active').last()
        if data and not self.Emp_No:
            self.Emp_Name=data.name
        info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).exclude(Emp_Status='In Active').last()
        if info:
            self.Division=info.division
        info = EmployeeAuth.objects.filter(emp_id=self.Create_By_No).exclude(Emp_Status='In Active').last()
        if info:
            raise_division = info.division
            company_division = Master_Company_Division.objects.filter(Company_Division=raise_division).first()
            Div = company_division.Division_Code if company_division else ""
        else:
            Div = ""
        # company_division = Master_Company_Division.objects.filter(Company_Division=self.Division).first()
        # if company_division:
        #     Div = company_division.Division_Code
        # else:
        #     Div = ""
        if not self.Ticket_No:
            if not self.pk:
                count=Service_Ticket.objects.count()+1
                formatted_count = f'{count:04}'
                self.Ticket_No= f'{"ST"}-{Div}-{formatted_count}'
        if not self.Call_Status and not self.Call_Opened_Date :
            self.Call_Status="Open"
            self.Call_Opened_Date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Start_From and not self.Call_Status and not self.Call_Sub_Status:
            self.Call_Status='In Progress'
            self.Call_Sub_Status='In Progress'
        # if self.Emp_Status=='Accepted':
        #     self.Call_Status="Open"
        #     self.Call_Opened_Date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        if self.Call_Sub_Status =='Closed':
            self.Call_Sub_Closed_Date=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        data=EmployeeAuth.objects.filter(name=self.Create_By).exclude(Emp_Status='In Active').last()
        if data and not self.Create_By_No:
            self.Create_By_No=data.emp_id
        manchine=Master_Machine_Population.objects.filter(Machine_Sl_No=self.Machine_S_No,Model=self.Machine_Model).first()
        if manchine and not self.Machine_Status and not self.Address and not self.State:
            self.Machine_Status=manchine.Machine_Status
            self.Address=manchine.Address_Line1
            self.State=manchine.State

        if self.Start_From and not self.Start_From_Time:
            self.Visit_Date = date.today()
            self.Start_From_Time = make_aware(datetime.now())

        if self.End_At and not self.End_At_Time:
            self.End_At_Time = make_aware(datetime.now())

        if self.Start_From_Time and self.End_At_Time:
            try:
                start_time = self.Start_From_Time
                end_time = self.End_At_Time

                if not is_aware(start_time):
                    start_time = make_aware(start_time)
                if not is_aware(end_time):
                    end_time = make_aware(end_time)

                time_difference = end_time - start_time
                hours, remainder = divmod(time_difference.total_seconds(), 3600)
                minutes, _ = divmod(remainder, 60)
                self.Worked_Hours = f"{int(hours)} Hours {int(minutes)} Minutes"
            except Exception as e:
                self.Worked_Hours = f"Error: {str(e)}"
                
        service_ticket=Service_Visit.objects.filter(Ticket_No=self.Ticket_No,Emp_No=self.Emp_No).exists()
        if self.Ticket_No and self.End_At is not None:
            if not service_ticket:
                Service_Visit.objects.create(
                    Emp_No=self.Emp_No,
                    Emp_Name=self.Emp_Name,
                    Ticket_No=self.Ticket_No,
                    HMR=self.Hours,
                    Machine_Model=self.Machine_Model,
                    Machine_Serial_No=self.Machine_S_No,
                    Machine_Status=self.Machine_Status,
                    Contact_Person_No=self.Contact_Person_Number,
                    Contact_Person_Name=self.Contact_Person_Name,
                    Division=self.Division,
                    Customer_Name=self.Customer_Name,
                    Visit_Date=self.Visit_Date,
                    Loc_Start_From=self.Start_From,
                    Loc_End_At=self.End_At,
                    Loc_Start_From_Time=self.Start_From_Time,
                    Loc_End_At_Time=self.End_At_Time,
                    Worked_Hours=self.Worked_Hours,
                    Call_No=self.Call,
                    Type_Of_Service=self.Call_Type,
                    Call_No_Date_Open=datetime.now(),
                    Complaint=self.Promblem_Summary
                )
            
        super().save(*args, **kwargs)


class AMC(models.Model):
    Customer_Name = models.CharField(max_length=100,null=True,blank=True)
    Machine_Model = models.CharField(max_length=100,null=True,blank=True)
    Machine_Serial_No = models.CharField(max_length=100,null=True,blank=True)
    Contract_Start_Date = models.DateField(null=True,blank=True)
    Contract_End_Date = models.DateField(null=True,blank=True)
    No_Of_Visits=models.CharField(max_length=100,null=True,blank=True)
    Contract_Days=models.CharField(max_length=100,null=True,blank=True)
    Visit_Dates=models.JSONField(null=True,blank=True) 
    Creted_At=models.DateTimeField(null=True,blank=True)
    Creted_By=models.CharField(max_length=100,null=True,blank=True)
    Payment_Status=models.CharField(max_length=100,null=True,blank=True)
    Place=models.CharField(max_length=100,null=True,blank=True)
    Completed_Visit_Dates=models.JSONField(null=True,blank=True)

    def save(self, *args, **kwargs):
        if self.Contract_Start_Date and self.Contract_End_Date:
            delta = self.Contract_End_Date - self.Contract_Start_Date
            self.Contract_Days = str(delta.days)
            if not self.Visit_Dates:
                try:
                    num_visits = int(self.No_Of_Visits)
                    if num_visits > 0:
                        interval = delta.days // num_visits
                        visit_dates = [
                            (self.Contract_Start_Date + timedelta(days=i * interval)).isoformat()
                            for i in range(num_visits)
                        ]
                        self.Visit_Dates = visit_dates
                except ValueError:
                    self.Visit_Dates = None  

        super().save(*args, **kwargs)


class Tele_call(models.Model):
    Customer_Name = models.CharField(max_length=100)
    Machine_Model = models.CharField(max_length=100)
    Machine_Serial_No = models.CharField(max_length=100)
    Visit_Date = models.DateField()
    Remarks=models.TextField(null=True,blank=True)
    Create_At=models.DateTimeField(null=True,blank=True)
    Create_By=models.CharField(max_length=100,null=True,blank=True)


class EmployeeDeleteHistory(models.Model):
    emp_no = models.CharField(max_length=20)
    emp_name = models.CharField(max_length=100)
    deleted_at = models.DateTimeField(auto_now_add=True)
    face_image = models.ImageField(upload_to="delete_face_images/", null=True, blank=True)
    

class DeletedDefaultPermissionHistory(models.Model):
    Screen_Code = models.IntegerField(null=True, blank=True)
    update = models.BooleanField(default=False)
    View = models.BooleanField(default=False)
    Delete = models.BooleanField(default=False)
    Submit = models.BooleanField(default=False)
    deleted_at = models.DateTimeField(auto_now_add=True)
    deleted_by = models.CharField(max_length=100, null=True, blank=True) 
    deleted_at = models.DateTimeField(auto_now_add=True)


class Note_Data(models.Model):
    Emp_No = models.CharField(max_length=100,blank=True,null=True)
    Timestamp = models.CharField(max_length=100,blank=True,null=True)
    Title = models.CharField(max_length=100,blank=True,null=True)
    Description = models.TextField(null=True,blank=True)
    Date = models.DateField(null=True,blank=True)
    Note_Type = models.CharField(max_length=100,null=True,blank=True)
    Tags = models.JSONField(default=list, blank=True, null=True)
    Note_Id = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.pk:
            self.Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            note_count = Note_Data.objects.filter(Emp_No=self.Emp_No, Date=self.Date).count()
            self.Note_Id = f"Note-{note_count + 1}"
        super().save(*args, **kwargs)
        
        

class Master_Parts_Data(models.Model):
    Part_No = models.CharField(max_length=100,null=True,blank=True)
    Part_Desc = models.CharField(max_length=100,null=True,blank=True)
    Alias = models.CharField(max_length=100,null=True,blank=True)
    ltrs = models.FloatField(default=0)
    Category1 = models.CharField(max_length=100,null=True,blank=True)
    Category2 = models.CharField(max_length=100,null=True,blank=True)
    Type = models.CharField(max_length=100,null=True,blank=True)
    Basic_Unit = models.CharField(max_length=100,null=True,blank=True)
    HSN_Code = models.BigIntegerField(null=True,blank=True)
    Alt_Unit = models.CharField(max_length=100,null=True,blank=True)
    Selling_With_Effect_From = models.DateField(null=True,blank=True)
    Selling_From_Date = models.DateField(null=True,blank=True)
    Selling_To_Date = models.DateField(null=True,blank=True)
    Selling_CGST = models.FloatField(default=0)
    Selling_SGST = models.FloatField(default=0)
    Selling_IGST = models.FloatField(default=0)
    Purchase_Price = models.FloatField(default=0)
    Selling_Price = models.FloatField(default=0)
    Selling_CESS = models.FloatField(default=0)
    Product_Category = models.CharField(max_length=100,null=True,blank=True)
    ECom_Product = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,null=True,blank=True)
    MOQ = models.CharField(max_length=100,null=True,blank=True)
    Superseed = models.CharField(max_length=100,null=True,blank=True)
    Category3 = models.CharField(max_length=100,null=True,blank=True)
    Category4 = models.CharField(max_length=100,null=True,blank=True)
    Category5 = models.CharField(max_length=100,null=True,blank=True)
    Category6 = models.CharField(max_length=100,null=True,blank=True)
    Brand = models.CharField(max_length=100,null=True,blank=True)
    Sub_Type = models.CharField(max_length=100,null=True,blank=True)
    Purchase_With_Effect_From = models.DateField(null=True,blank=True)
    Purchase_To_Date = models.DateField(null=True,blank=True)
    Purchase_From_Date = models.DateField(null=True,blank=True)
    Purchase_CGST = models.FloatField(default=0)
    Purchase_SGST = models.FloatField(default=0)
    Purchase_IGST = models.FloatField(default=0)
    Purchase_CESS = models.FloatField(default=0)
    Created_By_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Modified_By_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Modified_Timestamp = models.CharField(max_length=100,null=True,blank=True)
    Update = models.CharField(max_length=100,null=True,blank=True)

    def save(self,*args,**kwargs):
        if not self.pk:
            if self.Created_By_Emp_No:
                self.Created_Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Modified_By_Emp_No:
            self.Modified_Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        super().save(*args,**kwargs)

class Master_Parts_Type_Field(models.Model):
    Type = models.CharField(max_length=100,null=True,blank=True)

class Master_Product_Category_Field(models.Model):
    Product_Category = models.CharField(max_length=100,null=True,blank=True)

class Master_Ecom_Product_Field(models.Model):
    Ecom_Product = models.CharField(max_length=100,null=True,blank=True)

class Master_Status_Field(models.Model):
    Status = models.CharField(max_length=100,null=True,blank=True)


class Master_Alt_Units_Field(models.Model):
    Alt_Units = models.CharField(max_length=100,null=True,blank=True)

class Master_Gst_Percentage(models.Model):
    IGST = models.FloatField(default = 0)


class Tr_Timelines(models.Model):
    Type=models.CharField(max_length=100,null=True,blank=True)
    Days=models.CharField(max_length=100,null=True,blank=True)

class Master_Type_Field_Customer(models.Model):
    Type = models.CharField(max_length=100,null=True,blank=True)


class Projects_Maintance(models.Model):
    Create_By=models.CharField(max_length=100,null=True,blank=True)
    Create_At=models.CharField(max_length=100)
    Project_Title=models.TextField(null=True,blank=True) 
    Project_Client_Name=models.CharField(max_length=100,null=True,blank=True)
    Project_Handle_By=models.CharField(max_length=100,null=True,blank=True)
    Start_Date=models.DateField(null=True,blank=True)
    End_Date=models.DateField(null=True,blank=True)
    Working_Days=models.CharField(max_length=100,null=True,blank=True)
    Delay=models.CharField(max_length=100,null=True,blank=True)
    Unique_Project_ID=models.CharField(max_length=250,null=True,blank=True)
    Unique_ID=models.CharField(max_length=250,null=True,blank=True)
    key=models.CharField(max_length=50,null=True,blank=True)
    Parent_key=models.CharField(max_length=50,null=True,blank=True)
    Topic_Name=models.CharField(max_length=250,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Unique_Project_ID:
            prefix = "Druvoclient"
            count = Projects_Maintance.objects.filter(Unique_Project_ID__startswith=prefix).count() + 1
            self.Unique_Project_ID = f"{prefix}{str(count).zfill(5)}"

        if not self.Unique_ID:
            sub_count = Projects_Maintance.objects.filter(Unique_Project_ID=self.Unique_Project_ID).count() + 1
            self.Unique_ID = f"{self.Unique_Project_ID}-{sub_count}"
         
        super().save(*args, **kwargs)
        
        

class Tasks_Projects_Maintance(models.Model):
    Create_By=models.CharField(max_length=100,null=True,blank=True)
    Create_At=models.CharField(max_length=100)
    Project_Title=models.TextField(null=True,blank=True)
    Project_Describtion=models.TextField(null=True,blank=True)
    Project_Handle_By=models.JSONField(null=True,blank=True)
    Count=models.CharField(max_length=100,null=True,blank=True)
    Start_Date=models.DateField(null=True,blank=True)
    End_Date=models.DateField(null=True,blank=True)  
    Working_Days=models.CharField(max_length=100,null=True,blank=True)
    Unique_Project_ID=models.CharField(max_length=250,null=True,blank=True)
    key=models.CharField(max_length=50,null=True,blank=True)
    Parent_key=models.CharField(max_length=50,null=True,blank=True)
    
    def save(self, *args, **kwargs):
        if not self.Unique_Project_ID:
            prefix = self.Project_Title[:2].upper() if self.Project_Title else 'XX'
            
            now = timezone.now()
            date_part = now.strftime('%y%m')

            count = Tasks_Projects_Maintance.objects.count() + 1
            
            self.Unique_Project_ID = f'PR{prefix}{date_part}-{count}'

        if not self.Working_Days and self.Start_Date and self.End_Date:
            if isinstance(self.Start_Date, str):
                start_date = datetime.strptime(self.Start_Date, '%Y-%m-%d').date()
            else:
                start_date = self.Start_Date

            if isinstance(self.End_Date, str):
                end_date = datetime.strptime(self.End_Date, '%Y-%m-%d').date()
            else:
                end_date = self.End_Date

            self.Working_Days = (end_date - start_date).days
         
        super().save(*args, **kwargs)


class Tasks_Projects_Data(models.Model):
    Unique_Project_ID=models.CharField(max_length=250,null=True,blank=True)
    Unique_ID=models.CharField(max_length=250,null=True,blank=True)
    Project_Describtion=models.TextField(null=True,blank=True)
    Project_Title=models.TextField(null=True,blank=True)
    Count=models.CharField(max_length=100,null=True,blank=True)
    Update_Date=models.DateField(null=True,blank=True)
    Create_By=models.CharField(max_length=100,null=True,blank=True)
    Create_At=models.CharField(max_length=100)
    Attachments=models.FileField(upload_to='attachments/',null=True,blank=True)
    Extended_Start_Date=models.DateField(null=True,blank=True)
    Extended_End_Date=models.DateField(null=True,blank=True)
    Remarks=models.TextField(null=True,blank=True)
    Status=models.CharField(max_length=100,null=True,blank=True)
    Key=models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.Unique_ID:
            sub_count = Tasks_Projects_Data.objects.filter(Unique_Project_ID=self.Unique_Project_ID).count() + 1
            self.Unique_ID = f"{self.Unique_Project_ID}-{sub_count}"
         
        super().save(*args, **kwargs)


class Attendance_Tanishq(models.Model):
    emp_name = models.CharField(max_length=100)
    date = models.DateField()
    status = models.CharField(max_length=10)  # "P", "AB", "MJ", etc.
    division = models.CharField(max_length=100)
    
    class Meta:
        unique_together = ('emp_name', 'date')


class Master_Shifts(models.Model):
    Shift_Name=models.CharField(max_length=100,null=True,blank=True)
    Start_Time=models.CharField(max_length=100,null=True,blank=True)
    End_Time=models.CharField(max_length=100,null=True,blank=True)

class Employee_Shifts(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    Shift_Name=models.CharField(max_length=100,null=True,blank=True)
    Shift_Start_Time=models.CharField(max_length=100,null=True,blank=True)
    Shift_End_Time=models.CharField(max_length=100,null=True,blank=True)
    Date_Time=models.DateTimeField(auto_now=True)
    Start_Date=models.DateField(null=True,blank=True)
    End_Date=models.DateField(null=True,blank=True)
    def save(self, *args,**kwargs):
        if self.Shift_Name:
            info=Master_Shifts.objects.filter(Shift_Name=self.Shift_Name).first()
            if not self.Shift_Start_Time and not self.Shift_End_Time:
                self.Shift_Start_Time=info.Start_Time
                self.Shift_End_Time=info.End_Time
        super().save(*args, **kwargs)

class PaySheet_OT(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.BigIntegerField(null=True,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Employee_Name=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Location=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    PF_No=models.CharField(max_length = 100,null=True,blank=True)
    UAN=models.CharField(max_length = 100,null=True,blank=True)
    ESI_No=models.CharField(max_length = 100,null=True,blank=True)
    Earning_Gross_Actual=models.BigIntegerField(default=0)
    Basic_Actual=models.BigIntegerField(default=0)
    HRA_Actual=models.BigIntegerField(default=0)
    Special_Allowance_Actual=models.BigIntegerField(default=0)
    Food_Allowance_Actual=models.BigIntegerField(default=0)
    Gross_Actual=models.BigIntegerField(default=0)
    Total_Gross_Actual=models.BigIntegerField(default=0)
    PF_Actual=models.BigIntegerField(default=0)
    ESI_Actual=models.BigIntegerField(default=0)
    PT_Actual=models.BigIntegerField(default=0)
    Total_Days=models.BigIntegerField(default=0)
    Absent_LOP=models.FloatField(default=0)
    Net_Days=models.FloatField(default=0)
    Basic_Current=models.BigIntegerField(default=0)
    HRA_Current=models.BigIntegerField(default=0)
    Special_Allowance_Current=models.BigIntegerField(default=0)
    Food_Allowane_Current=models.BigIntegerField(default=0)
    Gross_Current=models.BigIntegerField(default=0)
    Arrears_Current=models.BigIntegerField(default=0)
    Arrears_Remarks = models.CharField(max_length = 100,null = True)
    Total_Gross_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current_Remarks = models.CharField(max_length = 100,null = True)
    PF_Current=models.BigIntegerField(default=0)
    ESI_Current=models.BigIntegerField(default=0)
    PT_Current=models.BigIntegerField(default=0)
    TDS_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current_Remarks=models.CharField(max_length = 100,null = True)
    Other_Deductions_Current=models.BigIntegerField(default=0)
    Other_Deductions_Current_Remarks = models.CharField(max_length = 100,null = True)
    Total_Earnings=models.BigIntegerField(default=0)
    Total_Deductions=models.BigIntegerField(default=0)
    Net_Payable = models.BigIntegerField(default = 0)
    Status=models.CharField(max_length=100,default="pending")
    PF_Basic=models.BigIntegerField(default=0)
    PF_EE=models.BigIntegerField(default=0)
    Total_PF=models.BigIntegerField(default=0)
    EE_Gross=models.BigIntegerField(default=0)
    ESI_EE=models.BigIntegerField(default=0)
    ER=models.BigIntegerField(default=0)
    Total_EE_ER=models.BigIntegerField(default=0)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    Bank_Acc_No=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    PAN=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    PaySheet_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Month_Days = models.IntegerField(null=True,blank=True)
    Rolls=models.CharField(max_length=100,null=True,blank=True)
    Month_ID = models.CharField(max_length=100,null=True,blank=True)
    sequence = models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks_Post = models.CharField(max_length=100,null=True,blank=True)
    Bh_Status = models.CharField(max_length=100,default="pending")
    Send_To_Finance = models.CharField(max_length=100,null=True,blank=True)
    Finance_Release = models.CharField(max_length=100,default="pending")
    Payment_Status = models.CharField(max_length=100,default="open")
    Employee_Status = models.CharField(max_length=100, null=True, blank=True)
    Hold_Status=models.CharField(max_length=100, null=True, blank=True)
    Hold_Status_Date=models.DateField(null=True, blank=True)
    Hold_Status_Updated_By=models.CharField(max_length=100, null=True, blank=True)
    Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
    UTR_No= models.CharField(max_length=100,null=True,blank=True)
    uploaded_Date=models.DateField(null=True, blank=True)
    Released_Status=models.CharField(max_length=100,null=True,blank=True)
    OT_Hours=models.CharField(max_length=100,null=True,blank=True)
    OT_Amount=models.CharField(max_length=100,null=True,blank=True)
    Loss_Amount=models.CharField(max_length=100,null=True,blank=True)
    Loss_Hours=models.CharField(max_length=100,null=True,blank=True)


class Other_PaySheet_OT(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.BigIntegerField(null=True,blank=True)
    Division=models.CharField(max_length=100,blank=True)
    Company=models.CharField(max_length=100,blank=True)
    Employee_Name=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Location=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.DateField(null=True,blank=True)
    Earning_Gross_Actual=models.BigIntegerField(default=0)
    Basic_Actual=models.BigIntegerField(default=0)
    HRA_Actual=models.BigIntegerField(default=0)
    Special_Allowance_Actual=models.BigIntegerField(default=0)
    Food_Allowance_Actual=models.BigIntegerField(default=0)
    Gross_Actual=models.BigIntegerField(default=0)
    Total_Gross_Actual=models.BigIntegerField(default=0)
    Total_Days=models.BigIntegerField(default=0)
    Absent_LOP=models.FloatField(default=0)
    Net_Days=models.FloatField(default=0)
    Basic_Current=models.BigIntegerField(default=0)
    HRA_Current=models.BigIntegerField(default=0)
    Special_Allowance_Current=models.BigIntegerField(default=0)
    Food_Allowane_Current=models.BigIntegerField(default=0)
    Gross_Current=models.BigIntegerField(default=0)
    Total_Gross_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current=models.BigIntegerField(default=0)
    Other_Reimbursments_Current_Remarks = models.CharField(max_length = 100,null = True)
    Salary_Advance_Loan_Current=models.BigIntegerField(default=0)
    Salary_Advance_Loan_Current_Remarks=models.CharField(max_length = 100,null = True)
    Other_Deductions_Current=models.BigIntegerField(default=0)
    Other_Deductions_Current_Remarks = models.CharField(max_length = 100,null = True)
    Total_Earnings=models.BigIntegerField(default=0)
    Total_Deductions=models.BigIntegerField(default=0)
    Net_Payable = models.BigIntegerField(default = 0)
    Status=models.CharField(max_length=100,default="pending")
    Total_EE_ER=models.BigIntegerField(default=0)
    Bank_Name=models.CharField(max_length=100,null=True,blank=True)
    Bank_Branch=models.CharField(max_length=100,null=True,blank=True)
    Bank_Acc_No=models.CharField(max_length=100,null=True,blank=True)
    IFSC_Code=models.CharField(max_length=100,null=True,blank=True)
    PAN=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    PaySheet_Remarks=models.CharField(max_length=100,null=True,blank=True)
    Month_Days = models.IntegerField(null=True,blank=True)
    Rolls=models.CharField(max_length=100,null=True,blank=True)
    Month_ID = models.CharField(max_length=100,null=True,blank=True)
    sequence = models.CharField(max_length=100,null=True,blank=True)
    Send_To_Bh = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks = models.CharField(max_length=100,null=True,blank=True)
    Bh_Remarks_Post = models.CharField(max_length=100,null=True,blank=True)
    Bh_Status = models.CharField(max_length=100,default="pending")
    Send_To_Finance = models.CharField(max_length=100,null=True,blank=True)
    Finance_Release = models.CharField(max_length=100,default="pending")
    Payment_Status = models.CharField(max_length=100,default="open")
    Employee_Status = models.CharField(max_length=100, null=True, blank=True)
    Hold_Status=models.CharField(max_length=100, null=True, blank=True)
    Hold_Status_Date=models.DateField(null=True, blank=True)
    Hold_Status_Updated_By=models.CharField(max_length=100, null=True, blank=True)
    Payment_Amount= models.CharField(max_length=100,null=True,blank=True)
    UTR_No= models.CharField(max_length=100,null=True,blank=True)
    uploaded_Date=models.DateField(null=True, blank=True)
    Released_Status=models.CharField(max_length=100,null=True,blank=True)
    OT_Hours=models.CharField(max_length=100,null=True,blank=True)
    OT_Amount=models.CharField(max_length=100,null=True,blank=True)
    Loss_Amount=models.CharField(max_length=100,null=True,blank=True)
    Loss_Hours=models.CharField(max_length=100,null=True,blank=True)


class Assets_Master(models.Model):
    Asset_Name=models.CharField(max_length=100, blank=True, null=True)
    Departs=models.JSONField(null=True,blank=True)


class Assets(models.Model):
    Emp_No=models.CharField(max_length=100, blank=True, null=True)
    Emp_Name=models.CharField(max_length=100, blank=True, null=True)
    Department=models.CharField(max_length=100, blank=True, null=True)
    Asset_Name=models.CharField(max_length=100, blank=True, null=True)
    Status=models.CharField(max_length=100, blank=True, null=True)
    Given_Date=models.DateField(blank=True, null=True)
    Return_Date=models.DateField(blank=True, null=True)
    Create_By=models.CharField(max_length=100, blank=True, null=True)
    Return_By=models.CharField(max_length=100, blank=True, null=True)
    Created_At=models.CharField(max_length=100, blank=True, null=True)


class Full_Final_Settlement(models.Model):
    Emp_No=models.CharField(max_length=100,null=True,blank=True)
    Emp_Name=models.CharField(max_length=100,null=True,blank=True)
    DOJ=models.CharField(max_length=100,null=True,blank=True)
    Designation=models.CharField(max_length=100,null=True,blank=True)
    Department=models.CharField(max_length=100,null=True,blank=True)
    Branch=models.CharField(max_length=100,null=True,blank=True)
    Resignation_Date=models.DateField(null=True,blank=True)
    Relieving_Date=models.DateField(null=True,blank=True)
    Salary_Payabe_Days=models.CharField(max_length=100,null=True,blank=True)
    Actual_Basic=models.CharField(max_length=100,null=True,blank=True)
    Actual_HRA=models.CharField(max_length=100,null=True,blank=True)
    Actual_Spl_Allow=models.CharField(max_length=100,null=True,blank=True)
    Actual_Arrears=models.CharField(max_length=100,null=True,blank=True)
    Actual_Totals=models.CharField(max_length=100,null=True,blank=True)
    Current_Earnings_Basic=models.CharField(max_length=100,null=True,blank=True)
    Current_Earning_HRA=models.CharField(max_length=100,null=True,blank=True)
    Current_Earning_Spl_Allow=models.CharField(max_length=100,null=True,blank=True)
    Current_Earning_Arrears=models.CharField(max_length=100,null=True,blank=True)
    Current_Earning_Totals=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_PF=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_ESI=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_TDS=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_PT=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_Advance=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_Loans=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_Any_Other=models.CharField(max_length=100,null=True,blank=True)
    Current_Deductions_Totals=models.CharField(max_length=100,null=True,blank=True)
    Leaves_Pre_Year=models.CharField(max_length=100,null=True,blank=True)
    Leaves_Current_Year=models.CharField(max_length=100,null=True,blank=True)
    Leaves_Total=models.CharField(max_length=100,null=True,blank=True)
    Leaves_Total_Amount=models.CharField(max_length=100,null=True,blank=True)
    No_Of_Years_Service=models.CharField(max_length=100,null=True,blank=True)
    Payable_Gratuity=models.CharField(max_length=100,null=True,blank=True)
    No_Of_Months_Eligible=models.CharField(max_length=100,null=True,blank=True)
    Payable_Bonus=models.CharField(max_length=100,null=True,blank=True)
    Grand_Total=models.CharField(max_length=100,null=True,blank=True)
    TR_Bills=models.CharField(max_length=100,null=True,blank=True)
    Any_Other_Deductions=models.CharField(max_length=100,null=True,blank=True)
    Total_Payable_Amount=models.CharField(max_length=100,null=True,blank=True)
    Created_By=models.CharField(max_length=100,null=True,blank=True)
    Created_By_Status=models.CharField(max_length=100,null=True,blank=True)
    BH_Status=models.CharField(max_length=100,null=True,blank=True)
    BH_Emp=models.CharField(max_length=100,null=True,blank=True)
    DH_Status=models.CharField(max_length=100,null=True,blank=True)
    DH_Emp=models.CharField(max_length=100,null=True,blank=True)
    Created_At=models.DateTimeField(null=True,blank=True)
    Modified_Data=models.JSONField(null=True,blank=True)
    def save(self, *args, **kwargs):
        try:
            pay_actual = Pay_Details_Actual.objects.filter(Emp_No=self.Emp_No).latest('id')
            self.Actual_Basic = pay_actual.Basic_Actual
            self.Actual_HRA = pay_actual.HRA_Actual
            self.Actual_Spl_Allow = pay_actual.Special_Allowance_Actual
        except Pay_Details_Actual.DoesNotExist:
            pass  
        try:
            paysheet_data = PaySheet.objects.filter(Emp_No=self.Emp_No).latest('id')
            if paysheet_data.Payment_Status.lower() == "hold":
                self.Salary_Payabe_Days =paysheet_data.Net_Days
                self.Current_Earnings_Basic=paysheet_data.Basic_Current
                self.Current_Earning_HRA=paysheet_data.HRA_Current
                self.Current_Earning_Spl_Allow=paysheet_data.Special_Allowance_Current
                self.Current_Earning_Arrears=paysheet_data.Arrears_Current
                self.Current_Deductions_PF=paysheet_data.PF_Current
                self.Current_Deductions_ESI=paysheet_data.ESI_Current
                self.Current_Deductions_TDS=paysheet_data.TDS_Current
                self.Current_Deductions_PT=paysheet_data.PT_Current
                self.Current_Deductions_Advance=paysheet_data.Salary_Advance_Loan_Current
        except PaySheet.DoesNotExist:
            pass 

        try:
            if self.Relieving_Date:
                prev_year = self.Relieving_Date.year - 1
                prev_leaves = Leaves_Data.objects.filter(Emp_No=self.Emp_No,year=prev_year).latest('id')
                self.Leaves_Pre_Year = prev_leaves.Total_Earned_Leaves
        except Leaves_Data.DoesNotExist:
            prev_leaves = None

        try:
            if self.Relieving_Date:
                year = self.Relieving_Date.year
                current_leaves = Leaves_Data.objects.filter(Emp_No=self.Emp_No, year=year).latest('id')
            if current_leaves and prev_leaves:
                current_val = float(current_leaves.Total_Earned_Leaves)
                prev_val = float(prev_leaves.Total_Earned_Leaves)
                diff = current_val - prev_val
                self.Leaves_Current_Year = str(diff)
        except:
            pass
        if not  self.No_Of_Years_Service:
            try:
                if self.DOJ and self.Relieving_Date:
                    doj = datetime.strptime(self.DOJ, "%Y-%m-%d").date()  # adjust format if needed
                    dor = self.Relieving_Date

                    delta_years = dor.year - doj.year - ((dor.month, dor.day) < (doj.month, doj.day))
                    self.No_Of_Years_Service = str(delta_years)
            except Exception:
                self.No_Of_Years_Service = "0"

        if not self.Leaves_Total:
            try:
                leaves_current = float(self.Leaves_Current_Year or 0)
                leaves_prev = float(self.Leaves_Pre_Year or 0)
                self.Leaves_Total = str(leaves_current + leaves_prev)
            except (ValueError, TypeError):
                self.Leaves_Total = "0"
        if not self.Actual_Totals:
            try:
                actual_basic = float(self.Actual_Basic or 0)
                actual_hra = float(self.Actual_HRA or 0)
                actual_spl = float(self.Actual_Spl_Allow or 0)
                actual_arrears = float(self.Actual_Arrears or 0)
                self.Actual_Totals = str(actual_basic + actual_hra + actual_spl + actual_arrears)
            except (ValueError, TypeError):
                self.Actual_Totals = "0"
        if not self.Current_Earning_Totals:
            try:
                earning_basic = float(self.Current_Earnings_Basic or 0)
                earning_hra = float(self.Current_Earning_HRA or 0)
                earning_spl = float(self.Current_Earning_Spl_Allow or 0)
                earning_arrears = float(self.Current_Earning_Arrears or 0)
                self.Current_Earning_Totals = str(earning_basic + earning_hra + earning_spl + earning_arrears)
            except (ValueError, TypeError):
                self.Current_Earning_Totals = "0"
        if not self.Current_Deductions_Totals :
            try:
                pf = float(self.Current_Deductions_PF or 0)
                esi = float(self.Current_Deductions_ESI or 0)
                tds = float(self.Current_Deductions_TDS or 0)
                pt = float(self.Current_Deductions_PT or 0)
                adv = float(self.Current_Deductions_Advance or 0)
                loans = float(self.Current_Deductions_Loans or 0)
                other = float(self.Current_Deductions_Any_Other or 0)
                self.Current_Deductions_Totals = str(pf + esi + tds + pt + adv + loans + other)
            except (ValueError, TypeError):
                self.Current_Deductions_Totals = "0"
        if not self.Leaves_Total_Amount:
            try:
                basic = float(self.Actual_Basic or 0)
                leaves_total = float(self.Leaves_Total or 0)
                eligible_leaves = leaves_total if leaves_total < 45 else 45
                self.Leaves_Total_Amount = str((basic / 26) * eligible_leaves)
            except Exception as e:
                self.Leaves_Total_Amount = "0"
        if not self.Payable_Gratuity:
            try:
                years = float(self.No_Of_Years_Service or 0)
                if years > 5:
                    basic = float(self.Actual_Basic or 0)
                    self.Payable_Gratuity = str((basic * 15 / 26) * years)
                else:
                    self.Payable_Gratuity = "Not Eligible"
            except Exception as e:
                self.Payable_Gratuity = "Not Eligible"

        super().save(*args, **kwargs)



# class Master_Appraisal_Percentage(models.Model):
#     From_Rating = models.FloatField(default=0)  
#     To_Rating = models.FloatField(default=0)
#     Percentage = models.FloatField(default=0)



class Form16Saving(models.Model):
    emp_no = models.CharField(max_length=50)
    finance_year = models.CharField(max_length=20)
    saving_type = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    lifetime = models.CharField(max_length=50, null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)




    
# class Updated_LoanLead(models.model):
#     Lead_Date = models.DateField(default=date.today)
#     Lead_Id = models.CharField(max_length=100, unique=True, null=True, blank=True)
#     Lead_Name = models.CharField(max_length=100, null=True, blank=True)
#     customer_name = models.CharField(max_length=250)
#     Customer_Address = models.CharField(max_length=250, null=True, blank=True)
#     customer_contact = models.CharField(max_length=15)
#     Contact_Person = models.CharField(max_length=100, null=True, blank=True)
#     loan_type = models.CharField(max_length=100)
#     loan_amount = models.DecimalField(max_digits=12, decimal_places=2)
#     broker_name = models.CharField(max_length=200)
#     broker_contact = models.CharField(max_length=15)
#     bank_name = models.CharField(max_length=200, null=True, blank=True)
#     bank_response = models.TextField(null=True, blank=True)
#     created_at = models.DateTimeField(auto_now_add=True)
#     updated_at = models.DateTimeField(auto_now=True)


    
    


    