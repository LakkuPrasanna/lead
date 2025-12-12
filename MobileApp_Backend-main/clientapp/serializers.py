from rest_framework import serializers
from django.db.models import Max
from django.contrib.auth.hashers import make_password
from clientapp.models import (about_me_emp,office_details_emp,bank_details_emp,emergency_details_emp,Data,payment_details,
AttachmentModel,EmployeeAuth,Payment_Remarks,Master_Branch,Master_Condition_of_Machine,Master_State,
Master_Type_Of_Service,Master_Complaint_Status,Master_Requirement,Master_If_Sale_Requirement_YES_Mention_Time_Period,
Master_Type_Of_Visit,Master_Customer_Type,Master_Working_Segment,Master_Conversion_Status,
Master_Mode_Of_Meeting,Master_Division,Master_Sub_Division,Master_Lead_Type,Sales,Service,Day_Login,TR_Data,
Tr_info,SalesRegister,PurchaseRegister,BalancePS,Master_Part,UserProfile,Leaves_Data,Joining_Report,
Joining_Report_Attachments,Approved_Joining_Report,Appointment_Letter_Form,Leaves_Form,Depart_Head_Leaves,
HR_Leaves,Increment,Pay_Details_Actual,Offer_Letter_Form,Interview_Form,Interview_Final_Status,Candidate_Login,Master_Department,
Master_Designation,Master_Company_Division,Master_Company,Master_company_Code,Permissions,permissions_on_the_methods,Leave_Status,
Employee_Leave,Master_Combine,PaySheet,Bonus,Other_Reimbursments,Other_Deductions,Arrears,TDS,Salary_Advance,Salary_Advance_Sheet,Task_list,
Organization_Structure,Transfer_Letter,Memo,Termination_Letter,Exit_Form,Claims,Relieving_Form,Service_Certificate,Incentive,Cancelled_PaySheet,
Master_Task_Priority,Master_Task_Type,Resignation_Form,ResumeModel,Paysheet_Requirments,Temp_Joining_Report,Grievance_Redressal,Notifications,
Paysheet_Accountant,ToDo,Reporting_Manager_Leaves,Other_Claims,Other_Claims_Image,Master_Branch_Hrm,
User_Profile,DivisionGroup,NO_DUES_FORM,Esacalation_Info,Insurance,Assistant,Self_Assessment,
Peer_Assessment,Subordinate_Assessment,Superior_Assessment,OT_Cal,Skill_Evaluation_Superior,Skill_Evaluation_Bh,Skill_Evaluation_Hr,
ServiceAssessmentSelf,ServiceAssessmentManager,PartsAssessmentSelf,PartsAssessmentManager,SalesAssessmentSelf,SalesAssessmentManager,
Notices,Master_Lead_From,Home_Images,Master_Type_Of_Complaints,Master_Sr_Type,Master_Lead_Type_SSPL,Master_Lead_If_Yes,Sspl_Visit,
Interview_Temp,OtherClaims,Interview_Form1,Holidays,Master_Machine,Service_Visit,Office_Visits,Master_Prospect_Status,Master_Mode_Of_Travel,
Master_Tr_Purpose,Master_Approvals,Master_Tr_Restrict_Dates,Statutory,Old_TR_Data,Monthly_Target_Entry,Daily_Target_Entry,Master_Parts_Data,Master_Machine_Population,Master_Cost_Center,
Master_Ware_House,Service_Checklist_Documents,Master_Academic_Years,Master_Vehicles,Vehicles_Info,Master_Accounts,Master_Type_Of_Tax_Payer,
Master_Business_Type,Visits_Info,other_claims_statements,Contracter_Details,Daily_Details_Contractor,PaySheet_Contractor,
Service_Ticket,Attendance,Employee,AMC,Tele_call,Default_Permissions,Note_Data,Master_Parts_Type_Field,Master_Product_Category_Field,
Master_Ecom_Product_Field,Master_Status_Field,Master_Alt_Units_Field,Master_Gst_Percentage,Tr_Timelines,Master_Type_Field_Customer,
Projects_Maintance,Tasks_Projects_Maintance,Tasks_Projects_Data,Attendance_Tanishq,PaySheet_OT,Master_Shifts,Employee_Shifts,
Full_Final_Settlement,Assets,Other_PaySheet_OT,Form16Saving)



class AboutMeSerializer(serializers.ModelSerializer):
    class Meta:
        model=about_me_emp
        fields="__all__"
class OfficeDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model=office_details_emp
        fields="__all__"
class BankDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model=bank_details_emp
        fields="__all__"
class EmergencySerializer(serializers.ModelSerializer):
    class Meta:
        model=emergency_details_emp
        fields="__all__"
class DataSerializer(serializers.ModelSerializer):
    class Meta:
        model=Data
        fields="__all__"
class PaymentDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model=payment_details
        fields="__all__"
class PaymentRemarksSerializer(serializers.ModelSerializer):
    class Meta:
        model=Payment_Remarks
        fields="__all__"
class AttachmentsSerializer(serializers.ModelSerializer):
    class Meta:
        model=AttachmentModel
        fields="__all__"
class EmployeeAuthSerializer(serializers.ModelSerializer):

    class Meta:
        model = EmployeeAuth
        fields = "__all__"
    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data.get('password'))
        return super(EmployeeAuthSerializer, self).create(validated_data)
class BranchMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Branch
        fields="__all__"
class ConditionOfMachneSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Condition_of_Machine
        fields="__all__"
class StateMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_State
        fields="__all__"
class TypeOfServiceMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Type_Of_Service
        fields="__all__"
class ComplaintStatusMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Complaint_Status
        fields="__all__"
class RequirementMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Requirement
        fields="__all__"
class IfSaleRequiremnetYESMentionTimePeriodMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_If_Sale_Requirement_YES_Mention_Time_Period
        fields="__all__"
class TypeOfVisitMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Type_Of_Visit
        fields=["Type_Of_Visit"]
class CustomerTypeMaterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Customer_Type
        fields="__all__"
class WorkingSegmentMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Working_Segment
        fields=["Working_Segment"]
class ConversionStatusMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Conversion_Status
        fields="__all__"
class ModeOfMeetingMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Mode_Of_Meeting
        fields="__all__"
class DivisionMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Division
        fields="__all__"
class SubDivisionMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Sub_Division
        fields="__all__"
class LeadTypeMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Lead_Type
        fields="__all__"
class DepartmentMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Department
        fields="__all__"
class DesignationMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Designation
        fields="__all__"
class CompanyDivisionMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Company_Division
        fields="__all__"
class CompanyMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Company
        fields="__all__"
class CombineMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Combine
        fields="__all__"
class CompanyCodeMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_company_Code
        fields="__all__"
class SalesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sales
        fields='__all__'
        
    # def update(self, instance, validated_data):
    #     instance = super().update(instance, validated_data)

    #     instance.Tr_Amount = instance.Site_distance_travelled * 3
    #     instance.Other_Amount = instance.Other_Amount1 + instance.Other_Amount2 + instance.Other_Amount3
    #     instance.Total_Amount = instance.Tr_Amount + instance.Other_Amount
    #     instance.save()

        # return instance
        
class ServiceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Service
        fields='__all__'
class DayLoginSerializer(serializers.ModelSerializer):
    class Meta:
        model = Day_Login
        fields='__all__'
class TrSerializer(serializers.ModelSerializer):
    class Meta:
        model = TR_Data
        fields='__all__'
class Tr_infoSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tr_info
        fields='__all__'
class SalesRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalesRegister
        fields='__all__'
class PurchaseRegisterSerializer(serializers.ModelSerializer):
    class Meta:
        model = PurchaseRegister
        fields="__all__"
class BalancePSSerializer(serializers.ModelSerializer):
    class Meta:
        model = BalancePS
        fields="__all__"
class PartMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Part
        fields="__all__"
class UserprofileSerializers(serializers.ModelSerializer):
    class Meta:
        model=UserProfile
        fields="__all__"
class LeavesDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leaves_Data
        fields = '__all__'


# class JoiningReortSerializer(serializers.ModelSerializer):
#     class Meta:
#         model=Joining_Report
#         fields="_all_"
#     def update(self, instance, validated_data):
#         if 'Division' in validated_data:
#             division = validated_data['Division']
#             if division == 'Epiroc':
#                 count = Joining_Report.objects.filter(Division='Epiroc').count() + 1
#                 instance.Emp_No = f'EPI{count}'
#             elif division == 'Acil':
#                 count = Joining_Report.objects.filter(Division='Acil').count() + 1
#                 instance.Emp_No = f'ACI{count}'
#             elif division == 'Shell':
#                 count = Joining_Report.objects.filter(Division='Shell').count() + 1
#                 instance.Emp_No = f'SHE{count}'
#             elif division == 'LNT':
#                 count = Joining_Report.objects.filter(Division='LNT').count() + 1
#                 instance.Emp_No = f'LNT{count}'
#             elif division == 'Komatsu':
#                 count = Joining_Report.objects.filter(Division='Komatsu').count() + 1
#                 instance.Emp_No = f'KOM{count}'
#             elif division == 'Om':
#                 count = Joining_Report.objects.filter(Division='Om').count() + 1
#                 instance.Emp_No = f'OM{count}'
#             elif division == 'IT':
#                 count = Joining_Report.objects.filter(Division='IT').count() + 1
#                 instance.Emp_No = f'IT{count}'
#             elif division == 'Almanord':
#                 count = Joining_Report.objects.filter(Division='Almanord').count() + 1
#                 instance.Emp_No = f'AlM{count}'
#             elif division == 'MJ':
#                 count = Joining_Report.objects.filter(Division='MJ').count() + 1
#                 instance.Emp_No = f'MJ{count}'
#             elif division == 'Cummins':
#                 count = Joining_Report.objects.filter(Division='Cummins').count() + 1
#                 instance.Emp_No = f'CUM{count}'
#         return super().update(instance, validated_data)

# class JoiningReortSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Joining_Report
#         fields = "__all__"

#     def update(self, instance, validated_data):
#         # Define groups of divisions sharing the same base number
#         division_groups = {
#             'group_1': ['Epiroc', 'Acil', 'Shell'],
#             'group_2': ['LNT', 'Komatsu'],
#             'group_3': ['Om'],
#             'group_4': ['Cummins'],
#             'group_5': ['MJ'],
#             'group_6': ['IT', 'Almonard'],
#         }

#         # Define base numbers for each group
#         group_base_numbers = {
#             'group_1': 100000,
#             'group_2': 200000,
#             'group_3': 300000,
#             'group_4': 400000,
#             'group_5': 600000,
#             'group_6': 700000,
#         }

#         if 'Division' in validated_data:
#             division = validated_data['Division']
#             group = None

#             # Determine the group for the given division
#             for key, divisions in division_groups.items():
#                 if division in divisions:
#                     group = key
#                     break

#             if group:
#                 base_number = group_base_numbers[group]
#                 max_emp_no = (
#                     Joining_Report.objects.filter(Division__in=division_groups[group])
#                     .aggregate(max_emp_no=Max('Emp_No'))
#                     .get('max_emp_no')
#                 )

#                 if max_emp_no:
#                     count = int(max_emp_no) - base_number + 1
#                 else:
#                     count = 1

#                 instance.Emp_No = f'{base_number + count:06d}'

#         return super().update(instance, validated_data)

class JoiningReortSerializer(serializers.ModelSerializer):
    class Meta:
        model = Joining_Report
        fields = "__all__"


    def update(self, instance, validated_data):
        if 'Division' in validated_data:
            division = validated_data['Division']
            company = validated_data['Company']


            # Retrieve group and base number from the database using partial match
            # try:
            #     division_group = DivisionGroup.objects.get(division_name__icontains=division)
            #     group_name = division_group.group_name
            #     base_number = division_group.base_number
            # except DivisionGroup.DoesNotExist:
            #     raise serializers.ValidationError(f"No group found for division {division}")


            # # Get the max employee number in the same group
            # max_emp_no = (
            #     Joining_Report.objects.filter(Division=division)
            #     .aggregate(max_emp_no=Max('Emp_No'))
            #     .get('max_emp_no')
            # )
            try:
                division_group = DivisionGroup.objects.filter(division_name__icontains=f'"{division}"').first()
                if division_group:
                    group_name = division_group.group_name
                    base_number = division_group.base_number
                else:
                    raise DivisionGroup.DoesNotExist
            except DivisionGroup.DoesNotExist:
                raise serializers.ValidationError(f"No group found for division {division}")



            # Get the max employee number in the same group
            max_emp_no = (
                Joining_Report.objects.filter(Company=company)
                .aggregate(max_emp_no=Max('Emp_No'))
                .get('max_emp_no')
            )


            if max_emp_no:
                count = int(max_emp_no) - base_number + 1
            else:
                count = 1


            instance.Emp_No = f'{base_number + count:06d}'


        return super().update(instance, validated_data)

# class JoiningReortSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Joining_Report
#         fields = '__all__'

#     def update(self, instance, validated_data):
#         # Update Emp_No based on Company if provided in the request
#         company = validated_data.get('Company')
#         if company:
#             if company == 'THE MITHRA AGENICES':
#                 count = Joining_Report.objects.filter(Division='Om').count() + 1
#                 instance.Emp_No = f'{300000 + count}'
#             elif company == 'MITHRA JEWELLERS':
#                 count = Joining_Report.objects.filter(Division='MJ').count() + 1
#                 instance.Emp_No = f'{600000 + count}'
#             elif company == 'SRINIVASA SALES & SERVICE PRIVATE LIMITED':
#                 count = Joining_Report.objects.filter(Division='Cummins').count() + 1
#                 instance.Emp_No = f'{500000 + count}'
#             elif company == 'MITHRA CONSTRUCTION EQUIPMENT COMPANY':
#                 count = Joining_Report.objects.filter(Company='MCEC').count() + 1
#                 instance.Emp_No = f'{100000 + count}'
#             elif company == 'MITHRA EARTH MOVERS':
#                 count = Joining_Report.objects.filter(Company='MEM').count() + 1
#                 instance.Emp_No = f'{200000 + count}'
#             elif company == 'DHRUVA ALLIED PRODUCTS':
#                 count = Joining_Report.objects.filter(Company='DHRUVA').count() + 1
#                 instance.Emp_No = f'{700000 + count}'

#         # Save the instance after updating Emp_No
#         instance.save(update_fields=['Emp_No'])
#         return instance


# class JoiningReortSerializer(serializers.ModelSerializer):
#     class Meta:
#         model=Joining_Report
#         fields='__all__'
#     def update(self, instance, validated_data):
#         if 'Division' in validated_data:
#             division = validated_data['Division']
#             if division == 'Om':
#                 count = Joining_Report.objects.filter(Division='Om').count() + 1
#                 instance.Emp_No = f'{300000+count}'
#             elif division == 'Tanishq':
#                 count = Joining_Report.objects.filter(Division='MJ').count() + 1
#                 instance.Emp_No = f'{600000+count}'
#             elif division == 'Cummins': 
#                 count = Joining_Report.objects.filter(Division='Cummins').count() + 1
#                 instance.Emp_No = f'{500000+count}'
#         elif 'Company' in validated_data:
#             company = validated_data['Company']
#             if company == 'MCEC':
#                 count = Joining_Report.objects.filter(Company='MCEC').count() + 1
#                 instance.Emp_No = f'{100000+count}'
#             elif company == 'MEM':
#                 count = Joining_Report.objects.filter(Company='MEM').count() + 1
#                 instance.Emp_No = f'{200000+count}'
#             elif company == 'DHRUVA':
#                 count = Joining_Report.objects.filter(Company='DHRUVA').count() + 1
#                 instance.Emp_No = f'{700000+count}'
#         return super().update(instance, validated_data)

class JoiningReportAttachmentsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Joining_Report_Attachments
        fields="__all__"

class ApprovedJoingReportSerializer(serializers.ModelSerializer):   
    class Meta:
        model=Approved_Joining_Report
        fields="__all__"
class AppointmentLetterFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment_Letter_Form
        fields = '__all__'
class LeavesDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leaves_Data
        fields = '__all__'
    
class LeavesFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leaves_Form
        fields = ['Emp_No', 'Name', 'Designation', 'Branch','Division',  'From_Date', 'To_Date', 'Reason_For_Leave', 'Contact_Number', 
                  'Address','Date_Of_Application','Total_Days_Leaves','Days_Leaves','Branch','Type_Of_Leave','Leave_ID','C_Off_Date',
                  'Half_Day','Half_Day_Selection','Is_Cancelled']

class ReportingManagerLeavesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Reporting_Manager_Leaves
        fields = '__all__'

class DepartHeadLeavesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Depart_Head_Leaves
        fields = '__all__'
class HRLeavesSerializer(serializers.ModelSerializer):
    class Meta:
        model = HR_Leaves
        fields = '__all__'
# class PayDetailsActualSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Pay_Details_Actual
#         fields='__all__'

#     def create(self, validated_data):
#         date_obj = validated_data.get('Date')
#         validated_data['Month'] = date_obj.strftime('%B')
#         validated_data['year'] = date_obj.year
#         earning_gross_actual = validated_data.get('Earning_Gross_Actual')
#         validated_data['Basic_Actual'] = earning_gross_actual * 0.5
#         return Pay_Details_Actual.objects.create(**validated_data)

class PayDetailsActualSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pay_Details_Actual
        fields = '__all__'

    def create(self, validated_data):
        date_obj = validated_data.get('Date')
        validated_data['Month'] = date_obj.strftime('%B')
        validated_data['year'] = date_obj.year
        earning_gross_actual = validated_data.get('Earning_Gross_Actual')
        emp_no = validated_data.get('Emp_No')

        # Fetch Rolls value from Office_Details_Emp model
        office_emp_detail = office_details_emp.objects.get(Emp_No=emp_no)
        rolls = office_emp_detail.Rolls

        # Apply condition to calculate Basic_Actual
        if rolls.lower() in ["onrolls",'on-rolls']:
            validated_data['Basic_Actual'] = earning_gross_actual * 0.5
        else:
            validated_data['Basic_Actual'] = 0  # or some other default value

        return Pay_Details_Actual.objects.create(**validated_data)

class IncrementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Increment
        fields='__all__'
# class EmpProvidentFundSerializer(serializers.ModelSerializer):
#     class Meta:
#         model = Emp_Provident_Fund
#         fields = "__all__"
# class EmpESISerializer(serializers.ModelSerializer):
#     class Meta:
#         model = ESI_Data
#         fields = "__all__"
# class EmpGratuitySerializer(serializers.ModelSerializer):
#     class Meta:
#         model=Gratuity_Data
#         fields = "__all__"
class OfferLetterFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = Offer_Letter_Form
        fields = '__all__'
class InterviewFormSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview_Form
        fields = '__all__'
class InterviewStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model=Interview_Final_Status
        fields="__all__"
class CandidateLoginSerializer(serializers.ModelSerializer):
    class Meta:
        model = Candidate_Login
        fields = "__all__"
    def create(self, validated_data):
        validated_data['password'] = make_password(validated_data.get('password'))
        return super(CandidateLoginSerializer, self).create(validated_data)
class PermissionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Permissions
        fields = "__all__"
class PermissionMethodSerializer(serializers.ModelSerializer):
    class Meta:
        model = permissions_on_the_methods
        fields = "__all__"
class LeavesStatusSerializer(serializers.ModelSerializer):
    class Meta:
        model = Leave_Status
        fields = "__all__"
class EmployeeLeaveSerializer(serializers.ModelSerializer):
    class Meta:
        model=Employee_Leave
        fields="__all__"
class PaySheet1Serializer(serializers.ModelSerializer):
    class Meta:
        model = PaySheet
        fields ="__all__"
class BonusSerializer(serializers.ModelSerializer):
    class Meta:
        model=Bonus
        fields = "__all__"
class OtherReimbursmentsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Other_Reimbursments
        fields="__all__"
class OtherDeductionSerializer(serializers.ModelSerializer):
    class Meta:
        model=Other_Deductions
        fields="__all__"
class ArrearsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Arrears
        fields="__all__"
class TDS_Serializer(serializers.ModelSerializer):
    class Meta:
        model = TDS
        fields = "__all__"
class SalaryAdvanceSerializer(serializers.ModelSerializer):
    class Meta:
        model=Salary_Advance
        fields="__all__"
class SalaryAdvanceSheetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Salary_Advance_Sheet
        fields ="__all__"
class TaskListSerializer(serializers.ModelSerializer):
    class Meta:
        model=Task_list
        fields="__all__"
class OrganizationStructureSerializer(serializers.ModelSerializer):
    class Meta:
        model=Organization_Structure
        fields="__all__"
class TransferLetterViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Transfer_Letter
        fields="__all__"
class MemoviewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Memo
        fields="__all__"
class TerminationViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Termination_Letter
        fields="__all__"
class ExitFormViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Exit_Form
        fields="__all__"
class ClaimsViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Claims
        fields="__all__"
class RelievingFormSerializer(serializers.ModelSerializer):
    class Meta:
        model=Relieving_Form
        fields="__all__"
class ServiceCertificateSerializer(serializers.ModelSerializer):
    class Meta:
        model=Service_Certificate
        fields="__all__"
class IncentiveSerializer(serializers.ModelSerializer):
    class Meta:
        model = Incentive
        fields='__all__'
class CancelledSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cancelled_PaySheet
        fields='__all__'
class TaskTypeMasterSerializer(serializers.ModelSerializer):
    class Meta:
        model= Master_Task_Type
        fields='__all__'
class PriorityTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Task_Priority
        fields='__all__'
class ResignationFormViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Resignation_Form
        fields='__all__'
class ResumeModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = ResumeModel
        fields = ('image','Can_ID')
class PaysheetRequirmentsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Paysheet_Requirments
        fields='__all__'
class TempJoiningReportSerializer(serializers.ModelSerializer):
    class Meta:
        model=Temp_Joining_Report
        fields="__all__"
class GrievanceRedressalViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Grievance_Redressal
        fields='__all__'
class NotificationsViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Notifications
        fields='__all__'
class Accountant_paysheetSerializer(serializers.ModelSerializer):
    class Meta:
        model=Paysheet_Accountant
        fields="_all_"
class ToDoSerializer(serializers.ModelSerializer):
    class Meta:
        model=ToDo
        fields='__all__'
class OtherClaimsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Other_Claims
        fields="__all__"
class OtherClaimsImageSerializer(serializers.ModelSerializer):
    class Meta:
        model=Other_Claims_Image
        fields="__all__"
class MasterBranchSerializerHrm(serializers.ModelSerializer):
    class Meta:
        model=Master_Branch_Hrm
        fileds="__all__"
class PaySheetCustomSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaySheet
        fields = ['Emp_No','Month','Year','Division','Employee_Name','Designation','DOJ','PF_No','ESI_No','Earning_Gross_Actual','PF_Actual','ESI_Actual','PF_Current','ESI_Current']
class PaySheetCustomSerializer1(serializers.ModelSerializer):
    class Meta:
        model = PaySheet
        fields=['Month','Year','Division']
class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User_Profile
        fields="__all__"
        
class NODUESFORMSerializer(serializers.ModelSerializer):
    class Meta:
        model=NO_DUES_FORM
        fields="__all__"
        
class EsacalationInfoSerializer(serializers.ModelSerializer):
    class Meta:
        model=Esacalation_Info
        fields='__all__'
        
class InsuranceSerializer(serializers.ModelSerializer):
    class Meta:
        model=Insurance
        fields='__all__'
        
class AssistantSerializer(serializers.ModelSerializer):
    class Meta:
        model=Assistant
        fields='__all__'


class SelfAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Self_Assessment
        fields='__all__'


class PeerAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Peer_Assessment
        fields='__all__'


class SuperiorAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Superior_Assessment
        fields='__all__'


class SubordinateAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Subordinate_Assessment
        fields='__all__'


class OT_CalSerializer(serializers.ModelSerializer):
    class Meta:
        model=OT_Cal
        fields='__all__'


class SkillEvaluationSuperiorSerializers(serializers.ModelSerializer):
    class Meta:
        model=Skill_Evaluation_Superior
        fields="__all__"
class SkillEvaluationBhSerializers(serializers.ModelSerializer):
    class Meta:
        model=Skill_Evaluation_Bh
        fields="__all__"
class SkillEvaluationHrSerializers(serializers.ModelSerializer):
    class Meta:
        model=Skill_Evaluation_Hr
        fields="__all__"
class ServiceAssessmentSelfSerializer(serializers.ModelSerializer):
    class Meta:
        model=ServiceAssessmentSelf
        fields="__all__"
class ServiceAssessmentManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model=ServiceAssessmentManager
        fields="__all__"
class PartsAssessmentSelfSerializer(serializers.ModelSerializer):
    class Meta:
        model=PartsAssessmentSelf
        fields="__all__"


class PartsAssessmentManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model=PartsAssessmentManager
        fields="__all__"


class SalesAssessmentSelfSerializer(serializers.ModelSerializer):
    class Meta:
        model=SalesAssessmentSelf
        fields="__all__"


class SalesAssessmentManagerSerializer(serializers.ModelSerializer):
    class Meta:
        model=SalesAssessmentManager
        fields="__all__"


class NoticesSerializer(serializers.ModelSerializer):
    class Meta:
        model=Notices
        fields="__all__"


class MasterLeadFromSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Lead_From
        fields="__all__"


class HomeImageSerializers(serializers.ModelSerializer):
    images = serializers.ListField(
        child=serializers.ImageField(),
        write_only=True
    )


    class Meta:
        model = Home_Images
        fields = ['Image_Type', 'images', 'Image', 'id']


    def create(self, validated_data):
        images = validated_data.pop('images')
        image_instances = []
        for image in images:
            image_instance = Home_Images.objects.create(Image=image, **validated_data)
            image_instances.append(image_instance)
        return image_instances


class MasterTypeOfComplaintsSerializers(serializers.ModelSerializer):
    class Meta:
        model = Master_Type_Of_Complaints
        fields = "__all__"
class MasterSrTypeSerializers(serializers.ModelSerializer):
    class Meta:
        model = Master_Sr_Type
        fields = "__all__"
class MasterLeadTypeSerializers(serializers.ModelSerializer):
    class Meta:
        model = Master_Lead_Type_SSPL
        fields = "__all__"
class MasterLeadIfYesSerializers(serializers.ModelSerializer):
    class Meta:
        model = Master_Lead_If_Yes
        fields = "__all__"
class SsplVisitSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sspl_Visit
        fields = "__all__"

class Interview_TempSerializer(serializers.ModelSerializer):
    class Meta:
        model = Interview_Temp
        fields = "__all__"

class Other_Claims_Serializer(serializers.ModelSerializer):
    class Meta:
        model = OtherClaims
        fields = "__all__"
        
class InterviewForm1Serializer(serializers.ModelSerializer):
    class Meta:
        model=Interview_Form1
        fields="__all__"

class Holidayserializer(serializers.ModelSerializer):
    class Meta:
        model=Holidays
        fields="__all__"

class MasterMachineSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Machine
        fields="__all__"

class ServiceVisitSerializer(serializers.ModelSerializer):
    class Meta:
        model=Service_Visit
        fields="__all__"

class Office_VisitSerializer(serializers.ModelSerializer):
    class Meta:
        model=Office_Visits
        fields="__all__"
        
class MasterProspectStatus(serializers.ModelSerializer):
    class Meta:
        model = Master_Prospect_Status
        fields = ["Prospect"]

class MasterModeOfTravelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Mode_Of_Travel
        fields="__all__"


class MasterTrPurposeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Tr_Purpose
        fields = "__all__"
        
        
from django.utils import timezone

class Master_ApprovalsSerializer(serializers.ModelSerializer):
    Tr_Level1 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    Tr_Level2 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    Tr_Level3 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    Tr_Level4 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    Tr_Level5 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    OtherClaims_Level1 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    OtherClaims_Level2 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    OtherClaims_Level3 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
    OtherClaims_Level4 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)

    class Meta:
        model = Master_Approvals
        fields = "__all__"

    def to_representation(self, instance):
        representation = super().to_representation(instance)

        representation.pop('Tr_Approval', None)
        representation.pop('Otherclaims_Approval', None)

        # Add Service Level fields with null values if not present
        tr_approvals = instance.Tr_Approval or {}
        representation['Tr_Level1'] = tr_approvals.get('Level1') or None
        representation['Tr_Level2'] = tr_approvals.get('Level2') or None
        representation['Tr_Level3'] = tr_approvals.get('Level3') or None
        representation['Tr_Level4'] = tr_approvals.get('Level4') or None
        representation['Tr_Level5'] = tr_approvals.get('Level5') or None

        other_claims_approvals = instance.Otherclaims_Approval or {}
        representation['OtherClaims_Level1'] = other_claims_approvals.get('Level1') or None
        representation['OtherClaims_Level2'] = other_claims_approvals.get('Level2') or None
        representation['OtherClaims_Level3'] = other_claims_approvals.get('Level3') or None
        representation['OtherClaims_Level4'] = other_claims_approvals.get('Level4') or None

        return representation

    def create(self, validated_data):
        emp_no = self.context.get('emp_no')

        # Extract and structure approval data
        tr_approvals = {
            'Level1': validated_data.pop('Tr_Level1', ''),
            'Level2': validated_data.pop('Tr_Level2', ''),
            'Level3': validated_data.pop('Tr_Level3', ''),
            'Level4': validated_data.pop('Tr_Level4', ''),
            'Level5': validated_data.pop('Tr_Level5', '')
        }

        other_claims_approvals = {
            'Level1': validated_data.pop('OtherClaims_Level1', ''),
            'Level2': validated_data.pop('OtherClaims_Level2', ''),
            'Level3': validated_data.pop('OtherClaims_Level3', ''),
            'Level4': validated_data.pop('OtherClaims_Level4', '')
        }

        validated_data['Tr_Approval'] = tr_approvals
        validated_data['Otherclaims_Approval'] = other_claims_approvals

        instance = Master_Approvals.objects.create(**validated_data)

        if instance.TimeLine and isinstance(instance.TimeLine, list):
            instance.TimeLine[-1]['modified_by'] = emp_no
            instance.save()

        return instance

    def update(self, instance, validated_data):
        emp_no = self.context.get('emp_no')
        current_time = timezone.now().strftime("%Y-%m-%d %H:%M:%S")

        changes = {}

        # Handle Service Approvals
        if any(key in validated_data for key in ['Tr_Level1', 'Tr_Level2', 'Tr_Level3', 'Tr_Level4', 'Tr_Level5']):
            tr_approvals = instance.Tr_Approval or {}
            old_tr_approvals = tr_approvals.copy()

            tr_approvals.update({
                'Level1': validated_data.pop('Tr_Level1', tr_approvals.get('Level1', '')),
                'Level2': validated_data.pop('Tr_Level2', tr_approvals.get('Level2', '')),
                'Level3': validated_data.pop('Tr_Level3', tr_approvals.get('Level3', '')),
                'Level4': validated_data.pop('Tr_Level4', tr_approvals.get('Level4', '')),
                'Level5': validated_data.pop('Tr_Level5', tr_approvals.get('Level5', ''))
            })

            if old_tr_approvals != tr_approvals:
                changes['Tr_Approval'] = {"from": old_tr_approvals, "to": tr_approvals}
                instance.Tr_Approval = tr_approvals

        # Handle OtherClaims Approvals
        if any(key in validated_data for key in ['OtherClaims_Level1', 'OtherClaims_Level2', 'OtherClaims_Level3', 'OtherClaims_Level4']):
            other_claims_approvals = instance.Otherclaims_Approval or {}
            old_other_claims_approvals = other_claims_approvals.copy()

            other_claims_approvals.update({
                'Level1': validated_data.pop('OtherClaims_Level1', other_claims_approvals.get('Level1', '')),
                'Level2': validated_data.pop('OtherClaims_Level2', other_claims_approvals.get('Level2', '')),
                'Level3': validated_data.pop('OtherClaims_Level3', other_claims_approvals.get('Level3', '')),
                'Level4': validated_data.pop('OtherClaims_Level4', other_claims_approvals.get('Level4', ''))
            })

            if old_other_claims_approvals != other_claims_approvals:
                changes['Otherclaims_Approval'] = {"from": old_other_claims_approvals, "to": other_claims_approvals}
                instance.Otherclaims_Approval = other_claims_approvals

        # Handle other fields
        for attr, value in validated_data.items():
            old_value = getattr(instance, attr)
            if old_value != value:
                changes[attr] = {"from": old_value, "to": value}
                setattr(instance, attr, value)

        if changes:
            if not instance.TimeLine:
                instance.TimeLine = []

            instance.TimeLine.append({
                "action": "modified",
                "timestamp": current_time,
                "changes": changes,
                "modified_by": emp_no
            })

        instance.save()
        return instance

# class Master_ApprovalsSerializer(serializers.ModelSerializer):
#     Tr_Level1 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
#     Tr_Level2 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
#     Tr_Level3 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
#     Tr_Level4 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)
#     Tr_Level5 = serializers.CharField(write_only=True, required=False, allow_null=True, allow_blank=True)

#     class Meta:
#         model = Master_Approvals
#         fields = "__all__"

#     def to_representation(self, instance):
#         representation = super().to_representation(instance)
        
#         representation.pop('Tr_Approval', None)
        
#         # Add Service Level fields with null values if not present
#         tr_approvals = instance.Tr_Approval or {}
#         representation['Tr_Level1'] = tr_approvals.get('Level1') or None
#         representation['Tr_Level2'] = tr_approvals.get('Level2') or None
#         representation['Tr_Level3'] = tr_approvals.get('Level3') or None
#         representation['Tr_Level4'] = tr_approvals.get('Level4') or None
#         representation['Tr_Level5'] = tr_approvals.get('Level5') or None

#         return representation

#     def create(self, validated_data):
#         emp_no = self.context.get('emp_no')
        
#         # Extract and structure approval data
#         tr_approvals = {
#             'Level1': validated_data.pop('Tr_Level1', ''),
#             'Level2': validated_data.pop('Tr_Level2', ''),
#             'Level3': validated_data.pop('Tr_Level3', ''),
#             'Level4': validated_data.pop('Tr_Level4', ''),
#             'Level5': validated_data.pop('Tr_Level5', '')
#         }
        

#         validated_data['Tr_Approval'] = tr_approvals

#         instance = Master_Approvals.objects.create(**validated_data)
        
#         if instance.TimeLine and isinstance(instance.TimeLine, list):
#             instance.TimeLine[-1]['modified_by'] = emp_no
#             instance.save()
        
#         return instance

#     def update(self, instance, validated_data):
#         emp_no = self.context.get('emp_no')
#         current_time = timezone.now().strftime("%Y-%m-%d %H:%M:%S")
        
#         changes = {}

#         # Handle Service Approvals
#         if any(key in validated_data for key in ['Tr_Level1', 'Tr_Level2', 'Tr_Level3', 'Tr_Level4', 'Tr_Level5']):
#             tr_approvals = instance.Tr_Approval or {}
#             old_service = tr_approvals.copy()
            
#             tr_approvals.update({
#                 'Level1': validated_data.pop('Tr_Level1', tr_approvals.get('Level1', '')),
#                 'Level2': validated_data.pop('Tr_Level2', tr_approvals.get('Level2', '')),
#                 'Level3': validated_data.pop('Tr_Level3', tr_approvals.get('Level3', '')),
#                 'Level4': validated_data.pop('Tr_Level4', tr_approvals.get('Level4', '')),
#                 'Level5': validated_data.pop('Tr_Level5', tr_approvals.get('Level5', ''))
#             })
            
#             if old_service != tr_approvals:
#                 changes['Tr_Approval'] = {"from": old_service, "to": tr_approvals}
#                 instance.Tr_Approval = tr_approvals


#         # Handle other fields
#         for attr, value in validated_data.items():
#             old_value = getattr(instance, attr)
#             if old_value != value:
#                 changes[attr] = {"from": old_value, "to": value}
#                 setattr(instance, attr, value)

#         if changes:
#             if not instance.TimeLine:
#                 instance.TimeLine = []
            
#             instance.TimeLine.append({
#                 "action": "modified",
#                 "timestamp": current_time,
#                 "changes": changes,
#                 "modified_by": emp_no
#             })

#         instance.save()
#         return instance


class Restricted_Dates_MasterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Tr_Restrict_Dates
        fields = "__all__"


class StatutorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Statutory
        fields = '__all__'    


class OldTRDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Old_TR_Data
        fields = "__all__"




class Daily_Target_Entry_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Daily_Target_Entry
        fields = '__all__'
        
class Monthly_Target_view_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Monthly_Target_Entry
        fields = '__all__'

class MasterPartsDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Parts_Data
        fields = "__all__"
        

class MasterCostCenterSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Cost_Center
        fields = ["name"]


class MasterMachinePopulationSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Machine_Population
        fields = ["Machine_Sl_No"]

class MasterWareHouseSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Ware_House
        fields = ['WareHouse']
class Service_Checklist_Documents_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Service_Checklist_Documents
        fields = '__all__'

        
class MasterAcademicYearsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Academic_Years
        fields = "__all__"
        
class Vehicles_Info_View_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Vehicles_Info
        fields = '__all__'

class Get_Master_Vehicles_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Vehicles
        fields = '__all__'
        
class MasterAccountsSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Accounts
        fields = '__all__'

class MasterTypeOfTaxPayerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Type_Of_Tax_Payer
        fields = "__all__"

class MasterBusinessTypeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Business_Type
        fields = "__all__"
        
class Visits_Info_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Visits_Info
        fields = '__all__'


class other_claims_statements_Serializer(serializers.ModelSerializer):
    class Meta:
        model = other_claims_statements
        fields = '__all__'

class ContracterDetailsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Contracter_Details
        fields = '__all__'

class Daily_Details_ContractorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Daily_Details_Contractor
        fields = '__all__'
    
class PaySheetContractorSerializer(serializers.ModelSerializer):
    class Meta:
        model = PaySheet_Contractor
        fields = '__all__'
        

class Service_Ticket_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Service_Ticket
        fields = '__all__'

class MasterMachinePopulationSerializer1(serializers.ModelSerializer):
    class Meta:
        model=Master_Machine_Population
        fields = '__all__'
class Attendance_Serializer(serializers.ModelSerializer):
    class Meta:
        model=Attendance
        fields = '__all__'
class Employee_Serializer(serializers.ModelSerializer):
    class Meta:
        model=Employee
        fields = '__all__'
class AMC_Serializer(serializers.ModelSerializer):
    class Meta:
        model=AMC
        fields = '__all__'
class Tele_Call_Serializer(serializers.ModelSerializer):
    class Meta:
        model=Tele_call
        fields = '__all__'


class Default_Permissions_Serializer(serializers.ModelSerializer):
    class Meta:
        model=Default_Permissions
        fields = '__all__'
        
        
class NoteDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Note_Data
        fields = '__all__'


class MasterPartsTypeFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Parts_Type_Field
        fields = "__all__"


class MasterProductCategoryFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Product_Category_Field
        fields = "__all__"


class MasterEcomProductFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Ecom_Product_Field
        fields = "__all__"

class MasterStatusFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Status_Field
        fields = "__all__"


class MasterAltUnitsFieldSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Alt_Units_Field
        fields = "__all__"


class MasterGstPercentageSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Gst_Percentage
        fields = "__all__"


class Tr_TimelinesSerializer(serializers.ModelSerializer):
    class Meta:
        model = Tr_Timelines
        fields = "__all__"

class MasterTypeFieldCustomerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Type_Field_Customer
        fields = "__all__"


class Projects_Maintance_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Projects_Maintance
        fields = "__all__"



class Tasks_Projects_Maintance_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Tasks_Projects_Maintance
        fields = "__all__"
class Tasks_Projects_Data_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Tasks_Projects_Data
        fields = "__all__"

class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance_Tanishq
        fields = '__all__'


class PaySheet2Serializer(serializers.ModelSerializer):
    class Meta:
        model = PaySheet_OT
        fields ="__all__"

class Master_Shifts_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Shifts
        fields = '__all__'

class Employee_Shifts_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Employee_Shifts
        fields = '__all__'

class Full_Final_Settlement_Serializer(serializers.ModelSerializer):
    class Meta:
        model=Full_Final_Settlement
        fields = '__all__'        

class AssetsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assets
        fields = '__all__'
class PaySheet3Serializer(serializers.ModelSerializer):
    class Meta:
        model = Other_PaySheet_OT
        fields ="__all__"
class Form16SavingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Form16Saving
        fields ="__all__"
        


