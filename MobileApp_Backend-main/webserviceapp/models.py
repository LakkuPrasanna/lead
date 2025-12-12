
from django.db import models
from django.utils import timezone
from clientapp.models import office_details_emp
from datetime import datetime
# Create your models here.


class Issue_Raise(models.Model):
    Issue_ID = models.CharField(max_length = 250,null = True,blank = True)
    Issue_Title=models.CharField(max_length = 250,null = True,blank = True)
    Issue_Description = models.TextField(null = True,blank = True)
    Issue_Raised_By = models.CharField(max_length = 100,null = True,blank = True)
    Issue_attachement= models.FileField(upload_to='issue_attachment/', null = True,blank = True)
    Issue_Raised_Timeline = models.CharField(max_length = 100,null = True,blank = True)
    Issue_Status = models.CharField(max_length = 100,null = True,blank = True)
    Issue_Accepted_By = models.CharField(max_length = 100,null = True,blank = True)
    Issue_Accepted_By_Timeline = models.CharField(max_length = 100,null = True,blank = True)
    Type_Of_Issue = models.CharField(max_length = 100,null = True,blank = True)
    Deadline = models.CharField(max_length = 100,null = True,blank = True)
    Assign_By = models.CharField(max_length = 100,null = True,blank = True)
    Assign_By_Name= models.CharField(max_length = 100,null = True,blank = True)
    Assign_To = models.CharField(max_length = 100,null = True,blank = True)
    Assign_To_Name = models.CharField(max_length = 100,null = True,blank = True)
    Assign_Status = models.CharField(max_length = 100,null = True,blank = True)
    Assign_To_Remarks = models.TextField(null = True,blank = True)
    Assign_Timeline= models.CharField(max_length = 100,null = True,blank = True)
    Accepted_Timeline = models.CharField(max_length = 100,null = True,blank = True)
    Closed_Timeline = models.CharField(max_length = 100,null = True,blank = True)
    def save(self, *args, **kwargs):
        if not self.Issue_ID and self.Issue_Raised_By:
            try:
                # Get division from employee
                office_info = office_details_emp.objects.get(Emp_No=self.Issue_Raised_By)
                division = office_info.Division

                # Get all emp_nos in that division
                emp_nos_in_division = office_details_emp.objects.filter(Division=division).values_list('Emp_No', flat=True)

                # Count issues for this division
                count = Issue_Raise.objects.filter(Issue_Raised_By__in=emp_nos_in_division).count() + 1

                # Format issue ID
                self.Issue_ID = f"{division.upper()}-ISSUE-{count:04d}"

            except office_details_emp.DoesNotExist:
                self.Issue_ID = f"UNKNOWN-ISSUE-{timezone.now().strftime('%Y%m%d%H%M%S')}"

        if not self.Issue_Accepted_By_Timeline and self.Issue_Status == 'Accepted':
            self.Issue_Accepted_By_Timeline=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Assign_To is not None:
            off_info=office_details_emp.objects.get(Emp_No=self.Assign_To)
            if off_info:
                self.Assign_To_Name=off_info.Emp_Name
        if self.Assign_By is not None:
            off_info=office_details_emp.objects.get(Emp_No=self.Assign_By)
            if off_info:
                self.Assign_By_Name=off_info.Emp_Name

        if not self.Assign_Timeline and self.Assign_To:
            self.Assign_Timeline=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.Accepted_Timeline and self.Assign_Status == 'Accepted':
            self.Accepted_Timeline=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if not self.Closed_Timeline and self.Assign_Status == 'Closed':
            self.Closed_Timeline=datetime.now().strftime('%Y-%m-%d %H:%M:%S')

        super().save(*args, **kwargs)
        
class Issue_Discussion(models.Model):
    Issue_ID = models.CharField(max_length=250, null=True, blank=True)
    From_Emp = models.CharField(max_length=100, null=True, blank=True)
    From_Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    To_Emp = models.CharField(max_length=100, null=True, blank=True)
    To_Emp_Name = models.CharField(max_length=100, null=True, blank=True)
    Message = models.TextField(null=True, blank=True)
    Timestamp = models.CharField(max_length=100, null=True, blank=True)
    Read_Status = models.BooleanField(default=False)
    
    def save(self, *args, **kwargs):
        if not self.Timestamp:
            self.Timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # Get employee names if they're not provided
        if self.From_Emp and not self.From_Emp_Name:
            try:
                from_emp_info = office_details_emp.objects.get(Emp_No=self.From_Emp)
                self.From_Emp_Name = from_emp_info.Emp_Name
            except office_details_emp.DoesNotExist:
                pass
                
        if self.To_Emp and not self.To_Emp_Name:
            try:
                to_emp_info = office_details_emp.objects.get(Emp_No=self.To_Emp)
                self.To_Emp_Name = to_emp_info.Emp_Name
            except office_details_emp.DoesNotExist:
                pass
                
        super().save(*args, **kwargs)


