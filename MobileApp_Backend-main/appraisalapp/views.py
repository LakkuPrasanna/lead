from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from datetime import datetime, timedelta
from django.db.models import Sum
from rest_framework import status
from appraisalapp.models import (Peer_Assessment,AssessmentWeightage,Superior_Assessment,
                                          Subordinate_Assessment,SkillAssessmentWeightage,Skill_Evaluation,Kpi_Assessment,Self_Assessment,
                                          Appraisal_Increment,Master_Appraisal_Percentage,Okr_Assessment)
from appraisalapp.serializers import (PeerAssessmentViewSerializer,SuperiorAssessmentViewSerializer,
                                               SubordinateAssessmentViewSerializer,SkillEvaluationSerializer,KpiAssessmentSerializer,
                                               SelfAssessmentViewSerializer,AppraisalIncrementSerializer,OkrAssessmentSerializer)
from clientapp.models import office_details_emp,EmployeeAuth,User_Profile,Pay_Details_Actual,permissions_on_the_methods
from collections import defaultdict
from datetime import datetime, timedelta , date
from django.conf import settings
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from django.http import HttpResponse

@api_view(['POST', 'GET','PATCH'])
def Peer_Assessment_View(request):
    if request.method == 'POST':
        data = request.data
        successful_creations = []
        skipped_records = []
        if isinstance(data, list):
            for item in data:
                emp_no = item.get('Emp_No')
                period = item.get('Period')
                created_emp_no = item.get('Created_Emp_No')
                existing = Peer_Assessment.objects.filter(Period=period,Emp_No=emp_no,Status="Accept",Created_Emp_No=created_emp_no).first()
                if existing:
                    serializer=PeerAssessmentViewSerializer(existing,data=item)
                else:
                    serializer = PeerAssessmentViewSerializer(data=item)
                if serializer.is_valid():
                    serializer.save()
                    successful_creations.append(serializer.data)
                else:
                    skipped_records.append({"error": f"Failed to create Emp_No {emp_no}, Period {period}", "details": serializer.errors})
        else:
            emp_no = data.get('Emp_No')
            period = data.get('Period')
            created_emp_no = item.get('Created_Emp_No')
            existing = Peer_Assessment.objects.filter(Period=period,Emp_No=emp_no,Status="Accept",Created_Emp_No=created_emp_no).first()
            if existing:
                serializer = PeerAssessmentViewSerializer(existing, data=data)
            else:
                serializer = PeerAssessmentViewSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                successful_creations.append(serializer.data)
            else:
                skipped_records.append({"error": f"Failed to create Emp_No {emp_no}, Period {period}", "details": serializer.errors})
        return Response({"created": successful_creations,"skipped": skipped_records}, status=status.HTTP_207_MULTI_STATUS)

    elif request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        branch = request.query_params.get('Branch')
        if emp_no:
            ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).values('Division', 'Level','Designation').first()
            if ofc_details:
                div = ofc_details['Division']
                lev = ofc_details['Level']
                desi = ofc_details['Designation']
                if lev == "Level10":
                    if branch and branch.strip() != 'null':
                        branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                        Emp_Details = office_details_emp.objects.filter(Level=lev, Branch__in=branch_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                    else:
                        Emp_Details = office_details_emp.objects.filter(Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                else:   
                    if branch and branch.strip() != 'null':
                        branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                        Emp_Details = office_details_emp.objects.filter(Division=div, Level=lev, Branch__in=branch_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                    else:
                        Emp_Details = office_details_emp.objects.filter(Division=div, Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                # Emp_Details = office_details_emp.objects.filter(Division=div, Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
                current_date = datetime.now()
                current_month = current_date.month
                current_year = current_date.year
                if current_month in [4, 5, 6]:
                    current_quarter = "Q1"
                elif current_month in [7, 8, 9]:
                    current_quarter = "Q2"
                elif current_month in [10, 11, 12]:
                    current_quarter = "Q3"
                else:
                    current_quarter = "Q4"
                if current_month >= 4:
                    financial_year_start = current_year
                    financial_year_end = current_year + 1
                else:
                    financial_year_start = current_year - 1
                    financial_year_end = current_year
                current_period = f"{financial_year_start}-{financial_year_end}"
                peer_assessments = Peer_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
                exclude_emp_nos = peer_assessments.filter(Status__in=["Accept","Reject"]).values_list('Emp_No', flat=True)
                exclude_names = peer_assessments.filter(Status__in=["Accept","Reject"]).values_list('Emp_Name', flat=True)
                filtered_emp_details = [
                    {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
                    for emp in Emp_Details if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_names
                ]
                branches = list(set(emp["Branch"] for emp in filtered_emp_details))
                return Response({"Employees": filtered_emp_details,"Branches":branches}, status=status.HTTP_200_OK)
            else:
                return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        
    elif request.method == 'PATCH':
        period = request.query_params.get('Period')
        created_emp_no = request.query_params.get('Created_Emp_No')
        emp_no = request.query_params.get('Emp_No')
        try:
            Peer_Data=Peer_Assessment.objects.get(Period=period,Created_Emp_No=created_emp_no,Emp_No=emp_no)
            data=request.data
            serializer=PeerAssessmentViewSerializer(Peer_Data,data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)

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

def convert_to_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0

@api_view(['PATCH', 'GET'])
def Peer_Revert_Patch(request):
    period = request.query_params.get('Period')
    created_emp_no = request.query_params.get('Created_Emp_No')
    emp_no = request.query_params.get('Emp_No')
    try:
        peer_data = Peer_Assessment.objects.get(Period=period, Created_Emp_No=created_emp_no, Emp_No=emp_no)
        data = request.data
        mapped_values = {
            "Team_player": ASSESSMENT_MAPPING1.get(data.get("Team_player"), data.get("Team_player")),
            "Frequently_late": ASSESSMENT_MAPPING2.get(data.get("Frequently_late"), data.get("Frequently_late")),
            "Frequently_absent": ASSESSMENT_MAPPING2.get(data.get("Frequently_absent"), data.get("Frequently_absent")),
            "Productivity_behavior_impact": ASSESSMENT_MAPPING2.get(data.get("Productivity_behavior_impact"), data.get("Productivity_behavior_impact")),
            "Well_disciplined": ASSESSMENT_MAPPING1.get(data.get("Well_disciplined"), data.get("Well_disciplined")),
            "Work_completed_on_time": ASSESSMENT_MAPPING1.get(data.get("Work_completed_on_time"), data.get("Work_completed_on_time")),
            "Missed_deadlines": ASSESSMENT_MAPPING2.get(data.get("Missed_deadlines"), data.get("Missed_deadlines")),
            "Verbally_abusive_to_colleagues": ASSESSMENT_MAPPING2.get(data.get("Verbally_abusive_to_colleagues"), data.get("Verbally_abusive_to_colleagues")),
        }
        float_values = {key: convert_to_float(value) for key, value in mapped_values.items()}
        float_values["Communication"] = convert_to_float(data.get("Communication"))
        float_values["Biggest_achievements"] = convert_to_float(data.get("Biggest_achievements"))
        float_values["Biggest_challenges_faced"] = convert_to_float(data.get("Biggest_challenges_faced"))
        incoming_sum = sum(float_values.values())
        existing_sum = convert_to_float(peer_data.Sum)
        data["Status"] = "Accept"
        data['Updated_Status'] = True
        if incoming_sum > existing_sum:
            data["Sum"] = incoming_sum
            serializer = PeerAssessmentViewSerializer(peer_data, data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            peer_data.Status = "Accept"
            peer_data.Updated_Status = True
            peer_data.save(update_fields=["Status","Updated_Status"])
            return Response(PeerAssessmentViewSerializer(peer_data).data, status=status.HTTP_200_OK)
    except Peer_Assessment.DoesNotExist:
        return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def Peer_Revert_Get(request):
    created_emp_no = request.query_params.get('Created_Emp_No')
    try:
        peer_data = Peer_Assessment.objects.filter(Created_Emp_No=created_emp_no,Status="Reject")
        serializer=PeerAssessmentViewSerializer(peer_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    


        
from django.db.models import Avg
def convert_to_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return value

@api_view(['GET'])
def Peer_Assessment_Get(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    if not emp_no or not period:
        return Response({"error": "Emp_No and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        emp_details=office_details_emp.objects.get(Emp_No=emp_no)
        emp_name=emp_details.Emp_Name
    except office_details_emp.DoesNotExist:
        return Response({"error": "Employee not found in Office_Details_Emp"}, status=status.HTTP_404_NOT_FOUND)
    manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
    if manager_records.exists():
        emp_statuses = manager_records.values_list('Employee_Status', flat=True)
        if "Active" in emp_statuses:
            multiplier = 0.05
        else:
            multiplier = 0.075
    else:
        multiplier = 0.075
    data = Peer_Assessment.objects.filter(Emp_No=emp_no, Period=period)
    if not data.exists():
        return Response({'error': 'No data found'}, status=status.HTTP_404_NOT_FOUND)
    serializer = PeerAssessmentViewSerializer(data, many=True)
    serialized_data = serializer.data
    fields_to_convert = [
        "Communication", "Team_player", "Frequently_late", "Frequently_absent",
        "Productivity_behavior_impact", "Well_disciplined", "Work_completed_on_time",
        "Missed_deadlines", "Biggest_achievements", "Biggest_challenges_faced",
        "Verbally_abusive_to_colleagues"
    ]
    for entry in serialized_data:
        for field in fields_to_convert:
            entry[field] = convert_to_float(entry.get(field))
    avg_scores = data.aggregate(**{field: Avg(field) for field in fields_to_convert})
    avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
    weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
    weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 2) for field in fields_to_convert}
    total_weighted_score = round(sum(weighted_scores.values()), 2)
    final_ratings = {field: round(weighted_scores[field] * multiplier, 4) for field in weighted_scores}
    total_final_rating = round(sum(final_ratings.values()), 2)
    weighted_scores["Total_Weighted_Score"] = total_weighted_score
    final_ratings["Total_Final_Rating_Score"] = total_final_rating
    response_data = {
        "Peer_individual_responses": serialized_data,
        "Peer_Averages": avg_scores,
        "Peer_Weighted_Scores": weighted_scores,
        "Perr_final_Scores": final_ratings
    }
    return Response(response_data, status=status.HTTP_200_OK)

@api_view(['GET'])
def Get_Peer_Data_Revert(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    if not emp_no or not period:
        return Response({"error": "Employee number and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        peer_data=Peer_Assessment.objects.filter(Period=period,Emp_No=emp_no).exclude(Submit_Status=False).exclude(Skip_Status="Skipped")
        serializer=PeerAssessmentViewSerializer(peer_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['GET'])
def Superior_Assessment_Get(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    
    if not emp_no or not period:
        return Response({"error": "Emp_No and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    multiplier = 0.1
    data = Superior_Assessment.objects.filter(Emp_No=emp_no, Period=period)
    if not data.exists():
        return Response({'error': 'No data found'}, status=status.HTTP_404_NOT_FOUND)
    serializer = SuperiorAssessmentViewSerializer(data, many=True)
    serialized_data = serializer.data
    fields_to_convert = [
        "Communication", "Team_player", "Frequently_late", "Frequently_absent",
        "Productivity_behavior_impact", "Well_disciplined", "Work_completed_on_time",
        "Missed_deadlines", "Biggest_achievements", "Biggest_challenges_faced",
        "Verbally_abusive_to_colleagues"
    ]
    for entry in serialized_data:
        for field in fields_to_convert:
            entry[field] = convert_to_float(entry.get(field))
    avg_scores = data.aggregate(**{field: Avg(field) for field in fields_to_convert})
    avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
    weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
    weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 2) for field in fields_to_convert}
    total_weighted_score = round(sum(weighted_scores.values()), 2)
    final_ratings = {field: round(weighted_scores[field] * multiplier, 4) for field in weighted_scores}
    total_final_rating = round(sum(final_ratings.values()), 2)
    weighted_scores["Total_Weighted_Score"] = total_weighted_score
    final_ratings["Total_Final_Rating_Score"] = total_final_rating
    response_data = {
        "Superior_individual_responses": serialized_data,
        "Superior_Averages": avg_scores,
        "Superior_Weighted_Scores": weighted_scores,
        "Superior_final_Scores": final_ratings
    }
    return Response(response_data, status=status.HTTP_200_OK)



@api_view(['GET','POST','PATCH'])
def Superior_Assessment_View(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        branch = request.query_params.get('Branch')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Division', 'Reporting_manager','Designation','Level').first()
        if not ofc_details:
            return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
        division = ofc_details['Division']
        reporting_manager_name = ofc_details['Reporting_manager']
        emp_designation = ofc_details['Designation']
        levels = ofc_details['Level']
        if branch and branch.strip() != 'null':
                    branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                    reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch").first()
        else:
            reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch").first()

        # reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name').first()
        # business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name'))
        business_heads_raw = []
        if emp_designation != "Business Head":
            if branch and branch.strip() != 'null':
                    branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                    business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head",Branch__in=branch_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch"))
            else:
                business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch"))
            # business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name'))
        filtered_business_heads = []
        for bh in business_heads_raw:
            bh_reporting_manager_name = office_details_emp.objects.filter(Emp_No=bh['Emp_No']).values_list('Reporting_manager', flat=True).first()
            bh_reporting_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_reporting_manager_name).values_list('Emp_No', flat=True).first()
            if bh_reporting_manager_emp != emp_no:
                filtered_business_heads.append(bh)
        if branch and branch.strip() != 'null':
                    branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                    hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head",Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch"))
        else:
            hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch"))
        # hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name'))
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        combined_employees = []
        if reporting_manager:
            combined_employees.append(reporting_manager)
        combined_employees.extend(filtered_business_heads)
        combined_employees.extend(hr_heads)
        if levels == "Level10":
            Level1_row_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch",'Level')
            Level1_row = [
                r for r in Level1_row_qs
                if 1 <= extract_level_number(r['Level']) <= 9
            ]
            combined_employees.extend(Level1_row)
        seen_emp_nos = set()
        unique_employees = []
        for emp in combined_employees:
            if emp['Emp_No'] not in seen_emp_nos:
                seen_emp_nos.add(emp['Emp_No'])
                unique_employees.append(emp)
        now = datetime.now()
        current_year = now.year
        fy_start = current_year if now.month >= 4 else current_year - 1
        fy_end = fy_start + 1
        current_period = f"{fy_start}-{fy_end}"
        assessments = Superior_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
        exclude_emp_nos = assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
        exclude_names = assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_Name', flat=True)
        final_employees = [
            emp for emp in unique_employees
            if emp['Emp_No'] not in exclude_emp_nos and emp['Emp_Name'] not in exclude_names
        ]
        branches = list({emp["Branch"] for emp in final_employees})
        return Response({"Employees": final_employees,"Branches":branches}, status=status.HTTP_200_OK)
    
    elif request.method == 'POST':
        data = request.data
        successful_creations = []
        skipped_records = []
        if isinstance(data, list):
            for item in data:
                emp_no = item.get('Emp_No')
                period = item.get('Period')
                created_emp_no = item.get('Created_Emp_No')
                existing=Superior_Assessment.objects.filter(Period=period,Emp_No=emp_no,Status="Accept",Created_Emp_No=created_emp_no).first()
                if existing:
                    serializer=SuperiorAssessmentViewSerializer(existing,data=item)
                else:
                    serializer = SuperiorAssessmentViewSerializer(data=item)
                if serializer.is_valid():
                    serializer.save()
                    successful_creations.append(serializer.data)
                else:
                    skipped_records.append({"error": f"Failed to create Emp_No {emp_no}, Period {period}", "details": serializer.errors})
        else:
            emp_no = data.get('Emp_No')
            period = data.get('Period')
            created_emp_no = item.get('Created_Emp_No')
            existing = Superior_Assessment.objects.filter(Period=period,Emp_No=emp_no,Status="Accept",Created_Emp_No=created_emp_no).first()
            if existing:
                serializer = SuperiorAssessmentViewSerializer(existing, data=data)
            else:
                serializer = SuperiorAssessmentViewSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                successful_creations.append(serializer.data)
            else:
                skipped_records.append({"error": f"Failed to create Emp_No {emp_no}, Period {period}", "details": serializer.errors})
        return Response({"created": successful_creations,"skipped": skipped_records}, status=status.HTTP_207_MULTI_STATUS)
    
    elif request.method == 'PATCH':
        period = request.query_params.get('Period')
        created_emp_no = request.query_params.get('Created_Emp_No')
        emp_no = request.query_params.get('Emp_No')
        try:
            Superior_Data=Superior_Assessment.objects.get(Period=period,Created_Emp_No=created_emp_no,Emp_No=emp_no)
            data=request.data
            serializer=SuperiorAssessmentViewSerializer(Superior_Data,data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)    
    
@api_view(['PATCH', 'GET'])
def Superior_Revert_Patch(request):
    period = request.query_params.get('Period')
    created_emp_no = request.query_params.get('Created_Emp_No')
    emp_no = request.query_params.get('Emp_No')
    try:
        superior_data = Superior_Assessment.objects.get(Period=period, Created_Emp_No=created_emp_no, Emp_No=emp_no)
        data = request.data
        mapped_values = {
            "Team_player": ASSESSMENT_MAPPING1.get(data.get("Team_player"), data.get("Team_player")),
            "Frequently_late": ASSESSMENT_MAPPING2.get(data.get("Frequently_late"), data.get("Frequently_late")),
            "Frequently_absent": ASSESSMENT_MAPPING2.get(data.get("Frequently_absent"), data.get("Frequently_absent")),
            "Productivity_behavior_impact": ASSESSMENT_MAPPING2.get(data.get("Productivity_behavior_impact"), data.get("Productivity_behavior_impact")),
            "Well_disciplined": ASSESSMENT_MAPPING1.get(data.get("Well_disciplined"), data.get("Well_disciplined")),
            "Work_completed_on_time": ASSESSMENT_MAPPING1.get(data.get("Work_completed_on_time"), data.get("Work_completed_on_time")),
            "Missed_deadlines": ASSESSMENT_MAPPING2.get(data.get("Missed_deadlines"), data.get("Missed_deadlines")),
            "Verbally_abusive_to_colleagues": ASSESSMENT_MAPPING2.get(data.get("Verbally_abusive_to_colleagues"), data.get("Verbally_abusive_to_colleagues")),
        }
        float_values = {key: convert_to_float(value) for key, value in mapped_values.items()}
        float_values["Communication"] = convert_to_float(data.get("Communication"))
        float_values["Biggest_achievements"] = convert_to_float(data.get("Biggest_achievements"))
        float_values["Biggest_challenges_faced"] = convert_to_float(data.get("Biggest_challenges_faced"))
        incoming_sum = sum(float_values.values())
        existing_sum = convert_to_float(superior_data.Sum)
        data["Status"] = "Accept"
        data['Updated_Status'] = True
        if incoming_sum > existing_sum:
            data["Sum"] = incoming_sum
            serializer = SuperiorAssessmentViewSerializer(superior_data, data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            superior_data.Status = "Accept"
            superior_data.Updated_Status = True
            superior_data.save(update_fields=["Status","Updated_Status"])
            return Response(SuperiorAssessmentViewSerializer(superior_data).data, status=status.HTTP_200_OK)
    except Superior_Assessment.DoesNotExist:
        return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def Superior_Revert_Get(request):
    created_emp_no = request.query_params.get('Created_Emp_No')
    try:
        superior_data = Superior_Assessment.objects.filter(Created_Emp_No=created_emp_no,Status="Reject")
        serializer=SuperiorAssessmentViewSerializer(superior_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
def Get_Superior_Data_Revert(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    if not emp_no or not period:
        return Response({"error": "Employee number and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        superior_data=Superior_Assessment.objects.filter(Period=period,Emp_No=emp_no).exclude(Submit_Status=False).exclude(Skip_Status="Skipped")
        serializer=SuperiorAssessmentViewSerializer(superior_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET','POST','PATCH'])
def Subordinate_Assessment_View(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        branch = request.query_params.get("Branch")
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            emp_obj = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = emp_obj.Emp_Name
            emp_level = emp_obj.Level
            def extract_level_number(level_str):
                try:
                    return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
                except:
                    return 0
            if emp_level == "Level1":
                if branch and branch.strip() != 'null':
                    branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                    reportees_qs = office_details_emp.objects.filter(Branch__in=branch_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch","Level")
                else:
                    reportees_qs = office_details_emp.objects.exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch","Level")
                reportees = [
                    r for r in reportees_qs
                    if 1 <= extract_level_number(r['Level']) <= 10
                ]
            else:
                if branch and branch.strip() != 'null':
                    branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                    reportees = office_details_emp.objects.filter(Reporting_manager=emp_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                else:
                    reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")         

            # if branch and branch.strip() != 'null':
            #     branch_list = [b.strip() for b in branch.split(',') if b.strip()]
            #     reportees = office_details_emp.objects.filter(Reporting_manager=emp_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
            # else:
            #     reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
            # reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
            current_date = datetime.now()
            current_month = current_date.month
            current_year = current_date.year
            if current_month in [4, 5, 6]:
                current_quarter = "Q1"
            elif current_month in [7, 8, 9]:
                current_quarter = "Q2"
            elif current_month in [10, 11, 12]:
                current_quarter = "Q3"
            else:
                current_quarter = "Q4"
            if current_month >= 4:
                financial_year_start = current_year
                financial_year_end = current_year + 1
            else:
                financial_year_start = current_year - 1
                financial_year_end = current_year
            current_period = f"{financial_year_start}-{financial_year_end}"
            subordinate_assessments = Subordinate_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
            exclude_emp_nos = subordinate_assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
            exclude_names = subordinate_assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_Name', flat=True)
            final_reportees = [
                {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
                for emp in reportees
                if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_names
            ]
            branches = list(set(emp["Branch"] for emp in final_reportees))
            return Response({"Employees": final_reportees,"Branches":branches}, status=status.HTTP_200_OK)
        except office_details_emp.DoesNotExist:
            return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
        
    elif request.method == 'POST':
        data = request.data
        successful_creations = []
        skipped_records = []
        if isinstance(data, list):
            for item in data:
                emp_no = item.get('Emp_No')
                period = item.get('Period')
                created_emp_no = item.get('Created_Emp_No')
                existing = Subordinate_Assessment.objects.filter(Period=period,Emp_No=emp_no,Status="Accept",Created_Emp_No=created_emp_no).first()
                if existing:
                    serializer=SubordinateAssessmentViewSerializer(existing,data=item)
                else:
                    serializer = SubordinateAssessmentViewSerializer(data=item)
                if serializer.is_valid():
                    serializer.save()
                    successful_creations.append(serializer.data)
                else:
                    skipped_records.append({"error": f"Failed to create Emp_No {emp_no}, Period {period}", "details": serializer.errors})
        else:
            emp_no = data.get('Emp_No')
            period = data.get('Period')
            created_emp_no = item.get('Created_Emp_No')
            existing = Subordinate_Assessment.objects.filter(Period=period,Emp_No=emp_no,Status="Accept",Created_Emp_No=created_emp_no).first()
            if existing:
                serializer = SubordinateAssessmentViewSerializer(existing, data=data)
            else:
                serializer = SubordinateAssessmentViewSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                successful_creations.append(serializer.data)
            else:
                skipped_records.append({"error": f"Failed to create Emp_No {emp_no}, Period {period}", "details": serializer.errors})
        return Response({"created": successful_creations,"skipped": skipped_records}, status=status.HTTP_207_MULTI_STATUS)


    elif request.method == 'PATCH':
        period = request.query_params.get('Period')
        created_emp_no = request.query_params.get('Created_Emp_No')
        emp_no = request.query_params.get('Emp_No')
        try:
            Subordinate_Data=Subordinate_Assessment.objects.get(Period=period,Created_Emp_No=created_emp_no,Emp_No=emp_no)
            data=request.data
            serializer=SubordinateAssessmentViewSerializer(Subordinate_Data,data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)    


@api_view(['PATCH', 'GET'])
def Subordinate_Revert_Patch(request):
    period = request.query_params.get('Period')
    created_emp_no = request.query_params.get('Created_Emp_No')
    emp_no = request.query_params.get('Emp_No')
    try:
        Subordinate_data = Subordinate_Assessment.objects.get(Period=period, Created_Emp_No=created_emp_no, Emp_No=emp_no)
        data = request.data
        mapped_values = {
            "Team_player": ASSESSMENT_MAPPING1.get(data.get("Team_player"), data.get("Team_player")),
            "Frequently_late": ASSESSMENT_MAPPING2.get(data.get("Frequently_late"), data.get("Frequently_late")),
            "Frequently_absent": ASSESSMENT_MAPPING2.get(data.get("Frequently_absent"), data.get("Frequently_absent")),
            "Productivity_behavior_impact": ASSESSMENT_MAPPING2.get(data.get("Productivity_behavior_impact"), data.get("Productivity_behavior_impact")),
            "Well_disciplined": ASSESSMENT_MAPPING1.get(data.get("Well_disciplined"), data.get("Well_disciplined")),
            "Work_completed_on_time": ASSESSMENT_MAPPING1.get(data.get("Work_completed_on_time"), data.get("Work_completed_on_time")),
            "Missed_deadlines": ASSESSMENT_MAPPING2.get(data.get("Missed_deadlines"), data.get("Missed_deadlines")),
            "Verbally_abusive_to_colleagues": ASSESSMENT_MAPPING2.get(data.get("Verbally_abusive_to_colleagues"), data.get("Verbally_abusive_to_colleagues")),
        }
        float_values = {key: convert_to_float(value) for key, value in mapped_values.items()}
        float_values["Communication"] = convert_to_float(data.get("Communication"))
        float_values["Biggest_achievements"] = convert_to_float(data.get("Biggest_achievements"))
        float_values["Biggest_challenges_faced"] = convert_to_float(data.get("Biggest_challenges_faced"))
        incoming_sum = sum(float_values.values())
        existing_sum = convert_to_float(Subordinate_data.Sum)
        data["Status"] = "Accept"
        data['Updated_Status'] = True
        if incoming_sum > existing_sum:
            data["Sum"] = incoming_sum
            serializer = SubordinateAssessmentViewSerializer(Subordinate_data, data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            Subordinate_data.Status = "Accept"
            Subordinate_data.Updated_Status = True
            Subordinate_data.save(update_fields=["Status","Updated_Status"])
            return Response(SubordinateAssessmentViewSerializer(Subordinate_data).data, status=status.HTTP_200_OK)
    except Subordinate_Assessment.DoesNotExist:
        return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def Subordinate_Revert_Get(request):
    created_emp_no = request.query_params.get('Created_Emp_No')
    try:
        sub_data = Subordinate_Assessment.objects.filter(Created_Emp_No=created_emp_no,Status="Reject")
        serializer=SubordinateAssessmentViewSerializer(sub_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
def Get_Subordinate_Data_Revert(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    if not emp_no or not period:
        return Response({"error": "Employee number and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        sub_data=Subordinate_Assessment.objects.filter(Period=period,Emp_No=emp_no).exclude(Submit_Status=False).exclude(Skip_Status="Skipped")
        serializer=SubordinateAssessmentViewSerializer(sub_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET','POST','PATCH'])
def Skill_Assessment_View(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        e_name = request.query_params.get('Emp_Name')
        branch = request.query_params.get('Branch')
        if not emp_no and not e_name:
            return Response({"error": "Emp_No and Emp_Name is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            emp_auth = EmployeeAuth.objects.get(emp_id=emp_no)
            designation = emp_auth.designation
        except EmployeeAuth.DoesNotExist:
            return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        if current_month in [4, 5, 6]:
            current_quarter = "Q1"
        elif current_month in [7, 8, 9]:
            current_quarter = "Q2"
        elif current_month in [10, 11, 12]:
            current_quarter = "Q3"
        else:
            current_quarter = "Q4"
        if current_month >= 4:
            financial_year_start = current_year
            financial_year_end = current_year + 1
        else:
            financial_year_start = current_year - 1
            financial_year_end = current_year
        current_period = f"{financial_year_start}-{financial_year_end}"
        if designation in ["Hr Head", "HR Head"]:
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Status__in=["Accept", "Reject"],Evaluator_Designation__in=["Hr Head","HR Head"]).exclude(Submit_Status=False).values_list('Emp_No', flat=True)
            # emp_details = office_details_emp.objects.exclude(Designation__in=["Director"]).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Department')
            
            if branch and branch.strip() != 'null':
                                branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                                emp_details = office_details_emp.objects.filter(Branch__in=branch_list).exclude(Designation__in=["Director"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
            else:
                emp_details = office_details_emp.objects.exclude(Designation__in=["Director"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        elif designation == "Business Head":
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Status__in=["Accept", "Reject"],Evaluator_Designation="Business Head").exclude(Submit_Status=False).values_list('Emp_No', flat=True)
            if branch and branch.strip() != 'null':
                    branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                    emp_details = office_details_emp.objects.filter(Division=emp_auth.division,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
            else:
                emp_details = office_details_emp.objects.filter(Division=emp_auth.division).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
            # emp_details = office_details_emp.objects.filter(Division=emp_auth.division).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Department')
        else:
            def extract_level_number(level_str):
                try:
                    return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
                except:
                    return 0
            if designation == "Director":
                exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).values_list('Emp_No', flat=True)
                if branch and branch.strip() != 'null':
                        branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                        emp_details_qs = office_details_emp.objects.filter(Branch__in=branch_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch','Level')
                else:
                    emp_details_qs = office_details_emp.objects.exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch','Level')
                emp_details = [
                    r for r in emp_details_qs
                    if 1 <= extract_level_number(r['Level']) <= 10
                ]
            else:
                exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).values_list('Emp_No', flat=True)
                if branch and branch.strip() != 'null':
                        branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                        emp_details = office_details_emp.objects.filter(Reporting_manager=e_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
                else:
                    emp_details = office_details_emp.objects.filter(Reporting_manager=e_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        # else:
        #     exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).values_list('Emp_No', flat=True)
        #     if branch and branch.strip() != 'null':
        #             branch_list = [b.strip() for b in branch.split(',') if b.strip()]
        #             emp_details = office_details_emp.objects.filter(Reporting_manager=e_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        #     else:
        #         emp_details = office_details_emp.objects.filter(Reporting_manager=e_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
            # emp_details = office_details_emp.objects.filter(Reporting_manager=e_name).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Department')
        skipped_emp_nos = set(Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Skip_Status="Skipped").values_list('Emp_No', flat=True))
        evaluated_emp_nos = set(exclude_details)
        final_emp_details = [
            {
                "Emp_No": emp["Emp_No"],
                "Emp_Name": emp["Emp_Name"],
                "Department" : emp["Department"],
                "Branch":emp["Branch"],
                "Status": "Skipped" if emp["Emp_No"] in skipped_emp_nos else ("Completed" if emp["Emp_No"] in evaluated_emp_nos else "Pending")
                # "Status": "Completed" if emp["Emp_No"] in evaluated_emp_nos else "Pending"
            }
            for emp in emp_details
        ]
        branches = list(set(emp["Branch"] for emp in final_emp_details))
        return Response({"Employees":final_emp_details,"Branches":branches}, status=status.HTTP_200_OK)
    elif request.method == 'POST':
        data = request.data
        successful_creations = []
        def compute_safety_fields(item):
            department = item.get('Department')
            if department and department.strip().lower() != "service":
                challenging_score = item.get('Challenging_Situations_Score')
                getting_along_score = item.get('getting_along_with_managers_business_head_Score')
                Coordinate_Score = item.get('Coordinate_Effectively_Score')
                getting_along_principals_Score = item.get('getting_along_with_principals_Score')
                Together_Score = item.get('Together_And_Inculate_Score')
                Respecting_Score = item.get('Respecting_Other_Employee_Score')
                Accept_Innovations_Score = item.get('Accept_New_Innovations_Score')
                Team_Score = item.get('Team_Along_Score')
                Ass_Effectively_Score = item.get('Assignments_Effectively_Score')
                getting_peers_Score = item.get('getting_along_with_peers_Score')
                Assignments_On_Score = item.get('Assignments_On_Time_Score')
                getting_subordinates_Score = item.get('getting_along_with_subordinates_Score')
                if challenging_score is not None and getting_along_score is not None:
                    try:
                        item['Saftey_Shoes_Score'] = (float(challenging_score) / 2) + (float(getting_along_score) / 2)
                        item['Saftey_Helmet_Score'] = (float(Coordinate_Score) / 2) + (float(getting_along_principals_Score) / 2) 
                        item['Saftey_Clothing_Score'] = (float(Together_Score) / 2) + (float(Respecting_Score) / 2)
                        item['Saftey_gloves_Score'] = (float(Accept_Innovations_Score) / 2) + (float(Team_Score) / 2)
                        item['Saftey_Awarness_Score'] = (float(Ass_Effectively_Score) / 2) + (float(getting_peers_Score) / 2)
                        item['Workspace_Score'] = (float(Assignments_On_Score) / 2) + (float(getting_subordinates_Score) / 2)
                    except (ValueError, TypeError):
                        item['Saftey_Shoes_Score'] = 0.0
        if isinstance(data, list):
            for item in data:
                compute_safety_fields(item)
                emp_no = item.get('Emp_No')
                created_emp_no = item.get('Created_Emp_No')
                period = item.get('Period')
                existing = Skill_Evaluation.objects.filter(Period=period,Emp_No=emp_no,Created_Emp_No=created_emp_no).first()
                if existing:
                    serializer = SkillEvaluationSerializer(existing,data=item)
                else:
                    serializer = SkillEvaluationSerializer(data=item)
                if serializer.is_valid():
                    serializer.save()
                    successful_creations.append(serializer.data)
        else:
            compute_safety_fields(data)
            emp_no = data.get('Emp_No')
            created_emp_no = data.get('Created_Emp_No')
            period = data.get("Period")
            existing = Skill_Evaluation.objects.filter(Period=period,Emp_No=emp_no,Created_Emp_No=created_emp_no).first()
            if existing:
                serializer = SkillEvaluationSerializer(existing,data=data)
            else:
                serializer = SkillEvaluationSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                successful_creations.append(serializer.data)
        return Response({"created": successful_creations}, status=status.HTTP_207_MULTI_STATUS)

    # elif request.method == 'POST':
    #     data = request.data
    #     successful_creations = []
    #     def compute_safety_fields(item):
    #         department = item.get('Department')
    #         if department and department.strip().lower() == "service":
    #             challenging_score = item.get('Challenging_Situations_Score')
    #             getting_along_score = item.get('getting_along_with_managers_business_head_Score')
    #             Coordinate_Score = item.get('Coordinate_Effectively_Score')
    #             getting_along_principals_Score = item.get('getting_along_with_principals_Score')
    #             Together_Score = item.get('Together_And_Inculate_Score')
    #             Respecting_Score = item.get('Respecting_Other_Employee_Score')
    #             Accept_Innovations_Score = item.get('Accept_New_Innovations_Score')
    #             Team_Score = item.get('Team_Along_Score')
    #             Ass_Effectively_Score = item.get('Assignments_Effectively_Score')
    #             getting_peers_Score = item.get('getting_along_with_peers_Score')
    #             Assignments_On_Score = item.get('Assignments_On_Time_Score')
    #             getting_subordinates_Score = item.get('getting_along_with_subordinates_Score')
    #             if challenging_score is not None and getting_along_score is not None:
    #                 try:
    #                     item['Saftey_Shoes_Score'] = (float(challenging_score) / 2) + (float(getting_along_score) / 2)
    #                     item['Saftey_Helmet_Score'] = (float(Coordinate_Score) / 2) + (float(getting_along_principals_Score) / 2) 
    #                     item['Saftey_Clothing_Score'] = (float(Together_Score) / 2) + (float(Respecting_Score) / 2)
    #                     item['Saftey_gloves_Score'] = (float(Accept_Innovations_Score) / 2) + (float(Team_Score) / 2)
    #                     item['Saftey_Awarness_Score'] = (float(Ass_Effectively_Score) / 2) + (float(getting_peers_Score) / 2)
    #                     item['Workspace_Score'] = (float(Assignments_On_Score) / 2) + (float(getting_subordinates_Score) / 2)
    #                 except (ValueError, TypeError):
    #                     item['Saftey_Shoes_Score'] = 0.0
    #     if isinstance(data, list):
    #         for item in data:
    #             compute_safety_fields(item)
    #             emp_no = item.get('Emp_No')
    #             created_emp_no = item.get('Created_Emp_No')
    #             serializer = SkillEvaluationSerializer(data=item)
    #             if serializer.is_valid():
    #                 serializer.save()
    #                 successful_creations.append(serializer.data)
    #     else:
    #         compute_safety_fields(data)
    #         emp_no = data.get('Emp_No')
    #         created_emp_no = data.get('Created_Emp_No')
    #         serializer = SkillEvaluationSerializer(data=data)
    #         if serializer.is_valid():
    #             serializer.save()
    #             successful_creations.append(serializer.data)
    #     return Response({"created": successful_creations}, status=status.HTTP_207_MULTI_STATUS)
    
    # elif request.method == 'POST':
    #     data = request.data
    #     successful_creations = []
    #     if isinstance(data, list):
    #         for item in data:
    #             emp_no = item.get('Emp_No')
    #             created_emp_no = item.get('Created_Emp_No')
    #             serializer = SkillEvaluationSerializer(data=item)
    #             if serializer.is_valid():
    #                 serializer.save()
    #                 successful_creations.append(serializer.data)
    #     else:
    #         emp_no = data.get('Emp_No')
    #         created_emp_no = data.get('Created_Emp_No')
    #         serializer = SkillEvaluationSerializer(data=data)
    #         if serializer.is_valid():
    #             serializer.save()
    #             successful_creations.append(serializer.data)
    #     return Response({"created": successful_creations}, status=status.HTTP_207_MULTI_STATUS)


    elif request.method == 'PATCH':
        period = request.query_params.get('Period')
        created_emp_no = request.query_params.get('Created_Emp_No')
        emp_no = request.query_params.get('Emp_No')
        try:
            Skill_Data=Skill_Evaluation.objects.get(Period=period,Created_Emp_No=created_emp_no,Emp_No=emp_no)
            data=request.data
            serializer=SkillEvaluationSerializer(Skill_Data,data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)  


@api_view(['GET'])
def Skill_Evaluation_Get(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    if not emp_no or not period:
        return Response({"error": "Emp_No and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    multiplier = 0.04
    data = Skill_Evaluation.objects.filter(Emp_No=emp_no, Period=period)
    if not data.exists():
        return Response({'error': 'No data found'}, status=status.HTTP_404_NOT_FOUND)
    serializer = SkillEvaluationSerializer(data, many=True)
    serialized_data = serializer.data
    fields_to_convert = [
        "Understanding_Job_Description_Score","Experience_Score","Presence_Required_Skills_Score","Problem_On_Site_Score","Timely_Sloving_Score",
        "Problem_Solving_Score","Communication_Customers_Score","Heeding_to_peers_Score","Heeding_to_Subordinates","Expressing_Of_Ideas_Score","Ideas_management_Score",
        "Lower_Budget_Score","Controls_Budeget_Score","Accept_New_Peers_Score","Accept_New_Subordinates_Score","Accept_New_Methods_Score","Saftey_Shoes_Score",
        "Saftey_gloves_Score","Saftey_Helmet_Score","Saftey_Clothing_Score","Saftey_Awarness_Score","Workspace_Score","Assignments_Effectively_Score",
        "Assignments_On_Time_Score","Challenging_Situations_Score","Coordinate_Effectively_Score","Together_And_Inculate_Score","Accept_New_Innovations_Score",
        "Effectiveness_In_Planning_Score","Effectiveness_in_organizing_Score","Handling_Activities_Score","Eliminate_Unnecessary_Activities_Score","getting_along_with_peers_Score","getting_along_with_subordinates_Score",
        "getting_along_with_managers_business_head_Score","getting_along_with_principals_Score","Respecting_Other_Employee_Score","Team_Along_Score","Selection_Of_Qualified_People_Score",
        "Providing_Constructive_Feedback_Score","unsatisfactory_performers_Score","Subordinates_Performance_Score","Trainings_To_Subordinates_Score"
    ]
    for entry in serialized_data:
        for field in fields_to_convert:
            entry[field] = convert_to_float(entry.get(field))
    avg_scores = data.aggregate(**{field: Avg(field) for field in fields_to_convert})
    avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
    weightage_map = {item.Question: item.Weightage for item in SkillAssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
    weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 3) for field in fields_to_convert}
    total_weighted_score = round(sum(weighted_scores.values()), 2)
    final_ratings = {field: round(weighted_scores[field] * multiplier, 4) for field in weighted_scores}
    total_final_rating = round(sum(final_ratings.values()), 2)
    weighted_scores["Total_Weighted_Score"] = total_weighted_score
    final_ratings["Total_Final_Rating_Score"] = total_final_rating
    response_data = {
        "Skill_Evaluation_individual_responses": serialized_data,
        "Skill_Evaluation_Averages": avg_scores,
        "Skill_Evaluation_Weighted_Scores": weighted_scores,
        "Skill_Evaluation_final_Scores": final_ratings
    }
    return Response(response_data, status=status.HTTP_200_OK)

@api_view(['PATCH', 'GET'])
def Skill_Evaluation_Revert_Patch(request):
    period = request.query_params.get('Period')
    created_emp_no = request.query_params.get('Created_Emp_No')
    emp_no = request.query_params.get('Emp_No')
    try:
        skill_data = Skill_Evaluation.objects.get(Period=period, Created_Emp_No=created_emp_no, Emp_No=emp_no)
        data = request.data
        float_values = {key: convert_to_float(data.get(key)) for key in [
            "Understanding_Job_Description_Score","Experience_Score","Presence_Required_Skills_Score","Problem_On_Site_Score",
            "Timely_Sloving_Score","Problem_Solving_Score","Communication_Customers_Score","Heeding_to_peers_Score",
            "Heeding_to_Subordinates","Expressing_Of_Ideas_Score","Ideas_management_Score","Lower_Budget_Score",
            "Controls_Budeget_Score","Accept_New_Peers_Score","Accept_New_Subordinates_Score","Accept_New_Methods_Score",
            "Saftey_Shoes_Score","Saftey_gloves_Score","Saftey_Helmet_Score","Saftey_Clothing_Score",
            "Saftey_Awarness_Score","Workspace_Score","Assignments_Effectively_Score","Assignments_On_Time_Score",
            "Challenging_Situations_Score","Coordinate_Effectively_Score","Together_And_Inculate_Score","Accept_New_Innovations_Score",
            "Effectiveness_In_Planning_Score","Effectiveness_in_organizing_Score","Handling_Activities_Score","Eliminate_Unnecessary_Activities_Score",
            "getting_along_with_peers_Score","getting_along_with_subordinates_Score","getting_along_with_managers_business_head_Score",
            "getting_along_with_principals_Score","Respecting_Other_Employee_Score","Team_Along_Score","Selection_Of_Qualified_People_Score",
            "Providing_Constructive_Feedback_Score","unsatisfactory_performers_Score","Subordinates_Performance_Score","Trainings_To_Subordinates_Score"
        ]}
        incoming_sum = sum(float_values.values())
        existing_sum = convert_to_float(skill_data.Sum)
        data["Status"] = "Accept"
        data['Updated_Status'] = True
        if incoming_sum > existing_sum:
            data["Sum"] = incoming_sum
            serializer = SkillEvaluationSerializer(skill_data, data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            skill_data.Status = "Accept"
            skill_data.save(update_fields=["Status","Updated_Status"])
            return Response(SkillEvaluationSerializer(skill_data).data, status=status.HTTP_200_OK)
    except Skill_Evaluation.DoesNotExist:
        return Response({"error": "Record not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def Skill_Revert_Get(request):
    created_emp_no = request.query_params.get('Created_Emp_No')
    try:
        superior_data = Skill_Evaluation.objects.filter(Created_Emp_No=created_emp_no,Status="Reject")
        serializer=SkillEvaluationSerializer(superior_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
@api_view(['GET'])
def Get_Skill_Data_Revert(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    if not emp_no or not period:
        return Response({"error": "Employee number and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        superior_data=Skill_Evaluation.objects.filter(Period=period,Emp_No=emp_no).exclude(Skip_Status="Skipped")
        serializer=SkillEvaluationSerializer(superior_data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def generate_temporary_period(instance_date=None):
    if instance_date is None:
        instance_date = date.today()
    month = instance_date.month
    year = instance_date.year
    if month >= 4:
        financial_year_start = year
        financial_year_end = year + 1
    else:
        financial_year_start = year - 1
        financial_year_end = year
    if month in [4, 5, 6]:
        quarter = "Q1"
    elif month in [7, 8, 9]:
        quarter = "Q2"
    elif month in [10, 11, 12]:
        quarter = "Q3"
    else:
        quarter = "Q4"
    return f"{financial_year_start}-{financial_year_end}"

@api_view(['POST', 'GET', 'PATCH', 'DELETE'])
def Kpi_Performance(request):
    if request.method == "POST":
        data = request.data
        if isinstance(data, list):
            new_data_totals = defaultdict(float)
            kpi_name_map = defaultdict(set)
            for item in data:
                date_str = item.get("Date")
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
                item["Temperory_Period"] = generate_temporary_period(date_obj)
                emp_no = item.get("Emp_No")
                created_emp_no = item.get("Created_Emp_No")
                period = item["Temperory_Period"]
                kpi_name = item.get("Kpi")
                key = (emp_no, created_emp_no, period)
                new_data_totals[key] += float(item.get("Kpi_Percentage", 0))
                if kpi_name in kpi_name_map[key]:
                    return Response({"error": "Kpi names should not be same"}, status=status.HTTP_400_BAD_REQUEST)
                kpi_name_map[key].add(kpi_name)
            for key, new_total in new_data_totals.items():
                emp_no, created_emp_no, period = key
                existing_total = Kpi_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period).aggregate(total=Sum('Kpi_Percentage'))['total'] or 0
                if existing_total + new_total > 100:
                    return Response({"error": f"KPI percentage greater than 100%."}, status=status.HTTP_400_BAD_REQUEST)
                existing_kpi_names = set(Kpi_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period).values_list('Kpi', flat=True))
                duplicate_names = existing_kpi_names.intersection(kpi_name_map[key])
                if duplicate_names:
                    return Response({"error": "Kpi names should not be same"}, status=status.HTTP_400_BAD_REQUEST)
            serializer = KpiAssessmentSerializer(data=data, many=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            date_str = data.get("Date")
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
            data["Temperory_Period"] = generate_temporary_period(date_obj)
            emp_no = data.get("Emp_No")
            created_emp_no = data.get("Created_Emp_No")
            period = data["Temperory_Period"]
            kpi_name = data.get("Kpi")
            existing_total = Kpi_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period).aggregate(total=Sum('Kpi_Percentage'))['total'] or 0
            if existing_total + float(data.get("Kpi_Percentage", 0)) > 100:
                return Response({"error": "KPI percentage is greater than 100%"}, status=status.HTTP_400_BAD_REQUEST)
            if Kpi_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period, Kpi=kpi_name).exists():
                return Response({"error": f"KPI name '{kpi_name}' already exists for this employee in this period."}, status=status.HTTP_400_BAD_REQUEST)
            serializer = KpiAssessmentSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    # elif request.method == 'GET':
    #     emp_no = request.query_params.get('Emp_No')
    #     if not emp_no:
    #         return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
    #     try:
    #         emp_auth = EmployeeAuth.objects.get(emp_id=emp_no)
    #         designation = emp_auth.designation
    #     except EmployeeAuth.DoesNotExist:
    #         return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
    #     current_date = datetime.now()
    #     current_month = current_date.month
    #     current_year = current_date.year
    #     if current_month in [4, 5, 6]:
    #         current_quarter = "Q1"
    #     elif current_month in [7, 8, 9]:
    #         current_quarter = "Q2"
    #     elif current_month in [10, 11, 12]:
    #         current_quarter = "Q3"
    #     else:
    #         current_quarter = "Q4"
    #     if current_month >= 4:
    #         financial_year_start = current_year
    #         financial_year_end = current_year + 1
    #     else:
    #         financial_year_start = current_year - 1
    #         financial_year_end = current_year
    #     current_period = f"{financial_year_start}-{financial_year_end}"
    #     if designation in ["Business Head","Director"]:
    #         exclude_details = Kpi_Assessment.objects.filter(Period=current_period,Created_Emp_Designation__in=["Business Head","Director"]).values_list('Emp_No', 'Emp_Name')
    #         emp_details = office_details_emp.objects.filter(Division=emp_auth.division).exclude(Designation__in=["Director", "Business Head"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
    #     exclude_emp_nos = {emp_no for emp_no, _ in exclude_details}
    #     exclude_emp_names = {emp_name for _, emp_name in exclude_details}
    #     final_emp_details = [
    #         {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"]}
    #         for emp in emp_details
    #         if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_emp_names
    #     ]
    #     return Response({"Employees": final_emp_details}, status=status.HTTP_200_OK)
    
    elif request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        branch = request.query_params.get('Branch')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            employee = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = employee.Emp_Name
            division = employee.Division
            level = employee.Level
        except office_details_emp.DoesNotExist:
            return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        if current_month in [4, 5, 6]:
            current_quarter = "Q1"
        elif current_month in [7, 8, 9]:
            current_quarter = "Q2"
        elif current_month in [10, 11, 12]:
            current_quarter = "Q3"
        else:
            current_quarter = "Q4"
        if current_month >= 4:
            financial_year_start = current_year
            financial_year_end = current_year + 1
        else:
            financial_year_start = current_year - 1
            financial_year_end = current_year
        current_period = f"{financial_year_start}-{financial_year_end}"
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        if level == "Level1":
            if branch and branch.strip() != 'null':
                        branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                        emp_details_qs = office_details_emp.objects.filter(Branch__in=branch_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch','Level')
            else:
                emp_details_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch','Level')
            emp_details = [
                r for r in emp_details_qs
                if 1 <= extract_level_number(r['Level']) <= 10
            ]
        else:
            if branch and branch.strip() != 'null':
                        branch_list = [b.strip() for b in branch.split(',') if b.strip()]
                        emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
            else:
                emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
        # if branch and branch.strip() != 'null':
        #             branch_list = [b.strip() for b in branch.split(',') if b.strip()]
        #             emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name,Branch__in=branch_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
        # else:
        #     emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')

        # emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name,Division=division).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
        exclude_details = Kpi_Assessment.objects.filter(Period=current_period).values_list('Emp_No', 'Emp_Name')
        exclude_emp_nos = {emp_no for emp_no, _ in exclude_details}
        exclude_emp_names = {emp_name for _, emp_name in exclude_details}
        final_emp_details = [
            {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
            for emp in emp_details
            if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_emp_names
        ]
        branches = list(set(emp["Branch"] for emp in final_emp_details))
        return Response({"Employees": final_emp_details,"Branches":branches}, status=status.HTTP_200_OK)
    
    elif request.method == 'PATCH':
        emp_no = request.query_params.get('Emp_No')
        kpi = request.query_params.get('Kpi')
        period = request.query_params.get('Period')
        kpi_no = request.query_params.get('Kpi_No')
        if not emp_no or not kpi or not period:
            return Response({"error": "Emp_No, Kpi, and Period are required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            kpi_data = Kpi_Assessment.objects.get(Emp_No=emp_no, Kpi=kpi, Kpi_No=kpi_no, Period=period)
        except Kpi_Assessment.DoesNotExist:
            return Response({"error": "KPI record not found"}, status=status.HTTP_404_NOT_FOUND)
        sub_kpi_data = request.data.get("Sub_Kpi")
        main_kpi_percentage = request.data.get("Kpi_Percentage", kpi_data.Kpi_Percentage)
        if sub_kpi_data:
            try:
                sub_kpi_list = sub_kpi_data if isinstance(sub_kpi_data, list) else eval(sub_kpi_data)
                sub_total = sum(float(item.get("kpi_percentage", 0)) for item in sub_kpi_list)
                if sub_total > float(main_kpi_percentage):
                    return Response({"error": f"Sub kpi percentage is greater kpi percentage"}, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                return Response({"error": f"Invalid Sub_Kpi format. {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        serializer = KpiAssessmentSerializer(kpi_data, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'DELETE':
        emp_no = request.query_params.get('Emp_No')
        kpi = request.query_params.get('Kpi')
        period = request.query_params.get('Period')
        kpi_no = request.query_params.get('Kpi_No')
        if not emp_no and not kpi and period:
            return Response({"error": "Emp_No,Kpi and period are required"}, status=status.HTTP_400_BAD_REQUEST)
        Kpi_Row = Kpi_Assessment.objects.get(Emp_No=emp_no,Kpi=kpi,Period=period,Kpi_No=kpi_no)
        Kpi_Row.delete()
        return Response({"message": "Kpi Row deleted"}, status=status.HTTP_200_OK)


from django.db.models import F
@api_view(['GET'])
def get_aggregated_kpi_assessments(request):
    emp_no=request.query_params.get("Emp_No")
    if not emp_no:
        return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        emp_obj = office_details_emp.objects.get(Emp_No=emp_no)
        desgination = emp_obj.Designation
        emp_name = emp_obj.Emp_Name
        division = emp_obj.Division
    except:
        return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)
    # if desgination =="Business Head":
    if desgination in ["Business Head", "Director"]:
        kpi_queryset = Kpi_Assessment.objects.filter(Division=division)
    else:
        reporting_emps = office_details_emp.objects.filter(Reporting_manager=emp_name).values_list('Emp_No', flat=True)
        kpi_queryset = Kpi_Assessment.objects.filter(Emp_No__in=reporting_emps)
    data = kpi_queryset.values('Emp_No').annotate(
        Emp_Name=F('Emp_Name'),
        Designation=F('Designation'),
        Department=F('Department'),
        Overall_Percentage=Avg('Kpi_Achievement_Percentage')
    )
    # division = request.query_params.get('Division')
    # if not division:
    #     return Response({"error": "Division is required"}, status=status.HTTP_400_BAD_REQUEST)
    # data = Kpi_Assessment.objects.filter(Division=division).values('Emp_No').annotate(
    #     Emp_Name=F('Emp_Name'),
    #     Designation=F('Designation'),
    #     Department=F('Department'),
    #     Overall_Percentage=Avg('Kpi_Achievement_Percentage')
    # )
    results = []
    for item in data:
        percentage = item['Overall_Percentage']
        if percentage >= 85:
            rating = "Very Good"
        elif percentage >= 70:
            rating = "Good"
        elif percentage >= 60:
            rating = "Average"
        elif percentage >= 50:
            rating = "Below Average"
        elif percentage > 0:
            rating = "Poor"
        else:
            rating = "-"

        item['Rating'] = rating
        results.append(item)
    return Response(data)


@api_view(["GET","DELETE"])
def Get_Kpi_Data_Emp_No(request):
    emp_no=request.query_params.get("Emp_No")
    kpi=request.query_params.get("Kpi")
    kpi_no=request.query_params.get("Kpi_No")
    if request.method == "GET":
        try:
            Kpi_Data = Kpi_Assessment.objects.filter(Emp_No=emp_no)
            serializer = KpiAssessmentSerializer(Kpi_Data,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == "DELETE":
        try:
            Kpi_Data = Kpi_Assessment.objects.get(Kpi=kpi,Kpi_No=kpi_no,Emp_No=emp_no)
            Kpi_Data.delete()
            return Response({"message":"Kpi Deleted Successfully"},status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            return Response({"error":str(e)},)


@api_view(['GET'])
def Kpi_Evaluation_Get(request):
    emp_no = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')

    if not emp_no or not period:
        return Response({"error": "Emp_No and Period are required"}, status=status.HTTP_400_BAD_REQUEST)

    multiplier = 0.4

    data = Kpi_Assessment.objects.filter(Emp_No=emp_no, Period=period)
    if not data.exists():
        return Response({'error': 'No data found'}, status=status.HTTP_404_NOT_FOUND)

    serializer = KpiAssessmentSerializer(data, many=True)
    serialized_data = serializer.data

    kpi_scores = {}
    weightage_map = {}

    for row in serialized_data:
        question = row.get("Kpi")
        rating = convert_to_float(row.get("Kpi_Achievement_Rating"))
        weightage = convert_to_float(row.get("Kpi_Weightage"))

        kpi_scores[question] = rating
        weightage_map[question] = weightage

    weighted_scores = {
        q: round(kpi_scores[q] * weightage_map.get(q, 0), 3)
        for q in kpi_scores
    }

    total_weighted_score = round(sum(weighted_scores.values()), 2)

    final_scores = {
        q: round(weighted_scores[q] * multiplier, 4)
        for q in weighted_scores
    }

    total_final_score = round(sum(final_scores.values()), 2)

    weighted_scores["Total_Weighted_Score"] = total_weighted_score
    final_scores["Total_Final_Rating_Score"] = total_final_score

    response_data = {
        "Kpi_Evaluation_Individual_Responses": serialized_data,
        "Kpi_Evaluation_Ratings": kpi_scores,
        "Kpi_Evaluation_Weighted_Scores": weighted_scores,
        "Kpi_Evaluation_Final_Scores": final_scores
    }

    return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET'])
def Get_Skill_Overall(request):
    if request.method == 'GET':
        period = request.query_params.get('Period')
        emp_no = request.query_params.get('Emp_No')
        if not period or not emp_no:
            return Response({'error': 'Emp_No and Period are required'}, status=400)
        evaluations = Skill_Evaluation.objects.filter(Period=period, Emp_No=emp_no)
        if not evaluations.exists():
            return Response({'error': 'Invalid Period or Emp_No or no data found'}, status=404)
        superior_data = {}
        business_data = {}
        hr_data = {}
        for evaluation in evaluations:
            serializer = SkillEvaluationSerializer(evaluation).data
            designation = evaluation.Evaluator_Designation.lower()
            if 'business head' in designation:
                business_data = serializer
            elif 'hr head' in designation:
                hr_data = serializer
            else:
                superior_data = serializer
        for data in [superior_data, business_data, hr_data]:
            if 'Sum' in data:
                data['Total'] = data.pop('Sum')
        fields_to_average = ['Understanding_Job_Description_Score','Experience_Score','Presence_Required_Skills_Score',
        'Work_Knowledge_Total','Problem_On_Site_Score','Timely_Sloving_Score','Problem_Solving_Score','Problem_Solving_Total',
        'Communication_Customers_Score','Heeding_to_peers_Score','Heeding_to_Subordinates','Expressing_Of_Ideas_Score',
        'Ideas_management_Score','Communication_Total','Lower_Budget_Score','Controls_Budeget_Score','Expense_Management_Total',
        'Accept_New_Peers_Score','Accept_New_Subordinates_Score','Accept_New_Methods_Score','Adapting_Change_Total','Saftey_Shoes_Score',
        'Saftey_gloves_Score','Saftey_Helmet_Score','Saftey_Clothing_Score','Saftey_Awarness_Score','Workspace_Score','Saftey_Total',
        'Assignments_Effectively_Score','Assignments_On_Time_Score','Challenging_Situations_Score','Coordinate_Effectively_Score',
        'Together_And_Inculate_Score','Accept_New_Innovations_Score','Leadership_qualities_Total','Effectiveness_In_Planning_Score',
        'Effectiveness_in_organizing_Score','Handling_Activities_Score','Eliminate_Unnecessary_Activities_Score','Planning_Organizing_Total',
        'getting_along_with_peers_Score','getting_along_with_subordinates_Score','getting_along_with_managers_business_head_Score',
        'getting_along_with_principals_Score','Respecting_Other_Employee_Score','Team_Along_Score','Teamwork_Score_Total','Selection_Of_Qualified_People_Score',
        'Providing_Constructive_Feedback_Score','unsatisfactory_performers_Score','Subordinates_Performance_Score','Trainings_To_Subordinates_Score','Resource_Management_Score_Total']
        averages = {}
        total_sum = 0
        total_count = 0
        for field in fields_to_average:
            scores = []
            for data in [superior_data, business_data, hr_data]:
                if data and field in data and data[field] not in [None, '']:
                    try:
                        scores.append(float(data[field]))
                    except ValueError:
                        pass
            if scores:
                avg = round(sum(scores) / len(scores), 2)
                averages[field] = avg
                total_sum += avg
                total_count += 1
            else:
                averages[field] = None
        sum_scores = []
        for data in [superior_data, business_data, hr_data]:
            if data and 'Total' in data and data['Total'] not in [None, '']:
                try:
                    sum_scores.append(float(data['Total']))
                except ValueError:
                    pass
        averages['Total'] = round(sum(sum_scores) / len(sum_scores), 2) if sum_scores else None
        averages['Overall_Average'] = round(total_sum, 2) if total_count else None
        response_data = {
            "Superior_Data": superior_data,
            "Business_Data": business_data,
            "Hr_Data": hr_data,
            "Averages": averages
        }
        return Response(response_data, status=200)


@api_view(['GET'])
def Get_Skill_Employee_Drop_Down(request):
    if request.method == 'GET':
        period = request.query_params.get('Period')
        emp_no = request.query_params.get('Emp_No')
        if not period or not emp_no:
            return Response({'error': 'Period and Emp_No are required'}, status=400)
        try:
            current_emp = office_details_emp.objects.get(Emp_No=emp_no)
        except office_details_emp.DoesNotExist:
            return Response({'error': 'Emp_No not found'}, status=404)
        manager_name = current_emp.Emp_Name
        reporting_emps = office_details_emp.objects.filter(Reporting_manager=manager_name)
        reporting_emp_nos = reporting_emps.values_list('Emp_No', flat=True)
        relevant_emp_nos = list(reporting_emp_nos) + [emp_no]
        employee_data = Skill_Evaluation.objects.filter(Period=period, Emp_No__in=relevant_emp_nos).values('Emp_Name', 'Emp_No')
        unique_employee_data = {
            emp['Emp_No']: {'Emp_Name': emp['Emp_Name'], 'Emp_No': emp['Emp_No']}
            for emp in employee_data
        }.values()
        return Response(list(unique_employee_data), status=200)
    return Response({'error': 'Invalid Request'}, status=400)

# @api_view(['GET'])
# def Get_Skill_Employee_Drop_Down(request):
#     if request.method == 'GET':
#         period = request.query_params.get('Period')
#         employee_data = Skill_Evaluation.objects.filter(Period=period).values('Emp_Name', 'Emp_No')
#         unique_employee_data = {emp['Emp_No']: {'Emp_Name': emp['Emp_Name'], 'Emp_No': emp['Emp_No']} for emp in employee_data}.values()
#         return Response(list(unique_employee_data), status=200)
#     else:
#         return Response({'error': 'Invalid Request'}, status=400)



def generate_temperary_period():
    current_date = datetime.now()
    year = current_date.year
    month = current_date.month
    if month >= 4:
        start_year = year
        end_year = year + 1
    else:
        start_year = year - 1
        end_year = year
    return f"{start_year}-{end_year}"

@api_view(['POST','GET'])
def Self_Assessment_View(request):
    if request.method == 'POST':
        emp_no = request.data.get('Emp_No')
        temp_period = generate_temperary_period()
        data = request.data.copy()
        data['Temperary_Period'] = temp_period
        if Self_Assessment.objects.filter(Emp_No=emp_no, Temperary_Period=temp_period).exists():
            return Response({"error": "Self assessment already created for this academic year."}, status=status.HTTP_400_BAD_REQUEST)
        serializer = SelfAssessmentViewSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        division = request.query_params.get('Division')


        if emp_no and division:
            self_assessment_records = Self_Assessment.objects.filter(Emp_No=emp_no, Division=division)
            serializer = SelfAssessmentViewSerializer(self_assessment_records, many=True)


            return Response(serializer.data)
       
        elif emp_no:
            self_assessment_records = Self_Assessment.objects.filter(Emp_No=emp_no)
            serializer = SelfAssessmentViewSerializer(self_assessment_records, many=True)
            return Response(serializer.data)
        elif division:
            self_assessment_records = Self_Assessment.objects.filter(Division=division)
            serializer = SelfAssessmentViewSerializer(self_assessment_records, many=True)
            return Response(serializer.data)
       
        else:
            self_assessment_records = Self_Assessment.objects.all()
            serializer = SelfAssessmentViewSerializer(self_assessment_records, many=True)
            return Response(serializer.data)

from django.db.models import Avg, Q
import math

def convert_to_float(value):
    try:
        return float(value) if value is not None else 0.0
    except (ValueError, TypeError):
        return 0.0

@api_view(['GET'])
def Combined_Assessment_Get(request):
    division = request.query_params.get('Division')
    login_emp_no = request.query_params.get('Login_Emp_No')
    emp_nos = request.query_params.get('Emp_No')
    period = request.query_params.get('Period')
    reporting_manager_name = request.query_params.get('Reporting_Manager_Emp_Name')
    if not period:
        return Response({"error": "Period is required"}, status=status.HTTP_400_BAD_REQUEST)
    login_designation = None
    login_emp_name = None
    select_emp_list = []
    if login_emp_no and login_emp_no.strip():
        try:
            login_emp = office_details_emp.objects.get(Emp_No=login_emp_no)
            login_designation = login_emp.Designation
            login_emp_name = login_emp.Emp_Name
            direct_reports = office_details_emp.objects.filter(Reporting_manager=login_emp_name).exclude(Employee_Status="In Active").exclude(Rolls="Consultant")
            select_emp_list = [{"Emp_No": emp.Emp_No, "Emp_Name": emp.Emp_Name} for emp in direct_reports]
        except office_details_emp.DoesNotExist:
            return Response({"error": "Logged-in employee not found"}, status=status.HTTP_400_BAD_REQUEST)
    if reporting_manager_name and reporting_manager_name.strip():
        manager_names = [name.strip() for name in reporting_manager_name.split(',') if name.strip()]
        try:
            managers = office_details_emp.objects.filter(
                Emp_Name__in=manager_names
            ).exclude(Employee_Status="In Active").exclude(Rolls="Consultant")
            q_objects = Q()
            for name in manager_names:
                q_objects |= Q(Reporting_manager=name)
            reporting_manager_emps = office_details_emp.objects.filter(
                q_objects
            ).exclude(Employee_Status="In Active").exclude(Rolls="Consultant")
            emp_no_list = [emp.Emp_No for emp in managers] + [emp.Emp_No for emp in reporting_manager_emps]
        except Exception as e:
            return Response({"error": f"Error fetching employees for reporting managers: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
    elif login_designation == "Business Head":
        if division and division.strip():
            try:
                employees = office_details_emp.objects.filter(Division=division).exclude(Employee_Status="In Active").exclude(Rolls="Consultant")
                emp_no_list = [emp.Emp_No for emp in employees]
            except Exception as e:
                return Response({"error": f"Error fetching employees for division: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({"error": "Division must be provided for Business Head"}, status=status.HTTP_400_BAD_REQUEST)
    else:
        if emp_nos and emp_nos.strip():
            emp_no_list = [no.strip() for no in emp_nos.split(',') if no.strip()]
        else:
            try:
                reporting_employees = office_details_emp.objects.filter(Reporting_manager=login_emp_name).exclude(Employee_Status="In Active").exclude(Rolls="Consultant")
                emp_no_list = [emp.Emp_No for emp in reporting_employees]
            except Exception as e:
                return Response({"error": f"Error fetching reporting employees: {str(e)}"}, status=status.HTTP_400_BAD_REQUEST)
    
    if not emp_no_list:
        return Response({"error": "No employees found to evaluate"}, status=status.HTTP_400_BAD_REQUEST)
    
    category_order = [
        {'type': 'Top Talent', 'performance': 'High Performance', 'potential': 'High Potential', 'category': 'Top Talent', 'color': '#10B981'},
        {'type': 'Rising Star', 'performance': 'Medium Performance', 'potential': 'High Potential', 'category': 'Rising Star', 'color': '#1E4E79'},
        {'type': 'Raw Talent', 'performance': 'Low Performance', 'potential': 'High Potential', 'category': 'Raw Talent', 'color': '#38BDF8'},
        {'type': 'Solid Performer', 'performance': 'High Performance', 'potential': 'Medium Potential', 'category': 'Solid Performer', 'color': '#14B8A6'},
        {'type': 'Core Player', 'performance': 'Medium Performance', 'potential': 'Medium Potential', 'category': 'Core Player', 'color': '#84CC16'},
        {'type': 'Experienced Contributor', 'performance': 'High Performance', 'potential': 'Low Potential', 'category': 'Experienced Contributor', 'color': '#94A3B8'},
        {'type': 'Steady Contributor', 'performance': 'Medium Performance', 'potential': 'Low Potential', 'category': 'Steady Contributor', 'color': '#A8A29E'},
        {'type': 'Underutilized Talent', 'performance': 'Low Performance', 'potential': 'Medium Potential', 'category': 'Underutilized Talent', 'color': '#F59E0B'},
        {'type': 'Underperformer', 'performance': 'Low Performance', 'potential': 'Low Potential', 'category': 'Underperformer', 'color': '#F43F5E'}
    ]
    
    result = {cat['category']: {
        'type': cat['type'],
        'performance': cat['performance'],
        'potential': cat['potential'],
        'category': cat['category'],
        'color': cat['color'],
        'employees': []
    } for cat in category_order}
    
    total_scores = []
    
    for emp_no in emp_no_list:
        try:
            emp_details = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = emp_details.Emp_Name
        except office_details_emp.DoesNotExist:
            continue
        
        fields_to_convert = [
            "Communication", "Team_player", "Frequently_late", "Frequently_absent",
            "Productivity_behavior_impact", "Well_disciplined", "Work_completed_on_time",
            "Missed_deadlines", "Biggest_achievements", "Biggest_challenges_faced",
            "Verbally_abusive_to_colleagues"
        ]
        
        peer_total_final_rating = None
        superior_total_final_rating = None
        Subordinate_total_final_rating = None
        Kpi_total_final_score = None
        skill_total_final_rating = None
        
        peer_data = Peer_Assessment.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status="Skipped")
        if peer_data.exists():
            peer_manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
            emp_statuses = peer_manager_records.values_list('Employee_Status', flat=True)
            peer_multiplier = 0.05 if "Active" in emp_statuses else 0.075
            peer_avg_scores = peer_data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            peer_avg_scores = {k: round(v, 2) if v is not None else None for k, v in peer_avg_scores.items()}
            peer_weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            peer_weighted_scores = {field: round(peer_avg_scores[field] * peer_weightage_map.get(field, 0), 2) for field in fields_to_convert}
            peer_total_final_rating = round(sum(peer_weighted_scores.values()) * peer_multiplier, 2)
        
        superior_data = Superior_Assessment.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status="Skipped")
        if superior_data.exists():
            multiplier = 0.1
            superior_avg_scores = superior_data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            superior_avg_scores = {k: round(v, 2) if v is not None else None for k, v in superior_avg_scores.items()}
            superior_weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            superior_weighted_scores = {field: round(superior_avg_scores[field] * superior_weightage_map.get(field, 0), 2) for field in fields_to_convert}
            superior_total_final_rating = round(sum(superior_weighted_scores.values()) * multiplier, 2)
        
        subordinate_data = Subordinate_Assessment.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status="Skipped")
        if subordinate_data.exists():
            subordinate_manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
            emp_statuses = subordinate_manager_records.values_list('Employee_Status', flat=True)
            subordinate_multiplier = 0.05 if "Active" in emp_statuses else 0.125
            avg_scores = subordinate_data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            avg_scores = {k: round(v, 2) if v is not None else None for k, v in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 2) for field in fields_to_convert}
            total_weighted_score = round(sum(weighted_scores.values()), 2)
            Subordinate_total_final_rating = round(total_weighted_score * subordinate_multiplier, 2)
        
        skill_data = Skill_Evaluation.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status="Skipped")
        if skill_data.exists():
            multiplier = 0.04
            skill_fields = [
                "Understanding_Job_Description_Score","Experience_Score","Presence_Required_Skills_Score",
                "Problem_On_Site_Score","Timely_Sloving_Score","Problem_Solving_Score",
                "Communication_Customers_Score","Heeding_to_peers_Score","Heeding_to_Subordinates",
                "Expressing_Of_Ideas_Score","Ideas_management_Score","Lower_Budget_Score",
                "Controls_Budeget_Score","Accept_New_Peers_Score","Accept_New_Subordinates_Score",
                "Accept_New_Methods_Score","Saftey_Shoes_Score","Saftey_gloves_Score",
                "Saftey_Helmet_Score","Saftey_Clothing_Score","Saftey_Awarness_Score",
                "Workspace_Score","Assignments_Effectively_Score","Assignments_On_Time_Score",
                "Challenging_Situations_Score","Coordinate_Effectively_Score",
                "Together_And_Inculate_Score","Accept_New_Innovations_Score",
                "Effectiveness_In_Planning_Score","Effectiveness_in_organizing_Score",
                "Handling_Activities_Score","Eliminate_Unnecessary_Activities_Score",
                "getting_along_with_peers_Score","getting_along_with_subordinates_Score",
                "getting_along_with_managers_business_head_Score","getting_along_with_principals_Score",
                "Respecting_Other_Employee_Score","Team_Along_Score","Selection_Of_Qualified_People_Score",
                "Providing_Constructive_Feedback_Score","unsatisfactory_performers_Score",
                "Subordinates_Performance_Score","Trainings_To_Subordinates_Score"
            ]
            avg_scores = skill_data.aggregate(**{field: Avg(field) for field in skill_fields})
            avg_scores = {k: round(v, 2) if v is not None else None for k, v in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in SkillAssessmentWeightage.objects.filter(Question__in=skill_fields)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 3) for field in skill_fields}
            skill_total_final_rating = round(sum(weighted_scores.values()) * multiplier, 2)
        
        kpi_data = Kpi_Assessment.objects.filter(Emp_No=emp_no, Period=period)
        if kpi_data.exists():
            multiplier = 0.4
            kpi_scores = {}
            weightage_map = {}
            for row in kpi_data:
                question = row.Kpi
                rating = convert_to_float(row.Kpi_Achievement_Rating)
                weightage = convert_to_float(row.Kpi_Weightage)
                kpi_scores[question] = rating
                weightage_map[question] = weightage
            weighted_scores = {q: round(kpi_scores[q] * weightage_map.get(q, 0), 3) for q in kpi_scores}
            Kpi_total_final_score = round(sum(weighted_scores.values()) * multiplier, 2)
        
        if superior_data.exists():
            Performance = (
                (peer_total_final_rating if peer_total_final_rating else 0) +
                (superior_total_final_rating if superior_total_final_rating else 0) +
                (Subordinate_total_final_rating if Subordinate_total_final_rating else 0) +
                (Kpi_total_final_score if Kpi_total_final_score else 0)
            )
        else:
            Performance = (
                (peer_total_final_rating if peer_total_final_rating else 0) +
                (Subordinate_total_final_rating if Subordinate_total_final_rating else 0) +
                (Kpi_total_final_score if Kpi_total_final_score else 0)
            )
        
        Potential = (skill_total_final_rating if skill_total_final_rating else 0)
        Total_Score = Performance + Potential
        total_scores.append(Total_Score)
        
        if Performance <= 1.0:
            performance_category = "Low Performance"
        elif 1.1 <= Performance <= 2.0:
            performance_category = "Medium Performance"
        else:
            performance_category = "High Performance"
        
        if Potential <= 1.0:
            potential_category = "Low Potential"
        elif 1.1 <= Potential <= 1.5:
            potential_category = "Medium Potential"
        else:
            potential_category = "High Potential"
        
        employee_data = {
            'name': emp_name,
            'performanceScore': round(Performance, 2),
            'potentialScore': round(Potential, 2),
            'empNo': emp_no
        }
        
        matching_category = None
        for cat in category_order:
            if (cat['performance'] == performance_category and cat['potential'] == potential_category):
                matching_category = cat['category']
                break
        
        if matching_category and matching_category in result:
            result[matching_category]['employees'].append(employee_data)
    
    final_result = [result[cat['category']] for cat in category_order]
    
    response_data = {
        "categories": final_result,
        "employee_hierarchy": {
            "direct_reports": select_emp_list,
        }
    }
    
    if (login_designation == "Business Head" and division and division.strip()) or (reporting_manager_name and reporting_manager_name.strip()):
        employees_list = [{"name": emp['name'], "emp_no": emp['empNo'], "performancescore": emp['performanceScore'],"potentialscore": emp['potentialScore'],"score":emp['performanceScore']+emp['potentialScore']} 
                         for cat in final_result for emp in cat['employees']]
        mean_total_score = round(sum(total_scores) / len(total_scores), 2) if total_scores else 0
        if len(total_scores) > 1:
            variance = sum((x - mean_total_score) ** 2 for x in total_scores) / len(total_scores)
            std_dev = round(math.sqrt(variance), 2)
        else:
            std_dev = 0
        response_data.update({
            "Employees": employees_list,
            "total_employees_evaluated": len(total_scores),
            "mean_total_score": mean_total_score,
            "standard_deviation": std_dev
        })
    
    return Response(response_data, status=status.HTTP_200_OK)


@api_view(["GET"])
def get_employee_performance(request):
    emp_no = request.query_params.get("Emp_No")
    period = request.query_params.get('Period')
    if not emp_no and not period:
        return Response({"error": "Emp_No and Period parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        employee = office_details_emp.objects.values("Emp_No", "Emp_Name", "Department","Designation").get(Emp_No=emp_no)
        emp_details = office_details_emp.objects.get(Emp_No=emp_no)
        emp_name = emp_details.Emp_Name
        employee_pic = User_Profile.objects.filter(Emp_No=emp_no).values('Profile_Pic').first()
        avatar_url = None
        if employee_pic and employee_pic["Profile_Pic"]:
            avatar_url = settings.MEDIA_URL + str(employee_pic["Profile_Pic"])
        fields_to_convert = [
            "Communication", "Team_player", "Frequently_late", "Frequently_absent",
            "Productivity_behavior_impact", "Well_disciplined", "Work_completed_on_time",
            "Missed_deadlines", "Biggest_achievements", "Biggest_challenges_faced",
            "Verbally_abusive_to_colleagues"
        ]
        peer_total_final_rating=None
        superior_total_final_rating=None
        Subordinate_total_final_rating=None
        Kpi_total_final_score=None
        skill_total_final_rating=None
        peer_data = Peer_Assessment.objects.filter(Emp_No=emp_no, Period=period)
        peer_assessment_details = []
        if peer_data.exists():
            peer_manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
            emp_statuses = peer_manager_records.values_list('Employee_Status', flat=True)
            peer_multiplier = 0.05 if "Active" in emp_statuses else 0.075
            peer_avg_scores = peer_data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            peer_avg_scores = {k: round(v, 2) if v is not None else None for k, v in peer_avg_scores.items()}
            peer_weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            peer_weighted_scores = {field: round(peer_avg_scores[field] * peer_weightage_map.get(field, 0), 2) for field in fields_to_convert}
            peer_total_final_rating = round(sum(peer_weighted_scores.values()) * peer_multiplier, 2)
            if emp_statuses in ["Active"]:
                Total_Ratings=0.25
            else:
                Total_Ratings=0.38
            for peer in peer_data:
                    peer_assessment_details.append({
                        "reviewer": getattr(peer, "Peer_No", None) if peer else None,
                        "date": getattr(peer, "Date", None)if peer else None,
                        "ratings": getattr(peer, "Sum", None)if peer else None
                    })
        superior_assessment_details = []
        superior_data = Superior_Assessment.objects.filter(Emp_No=emp_no, Period=period)
        if superior_data.exists():
            multiplier = 0.1
            superior_avg_scores = superior_data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            superior_avg_scores = {k: round(v, 2) if v is not None else None for k, v in superior_avg_scores.items()}
            superior_weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            superior_weighted_scores = {field: round(superior_avg_scores[field] * superior_weightage_map.get(field, 0), 2) for field in fields_to_convert}
            superior_total_final_rating = round(sum(superior_weighted_scores.values()) * multiplier, 2)
            for superior in superior_data:
                    superior_assessment_details.append({
                        "reviewer": getattr(superior, "Superior_No", None) if superior else None,
                        "date": getattr(superior, "Date", None)if superior else None,
                        "ratings": getattr(superior, "Sum", None)if superior else None
                    })
        subordinate_assessment_details = []
        subordinate_data = Subordinate_Assessment.objects.filter(Emp_No=emp_no, Period=period)
        if subordinate_data.exists():
            subordinate_manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
            emp_statusess = subordinate_manager_records.values_list('Employee_Status', flat=True)
            subordinate_multiplier = 0.05 if "Active" in emp_statusess else 0.125
            avg_scores = subordinate_data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            avg_scores = {k: round(v, 2) if v is not None else None for k, v in avg_scores.items()}
            weightage_map = {
                item.Question: item.Weightage
                for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)
            }
            weighted_scores = {
                field: round(avg_scores[field] * weightage_map.get(field, 0), 2)
                for field in fields_to_convert
            }
            total_weighted_score = round(sum(weighted_scores.values()), 2)
            Subordinate_total_final_rating = round(total_weighted_score * subordinate_multiplier, 2)
            if emp_statusess in ["Active"]:
                Sub_Total_Ratings=0.25
            else:
                Sub_Total_Ratings=0.62
            for subordinate in subordinate_data:
                    subordinate_assessment_details.append({
                        "reviewer": getattr(subordinate, "Subordinate_No", None) if subordinate else None,
                        "date": getattr(subordinate, "Date", None)if subordinate else None,
                        "ratings": getattr(subordinate, "Sum", None)if subordinate else None
                    })
        kpi_assessment_details = []
        kpi_data = Kpi_Assessment.objects.filter(Emp_No=emp_no, Period=period)
        if kpi_data.exists():
            multiplier = 0.4
            kpi_scores = {}
            weightage_map = {}
            for row in kpi_data:
                question = row.Kpi
                rating = convert_to_float(row.Kpi_Achievement_Rating)
                weightage = convert_to_float(row.Kpi_Weightage)
                kpi_scores[question] = rating
                weightage_map[question] = weightage
            weighted_scores = {
                q: round(kpi_scores[q] * weightage_map.get(q, 0), 3)
                for q in kpi_scores
            }
            Kpi_total_final_score = round(sum(weighted_scores.values()) * multiplier, 2)
            for index, kpi in enumerate(kpi_data, start=1):
                rating = convert_to_float(getattr(kpi, "Kpi_Achievement_Rating", 0))
                if rating >= 4.5:
                    status_rating = "Very Good"
                elif rating >= 3.5:
                    status_rating = "Good"
                elif rating >= 2.5:
                    status_rating = "Average"
                else:
                    status_rating = "Poor"
                kpi_assessment_details.append({
                    "id": f"Kpi-{index:03}",
                    "name": getattr(kpi, "Kpi", None),
                    "ratings": rating,
                    "Status": status_rating
                })
        skill_data = Skill_Evaluation.objects.filter(Emp_No=emp_no, Period=period)
        skillEvaluations = []
        if skill_data.exists():
            multiplier = 0.04
            skill_fields = [
                "Understanding_Job_Description_Score","Experience_Score","Presence_Required_Skills_Score",
                "Problem_On_Site_Score","Timely_Sloving_Score","Problem_Solving_Score",
                "Communication_Customers_Score","Heeding_to_peers_Score","Heeding_to_Subordinates",
                "Expressing_Of_Ideas_Score","Ideas_management_Score","Lower_Budget_Score",
                "Controls_Budeget_Score","Accept_New_Peers_Score","Accept_New_Subordinates_Score",
                "Accept_New_Methods_Score","Saftey_Shoes_Score","Saftey_gloves_Score",
                "Saftey_Helmet_Score","Saftey_Clothing_Score","Saftey_Awarness_Score",
                "Workspace_Score","Assignments_Effectively_Score","Assignments_On_Time_Score",
                "Challenging_Situations_Score","Coordinate_Effectively_Score",
                "Together_And_Inculate_Score","Accept_New_Innovations_Score",
                "Effectiveness_In_Planning_Score","Effectiveness_in_organizing_Score",
                "Handling_Activities_Score","Eliminate_Unnecessary_Activities_Score",
                "getting_along_with_peers_Score","getting_along_with_subordinates_Score",
                "getting_along_with_managers_business_head_Score","getting_along_with_principals_Score",
                "Respecting_Other_Employee_Score","Team_Along_Score","Selection_Of_Qualified_People_Score",
                "Providing_Constructive_Feedback_Score","unsatisfactory_performers_Score",
                "Subordinates_Performance_Score","Trainings_To_Subordinates_Score"
            ]
            avg_scores = skill_data.aggregate(**{field: Avg(field) for field in skill_fields})
            avg_scores = {k: round(v, 2) if v is not None else None for k, v in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in SkillAssessmentWeightage.objects.filter(Question__in=skill_fields)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 3) for field in skill_fields}
            skill_total_final_rating = round(sum(weighted_scores.values()) * multiplier, 2)
            field_to_category = {
                "Work_Knowledge_Total": "Work Knowledge",
                "Problem_Solving_Total": "Problem Solving",
                "Communication_Total": "Communication",
                "Expense_Management_Total": "Expenses Management",
                "Adapting_Change_Total": "Adapting change",
                "Saftey_Total": "Safety",
                "Leadership_qualities_Total": "Leadership qualities",
                "Planning_Organizing_Total": "Planning and organizing",
                "Teamwork_Score_Total": "Teamwork",
                "Resource_Management_Score_Total": "Resource Management",
            }
            category_max_values = {
                "Work_Knowledge_Total": 15,
                "Problem_Solving_Total": 15,
                "Communication_Total": 25,
                "Expense_Management_Total": 10,
                "Adapting_Change_Total": 15,
                "Saftey_Total": 30,
                "Leadership_qualities_Total": 30,
                "Planning_Organizing_Total": 20,
                "Teamwork_Score_Total": 30,
                "Resource_Management_Score_Total": 25,
            }
            category_fields = list(field_to_category.keys())
            category_avg_scores = skill_data.aggregate(
                **{field: Avg(field) for field in category_fields}
            )
            skillEvaluations = [
                {
                    "category": field_to_category[field],
                    "avg": round(category_avg_scores[field], 2) if category_avg_scores[field] is not None else 0,
                    "total_avg": category_max_values.get(field, 0)
                }
                for field in category_fields
            ]
        overall_assessment_details=[]
        overall_assessment_details.extend([
            {
                "peerRating": peer_total_final_rating,
                "totalPeerRating": Total_Ratings
            },
            {
                "superiorRating": superior_total_final_rating,
                "totalSuperiorRating": "{:.2f}".format(0.50)
            },
            {
                "subordinateRating": Subordinate_total_final_rating,
                "totalSubordinateRating": Sub_Total_Ratings
            },
            {
                "kpiRating":Kpi_total_final_score,
                "totalKpiRating": 2
            },
            {
                "skillRating":skill_total_final_rating,
                "totalSkillRating": 2
            }
        ])
        overall_rating = sum(rating for rating in [
            peer_total_final_rating,
            superior_total_final_rating,
            Subordinate_total_final_rating,
            Kpi_total_final_score,
            skill_total_final_rating
        ] if rating is not None)
        response_data = {
            "id": employee["Emp_No"],
            "name": employee["Emp_Name"],
            "department": employee["Department"],
            "position": employee["Designation"],
            "avatar": avatar_url,
            # "peerRating":peer_total_final_rating,
            # "totalPeerRating":Total_Ratings,
            # "superiorRating":superior_total_final_rating,
            # "totalSuperiorRating":"{:.2f}".format(0.50),
            # "subordinateRating":Subordinate_total_final_rating,
            # "totalSubordinateRating":Sub_Total_Ratings,
            # "kpiRating":Kpi_total_final_score,
            # "skillRating":skill_total_final_rating,
            "overallRating":overall_rating,
            "PeerAssessment": peer_assessment_details,
            "SuperiorAssessment": superior_assessment_details,
            "SubordinateAssessment": subordinate_assessment_details,
            "skillEvaluations": skillEvaluations,
            "Kpi":kpi_assessment_details,
            "Overall_Ratings":overall_assessment_details
        }
        return Response(response_data,status=status.HTTP_200_OK)
    except office_details_emp.DoesNotExist:
        return Response({"error": "Employee not found"}, status=status.HTTP_404_NOT_FOUND)



@api_view(['GET'])
def Peer_Status_Data(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if emp_no:
            ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).values('Division', 'Level').first()
            if ofc_details:
                div = ofc_details['Division']
                lev = ofc_details['Level']
                if lev == "Level10":
                    Emp_Details = office_details_emp.objects.filter( Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
                else:
                    Emp_Details = office_details_emp.objects.filter(Division=div, Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
                current_date = datetime.now()
                current_month = current_date.month
                current_year = current_date.year
                if current_month in [4, 5, 6]:
                    current_quarter = "Q1"
                elif current_month in [7, 8, 9]:
                    current_quarter = "Q2"
                elif current_month in [10, 11, 12]:
                    current_quarter = "Q3"
                else:
                    current_quarter = "Q4"
                if current_month >= 4:
                    financial_year_start = current_year
                    financial_year_end = current_year + 1
                else:
                    financial_year_start = current_year - 1
                    financial_year_end = current_year
                current_period = f"{financial_year_start}-{financial_year_end}"
                completed_assessments = Peer_Assessment.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status="Accept",Submit_Status="True").values('Emp_No', 'Sum','Skip_Status')
                assessment_status_dict = {}
                for assessment in completed_assessments:
                    emp = assessment['Emp_No']
                    skip = assessment.get('Skip_Status')
                    if skip == "Skipped":
                        assessment_status_dict[emp] = {"Status": "Skipped"}
                    else:
                        assessment_status_dict[emp] = {"Status": "Completed", "Sum": assessment.get('Sum')}
                # completed_with_sum = {a['Emp_No']: a['Sum'] for a in completed_assessments}
                filtered_emp_details = []
                for emp in Emp_Details:
                    emp_no_peer = emp['Emp_No']
                    emp_data = {"Emp_No": emp_no_peer, "Emp_Name": emp['Emp_Name']}
                    status_info = assessment_status_dict.get(emp_no_peer)
                    if status_info:
                        emp_data["Status"] = status_info["Status"]
                        if status_info["Status"] == "Completed":
                            emp_data["Total"] = status_info["Sum"]
                            peer_record = Peer_Assessment.objects.filter(Emp_No=emp_no_peer, Period=current_period, Created_Emp_No=emp_no, Status="Accept", Submit_Status=True).values().first()
                            if peer_record:
                                for key, value in peer_record.items():
                                    if key not in ['id', 'Emp_No', 'Created_Emp_No', 'Period', 'Status', 'Submit_Status']:
                                        emp_data[key] = value
                    else:
                        emp_data["Status"] = "Pending"
                    peer_record2 = Peer_Assessment.objects.filter(Emp_No=emp_no_peer,Created_Emp_No=emp_no,Period=current_period).values('Status').first()
                    emp_data["Status2"] = peer_record2['Status'] if peer_record2 else None
                # for emp in Emp_Details:
                #     emp_data = {"Emp_No": emp['Emp_No'], "Emp_Name": emp['Emp_Name'], "Status": "Completed" if emp['Emp_No'] in completed_with_sum else "Pending"}
                #     if emp['Emp_No'] in completed_with_sum:
                #         emp_data["Total"] = completed_with_sum[emp['Emp_No']]
                    filtered_emp_details.append(emp_data)
                return Response({"Employees": filtered_emp_details}, status=status.HTTP_200_OK)
            else:
                return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)

# @api_view(['GET'])
# def Superior_Status_Data(request):
#     if request.method == 'GET':
#         emp_no = request.query_params.get('Emp_No')
#         if not emp_no:
#             return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
#         ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Division', 'Reporting_manager','Level').first()
#         if not ofc_details:
#             return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
#         division = ofc_details['Division']
#         reporting_manager_name = ofc_details['Reporting_manager']
#         levels = ofc_details['Level']
#         emp_designation = ofc_details['Designation']
#         reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name').first()
#         business_heads_raw = []
#         if emp_designation != "Business Head":
#             business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name'))
#         # business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name'))
#         filtered_business_heads = []
#         for bh in business_heads_raw:
#             bh_reporting_manager_name = office_details_emp.objects.filter(Emp_No=bh['Emp_No']).values_list('Reporting_manager', flat=True).first()
#             bh_reporting_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_reporting_manager_name).values_list('Emp_No', flat=True).first()
#             if bh_reporting_manager_emp != emp_no:
#                 filtered_business_heads.append(bh)
#         hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name'))
#         def extract_level_number(level_str):
#             try:
#                 return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
#             except:
#                 return 0
#         if levels == "Level10":
#             Level1_row_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch",'Level')
#             Level1_row = [
#                 r for r in Level1_row_qs
#                 if 1 <= extract_level_number(r['Level']) <= 9
#             ]
#         combined_employees = []
#         if reporting_manager:
#             combined_employees.append(reporting_manager)
#         combined_employees.extend(filtered_business_heads)
#         combined_employees.extend(hr_heads)
#         combined_employees.extend(Level1_row)
#         seen_emp_nos = set()
#         unique_employees = []
#         for emp in combined_employees:
#             if emp['Emp_No'] not in seen_emp_nos:
#                 seen_emp_nos.add(emp['Emp_No'])
#                 unique_employees.append(emp)
#         now = datetime.now()
#         current_year = now.year
#         fy_start = current_year if now.month >= 4 else current_year - 1
#         fy_end = fy_start + 1
#         current_period = f"{fy_start}-{fy_end}"
#         assessments = Superior_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no, Submit_Status="True")
#         skipped_assessments = assessments.filter(Skip_Status="Skipped").values_list('Emp_No', flat=True)
#         completed_assessments = assessments.filter(Status="Accept", Skip_Status__isnull=True).values('Emp_No', 'Sum')
#         completed_with_sum = {a['Emp_No']: a['Sum'] for a in completed_assessments}
#         # assessments = Superior_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no,Submit_Status="True")
#         # completed_assessments = assessments.filter(Status="Accept").values('Emp_No', 'Sum')
#         # completed_with_sum = {a['Emp_No']: a['Sum'] for a in completed_assessments}
#         final_employees = []
#         for emp in unique_employees:
#             emp_no_inner = emp['Emp_No']
#             if emp_no_inner in skipped_assessments:
#                 emp['Status'] = "Skipped"
#             elif emp_no_inner in completed_with_sum:
#                 emp['Status'] = "Completed"
#                 emp['Total'] = completed_with_sum[emp_no_inner]
#                 superior_record = Superior_Assessment.objects.filter(Emp_No=emp_no_inner, Period=current_period, Created_Emp_No=emp_no, Status="Accept", Submit_Status="True").values().first()
#                 if superior_record:
#                     for key, value in superior_record.items():
#                         if key not in ['id', 'Emp_No', 'Created_Emp_No', 'Period', 'Status', 'Submit_Status']:
#                             emp[key] = value
#             else:
#                 emp['Status'] = "Pending"
#             record2 = Superior_Assessment.objects.filter(Emp_No=emp_no_inner,Created_Emp_No=emp_no,Period=current_period).values('Status').first()
#             emp['Status2'] = record2['Status'] if record2 else None
#         # for emp in unique_employees:
#         #     emp_no_inner = emp['Emp_No']
#         #     if emp_no_inner in completed_with_sum:
#         #         emp['Status'] = "Completed"
#         #         emp['Total'] = completed_with_sum[emp_no_inner]
#         #     else:
#         #         emp['Status'] = "Pending"
#             final_employees.append(emp)
#         return Response({"Employees": final_employees}, status=status.HTTP_200_OK)

@api_view(['GET'])
def Superior_Status_Data(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Division', 'Reporting_manager','Level','Designation').first()
        if not ofc_details:
            return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
        division = ofc_details['Division']
        reporting_manager_name = ofc_details['Reporting_manager']
        levels = ofc_details['Level']
        emp_designation = ofc_details['Designation']
        reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name').first()
        business_heads_raw = []
        if emp_designation != "Business Head":
            business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name'))
        filtered_business_heads = []
        for bh in business_heads_raw:
            bh_reporting_manager_name = office_details_emp.objects.filter(Emp_No=bh['Emp_No']).values_list('Reporting_manager', flat=True).first()
            bh_reporting_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_reporting_manager_name).values_list('Emp_No', flat=True).first()
            if bh_reporting_manager_emp != emp_no:
                filtered_business_heads.append(bh)
        hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name'))
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        combined_employees = []
        if reporting_manager:
            combined_employees.append(reporting_manager)
        combined_employees.extend(filtered_business_heads)
        combined_employees.extend(hr_heads)
        if levels == "Level10":
            Level1_row_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch",'Level')
            Level1_row = [
                r for r in Level1_row_qs
                if 1 <= extract_level_number(r['Level']) <= 9
            ]
            combined_employees.extend(Level1_row)
        seen_emp_nos = set()
        unique_employees = []
        for emp in combined_employees:
            if emp['Emp_No'] not in seen_emp_nos:
                seen_emp_nos.add(emp['Emp_No'])
                unique_employees.append(emp)
        now = datetime.now()
        current_year = now.year
        fy_start = current_year if now.month >= 4 else current_year - 1
        fy_end = fy_start + 1
        current_period = f"{fy_start}-{fy_end}"
        assessments = Superior_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no, Submit_Status="True")
        skipped_assessments = assessments.filter(Skip_Status="Skipped").values_list('Emp_No', flat=True)
        completed_assessments = assessments.filter(Status="Accept", Skip_Status__isnull=True).values('Emp_No', 'Sum')
        completed_with_sum = {a['Emp_No']: a['Sum'] for a in completed_assessments}
        # assessments = Superior_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no,Submit_Status="True")
        # completed_assessments = assessments.filter(Status="Accept").values('Emp_No', 'Sum')
        # completed_with_sum = {a['Emp_No']: a['Sum'] for a in completed_assessments}
        final_employees = []
        for emp in unique_employees:
            emp_no_inner = emp['Emp_No']
            if emp_no_inner in skipped_assessments:
                emp['Status'] = "Skipped"
            elif emp_no_inner in completed_with_sum:
                emp['Status'] = "Completed"
                emp['Total'] = completed_with_sum[emp_no_inner]
                superior_record = Superior_Assessment.objects.filter(Emp_No=emp_no_inner, Period=current_period, Created_Emp_No=emp_no, Status="Accept", Submit_Status="True").values().first()
                if superior_record:
                    for key, value in superior_record.items():
                        if key not in ['id', 'Emp_No', 'Created_Emp_No', 'Period', 'Status', 'Submit_Status']:
                            emp[key] = value
            else:
                emp['Status'] = "Pending"
            record2 = Superior_Assessment.objects.filter(Emp_No=emp_no_inner,Created_Emp_No=emp_no,Period=current_period).values('Status').first()
            emp['Status2'] = record2['Status'] if record2 else None
        # for emp in unique_employees:
        #     emp_no_inner = emp['Emp_No']
        #     if emp_no_inner in completed_with_sum:
        #         emp['Status'] = "Completed"
        #         emp['Total'] = completed_with_sum[emp_no_inner]
        #     else:
        #         emp['Status'] = "Pending"
            final_employees.append(emp)
        return Response({"Employees": final_employees}, status=status.HTTP_200_OK)
    
    
@api_view(['GET'])
def Subordinate_Status_Data(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            emp_obj = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = emp_obj.Emp_Name
            emp_level = emp_obj.Level
            def extract_level_number(level_str):
                try:
                    return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
                except:
                    return 0
            if emp_level == "Level1":
                reportees_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Level')
                reportees = [
                    r for r in reportees_qs
                    if 1 <= extract_level_number(r['Level']) <= 10
                ]
            else:
                reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
            # reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name')
            current_date = datetime.now()
            current_month = current_date.month
            current_year = current_date.year
            if current_month >= 4:
                financial_year_start = current_year
                financial_year_end = current_year + 1
            else:
                financial_year_start = current_year - 1
                financial_year_end = current_year
            current_period = f"{financial_year_start}-{financial_year_end}"
            subordinate_assessments = Subordinate_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no, Submit_Status="True")
            accepted_assessments = subordinate_assessments.filter(Status="Accept").values('Emp_No', 'Sum')
            accepted_with_sum = {a['Emp_No']: a['Sum'] for a in accepted_assessments}
            skipped_assessments = subordinate_assessments.filter(Skip_Status="Skipped").values_list('Emp_No', flat=True)
            # subordinate_assessments = Subordinate_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no,Submit_Status="True")
            # accepted_assessments = subordinate_assessments.filter(Status="Accept").values('Emp_No', 'Sum')
            # accepted_with_sum = {a['Emp_No']: a['Sum'] for a in accepted_assessments}
            final_reportees = []
            for emp in reportees:
                emp_id = emp['Emp_No']
                emp_name = emp['Emp_Name']
                record2 = Subordinate_Assessment.objects.filter(Emp_No=emp_id,Created_Emp_No=emp_no,Period=current_period).values('Status').first()
                status2 = record2['Status'] if record2 else None
                if emp_id in skipped_assessments:
                    final_reportees.append({"Emp_No": emp_id, "Emp_Name": emp_name, "Status": "Skipped","Status2": status2})
                elif emp_id in accepted_with_sum:
                    data = {"Emp_No": emp_id, "Emp_Name": emp_name, "Status": "Completed", "Total": accepted_with_sum[emp_id],"Status2": status2}
                    subordinate_record = Subordinate_Assessment.objects.filter(Emp_No=emp_id, Period=current_period, Created_Emp_No=emp_no, Status="Accept", Submit_Status="True").values().first()
                    if subordinate_record:
                        for key, value in subordinate_record.items():
                            if key not in ['id', 'Emp_No', 'Created_Emp_No', 'Period', 'Status', 'Submit_Status']:
                                data[key] = value
                    final_reportees.append(data)
                else:
                    final_reportees.append({"Emp_No": emp_id, "Emp_Name": emp_name, "Status": "Pending","Status2": status2})
            # for emp in reportees:
            #     emp_id = emp['Emp_No']
            #     emp_name = emp['Emp_Name']
            #     if emp_id in accepted_with_sum:
            #         final_reportees.append({"Emp_No": emp_id, "Emp_Name": emp_name, "Status": "Completed", "Total": accepted_with_sum[emp_id]})
            #     else:
            #         final_reportees.append({"Emp_No": emp_id, "Emp_Name": emp_name, "Status": "Pending"})
            return Response({"Employees": final_reportees}, status=status.HTTP_200_OK)
        except office_details_emp.DoesNotExist:
            return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)




@api_view(['GET'])
def Get_Draft_Peer_Data(request):
    period = request.query_params.get('Period')
    created_emp_no = request.query_params.get('Created_Emp_No')
    if not period or not created_emp_no:
        return Response({"error": "Period and Created Employee Number are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        peer_data = Peer_Assessment.objects.filter(Period=period, Created_Emp_No=created_emp_no, Submit_Status=False)
        serializer = PeerAssessmentViewSerializer(peer_data, many=True)
        data = serializer.data
        reverse_map1 = {v: k for k, v in Peer_Assessment.ASSESSMENT_MAPPING1.items()}
        reverse_map2 = {v: k for k, v in Peer_Assessment.ASSESSMENT_MAPPING2.items()}
        map1_fields = ['Team_player', 'Well_disciplined', 'Work_completed_on_time']
        map2_fields = ['Frequently_late', 'Frequently_absent', 'Productivity_behavior_impact', 'Missed_deadlines', 'Verbally_abusive_to_colleagues']
        for item in data:
            for field in map1_fields:
                try:
                    value = float(item.get(field))
                    item[field] = reverse_map1.get(value, item.get(field))
                except (TypeError, ValueError):
                    pass
            for field in map2_fields:
                try:
                    value = float(item.get(field))
                    item[field] = reverse_map2.get(value, item.get(field))
                except (TypeError, ValueError):
                    pass
        return Response(data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def Get_Draft_Superior_Data(request):
    period=request.query_params.get('Period')
    created_emp_no=request.query_params.get('Created_Emp_No')
    if not period or not created_emp_no:
        return Response({"error": "Period and Created Employee Number are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        superior_data=Superior_Assessment.objects.filter(Period=period,Created_Emp_No=created_emp_no, Submit_Status=False)
        serializer=SuperiorAssessmentViewSerializer(superior_data,many=True)
        data=serializer.data
        reverse_map1 = {v: k for k, v in Superior_Assessment.ASSESSMENT_MAPPING1.items()}
        reverse_map2 = {v: k for k, v in Superior_Assessment.ASSESSMENT_MAPPING2.items()}
        map1_fields = ['Team_player', 'Well_disciplined', 'Work_completed_on_time']
        map2_fields = ['Frequently_late', 'Frequently_absent', 'Productivity_behavior_impact', 'Missed_deadlines', 'Verbally_abusive_to_colleagues']
        for item in data:
            for field in map1_fields:
                try:
                    value = float(item.get(field))
                    item[field] = reverse_map1.get(value, item.get(field))
                except (TypeError, ValueError):
                    pass
            for field in map2_fields:
                try:
                    value = float(item.get(field))
                    item[field] = reverse_map2.get(value, item.get(field))
                except (TypeError, ValueError):
                    pass
        return Response(data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def Get_Draft_Subordinate_Data(request):
    period = request.query_params.get('Period')
    created_emp_no = request.query_params.get('Created_Emp_No')
    if not period or not created_emp_no:
        return Response({"error": "Period and Created Employee Number are required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        subordinate_data = Subordinate_Assessment.objects.filter(Period=period, Created_Emp_No=created_emp_no, Submit_Status=False)
        serializer = SubordinateAssessmentViewSerializer(subordinate_data, many=True)
        data = serializer.data
        reverse_map1 = {v: k for k, v in Subordinate_Assessment.ASSESSMENT_MAPPING1.items()}
        reverse_map2 = {v: k for k, v in Subordinate_Assessment.ASSESSMENT_MAPPING2.items()}
        map1_fields = ['Team_player', 'Well_disciplined', 'Work_completed_on_time']
        map2_fields = ['Frequently_late', 'Frequently_absent', 'Productivity_behavior_impact', 'Missed_deadlines', 'Verbally_abusive_to_colleagues']
        for item in data:
            for field in map1_fields:
                try:
                    value = float(item.get(field))
                    item[field] = reverse_map1.get(value, item.get(field))
                except (TypeError, ValueError):
                    pass
            for field in map2_fields:
                try:
                    value = float(item.get(field))
                    item[field] = reverse_map2.get(value, item.get(field))
                except (TypeError, ValueError):
                    pass
        return Response(data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# @api_view(['GET'])
# def appraisal_report_get(request):
#     period = request.query_params.get('Period')
#     division = request.query_params.get('Division')
#     if not period or not division:
#         return Response({"error": "Period and Division parameters are required"}, status=status.HTTP_400_BAD_REQUEST)
#     ofc_details = office_details_emp.objects.filter(Division=division).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name", "Department", "Designation", "Division", "Level", "Reporting_manager")
#     emp_nos = [item["Emp_No"] for item in ofc_details]
#     peer_assessed_emp_nos = set(Peer_Assessment.objects.filter(Emp_No__in=emp_nos, Period=period, Submit_Status=True, Status="Accept").values_list('Emp_No', flat=True))
#     subordinate_assessed_emp_nos = set(Subordinate_Assessment.objects.filter(Emp_No__in=emp_nos, Period=period, Submit_Status=True, Status="Accept").values_list('Emp_No', flat=True))
#     self_assessd_emp_nos = set(Self_Assessment.objects.filter(Emp_No__in=emp_nos, Period=period).values_list('Emp_No', flat=True))
#     skill_assessd_emp_nos = set(Skill_Evaluation.objects.filter(Emp_No__in=emp_nos, Period=period).values_list('Emp_No', flat=True))
#     kpi_assessed_emp_nos = set(Kpi_Assessment.objects.filter(Emp_No__in=emp_nos, Period=period).values_list('Emp_No', flat=True))
#     superior_assess_emp_nos = set(Superior_Assessment.objects.filter(Emp_No__in=emp_nos, Period=period).values_list('Emp_No', flat=True))
#     formatted_data = []
#     for item in ofc_details:
#         emp_no = item["Emp_No"]
#         emp_name = item["Emp_Name"]
#         division = item["Division"]
#         level = item["Level"]
#         designation = item["Designation"]
#         reporting_manager_name = item.get("Reporting_manager")
#         ofc_details2 = office_details_emp.objects.filter(Division=division, Level=level).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         peer_details = []
#         for peer in ofc_details2:
#             peer_emp_no = peer["Emp_No"]
#             peer_name = peer["Emp_Name"]
#             exists = Peer_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=peer_emp_no, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
#             peer_details.append({"name": peer_name, "status": "completed" if exists else "pending"})
#         subordinate_details = []
#         if reporting_manager_name:
#             manager_info = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name").first()
#             if manager_info:
#                 manager_emp_no = manager_info["Emp_No"]
#                 manager_emp_name = manager_info["Emp_Name"]
#                 exists = Subordinate_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=manager_emp_no, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
#                 subordinate_details.append({"name": manager_emp_name, "status": "completed" if exists else "pending"})
#         sup_reviewers = []
#         if designation == "Business Head":
#             sup_reviewers = office_details_emp.objects.filter(Division=division).exclude(Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         elif designation == "HR Head":
#             sup_reviewers = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         else:
#             sup_reviewers = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         sup_details = []
#         for reviewer in sup_reviewers:
#             sup_emp_no = reviewer["Emp_No"]
#             sup_name = reviewer["Emp_Name"]
#             exists = Superior_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=sup_emp_no, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
#             sup_details.append({"name": sup_name, "status": "completed" if exists else "pending"})
#         is_sup_assessment_applicable = (
#             office_details_emp.objects.filter(Reporting_manager=emp_name, Employee_Status="Active").exists()
#             or office_details_emp.objects.filter(Emp_No=emp_no, Designation__in=["HR Head", "Business Head"]).exists()
#         )
#         sup_status = "completed" if all(s["status"] == "completed" for s in sup_details) and sup_details else "pending"
#         skill_details = []
#         second_list = office_details_emp.objects.filter(Designation="HR Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         third_list = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         if designation != "Business Head":
#             first_list = office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
#         else:
#             first_list = []
#         combined_list = list(first_list) + list(second_list) + list(third_list)
#         for skil in combined_list:
#             skil_emp_no = skil["Emp_No"]
#             skil_emp_name = skil["Emp_Name"]
#             exists = Skill_Evaluation.objects.filter(Emp_No=emp_no, Created_Emp_No=skil_emp_no, Period=period).exists()
#             skill_details.append({"name": skil_emp_name, "status": "completed" if exists else "pending"})
#         kpi_details = []
#         if reporting_manager_name:
#             kpi_reviewers = office_details_emp.objects.filter(Emp_Name=reporting_manager_name,Division=division).values("Emp_No", "Emp_Name")
#             for reviewer in kpi_reviewers:
#                 kpi_emp_no = reviewer["Emp_No"]
#                 kpi_emp_name = reviewer["Emp_Name"]
#                 exists = Kpi_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=kpi_emp_no, Period=period).exists()
#                 kpi_details.append({"name": kpi_emp_name, "status": "completed" if exists else "pending"})
#         formatted_data.append({
#             "emp_no": emp_no,
#             "name": emp_name,
#             "department": item["Department"],
#             "position": item["Designation"],
#             "peerAssessment":"completed" if all(p["status"] == "completed" for p in peer_details) and peer_details else "pending",
#             "subordinateAssessment": "completed" if all(sb["status"] == "completed" for sb in subordinate_details) and subordinate_details else "pending",
#             "selfAssessment": "completed" if emp_no in self_assessd_emp_nos else "pending",
#             "skillEvaluation": "completed" if all(sk["status"] == "completed" for sk in skill_details) and skill_details else "pending",
#             "kpiEvaluation": "completed" if all(kp["status"] == "completed" for kp in kpi_details) and kpi_details else "pending",
#             "superiorAssessment": sup_status if is_sup_assessment_applicable else "not applicable",
#             "peerDetails": peer_details,
#             "subordinateDetails": subordinate_details,
#             "superiorDetails": sup_details,
#             "skillDetails": skill_details,
#             "kpiDetails":kpi_details
#         })
#     return Response(formatted_data, status=status.HTTP_200_OK)


@api_view(['GET'])
def appraisal_report_get(request):
    period = request.query_params.get('Period')
    division = request.query_params.get('Division')
    emp_no = request.query_params.get('Emp_No')
    if not period:
        return Response({"error": "Period parameters are required"}, status=status.HTTP_400_BAD_REQUEST)
    division_list = [d.strip() for d in division.split(',')] if division else []
    All_Permit_data = permissions_on_the_methods.objects.filter(Emp_No=emp_no,Screen_Name="Appraissal Report",All_View=1).exists()
    if All_Permit_data:
        ofc_details = office_details_emp.objects.filter(Division__in=division_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name", "Department", "Designation", "Division", "Level", "Reporting_manager")
        ofc_details_division = office_details_emp.objects.all().values_list('Division',flat=True).distinct()
    else:
        ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name", "Department", "Designation", "Division", "Level", "Reporting_manager")
        ofc_details_division = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Division',flat=True)
    # if not period or not division:
    #     return Response({"error": "Period and Division parameters are required"}, status=status.HTTP_400_BAD_REQUEST)
    # ofc_details = office_details_emp.objects.filter(Division=division).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name", "Department", "Designation", "Division", "Level", "Reporting_manager")
    formatted_data = []
    for item in ofc_details:
        emp_no = item["Emp_No"]
        emp_name = item["Emp_Name"]
        division = item["Division"]
        level = item["Level"]
        designation = item["Designation"]
        reporting_manager_name = item.get("Reporting_manager")
        self_assessd_emp_nos = set(Self_Assessment.objects.filter(Emp_No=emp_no, Period=period).values_list('Emp_No', flat=True))
        if level == "Level10":
            ofc_details2 = office_details_emp.objects.filter(Level=level).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
        else:
            ofc_details2 = office_details_emp.objects.filter(Division=division, Level=level).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
        peer_details = []
        for peer in ofc_details2:
            peer_emp_no = peer["Emp_No"]
            peer_name = peer["Emp_Name"]
            exists = Peer_Assessment.objects.filter(Emp_No=peer_emp_no, Created_Emp_No=emp_no, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
            peer_details.append({"name": peer_name, "status": "completed" if exists else "pending"})
        subordinate_details = []
        if emp_name:
            emp_info = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
            for subordinate in emp_info:
                emp_info_emp_no = subordinate["Emp_No"]
                emp_info_emp_name = subordinate["Emp_Name"]
                exists = Subordinate_Assessment.objects.filter(Emp_No=emp_info_emp_no,Created_Emp_No=emp_no,Period=period,Status="Accept").exclude(Submit_Status=False).exists()
                subordinate_details.append({"name": emp_info_emp_name,"status": "completed" if exists else "pending"})
        skill_details = []
        current_period = period
        designation = item["Designation"]
        e_name = emp_name
        emp_auth = item
        if designation in ["Hr Head", "HR Head"]:
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period, Status__in=["Accept", "Reject"], Evaluator_Designation__in=["Hr Head", "HR Head"]).values_list('Emp_No', flat=True)
            emp_details = office_details_emp.objects.exclude(Designation__in=["Director"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name')
        elif designation == "Business Head":
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period, Status__in=["Accept", "Reject"], Evaluator_Designation="Business Head").values_list('Emp_No', flat=True)
            emp_details = office_details_emp.objects.filter(Division=emp_auth["Division"]).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name')
        else:
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period, Created_Emp_No=emp_no, Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
            emp_details = office_details_emp.objects.filter(Reporting_manager=e_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name')
        for emp in emp_details:
            Status = "completed" if emp["Emp_No"] in exclude_details else "pending"
            skill_details.append({"name": emp["Emp_Name"], "status": Status})
        sup_reviewers = []
        if designation == "Business Head":
            sup_reviewers = office_details_emp.objects.filter(Division=division).exclude(Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
        elif designation == "HR Head":
            sup_reviewers = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
        else:
            sup_reviewers = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
        sup_details = []
        ofc_details_current = office_details_emp.objects.filter(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Division', 'Reporting_manager', 'Designation').first()
        if ofc_details_current:
            division = ofc_details_current['Division']
            emp_designation = ofc_details_current['Designation']
            reporting_manager_name = ofc_details_current['Reporting_manager']
            reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name', "Branch").first()
            business_heads_raw = []
            if emp_designation != "Business Head":
                business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name', "Branch"))
            filtered_business_heads = []
            for bh in business_heads_raw:
                bh_reporting_manager_name = office_details_emp.objects.filter(Emp_No=bh['Emp_No']).values_list('Reporting_manager', flat=True).first()
                bh_reporting_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_reporting_manager_name).values_list('Emp_No', flat=True).first()
                if bh_reporting_manager_emp != emp_no:
                    filtered_business_heads.append(bh)
            hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name', "Branch"))
            combined_employees = []
            if reporting_manager:
                combined_employees.append(reporting_manager)
            combined_employees.extend(filtered_business_heads)
            combined_employees.extend(hr_heads)
            seen_emp_nos = set()
            unique_employees = []
            for emp in combined_employees:
                if emp['Emp_No'] not in seen_emp_nos:
                    seen_emp_nos.add(emp['Emp_No'])
                    unique_employees.append(emp)
            assessments = Superior_Assessment.objects.filter(Period=period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
            completed_emp_nos = set(assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True))
            for emp in unique_employees:
                sup_status_val = "completed" if emp["Emp_No"] in completed_emp_nos else "pending"
                sup_details.append({"name": emp["Emp_Name"], "status": sup_status_val})
        is_sup_assessment_applicable = (
            office_details_emp.objects.filter(Reporting_manager=emp_name, Employee_Status="Active").exists()
            or office_details_emp.objects.filter(Emp_No=emp_no, Designation__in=["HR Head", "Business Head"]).exists()
        )
        sup_status = "completed" if all(s["status"] == "completed" for s in sup_details) and sup_details else "pending"
        kpi_details = []
        if emp_name:
            kpi_reviewers = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values("Emp_No", "Emp_Name")
            for reviewer in kpi_reviewers:
                kpi_emp_no = reviewer["Emp_No"]
                kpi_emp_name = reviewer["Emp_Name"]
                exists = Kpi_Assessment.objects.filter(Emp_No=kpi_emp_no, Created_Emp_No=emp_no, Period=period).exists()
                kpi_details.append({"name": kpi_emp_name, "status": "completed" if exists else "pending"})
        formatted_data.append({
            "emp_no": emp_no,
            "name": emp_name,
            "department": item["Department"],
            "position": item["Designation"],
            "peerAssessment":"completed" if all(p["status"] == "completed" for p in peer_details) and peer_details else "pending",
            # "subordinateAssessment": "completed" if all(sb["status"] == "completed" for sb in subordinate_details) and subordinate_details else "pending",
            # "skillEvaluation": "completed" if all(sk["status"] == "completed" for sk in skill_details) and skill_details else "pending",
            "subordinateAssessment":"not applicable"if not subordinate_details else("completed" if all(sb["status"] == "completed" for sb in subordinate_details) and subordinate_details else "pending"),
            "skillEvaluation": "not applicable"if not skill_details else ("completed" if all(sk["status"] == "completed" for sk in skill_details) and skill_details else "pending"),
            "selfAssessment": "completed" if emp_no in self_assessd_emp_nos else "pending",
            "peerDetails": peer_details,
            "subordinateDetails": subordinate_details,
            "skillDetails":skill_details,
            "superiorAssessment": sup_status,
            "superiorDetails": sup_details,
            # "kpiEvaluation": "completed" if all(kp["status"] == "completed" for kp in kpi_details) and kpi_details else "pending",
            "kpiEvaluation": "not applicable"if not kpi_details else ("completed" if all(kp["status"] == "completed" for kp in kpi_details) and kpi_details else "pending"),
            "kpiDetails":kpi_details,
        })
    return Response({"data": formatted_data,"Divisions": list(ofc_details_division)}, status=status.HTTP_200_OK)

# @api_view(['GET'])
# def Peer_Emp_Branches(request):
#     if request.method == 'GET':
#         emp_no = request.query_params.get('Emp_No')
#         if emp_no:
#             ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).values('Division', 'Level').first()
#             if ofc_details:
#                 div = ofc_details['Division']
#                 lev = ofc_details['Level']
#                 Emp_Details = office_details_emp.objects.filter(Division=div, Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
#                 current_date = datetime.now()
#                 current_month = current_date.month
#                 current_year = current_date.year
#                 if current_month in [4, 5, 6]:
#                     current_quarter = "Q1"
#                 elif current_month in [7, 8, 9]:
#                     current_quarter = "Q2"
#                 elif current_month in [10, 11, 12]:
#                     current_quarter = "Q3"
#                 else:
#                     current_quarter = "Q4"
#                 if current_month >= 4:
#                     financial_year_start = current_year
#                     financial_year_end = current_year + 1
#                 else:
#                     financial_year_start = current_year - 1
#                     financial_year_end = current_year
#                 current_period = f"{financial_year_start}-{financial_year_end}"
#                 peer_assessments = Peer_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
#                 exclude_emp_nos = peer_assessments.filter(Status__in=["Accept","Reject"]).values_list('Emp_No', flat=True)
#                 exclude_names = peer_assessments.filter(Status__in=["Accept","Reject"]).values_list('Emp_Name', flat=True)
#                 filtered_emp_details = [
#                     {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
#                     for emp in Emp_Details if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_names
#                 ]
#                 branches = list(set(emp["Branch"] for emp in filtered_emp_details))
#                 return Response({"Employees": filtered_emp_details,"Branches":branches}, status=status.HTTP_200_OK)
#             else:
#                 return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def Peer_Emp_Branches(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if emp_no:
            ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).values('Division', 'Level').first()
            if ofc_details:
                div = ofc_details['Division']
                lev = ofc_details['Level']
                if lev == "Level10":
                    Emp_Details = office_details_emp.objects.filter(Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                else:
                    Emp_Details = office_details_emp.objects.filter(Division=div, Level=lev).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch")
                current_date = datetime.now()
                current_month = current_date.month
                current_year = current_date.year
                if current_month in [4, 5, 6]:
                    current_quarter = "Q1"
                elif current_month in [7, 8, 9]:
                    current_quarter = "Q2"
                elif current_month in [10, 11, 12]:
                    current_quarter = "Q3"
                else:
                    current_quarter = "Q4"
                if current_month >= 4:
                    financial_year_start = current_year
                    financial_year_end = current_year + 1
                else:
                    financial_year_start = current_year - 1
                    financial_year_end = current_year
                current_period = f"{financial_year_start}-{financial_year_end}"
                peer_assessments = Peer_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
                exclude_emp_nos = peer_assessments.filter(Status__in=["Accept","Reject"]).values_list('Emp_No', flat=True)
                exclude_names = peer_assessments.filter(Status__in=["Accept","Reject"]).values_list('Emp_Name', flat=True)
                filtered_emp_details = [
                    {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
                    for emp in Emp_Details if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_names
                ]
                branches = list(set(emp["Branch"] for emp in filtered_emp_details))
                return Response({"Employees": filtered_emp_details,"Branches":branches}, status=status.HTTP_200_OK)
            else:
                return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)            


@api_view(['GET'])
def appraisal_Increment(request):
    period = request.query_params.get('Period')
    division = request.query_params.get('Division')
    percentage = request.query_params.get('Percentage')
    increment = request.query_params.get('Increment')
    emp_no_filter = request.query_params.get('Emp_No')
    if not period or not division:
        return Response({"error": "Period and Division parameters are required"}, status=status.HTTP_400_BAD_REQUEST)
    percentage = None if percentage in (None, '', 'null') else percentage
    increment = None if increment in (None, '', 'null') else increment
    office_query = office_details_emp.objects.filter(Division=division).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
    if emp_no_filter:
        office_query = office_query.filter(Emp_No=emp_no_filter)
    office_details = office_query.values("Emp_No", "Emp_Name", "Designation", "Department","Division")
    formatted_data = []
    for employee in office_details:
        emp_no = employee["Emp_No"]
        try:
            emp_details = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = emp_details.Emp_Name
        except office_details_emp.DoesNotExist:
            continue
        manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
        if manager_records.exists():
            emp_statuses = manager_records.values_list('Employee_Status', flat=True)
            if "Active" in emp_statuses:
                multiplier_peer = 0.05
            else:
                multiplier_peer = 0.075
        else:
            multiplier_peer = 0.075
        data = Peer_Assessment.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status='Skipped')
        if not data.exists():
            peer_score = 0
        else:
            serializer = PeerAssessmentViewSerializer(data, many=True)
            serialized_data = serializer.data
            fields_to_convert = ["Communication", "Team_player", "Frequently_late", "Frequently_absent", "Productivity_behavior_impact", "Well_disciplined", "Work_completed_on_time", "Missed_deadlines", "Biggest_achievements", "Biggest_challenges_faced", "Verbally_abusive_to_colleagues"]
            for entry in serialized_data:
                for field in fields_to_convert:
                    entry[field] = convert_to_float(entry.get(field))
            avg_scores = data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 2) for field in fields_to_convert}
            total_weighted_score = round(sum(weighted_scores.values()), 2)
            final_ratings = {field: round(weighted_scores[field] * multiplier_peer, 4) for field in weighted_scores}
            total_final_rating = round(sum(final_ratings.values()), 2)
            peer_score = total_final_rating
        try:
            emp_details = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = emp_details.Emp_Name
        except office_details_emp.DoesNotExist:
            continue
        
        manager_records = office_details_emp.objects.filter(Reporting_manager=emp_name)
        if manager_records.exists():
            emp_statuses = manager_records.values_list('Employee_Status', flat=True)
            if "Active" in emp_statuses:
                multiplier_sub = 0.05
            else:
                multiplier_sub = 0.125
        else:
            multiplier_sub = 0.125
        data = Subordinate_Assessment.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status='Skipped')
        if not data.exists():
            subordinate_score = 0
        else:
            serializer = SubordinateAssessmentViewSerializer(data, many=True)
            serialized_data = serializer.data
            for entry in serialized_data:
                for field in fields_to_convert:
                    entry[field] = convert_to_float(entry.get(field))
            avg_scores = data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 2) for field in fields_to_convert}
            total_weighted_score = round(sum(weighted_scores.values()), 2)
            final_ratings = {field: round(weighted_scores[field] * multiplier_sub, 3) for field in weighted_scores}
            total_final_rating = round(sum(final_ratings.values()), 2)
            subordinate_score = total_final_rating
        multiplier_sup = 0.1
        data = Superior_Assessment.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status='Skipped')
        if not data.exists():
            superior_score = 0
        else:
            serializer = SuperiorAssessmentViewSerializer(data, many=True)
            serialized_data = serializer.data
            for entry in serialized_data:
                for field in fields_to_convert:
                    entry[field] = convert_to_float(entry.get(field))
            avg_scores = data.aggregate(**{field: Avg(field) for field in fields_to_convert})
            avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in AssessmentWeightage.objects.filter(Question__in=fields_to_convert)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 2) for field in fields_to_convert}
            total_weighted_score = round(sum(weighted_scores.values()), 2)
            final_ratings = {field: round(weighted_scores[field] * multiplier_sup, 4) for field in weighted_scores}
            total_final_rating = round(sum(final_ratings.values()), 2)
            superior_score = total_final_rating
        skill_score = 0
        skill_fields = ["Understanding_Job_Description_Score", "Experience_Score", "Presence_Required_Skills_Score", "Problem_On_Site_Score", "Timely_Sloving_Score", "Problem_Solving_Score", "Communication_Customers_Score", "Heeding_to_peers_Score", "Heeding_to_Subordinates", "Expressing_Of_Ideas_Score", "Ideas_management_Score", "Lower_Budget_Score", "Controls_Budeget_Score", "Accept_New_Peers_Score", "Accept_New_Subordinates_Score", "Accept_New_Methods_Score", "Saftey_Shoes_Score", "Saftey_gloves_Score", "Saftey_Helmet_Score", "Saftey_Clothing_Score", "Saftey_Awarness_Score", "Workspace_Score", "Assignments_Effectively_Score", "Assignments_On_Time_Score", "Challenging_Situations_Score", "Coordinate_Effectively_Score", "Together_And_Inculate_Score", "Accept_New_Innovations_Score", "Effectiveness_In_Planning_Score", "Effectiveness_in_organizing_Score", "Handling_Activities_Score", "Eliminate_Unnecessary_Activities_Score", "getting_along_with_peers_Score", "getting_along_with_subordinates_Score", "getting_along_with_managers_business_head_Score", "getting_along_with_principals_Score", "Respecting_Other_Employee_Score", "Team_Along_Score", "Selection_Of_Qualified_People_Score", "Providing_Constructive_Feedback_Score", "unsatisfactory_performers_Score", "Subordinates_Performance_Score", "Trainings_To_Subordinates_Score"]
        multiplier_skill = 0.04
        skill_data = Skill_Evaluation.objects.filter(Emp_No=emp_no, Period=period).exclude(Skip_Status='Skipped')
        if skill_data.exists():
            serializer = SkillEvaluationSerializer(skill_data, many=True)
            serialized_data = serializer.data
            for entry in serialized_data:
                for field in skill_fields:
                    entry[field] = convert_to_float(entry.get(field))
            avg_scores = skill_data.aggregate(**{field: Avg(field) for field in skill_fields})
            avg_scores = {key: round(value, 2) if value is not None else None for key, value in avg_scores.items()}
            weightage_map = {item.Question: item.Weightage for item in SkillAssessmentWeightage.objects.filter(Question__in=skill_fields)}
            weighted_scores = {field: round(avg_scores[field] * weightage_map.get(field, 0), 3) for field in skill_fields}
            final_ratings = {field: round(weighted_scores[field] * multiplier_skill, 4) for field in weighted_scores}
            skill_score = round(sum(final_ratings.values()), 2)
        kpi_score = 0
        kpi_multiplier = 0.4
        kpi_data = Kpi_Assessment.objects.filter(Emp_No=emp_no, Period=period)
        if kpi_data.exists():
            kpi_serializer = KpiAssessmentSerializer(kpi_data, many=True)
            kpi_serialized = kpi_serializer.data
            kpi_scores = {}
            kpi_weights = {}
            for row in kpi_serialized:
                question = row.get("Kpi")
                rating = convert_to_float(row.get("Kpi_Achievement_Rating"))
                weightage = convert_to_float(row.get("Kpi_Weightage"))
                kpi_scores[question] = rating
                kpi_weights[question] = weightage
            weighted_kpi_scores = {q: round(kpi_scores[q] * kpi_weights.get(q, 0), 3) for q in kpi_scores}
            total_kpi_weighted = round(sum(weighted_kpi_scores.values()), 2)
            final_kpi_scores = {q: round(weighted_kpi_scores[q] * kpi_multiplier, 4) for q in weighted_kpi_scores}
            kpi_score = round(sum(final_kpi_scores.values()), 2)
        overall_rating = round(peer_score + subordinate_score + superior_score + skill_score + kpi_score,2)
        master_percentage = 0
        try:
            master_appraisal = Master_Appraisal_Percentage.objects.filter(
                From_Rating__lt=overall_rating,
                To_Rating__gte=overall_rating
            ).first()
            if master_appraisal:
                master_percentage = master_appraisal.Percentage
        except Exception as e:
            print(f"Error fetching master percentage: {e}")
        pay_data = Pay_Details_Actual.objects.filter(Emp_No=emp_no).latest('id')
        Gross = pay_data.Total_Gross_Actual
        if percentage is None and increment is None:
            try:
                existing_appraisal = Appraisal_Increment.objects.get(Emp_No=emp_no, Period=period)
                calculated_increment = float(existing_appraisal.Increment or 0)
                calculated_percentage = float(existing_appraisal.Percentage or 0)
                new_salary = float(existing_appraisal.New_Salary or Gross)
                edit_status = existing_appraisal.Status
                increment_status = existing_appraisal.Increment_Status
                finalize_status = 1
            except Appraisal_Increment.DoesNotExist:
                calculated_increment = 0
                calculated_percentage = 0
                new_salary = Gross
                edit_status = 0
                increment_status = 0
                finalize_status = 0
        else:
            calculated_increment = 0
            calculated_percentage = 0
            edit_status = 0
            increment_status = 0
            new_salary = Gross
            finalize_status = 0
            if emp_no_filter is None or str(emp_no) == str(emp_no_filter):
                if percentage:
                    try:
                        percentage_value = float(percentage)
                        calculated_increment = round((percentage_value / 100) * Gross, 2)
                        calculated_percentage = percentage_value
                        new_salary = round(Gross + calculated_increment, 2)
                    except Exception as e:
                        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
                elif increment:
                    try:
                        increment_value = float(increment)
                        calculated_percentage = round((increment_value / Gross) * 100, 2)
                        calculated_increment = increment_value
                        new_salary = round(Gross + calculated_increment, 2)
                    except Exception as e:
                        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        Assessment_Score={
                "peerToPeer":peer_score,
                "subordinateAssessment": subordinate_score,
                "superiorAssessment": superior_score,
                "skillEvaluation": skill_score,
                "kpi": kpi_score
            }
        formatted_data.append({
            "empno": employee["Emp_No"],
            "employeeName": employee["Emp_Name"],
            "position": employee["Designation"],
            "department": employee["Department"],
            "division":employee["Division"],
            "period": period,
            "assessmentScores":Assessment_Score,
            "overallRating":overall_rating,
            "Salary":Gross,
            "increment": calculated_increment,
            "percentage": calculated_percentage,
            "newSalary": new_salary,
            "Increment_Status":increment_status,
            "Status":edit_status,
            "Finalize_Status":finalize_status,
            "master_percentage":master_percentage,

        })
    return Response(formatted_data, status=status.HTTP_200_OK)



@api_view(['POST','PATCH'])
def Appraisal_Increment_Post(request):
    if request.method == "POST":
        try:
            emp_no = request.data.get("Emp_No")
            period = request.data.get("Period")
            existing_record = Appraisal_Increment.objects.filter(Emp_No=emp_no,Period=period).first()
            if existing_record:
                serializer = AppraisalIncrementSerializer(existing_record,data=request.data)
            else:
                serializer=AppraisalIncrementSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_201_CREATED)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == "PATCH":
        try:
            period=request.query_params.get("Period")
            emp_no=request.query_params.get("Emp_No")
            appraisalincrementdata=Appraisal_Increment.objects.filter(Period=period,Emp_No=emp_no).first()
            data=request.data
            serializer=AppraisalIncrementSerializer(appraisalincrementdata,data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def Skill_Evaluation_Emp_Branches(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        e_name = request.query_params.get('Emp_Name')
        if not emp_no and not e_name:
            return Response({"error": "Emp_No and Emp_Name is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            emp_auth = EmployeeAuth.objects.get(emp_id=emp_no)
            designation = emp_auth.designation
        except EmployeeAuth.DoesNotExist:
            return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        if current_month in [4, 5, 6]:
            current_quarter = "Q1"
        elif current_month in [7, 8, 9]:
            current_quarter = "Q2"
        elif current_month in [10, 11, 12]:
            current_quarter = "Q3"
        else:
            current_quarter = "Q4"
        if current_month >= 4:
            financial_year_start = current_year
            financial_year_end = current_year + 1
        else:
            financial_year_start = current_year - 1
            financial_year_end = current_year
        current_period = f"{financial_year_start}-{financial_year_end}"
        if designation in ["Hr Head", "HR Head"]:
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Status__in=["Accept", "Reject"],Evaluator_Designation__in=["Hr Head","HR Head"]).values_list('Emp_No', flat=True)
            emp_details = office_details_emp.objects.exclude(Designation__in=["Director"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        elif designation == "Business Head":
            exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Status__in=["Accept", "Reject"],Evaluator_Designation="Business Head").values_list('Emp_No', flat=True)
            emp_details = office_details_emp.objects.filter(Division=emp_auth.division).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        else:
            def extract_level_number(level_str):
                try:
                    return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
                except:
                    return 0
            if designation == "Director":
                exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
                emp_details_qs = office_details_emp.objects.exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch','Level')
                emp_details = [
                    r for r in emp_details_qs
                    if 1 <= extract_level_number(r['Level']) <= 10
                ]
            else:
                exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
                emp_details = office_details_emp.objects.filter(Reporting_manager=e_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        # else:
        #     exclude_details = Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no,Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
        #     emp_details = office_details_emp.objects.filter(Reporting_manager=e_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp_no).values('Emp_No', 'Emp_Name','Department','Branch')
        skipped_emp_nos = set(Skill_Evaluation.objects.filter(Period=current_period,Created_Emp_No=emp_no, Skip_Status="Skipped").values_list('Emp_No', flat=True))
        evaluated_emp_nos = set(exclude_details)
        final_emp_details = [
            {
                "Emp_No": emp["Emp_No"],
                "Emp_Name": emp["Emp_Name"],
                "Department":emp["Department"],
                "Branch":emp["Branch"],
                "Status": "Skipped" if emp["Emp_No"] in skipped_emp_nos else ("Completed" if emp["Emp_No"] in evaluated_emp_nos else "Pending")
                # "Status": "Completed" if emp["Emp_No"] in evaluated_emp_nos else "Pending"
            }
            for emp in emp_details
        ]
        branches = list(set(emp["Branch"] for emp in final_emp_details))
        return Response({"Employees": final_emp_details, "Branches": branches}, status=status.HTTP_200_OK)


@api_view(['GET'])
def Subordinate_Emp_Branches(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            emp_obj = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = emp_obj.Emp_Name
            emp_level = emp_obj.Level
            def extract_level_number(level_str):
                try:
                    return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
                except:
                    return 0
            if emp_level == "Level1":
                reportees_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch','Level')
                reportees = [
                    r for r in reportees_qs
                    if 1 <= extract_level_number(r['Level']) <= 10
                ]
            else:
                reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
            # reportees = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
            current_date = datetime.now()
            current_month = current_date.month
            current_year = current_date.year
            if current_month in [4, 5, 6]:
                current_quarter = "Q1"
            elif current_month in [7, 8, 9]:
                current_quarter = "Q2"
            elif current_month in [10, 11, 12]:
                current_quarter = "Q3"
            else:
                current_quarter = "Q4"
            if current_month >= 4:
                financial_year_start = current_year
                financial_year_end = current_year + 1
            else:
                financial_year_start = current_year - 1
                financial_year_end = current_year
            current_period = f"{financial_year_start}-{financial_year_end}"
            subordinate_assessments = Subordinate_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
            exclude_emp_nos = subordinate_assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
            exclude_names = subordinate_assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_Name', flat=True)
            final_reportees = [
                {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
                for emp in reportees
                if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_names
            ]
            branches = list(set(emp["Branch"] for emp in final_reportees))
            return Response({"Employees": final_reportees,"Branches":branches}, status=status.HTTP_200_OK)
        except office_details_emp.DoesNotExist:
            return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)


@api_view(["GET"])
def Superior_Assessment_Emp_Branches(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        ofc_details = office_details_emp.objects.filter(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Division', 'Reporting_manager','Designation','Level').first()
        if not ofc_details:
            return Response({"error": "No matching employee found"}, status=status.HTTP_404_NOT_FOUND)
        division = ofc_details['Division']
        reporting_manager_name = ofc_details['Reporting_manager']
        emp_designation = ofc_details['Designation']
        levels = ofc_details['Level']
        reporting_manager = office_details_emp.objects.filter(Emp_Name=reporting_manager_name).exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch").first()
        business_heads_raw = []
        if emp_designation != "Business Head":
            business_heads_raw = list(office_details_emp.objects.filter(Division=division, Designation="Business Head").exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch"))
        filtered_business_heads = []
        for bh in business_heads_raw:
            bh_reporting_manager_name = office_details_emp.objects.filter(Emp_No=bh['Emp_No']).values_list('Reporting_manager', flat=True).first()
            bh_reporting_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_reporting_manager_name).values_list('Emp_No', flat=True).first()
            if bh_reporting_manager_emp != emp_no:
                filtered_business_heads.append(bh)
        hr_heads = list(office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch"))
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        combined_employees = []
        if reporting_manager:
            combined_employees.append(reporting_manager)
        combined_employees.extend(filtered_business_heads)
        combined_employees.extend(hr_heads)
        if levels == "Level10":
            Level1_row_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name',"Branch",'Level')
            Level1_row = [
                r for r in Level1_row_qs
                if 1 <= extract_level_number(r['Level']) <= 9
            ]
            combined_employees.extend(Level1_row)
        seen_emp_nos = set()
        unique_employees = []
        for emp in combined_employees:
            if emp['Emp_No'] not in seen_emp_nos:
                seen_emp_nos.add(emp['Emp_No'])
                unique_employees.append(emp)
        now = datetime.now()
        current_year = now.year
        fy_start = current_year if now.month >= 4 else current_year - 1
        fy_end = fy_start + 1
        current_period = f"{fy_start}-{fy_end}"
        assessments = Superior_Assessment.objects.filter(Period=current_period, Created_Emp_No=emp_no).exclude(Submit_Status=False)
        exclude_emp_nos = assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_No', flat=True)
        exclude_names = assessments.filter(Status__in=["Accept", "Reject"]).values_list('Emp_Name', flat=True)
        final_employees = [
            emp for emp in unique_employees
            if emp['Emp_No'] not in exclude_emp_nos and emp['Emp_Name'] not in exclude_names
        ]
        branches = list({emp["Branch"] for emp in final_employees})
        return Response({"Employees": final_employees,"Branches":branches}, status=status.HTTP_200_OK)


@api_view(['GET'])
def Kpi_Performance_Emp_Branches(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            employee = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = employee.Emp_Name
            division = employee.Division
            level = employee.Level
        except office_details_emp.DoesNotExist:
            return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        if current_month in [4, 5, 6]:
            current_quarter = "Q1"
        elif current_month in [7, 8, 9]:
            current_quarter = "Q2"
        elif current_month in [10, 11, 12]:
            current_quarter = "Q3"
        else:
            current_quarter = "Q4"
        if current_month >= 4:
            financial_year_start = current_year
            financial_year_end = current_year + 1
        else:
            financial_year_start = current_year - 1
            financial_year_end = current_year
        current_period = f"{financial_year_start}-{financial_year_end}"
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        if level == "Level1":
            emp_details_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch','Level')
            emp_details = [
                r for r in emp_details_qs
                if 1 <= extract_level_number(r['Level']) <= 10
            ]
        else:
            emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
        # emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Branch')
        exclude_details = Kpi_Assessment.objects.filter(Period=current_period).values_list('Emp_No', 'Emp_Name')
        exclude_emp_nos = {emp_no for emp_no, _ in exclude_details}
        exclude_emp_names = {emp_name for _, emp_name in exclude_details}
        final_emp_details = [
            {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Branch":emp["Branch"]}
            for emp in emp_details
            if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_emp_names
        ]
        branches = list(set(emp["Branch"] for emp in final_emp_details))
        return Response({"Employees": final_emp_details,"Branches":branches}, status=status.HTTP_200_OK)


@api_view(['GET'])
def Get_Draft_Skill_Evaluation_Data(request):
    emp_no = request.query_params.get("Emp_No")
    created_emp_no = request.query_params.get('Created_Emp_No')
    period = request.query_params.get('Period')
    Skill_Data = Skill_Evaluation.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Period=period).first()
    if Skill_Data:
        serializer = SkillEvaluationSerializer(Skill_Data)
        return Response(serializer.data, status=status.HTTP_200_OK)
    else:
        return Response([], status=status.HTTP_200_OK)



# @api_view(['GET'])
# def full_appraisal_report_excel(request):
#     period = request.query_params.get('Period')
#     division = request.query_params.get('Division')
#     if not period or not division:
#         return Response({"error": "Period and Division parameters are required"}, status=status.HTTP_400_BAD_REQUEST)

#     employees = office_details_emp.objects.filter(Division=division).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
#     wb = Workbook()
#     summary_ws = wb.active
#     summary_ws.title = "Summary"
#     header_font = Font(bold=True)
#     border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
#     def set_status_cell(sheet, row, col, status_value):
#         if status_value in ["✓", "Completed"]:
#             color = "00B050"
#         elif status_value in ["✗", "Pending"]:
#             color = "FF0000"
#         else:
#             color = "000000"
#         cell = sheet.cell(row=row, column=col, value=status_value)
#         cell.font = Font(color=color)
#         cell.border = border

#     peer_ws = wb.create_sheet("Peer Details")
#     sub_ws = wb.create_sheet("Subordinate Details")
#     skill_ws = wb.create_sheet("Skill Details")
#     sup_ws = wb.create_sheet("Superior Details")
#     kpi_ws = wb.create_sheet("KPI Details")
#     detail_headers = ["Employee ID", "Employee Name", "Assessment For", "Status"]
#     for ws in [peer_ws, sub_ws, skill_ws, sup_ws, kpi_ws]:
#         for col_num, header in enumerate(detail_headers, 1):
#             cell = ws.cell(row=1, column=col_num, value=header)
#             cell.font = header_font
#             cell.border = border
#     summary_headers = ["Emp No", "Emp Name", "Department", "Designation", "Self", "Peer", "Subordinate", "Skill", "Superior", "KPI"]
#     for col_num, header in enumerate(summary_headers, 1):
#         cell = summary_ws.cell(row=1, column=col_num, value=header)
#         cell.font = header_font
#         cell.border = border
#     row_num = 2
#     for emp in employees:
#         summary_ws.cell(row=row_num, column=1, value=emp.Emp_No).border = border
#         summary_ws.cell(row=row_num, column=2, value=emp.Emp_Name).border = border
#         summary_ws.cell(row=row_num, column=3, value=emp.Department).border = border
#         summary_ws.cell(row=row_num, column=4, value=emp.Designation).border = border
        
#         self_status = "✓" if Self_Assessment.objects.filter(Emp_No=emp.Emp_No, Period=period).exists() else "✗"
#         set_status_cell(summary_ws, row_num, 5, self_status)

#         peers = office_details_emp.objects.filter(Division=division, Level=emp.Level).exclude(Emp_No=emp.Emp_No) if emp.Level != "Level10" else office_details_emp.objects.filter(Level=emp.Level).exclude(Emp_No=emp.Emp_No)
#         peer_completed = Peer_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
#         peer_status = "✓" if peer_completed else "✗"
#         set_status_cell(summary_ws, row_num, 6, peer_status)
#         for peer in peers:
#             status = "Completed" if Peer_Assessment.objects.filter(Emp_No=peer.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists() else "Pending"
#             peer_ws.append([emp.Emp_No, emp.Emp_Name, peer.Emp_Name, None])
#             set_status_cell(peer_ws, peer_ws.max_row, 4, status)

#         subs = office_details_emp.objects.filter(Reporting_manager=emp.Emp_Name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
#         sub_completed = Subordinate_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
#         sub_status = "✓" if sub_completed else "✗"
#         set_status_cell(summary_ws, row_num, 7, sub_status)
#         for sub in subs:
#             status = "Completed" if Subordinate_Assessment.objects.filter(Emp_No=sub.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists() else "Pending"
#             sub_ws.append([emp.Emp_No, emp.Emp_Name, sub.Emp_Name, None])
#             set_status_cell(sub_ws, sub_ws.max_row, 4, status)

#         if emp.Designation in ["Hr Head", "HR Head"]:
#             skills = office_details_emp.objects.exclude(Designation__in=["Director"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp.Emp_No)
#         elif emp.Designation == "Business Head":
#             skills = office_details_emp.objects.filter(Division=emp.Division).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").exclude(Emp_No=emp.Emp_No)
#         else:
#             skills = office_details_emp.objects.filter(Reporting_manager=emp.Emp_Name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp.Emp_No)
#         skill_completed = Skill_Evaluation.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exists()
#         skill_status = "✓" if skill_completed else "✗"
#         set_status_cell(summary_ws, row_num, 8, skill_status)
#         for skill in skills:
#             status = "Completed" if Skill_Evaluation.objects.filter(Emp_No=skill.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exists() else "Pending"
#             skill_ws.append([emp.Emp_No, emp.Emp_Name, skill.Emp_Name, None])
#             set_status_cell(skill_ws, skill_ws.max_row, 4, status)

#         superiors = []
#         if emp.Reporting_manager:
#             manager = office_details_emp.objects.filter(Emp_Name=emp.Reporting_manager).exclude(Rolls="Consultant").exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active").first()
#             if manager:
#                 superiors.append(manager)
#         if emp.Designation != "Business Head":
#             business_heads = office_details_emp.objects.filter(Division=emp.Division, Designation="Business Head").exclude(Rolls="Consultant").exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active")
#             for bh in business_heads:
#                 bh_manager = office_details_emp.objects.filter(Emp_No=bh.Emp_No).values_list('Reporting_manager', flat=True).first()
#                 bh_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_manager).values_list('Emp_No', flat=True).first() if bh_manager else None
#                 if bh_manager_emp != emp.Emp_No:
#                     superiors.append(bh)
#         hr_heads = office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active")
#         superiors.extend(hr_heads)
#         sup_completed = Superior_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).exists()
#         sup_status = "✓" if sup_completed else "✗"
#         set_status_cell(summary_ws, row_num, 9, sup_status)
#         for sup in superiors:
#             status = "Completed" if Superior_Assessment.objects.filter(Emp_No=sup.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).exists() else "Pending"
#             sup_ws.append([emp.Emp_No, emp.Emp_Name, sup.Emp_Name, None])
#             set_status_cell(sup_ws, sup_ws.max_row, 4, status)

#         kpis = office_details_emp.objects.filter(Reporting_manager=emp.Emp_Name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
#         kpi_completed = Kpi_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period).exists()
#         kpi_status = "✓" if kpi_completed else "✗"
#         set_status_cell(summary_ws, row_num, 10, kpi_status)
#         for kpi in kpis:
#             status = "Completed" if Kpi_Assessment.objects.filter(Emp_No=kpi.Emp_No, Created_Emp_No=emp.Emp_No, Period=period).exists() else "Pending"
#             kpi_ws.append([emp.Emp_No, emp.Emp_Name, kpi.Emp_Name, None])
#             set_status_cell(kpi_ws, kpi_ws.max_row, 4, status)

#         row_num += 1

#     for ws in wb.worksheets:
#         for col in ws.columns:
#             max_length = max(len(str(cell.value)) for cell in col)
#             ws.column_dimensions[get_column_letter(col[0].column)].width = max_length + 2

#     response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
#     response['Content-Disposition'] = f'attachment; filename=Full_Appraisal_Report_{division}_{period}.xlsx'
#     wb.save(response)
#     return response

from django.http import StreamingHttpResponse
from io import BytesIO

@api_view(['GET'])
def full_appraisal_report_excel(request):
    period = request.query_params.get('Period')
    division = request.query_params.get('Division')
    if not period or not division:
        return Response({"error": "Period and Division parameters are required"}, status=status.HTTP_400_BAD_REQUEST)
    
    division_param = division.replace(",", "_")
    employees = office_details_emp.objects.filter(Division__in=division.split(",")).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
    wb = Workbook()
    summary_ws = wb.active
    summary_ws.title = "Summary"
    header_font = Font(bold=True)
    border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
    
    def set_status_cell(sheet, row, col, status_value):
        if status_value in ["✓", "Completed"]:
            color = "00B050"
        elif status_value in ["✗", "Pending"]:
            color = "FF0000"
        else:
            color = "000000"
        cell = sheet.cell(row=row, column=col, value=status_value)
        cell.font = Font(color=color)
        cell.border = border

    peer_ws = wb.create_sheet("Peer Details")
    sub_ws = wb.create_sheet("Subordinate Details")
    skill_ws = wb.create_sheet("Skill Details")
    sup_ws = wb.create_sheet("Superior Details")
    kpi_ws = wb.create_sheet("KPI Details")
    detail_headers = ["Employee ID", "Employee Name", "Division", "Assessment For", "Status"]
    for ws in [peer_ws, sub_ws, skill_ws, sup_ws, kpi_ws]:
        for col_num, header in enumerate(detail_headers, 1):
            cell = ws.cell(row=1, column=col_num, value=header)
            cell.font = header_font
            cell.border = border
    summary_headers = ["Emp No", "Emp Name", "Department", "Designation", "Division", "Self", "Peer", "Peer Pending Count", "Subordinate", "Subordinate Pending Count", "Skill", "Skill Pending Count", "Superior", "Superior Pending Count", "KPI", "KPI Pending Count"]
    for col_num, header in enumerate(summary_headers, 1):
        cell = summary_ws.cell(row=1, column=col_num, value=header)
        cell.font = header_font
        cell.border = border
    
    row_num = 2
    for emp in employees:
        summary_ws.cell(row=row_num, column=1, value=emp.Emp_No).border = border
        summary_ws.cell(row=row_num, column=2, value=emp.Emp_Name).border = border
        summary_ws.cell(row=row_num, column=3, value=emp.Department).border = border
        summary_ws.cell(row=row_num, column=4, value=emp.Designation).border = border
        summary_ws.cell(row=row_num, column=5, value=emp.Division).border = border
        
        self_status = "✓" if Self_Assessment.objects.filter(Emp_No=emp.Emp_No, Period=period).exists() else "✗"
        set_status_cell(summary_ws, row_num, 6, self_status)

        peers = office_details_emp.objects.filter(Division=emp.Division, Level=emp.Level).exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active") if emp.Level != "Level10" else office_details_emp.objects.filter(Level=emp.Level).exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active")
        peer_completed = Peer_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
        peer_status = "✓" if peer_completed else "✗"
        set_status_cell(summary_ws, row_num, 7, peer_status)
        peer_pending_count = 0
        for peer in peers:
            status = "Completed" if Peer_Assessment.objects.filter(Emp_No=peer.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists() else "Pending"
            peer_ws.append([emp.Emp_No, emp.Emp_Name, emp.Division, peer.Emp_Name, None])
            set_status_cell(peer_ws, peer_ws.max_row, 5, status)
            if status == "Pending":
                peer_pending_count += 1
        summary_ws.cell(row=row_num, column=8, value=peer_pending_count).border = border

        subs = office_details_emp.objects.filter(Reporting_manager=emp.Emp_Name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
        sub_completed = Subordinate_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists()
        sub_status = "✓" if sub_completed else "✗"
        set_status_cell(summary_ws, row_num, 9, sub_status)
        sub_pending_count = 0
        for sub in subs:
            status = "Completed" if Subordinate_Assessment.objects.filter(Emp_No=sub.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status="Accept").exclude(Submit_Status=False).exists() else "Pending"
            sub_ws.append([emp.Emp_No, emp.Emp_Name, emp.Division, sub.Emp_Name, None])
            set_status_cell(sub_ws, sub_ws.max_row, 5, status)
            if status == "Pending":
                sub_pending_count += 1
        summary_ws.cell(row=row_num, column=10, value=sub_pending_count).border = border

        if emp.Designation in ["Hr Head", "HR Head"]:
            skills = office_details_emp.objects.exclude(Designation__in=["Director"]).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp.Emp_No)
        elif emp.Designation == "Business Head":
            skills = office_details_emp.objects.filter(Division=emp.Division).exclude(Rolls="Consultant").exclude(Designation__in=["Director", "Business Head"]).exclude(Employee_Status="In Active").exclude(Emp_No=emp.Emp_No)
        else:
            skills = office_details_emp.objects.filter(Reporting_manager=emp.Emp_Name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").exclude(Emp_No=emp.Emp_No)
        skill_completed = Skill_Evaluation.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exists()
        skill_status = "✓" if skill_completed else "✗"
        set_status_cell(summary_ws, row_num, 11, skill_status)
        skill_pending_count = 0
        for skill in skills:
            status = "Completed" if Skill_Evaluation.objects.filter(Emp_No=skill.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exists() else "Pending"
            skill_ws.append([emp.Emp_No, emp.Emp_Name, emp.Division, skill.Emp_Name, None])
            set_status_cell(skill_ws, skill_ws.max_row, 5, status)
            if status == "Pending":
                skill_pending_count += 1
        summary_ws.cell(row=row_num, column=12, value=skill_pending_count).border = border

        superiors = []
        if emp.Reporting_manager:
            manager = office_details_emp.objects.filter(Emp_Name=emp.Reporting_manager).exclude(Rolls="Consultant").exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active").first()
            if manager:
                superiors.append(manager)
        if emp.Designation != "Business Head":
            business_heads = office_details_emp.objects.filter(Division=emp.Division, Designation="Business Head").exclude(Rolls="Consultant").exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active")
            for bh in business_heads:
                bh_manager = office_details_emp.objects.filter(Emp_No=bh.Emp_No).values_list('Reporting_manager', flat=True).first()
                bh_manager_emp = office_details_emp.objects.filter(Emp_Name=bh_manager).values_list('Emp_No', flat=True).first() if bh_manager else None
                if bh_manager_emp != emp.Emp_No:
                    superiors.append(bh)
        hr_heads = office_details_emp.objects.filter(Designation="Hr Head").exclude(Rolls="Consultant").exclude(Emp_No=emp.Emp_No).exclude(Employee_Status="In Active")
        superiors.extend(hr_heads)
        sup_completed = Superior_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).exists()
        sup_status = "✓" if sup_completed else "✗"
        set_status_cell(summary_ws, row_num, 13, sup_status)
        sup_pending_count = 0
        for sup in superiors:
            status = "Completed" if Superior_Assessment.objects.filter(Emp_No=sup.Emp_No, Created_Emp_No=emp.Emp_No, Period=period, Status__in=["Accept", "Reject"]).exclude(Submit_Status=False).exists() else "Pending"
            sup_ws.append([emp.Emp_No, emp.Emp_Name, emp.Division, sup.Emp_Name, None])
            set_status_cell(sup_ws, sup_ws.max_row, 5, status)
            if status == "Pending":
                sup_pending_count += 1
        summary_ws.cell(row=row_num, column=14, value=sup_pending_count).border = border

        kpis = office_details_emp.objects.filter(Reporting_manager=emp.Emp_Name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active")
        kpi_completed = Kpi_Assessment.objects.filter(Created_Emp_No=emp.Emp_No, Period=period).exists()
        kpi_status = "✓" if kpi_completed else "✗"
        set_status_cell(summary_ws, row_num, 15, kpi_status)
        kpi_pending_count = 0
        for kpi in kpis:
            status = "Completed" if Kpi_Assessment.objects.filter(Emp_No=kpi.Emp_No, Created_Emp_No=emp.Emp_No, Period=period).exists() else "Pending"
            kpi_ws.append([emp.Emp_No, emp.Emp_Name, emp.Division, kpi.Emp_Name, None])
            set_status_cell(kpi_ws, kpi_ws.max_row, 5, status)
            if status == "Pending":
                kpi_pending_count += 1
        summary_ws.cell(row=row_num, column=16, value=kpi_pending_count).border = border

        row_num += 1

    for ws in wb.worksheets:
        for col in ws.columns:
            max_length = max(len(str(cell.value)) for cell in col)
            ws.column_dimensions[get_column_letter(col[0].column)].width = max_length + 2

    output = BytesIO()
    wb.save(output)
    output.seek(0)

    response = StreamingHttpResponse(output, content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    response['Content-Disposition'] = f'attachment; filename=Full_Appraisal_Report_{division_param}_{period}.xlsx'
    return response

@api_view(['GET'])
def get_success_message_self(request):
    emp_no = request.query_params.get("Emp_No")
    period = request.query_params.get("Period")
    if not emp_no or not period:
        return Response({"error": "Emp_No and Period are required."}, status=status.HTTP_400_BAD_REQUEST)
    self_assessment = Self_Assessment.objects.filter(Emp_No=emp_no, Period=period).first()
    serializer = SelfAssessmentViewSerializer(self_assessment)
    data = serializer.data
    try:
        total = sum([
                float(data.get("Communication_with_peers", 0)),
                float(data.get("Communication_with_managers", 0)),
                float(data.get("Team_player", 0)),
                float(data.get("Frequently_late", 0)),
                float(data.get("Frequently_absent", 0)),
                float(data.get("Productivity_behavior_impact",0)),
                float(data.get("Well_disciplined",0)),
                float(data.get("Work_completed_on_time",0)),
                float(data.get("Missed_deadlines",0)),
                float(data.get("Verbally_abusive_to_colleagues",0))
            ])
    except ValueError:
        total = 0
    if self_assessment:
        return Response({"message": "Self Assessment Already completed","Total":total,"data":data}, status=status.HTTP_200_OK)
    else:
        return Response([], status=status.HTTP_200_OK)


def okr_generate_temporary_period(instance_date=None):
    if instance_date is None:
        instance_date = date.today()
    month = instance_date.month
    year = instance_date.year
    if month >= 4:
        financial_year_start = year
        financial_year_end = year + 1
    else:
        financial_year_start = year - 1
        financial_year_end = year
    if month in [4, 5, 6]:
        quarter = "Q1"
    elif month in [7, 8, 9]:
        quarter = "Q2"
    elif month in [10, 11, 12]:
        quarter = "Q3"
    else:
        quarter = "Q4"
    return f"{financial_year_start}-{financial_year_end}"

@api_view(['GET','POST','PATCH'])
def Okr_Performance(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        division = request.query_params.get('Division')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            employee = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = employee.Emp_Name
            div = employee.Division
            level = employee.Level
        except office_details_emp.DoesNotExist:
            return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        if current_month in [4, 5, 6]:
            current_quarter = "Q1"
        elif current_month in [7, 8, 9]:
            current_quarter = "Q2"
        elif current_month in [10, 11, 12]:
            current_quarter = "Q3"
        else:
            current_quarter = "Q4"
        if current_month >= 4:
            financial_year_start = current_year
            financial_year_end = current_year + 1
        else:
            financial_year_start = current_year - 1
            financial_year_end = current_year
        current_period = f"{financial_year_start}-{financial_year_end}"
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        if level == "Level1":
            if division and division.strip() != 'null':
                        division_list = [d.strip() for d in division.split(',') if d.strip()]
                        emp_details_qs = office_details_emp.objects.filter(Division__in=division_list).exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Division','Level')
            else:
                emp_details_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Division','Level')
            emp_details = [
                r for r in emp_details_qs
                if 1 <= extract_level_number(r['Level']) <= 10
            ]
        else:
            if division and division.strip() != 'null':
                        division_list = [d.strip() for d in division.split(',') if d.strip()]
                        emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name,Division__in=division_list).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Division')
            else:
                emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Division')
        exclude_details = Okr_Assessment.objects.filter(Period=current_period).values_list('Emp_No', 'Emp_Name')
        exclude_emp_nos = {emp_no for emp_no, _ in exclude_details}
        exclude_emp_names = {emp_name for _, emp_name in exclude_details}
        final_emp_details = [
            {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Division":emp["Division"]}
            for emp in emp_details
            if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_emp_names
        ]
        divisions = list(set(emp["Division"] for emp in final_emp_details))
        return Response({"Employees": final_emp_details}, status=status.HTTP_200_OK)
    
    elif request.method == "POST":
        data = request.data
        if isinstance(data, list):
            payload_duplicates = defaultdict(set)
            for item in data:
                emp_no = item.get("Emp_No")
                created_emp_no = item.get("Created_Emp_No")
                date_str = item.get("Date")
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
                period = okr_generate_temporary_period(date_obj)
                okr_name = item.get("Okr")
                key = (emp_no, created_emp_no, period)
                if okr_name in payload_duplicates[key]:
                    return Response({"error": f"Duplicate OKR name '{okr_name}' in the submitted payload for employee {emp_no}."},
                                    status=status.HTTP_400_BAD_REQUEST)
                payload_duplicates[key].add(okr_name)
            
            new_data_totals = defaultdict(float)
            okr_name_map = defaultdict(set)
            for item in data:
                date_str = item.get("Date")
                date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
                item["Temperory_Period"] = okr_generate_temporary_period(date_obj)
                emp_no = item.get("Emp_No")
                created_emp_no = item.get("Created_Emp_No")
                period = item["Temperory_Period"]
                okr_name = item.get("Okr")
                key = (emp_no, created_emp_no, period)
                new_data_totals[key] += float(item.get("Okr_Percentage", 0))
                if okr_name in okr_name_map[key]:
                    return Response({"error": "Okr names should not be same"}, status=status.HTTP_200_OK)
                okr_name_map[key].add(okr_name)
            for key, new_total in new_data_totals.items():
                emp_no, created_emp_no, period = key
                existing_total = Okr_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period).aggregate(total=Sum('Okr_Percentage'))['total'] or 0
                if existing_total + new_total > 100:
                    return Response({"error": f"OKR percentage greater than 100%."}, status=status.HTTP_400_BAD_REQUEST)
                existing_okr_names = set(Okr_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period).values_list('Okr', flat=True))
                duplicate_names = existing_okr_names.intersection(okr_name_map[key])
                if duplicate_names:
                    return Response({"error": "Okr names should not be same"}, status=status.HTTP_400_BAD_REQUEST)
            serializer = OkrAssessmentSerializer(data=data, many=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            date_str = data.get("Date")
            date_obj = datetime.strptime(date_str, "%Y-%m-%d").date() if date_str else date.today()
            data["Temperory_Period"] = okr_generate_temporary_period(date_obj)
            emp_no = data.get("Emp_No")
            created_emp_no = data.get("Created_Emp_No")
            period = data["Temperory_Period"]
            okr_name = data.get("Okr")
            existing_total = Okr_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period).aggregate(total=Sum('Okr_Percentage'))['total'] or 0
            if existing_total + float(data.get("Okr_Percentage", 0)) > 100:
                return Response({"error": "OKR percentage is greater than 100%"}, status=status.HTTP_400_BAD_REQUEST)
            if Okr_Assessment.objects.filter(Emp_No=emp_no, Created_Emp_No=created_emp_no, Temperory_Period=period, Okr=okr_name).exists():
                return Response({"error": f"OKR name '{okr_name}' already exists for this employee in this period."}, status=status.HTTP_200_OK)
            serializer = OkrAssessmentSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'PATCH':
        emp_no = request.query_params.get('Emp_No')
        okr = request.query_params.get('Okr')
        period = request.query_params.get('Period')
        okr_no = request.query_params.get('Okr_No')
        if not emp_no or not okr or not period and okr_no:
            return Response({"error": "Emp_No,Okr,Period and Okr_No are required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            okr_data = Okr_Assessment.objects.get(Emp_No=emp_no, Okr=okr, Okr_No=okr_no, Period=period)
        except Okr_Assessment.DoesNotExist:
            return Response({"error": "OKR record not found"}, status=status.HTTP_404_NOT_FOUND)
        serializer = OkrAssessmentSerializer(okr_data, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def Okr_Performance_Emp_Divisions(request):
    if request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        if not emp_no:
            return Response({"error": "Emp_No is required"}, status=status.HTTP_400_BAD_REQUEST)
        try:
            employee = office_details_emp.objects.get(Emp_No=emp_no)
            emp_name = employee.Emp_Name
            division = employee.Division
            level = employee.Level
        except office_details_emp.DoesNotExist:
            return Response({"error": "Invalid Emp_No"}, status=status.HTTP_404_NOT_FOUND)
        current_date = datetime.now()
        current_month = current_date.month
        current_year = current_date.year
        if current_month in [4, 5, 6]:
            current_quarter = "Q1"
        elif current_month in [7, 8, 9]:
            current_quarter = "Q2"
        elif current_month in [10, 11, 12]:
            current_quarter = "Q3"
        else:
            current_quarter = "Q4"
        if current_month >= 4:
            financial_year_start = current_year
            financial_year_end = current_year + 1
        else:
            financial_year_start = current_year - 1
            financial_year_end = current_year
        current_period = f"{financial_year_start}-{financial_year_end}"
        def extract_level_number(level_str):
            try:
                return int(level_str.replace("Level", "")) if level_str.startswith("Level") else 0
            except:
                return 0
        if level == "Level1":
            emp_details_qs = office_details_emp.objects.exclude(Emp_No=emp_no).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Division','Level')
            emp_details = [
                r for r in emp_details_qs
                if 1 <= extract_level_number(r['Level']) <= 10
            ]
        else:
            emp_details = office_details_emp.objects.filter(Reporting_manager=emp_name).exclude(Rolls="Consultant").exclude(Employee_Status="In Active").values('Emp_No', 'Emp_Name','Division')
        exclude_details = Okr_Assessment.objects.filter(Period=current_period).values_list('Emp_No', 'Emp_Name')
        exclude_emp_nos = {emp_no for emp_no, _ in exclude_details}
        exclude_emp_names = {emp_name for _, emp_name in exclude_details}
        final_emp_details = [
            {"Emp_No": emp["Emp_No"], "Emp_Name": emp["Emp_Name"],"Division":emp["Division"]}
            for emp in emp_details
            if emp["Emp_No"] not in exclude_emp_nos and emp["Emp_Name"] not in exclude_emp_names
        ]
        divisions = list(set(emp["Division"] for emp in final_emp_details))
        return Response({"Divisions":divisions}, status=status.HTTP_200_OK)

from django.db.models import F
@api_view(['GET'])
def get_aggregated_okr_assessments(request):
    division = request.query_params.get('Division')
    queryset = Okr_Assessment.objects.all()
    if division and division.strip().lower() != 'null':
        queryset = queryset.filter(Division=division)
    data = queryset.values('Division', 'Quarter', 'Period','Okr_No','Emp_No','Emp_Name').annotate(Overall_Percentage=Avg('Okr_Achievement_Percentage')).order_by('Division', 'Period', 'Quarter')
    results = []
    for item in data:
        percentage = item.get('Overall_Percentage') or 0
        if percentage >= 85:
            rating = "Very Good"
        elif percentage >= 70:
            rating = "Good"
        elif percentage >= 60:
            rating = "Average"
        elif percentage >= 50:
            rating = "Below Average"
        elif percentage > 0:
            rating = "Poor"
        else:
            rating = "-"
        item['Rating'] = rating
        results.append(item)
    return Response(results)

@api_view(["GET","DELETE"])
def Get_Okr_Data_By_Id(request):
    period=request.query_params.get("Period")
    quarter=request.query_params.get("Quarter")
    okr_no=request.query_params.get("Okr_No")
    if request.method == "GET":
        try:
            Kpi_Data = Okr_Assessment.objects.filter(Period=period,Quarter=quarter,Okr_No=okr_no)
            serializer = OkrAssessmentSerializer(Kpi_Data,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)












