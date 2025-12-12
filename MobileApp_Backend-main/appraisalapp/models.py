from django.db import models
from datetime import date
from clientapp.models import EmployeeAuth,office_details_emp
from datetime import datetime,date

class Peer_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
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
    Biggest_achievements = models.FloatField(default=0)
    Biggest_Achievements_Text = models.TextField(null=True,blank=True)
    Biggest_challenges_faced = models.FloatField(default=0)
    Biggest_challenges_faced_Text = models.TextField(null=True,blank=True)
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    Mean_Score = models.CharField(max_length=100,null=True,blank=True)
    Std_Deviation = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Accept")
    Peer_No = models.CharField(max_length=100,null=True,blank=True)
    Sum = models.FloatField(null=True,blank=True)
    Updated_Status = models.BooleanField(default=False)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Revert_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)    
    Submit_Status = models.CharField(max_length=100,default=False)
    Skip_Status = models.CharField(max_length=100,null=True)
    Skip_Remarks = models.TextField(null=True,blank=True)
    ASSESSMENT_MAPPING1 = {
        "Never": 1.0,
        "Rarely": 2.0,
        "Sometimes": 3.0,
        "Often": 4.0,
        "Always": 5.0
    }
    ASSESSMENT_MAPPING2 = {
        "Never": 5.0,
        "Rarely": 4.0,
        "Sometimes": 3.0,
        "Often": 2.0,
        "Always": 1.0
    }
    def save(self, *args, **kargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Updated_Status is True:
            self.Revert_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year
        if self.Date.month >= 4:
            financial_year_start = self.Date.year
            financial_year_end = self.Date.year + 1
        else:
            financial_year_start = self.Date.year - 1
            financial_year_end = self.Date.year
        self.Period = f"{financial_year_start}-{financial_year_end}"
        if self.Month in ["January", "February", "March"]:
            self.Quarter = "Q4"
        elif self.Month in ["April", "May", "June"]:
            self.Quarter = "Q1"
        elif self.Month in ["July", "August", "September"]:
            self.Quarter = "Q2"
        elif self.Month in ["October", "November", "December"]:
            self.Quarter = "Q3"
        off_info = EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info2 = EmployeeAuth.objects.filter(emp_id=self.Created_Emp_No).last()
        if off_info2:
            self.Created_Emp_Name = off_info2.name
        off_info3 = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info3:
            self.Department = off_info3.Department
        def convert_to_float(value):
            try:
                return float(value) if value is not None else 0.0
            except ValueError:
                return 0.0
        self.Team_player = self.ASSESSMENT_MAPPING1.get(self.Team_player, self.Team_player)
        self.Frequently_late = self.ASSESSMENT_MAPPING2.get(self.Frequently_late, self.Frequently_late)
        self.Frequently_absent = self.ASSESSMENT_MAPPING2.get(self.Frequently_absent, self.Frequently_absent)
        self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING2.get(self.Productivity_behavior_impact, self.Productivity_behavior_impact)
        self.Well_disciplined = self.ASSESSMENT_MAPPING1.get(self.Well_disciplined, self.Well_disciplined)
        self.Work_completed_on_time = self.ASSESSMENT_MAPPING1.get(self.Work_completed_on_time, self.Work_completed_on_time)
        self.Missed_deadlines = self.ASSESSMENT_MAPPING2.get(self.Missed_deadlines, self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING2.get(self.Verbally_abusive_to_colleagues, self.Verbally_abusive_to_colleagues)
        if self.pk is None:
            existing_count = Peer_Assessment.objects.filter(Period=self.Period, Emp_No=self.Emp_No).count() + 1
            self.Peer_No = f"Peer{existing_count}"
        self.Sum = (
            self.Communication +
            convert_to_float(self.Team_player) +
            convert_to_float(self.Frequently_late) +
            convert_to_float(self.Frequently_absent) +
            convert_to_float(self.Productivity_behavior_impact) +
            convert_to_float(self.Well_disciplined) +
            convert_to_float(self.Work_completed_on_time) +
            convert_to_float(self.Missed_deadlines) +
            convert_to_float(self.Biggest_achievements) +
            convert_to_float(self.Biggest_challenges_faced) +
            convert_to_float(self.Verbally_abusive_to_colleagues)
        )
        super().save(*args, **kargs)


class AssessmentWeightage(models.Model):
    Question = models.CharField(max_length=255,null=True,blank=True)
    Percentage = models.FloatField(default=0)
    Weightage = models.FloatField(default=0) 


class Superior_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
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
    Biggest_achievements = models.FloatField(default=0)
    Biggest_Achievements_Text = models.TextField(null=True,blank=True)
    Biggest_challenges_faced = models.FloatField(default=0)
    Biggest_challenges_faced_Text = models.TextField(null=True,blank=True)
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    Mean_Score = models.CharField(max_length=100,null=True,blank=True)
    Std_Deviation = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Accept")
    Superior_No = models.CharField(max_length=100,null=True,blank=True)
    Sum = models.FloatField(null=True,blank=True)
    Updated_Status = models.BooleanField(default=False)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Revert_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Submit_Status = models.CharField(max_length=100,default=False)
    Skip_Status = models.CharField(max_length=100,null=True)
    Skip_Remarks = models.TextField(null=True,blank=True)
    ASSESSMENT_MAPPING1 = {
        "Never": 1.0,
        "Rarely": 2.0,
        "Sometimes": 3.0,
        "Often": 4.0,
        "Always": 5.0
    }
    ASSESSMENT_MAPPING2 = {
        "Never": 5.0,
        "Rarely": 4.0,
        "Sometimes": 3.0,
        "Often": 2.0,
        "Always": 1.0
    }
    def save(self, *args, **kwargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Updated_Status is True:
            self.Revert_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year
            if self.Date.month >= 4:
                financial_year_start = self.Date.year
                financial_year_end = self.Date.year + 1
            else:
                financial_year_start = self.Date.year - 1
                financial_year_end = self.Date.year
            self.Period = f"{financial_year_start}-{financial_year_end}"
            if self.Month in ["January", "February", "March"]:
                self.Quarter = "Q4"
            elif self.Month in ["April", "May", "June"]:
                self.Quarter = "Q1"
            elif self.Month in ["July", "August", "September"]:
                self.Quarter = "Q2"
            elif self.Month in ["October", "November", "December"]:
                self.Quarter = "Q3"
        off_info = EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info2 = EmployeeAuth.objects.filter(emp_id=self.Created_Emp_No).last()
        if off_info2:
            self.Created_Emp_Name = off_info2.name
        off_info3 = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info3:
            self.Department = off_info3.Department
        def convert_to_float(value):
            try:
                return float(value) if value is not None else 0.0
            except ValueError:
                return 0.0
        self.Team_player = self.ASSESSMENT_MAPPING1.get(self.Team_player, self.Team_player)
        self.Frequently_late = self.ASSESSMENT_MAPPING2.get(self.Frequently_late, self.Frequently_late)
        self.Frequently_absent = self.ASSESSMENT_MAPPING2.get(self.Frequently_absent, self.Frequently_absent)
        self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING2.get(self.Productivity_behavior_impact, self.Productivity_behavior_impact)
        self.Well_disciplined = self.ASSESSMENT_MAPPING1.get(self.Well_disciplined, self.Well_disciplined)
        self.Work_completed_on_time = self.ASSESSMENT_MAPPING1.get(self.Work_completed_on_time, self.Work_completed_on_time)
        self.Missed_deadlines = self.ASSESSMENT_MAPPING2.get(self.Missed_deadlines, self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING2.get(self.Verbally_abusive_to_colleagues, self.Verbally_abusive_to_colleagues)
        if self.pk is None:
            existing_count = Superior_Assessment.objects.filter(Period=self.Period, Emp_No=self.Emp_No).count() + 1
            self.Superior_No = f"Superior{existing_count}"
        self.Sum = (
            self.Communication +
            convert_to_float(self.Team_player) +
            convert_to_float(self.Frequently_late) +
            convert_to_float(self.Frequently_absent) +
            convert_to_float(self.Productivity_behavior_impact) +
            convert_to_float(self.Well_disciplined) +
            convert_to_float(self.Work_completed_on_time) +
            convert_to_float(self.Missed_deadlines) +
            convert_to_float(self.Biggest_achievements) +
            convert_to_float(self.Biggest_challenges_faced) +
            convert_to_float(self.Verbally_abusive_to_colleagues)
        )
        super().save(*args, **kwargs)




class Subordinate_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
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
    Biggest_achievements = models.FloatField(default=0)
    Biggest_Achievements_Text = models.TextField(null=True,blank=True)
    Biggest_challenges_faced = models.FloatField(default=0)
    Biggest_challenges_faced_Text = models.TextField(null=True,blank=True)
    Improvement_suggestions = models.TextField(null=True,blank=True)  
    Verbally_abusive_to_colleagues = models.CharField(max_length=100,null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    Mean_Score = models.CharField(max_length=100,null=True,blank=True)
    Std_Deviation = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Accept")
    Subordinate_No = models.CharField(max_length=100,null=True,blank=True)
    Sum = models.FloatField(null=True,blank=True)
    Updated_Status = models.BooleanField(default=False)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Revert_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Submit_Status = models.CharField(max_length=100,default=False)
    Skip_Status = models.CharField(max_length=100,null=True)
    Skip_Remarks = models.TextField(null=True,blank=True)
    ASSESSMENT_MAPPING1 = {
        "Never": 1.0,
        "Rarely": 2.0,
        "Sometimes": 3.0,
        "Often": 4.0,
        "Always": 5.0
    }
    ASSESSMENT_MAPPING2 = {
        "Never": 5.0,
        "Rarely": 4.0,
        "Sometimes": 3.0,
        "Often": 2.0,
        "Always": 1.0
    }
    def save(self, *args, **kwargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Updated_Status is True:
            self.Revert_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year
            if self.Date.month >= 4:
                financial_year_start = self.Date.year
                financial_year_end = self.Date.year + 1
            else:
                financial_year_start = self.Date.year - 1
                financial_year_end = self.Date.year
            self.Period = f"{financial_year_start}-{financial_year_end}"
            if self.Month in ["April", "May", "June"]:
                self.Quarter = "Q1"
            elif self.Month in ["July", "August", "September"]:
                self.Quarter = "Q2"
            elif self.Month in ["October", "November", "December"]:
                self.Quarter = "Q3"
            elif self.Month in ["January", "February", "March"]:
                self.Quarter = "Q4"
        off_info = EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info2 = EmployeeAuth.objects.filter(emp_id=self.Created_Emp_No).last()
        if off_info2:
            self.Created_Emp_Name = off_info2.name
        off_info3 = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info3:
            self.Department = off_info3.Department
        def convert_to_float(value):
            try:
                return float(value) if value is not None else 0.0
            except ValueError:
                return 0.0
        self.Team_player = self.ASSESSMENT_MAPPING1.get(self.Team_player, self.Team_player)
        self.Frequently_late = self.ASSESSMENT_MAPPING2.get(self.Frequently_late, self.Frequently_late)
        self.Frequently_absent = self.ASSESSMENT_MAPPING2.get(self.Frequently_absent, self.Frequently_absent)
        self.Productivity_behavior_impact = self.ASSESSMENT_MAPPING2.get(self.Productivity_behavior_impact, self.Productivity_behavior_impact)
        self.Well_disciplined = self.ASSESSMENT_MAPPING1.get(self.Well_disciplined, self.Well_disciplined)
        self.Work_completed_on_time = self.ASSESSMENT_MAPPING1.get(self.Work_completed_on_time, self.Work_completed_on_time)
        self.Missed_deadlines = self.ASSESSMENT_MAPPING2.get(self.Missed_deadlines, self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues = self.ASSESSMENT_MAPPING2.get(self.Verbally_abusive_to_colleagues, self.Verbally_abusive_to_colleagues)
        if self.pk is None:
            existing_count = Subordinate_Assessment.objects.filter(Period=self.Period, Emp_No=self.Emp_No).count() + 1
            self.Subordinate_No = f"Subordinate{existing_count}"
        self.Sum = (
            self.Communication +
            convert_to_float(self.Team_player) +
            convert_to_float(self.Frequently_late) +
            convert_to_float(self.Frequently_absent) +
            convert_to_float(self.Productivity_behavior_impact) +
            convert_to_float(self.Well_disciplined) +
            convert_to_float(self.Work_completed_on_time) +
            convert_to_float(self.Missed_deadlines) +
            convert_to_float(self.Biggest_achievements) +
            convert_to_float(self.Biggest_challenges_faced) +
            convert_to_float(self.Verbally_abusive_to_colleagues)
        )
        super().save(*args, **kwargs)



class SkillAssessmentWeightage(models.Model):
    Question = models.CharField(max_length=255,null=True,blank=True)
    Percentage = models.FloatField(default=0)
    Weightage = models.FloatField(default=0)


class Skill_Evaluation(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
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
    Other_Comments = models.TextField(null=True,blank=True)
    Date = models.DateField(default = date.today)
    Month = models.CharField(max_length=100,null=True,blank=True)
    Year = models.BigIntegerField(null=True,blank=True)
    Evaluator_Designation = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Status = models.CharField(max_length=100,default="Accept")
    Evaluator_No = models.CharField(max_length=100,null=True,blank=True)
    Sum = models.FloatField(null=True,blank=True)
    Updated_Status = models.BooleanField(default=False)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Submit_Status = models.CharField(max_length=100,default=False)
    Skip_Status = models.CharField(max_length=100,null=True)
    Skip_Remarks = models.TextField(null=True,blank=True)
    ASSESSMENT_MAPPING1 = {
        "Never": 1.0,
        "Rarely": 2.0,
        "Sometimes": 3.0,
        "Often": 4.0,
        "Always": 5.0
    }
    ASSESSMENT_MAPPING2 = {
        "Never": 5.0,
        "Rarely": 4.0,
        "Sometimes": 3.0,
        "Often": 2.0,
        "Always": 1.0
    }
    def save(self,*args,**kwargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.year
        if self.Date.month >= 4:
            financial_year_start = self.Date.year
            financial_year_end = self.Date.year + 1
        else:
            financial_year_start = self.Date.year - 1
            financial_year_end = self.Date.year
        self.Period = f"{financial_year_start}-{financial_year_end}"
        if self.Month in ["April", "May", "June"]:
            self.Quarter = "Q1"
        elif self.Month in ["July", "August", "September"]:
            self.Quarter = "Q2"
        elif self.Month in ["October", "November", "December"]:
            self.Quarter = "Q3"
        elif self.Month in ["January", "February", "March"]:
            self.Quarter = "Q4"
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
        if self.pk is None:
            existing_count = Skill_Evaluation.objects.filter(Period=self.Period, Emp_No=self.Emp_No).count() + 1
            self.Evaluator_No = f"Skill Evoluator{existing_count}"
        self.Sum=(self.Understanding_Job_Description_Score+self.Experience_Score+self.Presence_Required_Skills_Score+self.Problem_On_Site_Score+self.Timely_Sloving_Score+self.Problem_Solving_Score+
                  self.Communication_Customers_Score+self.Heeding_to_peers_Score+self.Heeding_to_Subordinates+self.Expressing_Of_Ideas_Score+self.Ideas_management_Score+self.Lower_Budget_Score+
                  self.Controls_Budeget_Score+self.Accept_New_Peers_Score+self.Accept_New_Subordinates_Score+self.Accept_New_Methods_Score+self.Saftey_Shoes_Score+self.Saftey_Helmet_Score+
                  self.Saftey_gloves_Score+self.Saftey_Clothing_Score+self.Saftey_Awarness_Score+self.Workspace_Score+self.Assignments_Effectively_Score+self.Assignments_On_Time_Score+
                  self.Challenging_Situations_Score+self.Coordinate_Effectively_Score+self.Together_And_Inculate_Score+self.Accept_New_Innovations_Score+self.Effectiveness_In_Planning_Score+
                  self.Effectiveness_in_organizing_Score+self.Handling_Activities_Score+self.Eliminate_Unnecessary_Activities_Score+self.getting_along_with_peers_Score+self.getting_along_with_subordinates_Score+
                  self.getting_along_with_managers_business_head_Score+self.getting_along_with_principals_Score+self.Respecting_Other_Employee_Score+self.Team_Along_Score+self.Selection_Of_Qualified_People_Score+
                  self.Providing_Constructive_Feedback_Score+self.unsatisfactory_performers_Score+self.Subordinates_Performance_Score+self.Trainings_To_Subordinates_Score)
        off_info1=EmployeeAuth.objects.filter(emp_id=self.Created_Emp_No).last()
        self.Created_Emp_Name = off_info1.name
        self.Evaluator_Designation = off_info1.designation
        off_info2=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        self.Emp_Name = off_info2.name
        self.Designation = off_info2.designation
        super(Skill_Evaluation,self).save(*args,**kwargs)


class Kpi_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Designation = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    # Evaluator_Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    Kpi = models.CharField(max_length=100,null=True,blank=True)
    Sub_Kpi = models.JSONField(max_length=100,null=True,blank=True)
    Kpi_Value = models.FloatField(default=0)
    Kpi_Quantity = models.FloatField(default=0)
    Kpi_Percentage =  models.FloatField(default=0)
    Kpi_Weightage = models.FloatField(default=0)
    Kpi_Achievement = models.FloatField(default=0)
    Kpi_Achievement_Percentage = models.FloatField(default=0)
    Kpi_Achievement_Rating = models.FloatField(default=0)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Temperory_Period = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Kpi_No = models.CharField(max_length=100,null=True,blank=True)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Update_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Kpi_Achievement is not 0:
            self.Update_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.year
            if self.Date.month >= 4:
                financial_year_start = self.Date.year
                financial_year_end = self.Date.year + 1
            else:
                financial_year_start = self.Date.year - 1
                financial_year_end = self.Date.year
            self.Period = f"{financial_year_start}-{financial_year_end}"
            if self.Month in ["April", "May", "June"]:
                self.Quarter = "Q1"
            elif self.Month in ["July", "August", "September"]:
                self.Quarter = "Q2"
            elif self.Month in ["October", "November", "December"]:
                self.Quarter = "Q3"
            elif self.Month in ["January", "February", "March"]:
                self.Quarter = "Q4"
        off_info = EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info2 = EmployeeAuth.objects.filter(emp_id=self.Created_Emp_No).last()
        if off_info2:
            self.Created_Emp_Name = off_info2.name
            self.Created_Emp_Designation = off_info2.designation
        off_info3 = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info3:
            self.Department = off_info3.Department
        if isinstance(self.Sub_Kpi, list) and self.Sub_Kpi:
            updated_sub_kpis = []
            total_quantity = 0
            total_value = 0
            total_achievement = 0
            total_percentage = 0
            count = 0
            for item in self.Sub_Kpi:
                quantity = item.get("Kpi_Quantity", 0)
                value = item.get("Kpi_Value", 0)
                achievement = item.get("Kpi_Achievement", 0)
                if quantity:
                    percentage = round((achievement / quantity) * 100, 2)
                elif value:
                    percentage = round((achievement / value) * 100, 2)
                else:
                    percentage = 0
                if 1 <= percentage <= 20:
                    rating = 1.0
                elif 21 <= percentage <= 40:
                    rating = 2.0
                elif 41 <= percentage <= 60:
                    rating = 3.0
                elif 61 <= percentage <= 80:
                    rating = 4.0
                elif 81 <= percentage <= 100:
                    rating = 5.0
                else:
                    rating = 0.0
                item["Kpi_Achievement_Percentage"] = percentage
                item["Kpi_Achievement_Rating"] = rating
                total_quantity += quantity
                total_value += value
                total_achievement += achievement
                total_percentage += percentage
                count += 1
                updated_sub_kpis.append(item)
            self.Sub_Kpi = updated_sub_kpis
            if count > 0:
                self.Kpi_Achievement_Percentage = round(total_percentage / count, 2)
        else:
            if self.Kpi_Value != 0:
                self.Kpi_Achievement_Percentage = round((self.Kpi_Achievement / self.Kpi_Value) * 100, 2)
            elif self.Kpi_Quantity != 0:
                self.Kpi_Achievement_Percentage = round((self.Kpi_Achievement / self.Kpi_Quantity) * 100, 2)
            else:
                self.Kpi_Achievement_Percentage = 0
        percentage = self.Kpi_Achievement_Percentage
        if 1 <= percentage <= 20:
            self.Kpi_Achievement_Rating = 1.0
        elif 21 <= percentage <= 40:
            self.Kpi_Achievement_Rating = 2.0
        elif 41 <= percentage <= 60:
            self.Kpi_Achievement_Rating = 3.0
        elif 61 <= percentage <= 80:
            self.Kpi_Achievement_Rating = 4.0
        elif 81 <= percentage <= 100:
            self.Kpi_Achievement_Rating = 5.0
        else:
            self.Kpi_Achievement_Rating = 0.0
        self.Kpi_Weightage = self.Kpi_Percentage / 100
        existing_kpi = Kpi_Assessment.objects.filter(Period=self.Period, Emp_No=self.Emp_No).first()
        if existing_kpi:
            self.Kpi_No = existing_kpi.Kpi_No
        else:
            existing_count = Kpi_Assessment.objects.filter(Kpi_No__startswith=f"{self.Emp_No}-Kpi-").count() + 1
            self.Kpi_No = f"{self.Emp_No}-Kpi-{existing_count}"
        super().save(*args, **kwargs)


class Self_Assessment(models.Model):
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
    Biggest_Achievements_Text = models.TextField(null=True,blank=True)
    Biggest_challenges_and_solutions = models.TextField(null=True,blank=True)
    Biggest_challenges_faced_Text = models.TextField(null=True,blank=True)
    # Biggest_achievements = models.TextField(null=True,blank=True)
    # Biggest_challenges_and_solutions = models.TextField(null=True,blank=True)
    Improvement_suggestions = models.TextField(null=True,blank=True)
    Required_trainings = models.TextField(null=True,blank=True)
    Other_comments = models.TextField(null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    Mean_Score = models.CharField(max_length=100,null=True,blank=True)
    Std_Deviation = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Temperary_Period = models.CharField(max_length=100,null=True,blank=True)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    ASSESSMENT_MAPPING1 = {
        "Never": 1.0,
        "Rarely": 2.0,
        "Sometimes": 3.0,
        "Often": 4.0,
        "Always": 5.0
    }
    ASSESSMENT_MAPPING2 = {
        "Never": 5.0,
        "Rarely": 4.0,
        "Sometimes": 3.0,
        "Often": 2.0,
        "Always": 1.0
    }
    def save (self,*args,**kargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year
        if self.Date:
            self.Month = self.Date.strftime("%B")
            self.Year = self.Date.year
        if self.Date.month >= 4:
            financial_year_start = self.Date.year
            financial_year_end = self.Date.year + 1
        else:
            financial_year_start = self.Date.year - 1
            financial_year_end = self.Date.year
        self.Period = f"{financial_year_start}-{financial_year_end}"
        if self.Month in ["January", "February", "March"]:
            self.Quarter = "Q4"
        elif self.Month in ["April", "May", "June"]:
            self.Quarter = "Q1"
        elif self.Month in ["July", "August", "September"]:
            self.Quarter = "Q2"
        elif self.Month in ["October", "November", "December"]:
            self.Quarter = "Q3"
        off_info=EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info=office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info:
            self.Department = off_info.Department
        self.Team_player=self.ASSESSMENT_MAPPING1.get(self.Team_player,self.Team_player)
        self.Frequently_late=self.ASSESSMENT_MAPPING2.get(self.Frequently_late,self.Frequently_late)
        self.Frequently_absent=self.ASSESSMENT_MAPPING2.get(self.Frequently_absent,self.Frequently_absent)
        self.Productivity_behavior_impact=self.ASSESSMENT_MAPPING2.get(self.Productivity_behavior_impact,self.Productivity_behavior_impact)
        self.Well_disciplined=self.ASSESSMENT_MAPPING1.get(self.Well_disciplined,self.Well_disciplined)
        self.Work_completed_on_time=self.ASSESSMENT_MAPPING1.get(self.Work_completed_on_time,self.Work_completed_on_time)
        self.Missed_deadlines=self.ASSESSMENT_MAPPING2.get(self.Missed_deadlines,self.Missed_deadlines)
        self.Verbally_abusive_to_colleagues=self.ASSESSMENT_MAPPING2.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)

        # self.Team_player=self.ASSESSMENT_MAPPING1.get(self.Team_player,self.Team_player)
        # self.Frequently_late=self.ASSESSMENT_MAPPING2.get(self.Frequently_late,self.Frequently_late)
        # self.Well_disciplined=self.ASSESSMENT_MAPPING1.get(self.Well_disciplined,self.Well_disciplined)
        # self.Missed_deadlines=self.ASSESSMENT_MAPPING2.get(self.Missed_deadlines,self.Missed_deadlines)
        # self.Verbally_abusive_to_colleagues=self.ASSESSMENT_MAPPING2.get(self.Verbally_abusive_to_colleagues,self.Verbally_abusive_to_colleagues)
        super ().save(*args,**kargs)


class Appraisal_Increment(models.Model):
    Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Salary = models.CharField(max_length=100,null=True,blank=True)
    Increment = models.CharField(max_length=100,null=True,blank=True)
    Percentage = models.CharField(max_length=100,null=True,blank=True)
    New_Salary = models.CharField(max_length=100,null=True,blank=True)
    Increment_Status = models.CharField(max_length=100,default="Pending")
    Status = models.BooleanField(default=False)

    def save(self,*args,**kwargs):
        if self.Increment_Status == "Finalize":
            self.Status=True
        super().save(*args,**kwargs)



class Master_Appraisal_Percentage(models.Model):
    From_Rating = models.FloatField(default=0)  
    To_Rating = models.FloatField(default=0)
    Percentage = models.FloatField(default=0)


class Okr_Assessment(models.Model):
    Emp_No = models.CharField(max_length=20)
    Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Name = models.CharField(max_length=100,null=True,blank=True)
    Created_Emp_Designation = models.CharField(max_length=100,null=True,blank=True)
    Designation = models.CharField(max_length=100,null=True,blank=True)
    Department = models.CharField(max_length=100,null=True,blank=True)
    Division = models.CharField(max_length=100,null=True,blank=True)
    Month=models.CharField(max_length=100,null=True,blank=True)
    Year=models.CharField(max_length=100,null=True,blank=True)
    Date=models.DateField(default = date.today)
    Okr = models.CharField(max_length=100,default="OKR")
    Okr_Value = models.FloatField(default=0)
    Okr_Quantity = models.FloatField(default=0)
    Okr_Percentage =  models.FloatField(default=0)
    Okr_Achievement = models.FloatField(default=0)
    Okr_Achievement_Percentage = models.FloatField(default=0)
    Okr_Achievement_Rating = models.FloatField(default=0)
    Period = models.CharField(max_length=100,null=True,blank=True)
    Temperory_Period = models.CharField(max_length=100,null=True,blank=True)
    Quarter = models.CharField(max_length=100,null=True,blank=True)
    Okr_No = models.CharField(max_length=100,null=True,blank=True)
    Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    Update_Emp_No = models.CharField(max_length=100,null=True,blank=True)
    Update_Times_Stamp = models.CharField(max_length=100,null=True,blank=True)
    def save(self, *args, **kwargs):
        if not self.pk:
            self.Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Update_Emp_No:
            self.Update_Times_Stamp=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        if self.Date:
            self.Month = self.Date.strftime('%B')
            self.Year = self.Date.year
            if self.Date.month >= 4:
                financial_year_start = self.Date.year
                financial_year_end = self.Date.year + 1
            else:
                financial_year_start = self.Date.year - 1
                financial_year_end = self.Date.year
            self.Period = f"{financial_year_start}-{financial_year_end}"
            if self.Month in ["April", "May", "June"]:
                self.Quarter = "Q1"
            elif self.Month in ["July", "August", "September"]:
                self.Quarter = "Q2"
            elif self.Month in ["October", "November", "December"]:
                self.Quarter = "Q3"
            elif self.Month in ["January", "February", "March"]:
                self.Quarter = "Q4"
        off_info = EmployeeAuth.objects.filter(emp_id=self.Emp_No).last()
        if off_info:
            self.Emp_Name = off_info.name
            self.Designation = off_info.designation
            self.Division = off_info.division
        off_info2 = EmployeeAuth.objects.filter(emp_id=self.Created_Emp_No).last()
        if off_info2:
            self.Created_Emp_Name = off_info2.name
            self.Created_Emp_Designation = off_info2.designation
        off_info3 = office_details_emp.objects.filter(Emp_No=self.Emp_No).first()
        if off_info3:
            self.Department = off_info3.Department
        if self.Okr_Value != 0:
            self.Okr_Achievement_Percentage = round((self.Okr_Achievement / self.Okr_Value) * 100, 2)
        elif self.Okr_Quantity != 0:
            self.Okr_Achievement_Percentage = round((self.Okr_Achievement / self.Okr_Quantity) * 100, 2)
        else:
            self.Okr_Achievement_Percentage = 0
        percentage = self.Okr_Achievement_Percentage
        if 1 <= percentage <= 20:
            self.Okr_Achievement_Rating = 1.0
        elif 21 <= percentage <= 40:
            self.Okr_Achievement_Rating = 2.0
        elif 41 <= percentage <= 60:
            self.Okr_Achievement_Rating = 3.0
        elif 61 <= percentage <= 80:
            self.Okr_Achievement_Rating = 4.0
        elif 81 <= percentage <= 100:
            self.Okr_Achievement_Rating = 5.0
        else:
            self.Okr_Achievement_Rating = 0.0
        existing_okr = Okr_Assessment.objects.filter(Period=self.Period,Quarter=self.Quarter, Emp_No=self.Emp_No).first()
        if existing_okr:
            self.Okr_No = existing_okr.Okr_No
        else:
            existing_count = Okr_Assessment.objects.filter(Okr_No__startswith=f"{self.Emp_No}-Okr-").count() + 1
            self.Okr_No = f"{self.Emp_No}-Okr-{existing_count}"
        super().save(*args, **kwargs)