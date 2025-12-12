from django.shortcuts import render
from rest_framework import status
from rest_framework.decorators import api_view,parser_classes
from rest_framework.response import Response
from datetime import datetime,timedelta
from crmapp.models import(Lead_Opportunity,Updated_Lead_Opportunity, Assign_Opportunity,Lead_Opp_Remarks,Lead_Opp_Priority,Attendance,
                          Master_Customer_Billing,Temp_Customer_Billing,Parent_Quotation,Parts_Parent,Parent_Quotation_History, PartsParentHistory,Temp_Parts,
                          Master_Terms_Conditions,Lso_Parts,Quotation_Balance_Quantity,Lso_Parent,Invoice_Parent,Invoice_Balance_Quantity,Invoice_Parts,Receipt_Parent_Bank,
                          Receipt_Parts_Bank,Conversion_Drop_Down,Updated_quotation_data,Updated_lso_data,Updated_invoice_data,
                          Updated_Next_Visit_Date,Delivery_Challan_Balance_Quantity,Delivery_Challan_Parent,Delivery_Challan_Parts,
                          Invoice_DC_Balance_Quantity,Direct_GRN,Cr_Note_Parent,Cr_Note_Parts,Cr_Note_Balance_Quantity,Stock_Audit,Stock_Audit_Assign,
                          Opening_Balance_Sales,Stock_Closing_As_Per_Software,Lso_Invoice_Approval,Master_Lso_Limit_Levels,Master_Group_Code,
                          Delivery_Challan_Cancel,Opening_Balance_Purcharse,Purchase_Return,Lso_Parts_History,Lso_Parent_History,
                          Delivery_Challan_Parts_History,Delivery_Challan_Parent_History,Invoice_Parts_History,Invoice_Parent_History,
                          Direct_Voucher,Payment_Parent_Bank,Payment_Parts_Bank,LoanLead,LoanLeadUpdate,Master_Bank)

from crmapp.serializers import(LeadOpportunitySerializer,AssignOpportunitySerializer,LeadOppRemarkSerializer,AttendanceSerializer,TempCustomerBillingSerializer,
                               MasterBillingSerializer,MatchingCustomerAddressSerializer,ParentQuotationSerializer,PartsParentSerializer,PartsHistorySerializer,
                               TempPartsSerializers,MasterTermsConditionsSerializer,ParentQuotationHistorySerializers,LSOParentSerializer,LSOPartSerializer,
                               InvoicePartSerializer,InvoiceParentSerializer,ReceiptParentSerializer,ReceiptPartsSerializer,
                               DiscussionEndDataSerializer,UpdatedNextVisitDateSerializer,DeliveryChallanParentSerializer,
                               DeliveryChallanPartsSerializer,DeliveryChallanCancelSerializer,Direct_GRN_Serializer,CrNoteParentSerializer,
                               CrNotePartsSerializer,Stock_Audit_Assign_Serializer,Opening_Balance_Sales_Serializer,Stock_Audit_Serializer,
                               LsoInvoiceApprovalSerializer,MasterLsoLimitLevelsSerializer,MasterGroupCodeSerializer,Purchase_Return_Serializer,
                               Direct_Voucher_Serializer,Opening_Balance_Purcharse_Serializer,PaymentsParentSerializer,PaymentsPartsSerializer,LoanLeadSerializer,LoanLeadUpdateSerializer,MasterBankSerializer)
from clientapp.models import (Master_Branch,Master_Company_Division,Master_Parts_Data,permissions_on_the_methods,Sales,office_details_emp,AMC)
from clientapp.serializers import MasterPartsDataSerializer,BranchMasterSerializer
from clientapp.utils import import_directgrn_excel,import_openingbalance_sales_excel,import_opening_purchase,import_master_group_data_excel,import_quotation_excel
from collections import defaultdict
from django.core.exceptions import ObjectDoesNotExist
from django.db import transaction
from django.db.models import Sum,Avg,Q,Max
from django.db import models
from django.db.models import Q
from django.db.models import Subquery, OuterRef,F
from django.db.models.functions import TruncDate
from django.db.models import Sum, Count, Case, When, Value, CharField, Q 
from django.db.models.functions import Coalesce
from django.db.models import DecimalField,ExpressionWrapper
# Create your views here.
from rest_framework.pagination import PageNumberPagination
import math, re

class CustomPagination(PageNumberPagination):
    page_size_query_param = 'page_size'
    max_page_size = 100

    def get_paginated_response(self, data):
        page_size = self.get_page_size(self.request)
        total_records = self.page.paginator.count
        total_pages = math.ceil(total_records / page_size) if page_size else 0

        return Response({
            'status': status.HTTP_200_OK,
            'count': total_records,
            'total_pages': total_pages,
            # 'next': self.get_next_link(),
            # 'previous': self.get_previous_link(),
            'results': data
        }, status=status.HTTP_200_OK)

import json
from decimal import Decimal

    
class DecimalEncoder(json.JSONEncoder):
    def default(self, obj):
        if isinstance(obj, Decimal):
            return float(obj)
        return super(DecimalEncoder, self).default(obj)        
        

@api_view(['POST','GET','PATCH'])
def Lead_Opp_View(request):
    if request.method=="POST":
        serializer = LeadOpportunitySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    elif request.method=="GET":        
        lead_opp_id=request.query_params.get('Lead_OPP_Id')
        emp_no=request.query_params.get('Emp_No')
        division=request.query_params.get('Division')
        user_emp_no=request.query_params.get('User_Emp_No')
        search = request.query_params.get('Search')
        if lead_opp_id:
            try:
                # Fetch the lead opportunity object
                data = Lead_Opportunity.objects.get(Lead_OPP_Id=lead_opp_id)
                serializer1 = LeadOpportunitySerializer(data)
                lead_opp_data = serializer1.data
                Next_Visit_Data = Updated_Next_Visit_Date.objects.filter(Lead_ID=lead_opp_id).values("Next_Visit_Date","Remarks")
                next_visit_data_list =list(Next_Visit_Data)



                assign_data_latest = Assign_Opportunity.objects.filter(Lead_OPP_Id=lead_opp_id).values('Lead_OPP_Id', 'Assign_Emp_Name', 'Remarks', 'TimeStamp', 'Updated_Emp_Name').order_by('-TimeStamp').first()




                remarks_data = Updated_Lead_Opportunity.objects.filter(Lead_OPP_Id=lead_opp_id).values('Updated_Emp_Name','Updated_Emp_No','Remarks','TimeStamp')
                remarks_data_list = list(remarks_data)
                
                emp_name_subquery = office_details_emp.objects.filter(Emp_No=OuterRef('Emp_No')).values('Emp_Name')[:1]
                sales_data = Sales.objects.filter(Lead_ID=lead_opp_id).annotate(Updated_Emp_No=F('Emp_No'),Updated_Emp_Name=Subquery(emp_name_subquery),Remarks=F('Auto_Remark'),TimeStamp=F('Timestamp')).values('Updated_Emp_No', 'Updated_Emp_Name', 'Remarks', 'TimeStamp')
                sales_data_list = list(sales_data)
               
                Assign_data = Assign_Opportunity.objects.filter(Lead_OPP_Id=lead_opp_id).values('Lead_OPP_Id','Assign_Emp_Name','Remarks','TimeStamp','Updated_Emp_Name')
                Assign_data_list = list(Assign_data)
                Quotation_data = Updated_quotation_data.objects.filter(Lead_OPP_Id=lead_opp_id).values('Updated_Emp_Name','Updated_Emp_No','Remarks','TimeStamp')
                Quotation_data_list = list(Quotation_data)
                Lso_data = Updated_lso_data.objects.filter(Lead_OPP_Id=lead_opp_id).values('Updated_Emp_Name','Updated_Emp_No','Remarks','TimeStamp')
                Lso_data_list = list(Lso_data)
                Invoice_data = Updated_invoice_data.objects.filter(Lead_OPP_Id=lead_opp_id).values('Updated_Emp_Name','Updated_Emp_No','Remarks','TimeStamp')
                Invoice_data_list = list(Invoice_data)
                Priority_data = Lead_Opp_Priority.objects.filter(Lead_OPP_Id=lead_opp_id).values('Lead_OPP_Id','TimeStamp','Priority_Remark','Updated_Emp_Name')
                Priority_data_list = []
                for priority in Priority_data:
                    priority['Remarks'] = priority.pop('Priority_Remark')
                    Priority_data_list.append(priority)
                Remarks_data = Lead_Opp_Remarks.objects.filter(Lead_OPP_Id=lead_opp_id).values('Lead_OPP_Id','Updated_Emp_Name','TimeStamp','Remarks')
                Manual_Remarks_data_list = list(Remarks_data)
                emp_name_subquery_sales = office_details_emp.objects.filter(Emp_No=OuterRef('Emp_No')).values('Emp_Name')[:1]
                Remarks_Sales_Data = Sales.objects.filter(Lead_ID=lead_opp_id).annotate(Updated_Emp_No=F('Emp_No'),Updated_Emp_Name=Subquery(emp_name_subquery_sales),Remarks=F('Customer_remarks'),TimeStamp=F('Timestamp')).values('Updated_Emp_No', 'Updated_Emp_Name', 'Remarks', 'TimeStamp')
                Remarks_Sales_Data_list = list(Remarks_Sales_Data)
                Priority_Remark_data = Lead_Opp_Priority.objects.filter(Lead_OPP_Id=lead_opp_id).values('Lead_OPP_Id','Updated_Emp_Name','Updated_Emp_No','TimeStamp','Remarks')
                Priority_Remark_data_list = list(Priority_Remark_data)
                Assign_Remark_data = Assign_Opportunity.objects.filter(Lead_OPP_Id=lead_opp_id).values('Lead_OPP_Id','Updated_Emp_Name','Updated_Emp_No','Assign_Remarks','TimeStamp')
                Assign_Remark_data_list = []
                for assign in Assign_Remark_data:
                    assign['Remarks'] = assign.pop('Assign_Remarks')
                    Assign_Remark_data_list.append(assign)
                combined_data1 = remarks_data_list + Assign_data_list+Priority_data_list+sales_data_list+Quotation_data_list+Lso_data_list+Invoice_data_list
                combined_data2 = Manual_Remarks_data_list + Priority_Remark_data_list+Assign_Remark_data_list+Remarks_Sales_Data_list
                response_data = {
                    'lead_opportunity': lead_opp_data,
                    'Latest_Assign': assign_data_latest,
                    'remarks': combined_data1,
                    'manual_remarks' : combined_data2,
                    'next_visit': next_visit_data_list
                }
               
                return Response(response_data, status=status.HTTP_200_OK)
            except Lead_Opportunity.DoesNotExist:
                return Response({'detail': 'Lead Opportunity not found'}, status=status.HTTP_404_NOT_FOUND)
            except Exception as e:
                return Response({'detail': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            if search and search.lower() != 'null':
                All_View_Employee=permissions_on_the_methods.objects.filter(Emp_No=emp_no,Screen_Name="Pipeline Leads",All_View=True).exists()
                paginator = CustomPagination()
                if All_View_Employee:
                    data = Lead_Opportunity.objects.filter(Q(Lead_Date__icontains=search)| Q(Lead_OPP_Id__icontains=search)| Q(Lead_Name__icontains=search)
                                                           | Q(Customer_Name__icontains=search)| Q(Customer_Address__icontains=search)
                                                           | Q(Contact_Person__icontains=search)| Q(Contact_Phone__icontains=search)
                                                           | Q(Description__icontains=search)| Q(Division__icontains=search)
                                                           | Q(Coustomer_segment__icontains=search)| Q(Project__icontains=search)
                                                           | Q(Type__icontains=search)| Q(Product_Status=search)).values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
                    paginated_queryset = paginator.paginate_queryset(data, request)
                    if paginated_queryset is not None:
                        return paginator.get_paginated_response(paginated_queryset)
                    else:
                        return Response(data, status=status.HTTP_200_OK)

                    # return Response(data, status=status.HTTP_200_OK)
                else:
                    data = Lead_Opportunity.objects.filter(Created_Emp_No=user_emp_no).filter(
                        Q(Lead_Date__icontains=search) |
                        Q(Lead_OPP_Id__icontains=search) |
                        Q(Lead_Name__icontains=search) |
                        Q(Customer_Name__icontains=search) |
                        Q(Customer_Address__icontains=search) |
                        Q(Contact_Person__icontains=search) |
                        Q(Contact_Phone__icontains=search) |
                        Q(Description__icontains=search) |
                        Q(Division__icontains=search) |
                        Q(Coustomer_segment__icontains=search) |
                        Q(Project__icontains=search) |
                        Q(Type__icontains=search) |
                        Q(Product_Status__icontains=search)
                    ).values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
                    paginated_queryset = paginator.paginate_queryset(data, request)
                    if paginated_queryset is not None:
                        return paginator.get_paginated_response(paginated_queryset)
                    else:
                        return Response(data, status=status.HTTP_200_OK)
            else:
                All_View_Employee = permissions_on_the_methods.objects.filter(
                    Emp_No=emp_no, Screen_Name="Pipeline Leads", All_View=True
                ).exists()
                paginator = CustomPagination()

                if All_View_Employee:
                    data = list(
                        Lead_Opportunity.objects.all().values(
                            'Lead_OPP_Id', 'Lead_Name', 'Customer_Name',
                            'Contact_Phone', 'Status', 'Priority_Status', 'Lead_Date'
                        )
                    )
                else:
                    data = list(
                        Lead_Opportunity.objects.filter(Created_Emp_No=user_emp_no).values(
                            'Lead_OPP_Id', 'Lead_Name', 'Customer_Name',
                            'Contact_Phone', 'Status', 'Priority_Status', 'Lead_Date'
                        )
                    )

                lead_ids = [d['Lead_OPP_Id'] for d in data]
                latest_visits = (
                    Updated_Next_Visit_Date.objects.filter(Lead_ID__in=lead_ids)
                    .order_by('Lead_ID', '-id')
                    .values('Lead_ID', 'Next_Visit_Date')
                )

                visit_map = {}
                for v in latest_visits:
                    if v['Lead_ID'] not in visit_map:
                        visit_map[v['Lead_ID']] = v['Next_Visit_Date']

                for d in data:
                    d['sort_date'] = visit_map.get(d['Lead_OPP_Id'], d['Lead_Date'])

                data.sort(key=lambda x: (x['sort_date'] or date.min), reverse=True)

                for d in data:
                    d.pop('Lead_Date', None)
                    d.pop('sort_date', None)

                paginated_queryset = paginator.paginate_queryset(data, request)
                if paginated_queryset is not None:
                    return paginator.get_paginated_response(paginated_queryset)
                else:
                    return Response(data, status=status.HTTP_200_OK)

            # else:
            #     All_View_Employee=permissions_on_the_methods.objects.filter(Emp_No=emp_no,Screen_Name="Pipeline Leads",All_View=True).exists()
            #     paginator = CustomPagination()
            #     if All_View_Employee:
            #         data = Lead_Opportunity.objects.filter().values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
            #         paginated_queryset = paginator.paginate_queryset(data, request)
            #         if paginated_queryset is not None:
            #             return paginator.get_paginated_response(paginated_queryset)
            #         else:
            #             return Response(data, status=status.HTTP_200_OK)

            #         # return Response(data, status=status.HTTP_200_OK)
            #     else:
            #         data = Lead_Opportunity.objects.filter(Created_Emp_No=user_emp_no).values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
            #         paginated_queryset = paginator.paginate_queryset(data, request)
            #         if paginated_queryset is not None:
            #             return paginator.get_paginated_response(paginated_queryset)
            #         else:
            #             return Response(data, status=status.HTTP_200_OK)
        # else:
        #     All_View_Employee=permissions_on_the_methods.objects.filter(Emp_No=emp_no,Screen_Name="Pipeline Leads",All_View=True).exists()
        #     if All_View_Employee:
        #         data = Lead_Opportunity.objects.all().values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
        #         return Response(data, status=status.HTTP_200_OK)
        #     else:
        #         data = Lead_Opportunity.objects.filter(Created_Emp_No=user_emp_no).values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
        #         return Response(data, status=status.HTTP_200_OK)
        # else:
        #     data = Lead_Opportunity.objects.all().values('Lead_OPP_Id','Lead_Name', 'Customer_Name','Contact_Phone','Status','Priority_Status')
        #     return Response(data, status=status.HTTP_200_OK)
    elif request.method=="PATCH":
        lead_opp_id=request.query_params.get('Lead_OPP_Id')
        if lead_opp_id:
            try:
                obj = Lead_Opportunity.objects.get(Lead_OPP_Id=lead_opp_id)
                data = request.data
                serializer = LeadOpportunitySerializer(obj, data=data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            except Lead_Opportunity.DoesNotExist:
                return Response({'error': 'Lead_Opportunity information not found.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'error':'Lead_OPP_Id required in the request.'},status=status.HTTP_404_NOT_FOUND)


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import Assign_Opportunity
from .serializers import AssignOpportunitySerializer


@api_view(['POST', 'GET', 'PATCH'])
def Assign_Opprtunity_View(request):
    if request.method == "POST":
        serializer = AssignOpportunitySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == "GET":
        assign_emp_no = request.query_params.get("Emp_No")
        if assign_emp_no:
            assigned_opportunities = Assign_Opportunity.objects.filter(Assign_Emp_No=assign_emp_no)
            if assigned_opportunities.exists():
                serializer = AssignOpportunitySerializer(assigned_opportunities, many=True)
                return Response(serializer.data, status=status.HTTP_200_OK)
            else:
                return Response({'error': 'No assignments found for the given Emp_No.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            assigned_opportunities = Assign_Opportunity.objects.all()
            serializer = AssignOpportunitySerializer(assigned_opportunities, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == "PATCH":
        assign_emp_no = request.query_params.get('Assign_Emp_No')
        if assign_emp_no:
            try:
                assigned_opportunity = Assign_Opportunity.objects.get(Assign_Emp_No=assign_emp_no)
                serializer = AssignOpportunitySerializer(assigned_opportunity, data=request.data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_200_OK)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            except Assign_Opportunity.DoesNotExist:
                return Response({'error': 'Assignment not found for the given Assign_Emp_No.'}, status=status.HTTP_404_NOT_FOUND)
        else:
            return Response({'error': 'Assign_Emp_No is required in the request.'}, status=status.HTTP_400_BAD_REQUEST)

    return Response({'error': 'Method not allowed.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


# @api_view(['POST','GET'])
# def Assign_Opprtunity_View(request):
#     if request.method=="POST":
#         serializer=AssignOpportunitySerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data,status=status.HTTP_201_CREATED)
#         return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
#     elif request.method=="GET":
#         assign_emp_no=request.query_params.get("Emp_No")
#         if assign_emp_no:
#             try:
#                 Data=Assign_Opportunity.objects.get(Assign_Emp_No=assign_emp_no)
#                 serializer=AssignOpportunitySerializer(Data)
#                 return Response(serializer.data,status=status.HTTP_200_OK)
#             except:
#                 return Response({'error': 'Emp_No required in the request.'}, status=status.HTTP_400_BAD_REQUEST)
#         else:
#             Data=Assign_Opportunity.objects.all()
#             serializer=AssignOpportunitySerializer(Data,many=True)
#             return Response(serializer.data,status=status.HTTP_200_OK)
#     elif request.method=="PATCH":
#         assign_emp_no=request.query_params.get('Assign_Emp_No')
#         if assign_emp_no:
#             try:
#                 obj = Assign_Opportunity.objects.get(Assign_Emp_No=assign_emp_no)
#                 data = request.data
#                 serializer = AssignOpportunitySerializer(obj, data=data, partial=True)
#                 if serializer.is_valid():
#                     serializer.save()
#                     return Response(serializer.data)
#                 return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
#             except Assign_Opportunity.DoesNotExist:
#                return Response({'error':'Assign Information not found.'},status=status.HTTP_400_BAD_REQUEST)
#         else:
#             return Response({'error':'Assign_Emp_No required in the request'},status=status.HTTP_404_NOT_FOUND)


@api_view(['POST','PATCH','GET'])
def AttendanceView(request):
    if request.method == 'POST':
        serializer = AttendanceSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'PATCH':
        emp_no = request.query_params.get('Emp_No')
        date = request.query_params.get('Date')

        if emp_no and date:
            try:
                obj = Attendance.objects.get(Emp_No=emp_no, Date=date)
                serializer = AttendanceSerializer(obj, data=request.data, partial=True)

                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data, status=status.HTTP_200_OK)
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            except Attendance.DoesNotExist:
                return Response({"error": "Attendance record not found"}, status=status.HTTP_404_NOT_FOUND)

        return Response({"error": "Emp_No and Date are required"}, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'GET':
        emp_no = request.query_params.get('Emp_No')
        date = request.query_params.get('Date')

        if emp_no and date:
            try:
                obj = Attendance.objects.get(Emp_No=emp_no,Date=date)
                serializer = AttendanceSerializer(obj)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Attendance.DoesNotExist:
                return Response({"error": "Attendance record not found"}, status=status.HTTP_404_NOT_FOUND)
            
@api_view(['POST','PATCH'])
def Temp_Customer_Billing_View(request):
    if request.method == 'POST':
        serializer = TempCustomerBillingSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=201)
        else:
            return Response(serializer.errors,status=400)


@api_view(['POST','GET','PATCH'])
def Get_Address(request):
    if request.method == 'GET':
        master_address=Master_Customer_Billing.objects.all()
        paginator = CustomPagination()
        paginated_queryset = paginator.paginate_queryset(master_address, request)
        serializer1 = MasterBillingSerializer(paginated_queryset, many=True)
        Temp_address=Temp_Customer_Billing.objects.filter(Status="Pending")
        serializer2 = TempCustomerBillingSerializer(Temp_address, many=True)
        paginated_response = paginator.get_paginated_response(serializer1.data)
        paginated_response.data['Temp_address'] = serializer2.data
        return paginated_response
    # if request.method == 'GET':
    #     master_address=Master_Customer_Billing.objects.all()
    #     serializer1 = MasterBillingSerializer(master_address, many=True)
    #     Temp_address=Temp_Customer_Billing.objects.filter(Status="Pending")
    #     serializer2 = TempCustomerBillingSerializer(Temp_address, many=True)
    #     return Response({'master_address':serializer1.data,'Temp_address':serializer2.data},status=status.HTTP_200_OK)
    
    elif request.method == "POST":
        master_billing_data = request.data.get('master_billing', None)
        matching_address_data = request.data.get('matching_address', None)
        response_data = {
            "master_billing": {},
            "matching_address": {}
        }
        errors = {}
        if master_billing_data:
            customer_code = master_billing_data.get('Customer_Code')
            if customer_code:
                try:
                    master_instance = Master_Customer_Billing.objects.get(Customer_Code=customer_code)
                    master_serializer = MasterBillingSerializer(master_instance, data=master_billing_data, partial=True)
                except Master_Customer_Billing.DoesNotExist:
                    master_serializer = MasterBillingSerializer(data=master_billing_data)
                if master_serializer.is_valid():
                    master_instance = master_serializer.save()
                    response_data['master_billing'] = MasterBillingSerializer(master_instance).data
                else:
                    errors['master_billing_errors'] = master_serializer.errors
            else:
                errors['master_billing_errors'] = {"Customer_Code": "This field is required."}
        if matching_address_data:
            matching_serializer = MatchingCustomerAddressSerializer(data=matching_address_data)
            if matching_serializer.is_valid():
                matching_instance = matching_serializer.save()
                response_data['matching_address'] = MatchingCustomerAddressSerializer(matching_instance).data
            else:
                errors['matching_address_errors'] = matching_serializer.errors
        if errors:
            return Response(errors, status=status.HTTP_400_BAD_REQUEST)
        return Response(response_data, status=status.HTTP_201_CREATED)
    elif request.method == "PATCH":
        customer_code = request.query_params.get('Customer_Code')
        if customer_code:
            try:
                obj = Master_Customer_Billing.objects.get(Customer_Code=customer_code)
                data = request.data
                serializer = MasterBillingSerializer(obj, data=data, partial=True)
                if serializer.is_valid():
                    serializer.save()
                    return Response(serializer.data)
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
            except Master_Customer_Billing.DoesNotExist:
                return Response({'error': 'Master_Customer_Billing information not found.'}, status=status.HTTP_404_NOT_FOUND)
    else:
        return Response({'error': 'Invalid request method.'}, status=status.HTTP_405_METHOD_NOT_ALLOWED)


@api_view(['POST'])
def Master_Address_Post(request):
    if request.method == 'POST':
        try:
            data=request.data
            serializer = MasterBillingSerializer(data=data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_201_CREATED)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"error": "An unexpected error occurred.", "details": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)




@api_view(['GET'])
def Search_Master_Address(request):
    search = request.query_params.get('Search','')
    if request.method == 'GET':
        try:
            results=Master_Customer_Billing.objects.filter(Q(Customer_Name__icontains=search)|Q(Customer_Code__icontains=search)|Q(Sub_Code__icontains=search)|Q(Address1__icontains=search)
                                                       |Q(City__icontains=search)|Q(Pin_Code__icontains=search)|Q(State__icontains=search)|Q(Business_Type__icontains=search)|Q(pan_number__icontains=search)
                                                       |Q(gst__icontains=search)|Q(email__icontains=search)|Q(Contact_Number__icontains=search)|Q(Contact_Person__icontains=search)
                                                       |Q(Country__icontains=search)|Q(Contact_Person2__icontains=search)|Q(Contact_Number2__icontains=search))
            serializer=MasterBillingSerializer(results,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": "An unexpected error occurred.", "details": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

@api_view(['GET'])
def search_address(request):
    search = request.query_params.get('Search')
    if search is None or search.strip() == "":
        result1 = Master_Customer_Billing.objects.all()
        serializer1 = MasterBillingSerializer(result1, many=True)
        result2 = Temp_Customer_Billing.objects.all().exclude(Status='Pending')
        serializer2 = TempCustomerBillingSerializer(result2, many=True)
        combined_data = serializer1.data + serializer2.data
        return Response(combined_data, status=status.HTTP_200_OK)
    results = Master_Customer_Billing.objects.filter(
        Q(Customer_Name__icontains=search) |
        Q(Customer_Code__icontains=search) |
        Q(Sub_Code__icontains=search) |
        Q(Address1__icontains=search) |
        Q(City__icontains=search) |
        Q(Pin_Code__icontains=search) |
        Q(State__icontains=search) |
        Q(Business_Type__icontains=search) |
        Q(pan_number__icontains=search) |
        Q(gst__icontains=search) |
        Q(email__icontains=search) |
        Q(Contact_Number__icontains=search) |
        Q(Contact_Person__icontains=search) |
        Q(Country__icontains=search) |
        Q(Contact_Number2__icontains=search) |
        Q(Contact_Person2__icontains=search)
    )
    if not results.exists():
        temp_results = Temp_Customer_Billing.objects.filter(
            Q(Customer_Name__icontains=search) |
            Q(Customer_Code__icontains=search) |
            Q(Sub_Code__icontains=search) |
            Q(Address1__icontains=search) |
            Q(City__icontains=search) |
            Q(Pin_Code__icontains=search) |
            Q(State__icontains=search) |
            Q(Business_Type__icontains=search) |
            Q(pan_number__icontains=search) |
            Q(gst__icontains=search) |
            Q(email__icontains=search) |
            Q(Contact_Number__icontains=search) |
            Q(Contact_Person__icontains=search) |
            Q(Country__icontains=search) |
            Q(District__icontains=search)
        )
        serializer = TempCustomerBillingSerializer(temp_results, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    serializer = MasterBillingSerializer(results, many=True)
    return Response(serializer.data, status=status.HTTP_200_OK)

@api_view(['GET'])
def get_customer(request):
    customer_name=request.query_params.get('Customer_Name')
    if customer_name:
        Customer_Data=Master_Customer_Billing.objects.filter(Customer_Name=customer_name)
        if not Customer_Data.exists():
            Temp_Customer_Data=Temp_Customer_Billing.objects.filter(Customer_Name=customer_name)
            serializer=TempCustomerBillingSerializer(Temp_Customer_Data,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        serializer=MasterBillingSerializer(Customer_Data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    return Response({"Error":"Customer_Name parameter is required"},status=status.HTTP_400_BAD_REQUEST)

def generate_document_no(branch, division, date):
    
    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_document_no = (
        Parent_Quotation.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Document_No'))
    )


    if latest_document_no['max_count']:
        numeric_part = latest_document_no['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'

    document_no = f'Q{division_code}{branch_code}{academic_year}{formatted_count}'

    return document_no




@api_view(['POST','GET'])
def Parent_Quotaion_View(request):
    if request.method == 'POST':
        parent_data = request.data.get('parent_quotation')
        parts_data = request.data.get('parts_parent')

        parent_serializer = ParentQuotationSerializer(data=parent_data)

        if parent_serializer.is_valid():
            try:
                with transaction.atomic(): 
                    parent_instance = parent_serializer.save()
                    parent_instance.Document_No = generate_document_no(
                        branch=parent_instance.Branch,
                        division=parent_instance.Division,
                        date=parent_instance.Document_Date
                    )
                    parent_instance.save()  

                    parts_errors = []
                    for part in parts_data:
                        part['Document_No'] = parent_instance.Document_No  
                        parts_serializer = PartsParentSerializer(data=part)
                        if parts_serializer.is_valid():
                            parts_serializer.save()
                        else:
                            parts_errors.append(parts_serializer.errors)

                    if parts_errors:
                        raise ValueError("Parts validation failed")

                    return Response({
                        "parent_quotation": parent_serializer.data,
                        "parts_parent": [part for part in parts_data]
                    }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({"error": "Transaction failed. Rolling back.", "details": str(e)}, status=status.HTTP_400_BAD_REQUEST)

        return Response({"parent_quotation_errors": parent_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    # elif request.method == 'GET':
    #     document_no = request.query_params.get('Document_No')
    #     pre_document_no = request.query_params.get('Previous_Document_No')
    #     branch=request.query_params.get('Branch')
    #     division=request.query_params.get('Division')
    #     if document_no:
    #         try:
    #             objs1=Parent_Quotation.objects.get(Document_No=document_no)
    #             serializer1=ParentQuotationSerializer(objs1)

    #             objs2=Parts_Parent.objects.filter(Document_No=document_no)
    #             serializer2=PartsParentSerializer(objs2,many=True)
    #             records=Parts_Parent.objects.filter(Document_No=document_no)
    #             summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
    #                                             Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
    #                                             CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
    #                                             Total_Amount=Sum('Total_Amount'))
    #             grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
    #             grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
    #             grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
    #             grouped_cgst_list = list(grouped_cgst_data)
    #             grouped_sgst_list = list(grouped_sgst_data)
    #             grouped_igst_list = list(grouped_igst_data)
    #             parts_data = serializer2.data
    #             updated_parts_data = [
    #                 {
    #                     **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
    #                     **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
    #                 }
    #                 for item in parts_data
    #             ]
    #             Totals={
    #                 "SUM":summed_data,
    #                 "Grouped_CGST":grouped_cgst_list,
    #                 "Grouped_SGST":grouped_sgst_list,
    #                 "Grouped_IGST":grouped_igst_list
    #             }
    #             Quotation_Data={
    #                 "Parent_Quotation":serializer1.data,
    #                 "Parts":updated_parts_data,
    #                 "Total":Totals
    #             }
    #             return Response(Quotation_Data)
    #         except Parent_Quotation.DoesNotExist:
    #             return Response({"error":'Parent_Quotation  Info for the specified Emp_No does not exist.'},status=404)
    elif request.method == 'GET':
        document_no = request.query_params.get('Document_No')
        pre_document_no = request.query_params.get('Previous_Document_No')
        branch=request.query_params.get('Branch')
        division=request.query_params.get('Division')
        if document_no:
            try:
                objs1=Parent_Quotation.objects.get(Document_No=document_no)
                serializer1=ParentQuotationSerializer(objs1)
                serializer1_data=serializer1.data.copy()
                branch_name = serializer1_data.get('Branch')
                try:
                    branch_obj = Master_Branch.objects.get(Branch_Name=branch_name)
                    serializer1_data['company_address_line1']=branch_obj.Branch_Address
                    serializer1_data['company_city']=branch_obj.Branch_City
                    serializer1_data['company_gstin']=branch_obj.Branch_GSTIN
                    serializer1_data['company_email']=branch_obj.Branch_Contact_Email
                    serializer1_data['documentType']="Quotation"
                    serializer1_data['company_pan']=branch_obj.Branch_PAN_No
                    serializer1_data['bank_name']=branch_obj.Branch_Bank_Name
                    serializer1_data['bank_account_number']=branch_obj.Branch_Bank_Account_No
                    serializer1_data['bank_branch']=branch_obj.Branch_Bank_Branch
                    serializer1_data['bank_ifsc']=branch_obj.Branch_Bank_IFSC_Code
                except Master_Branch.DoesNotExist:
                    serializer1_data['company_address_line1']=None
                    serializer1_data['company_city']=None
                    serializer1_data['company_gstin']=None
                    serializer1_data['company_email']=None
                    serializer1_data['documentType']=None
                    serializer1_data['company_pan']=None
                    serializer1_data['bank_name']=None
                    serializer1_data['bank_account_number']=None
                    serializer1_data['bank_branch']=None
                    serializer1_data['bank_ifsc']=None
                terms_condition_text = serializer1_data.get("Terms_Condition", "").strip()
                split_terms = re.split(r'(?=\d+\.\s)', terms_condition_text)
                terms_list = []

                for term in split_terms:
                    term = term.strip()
                    if term:
                        match = re.match(r'^\d+\.\s*(.*)', term)
                        if match:
                            content = match.group(1)
                            terms_list.append(content)

                serializer1_data["Terms_Condition"] = terms_list
                customer_gst = serializer1_data.get('Customer_Gst','')
                consignee_gst = serializer1_data.get('Consignee_Gst','')
                serializer1_data['Customer_State_Code'] = customer_gst[:2] if customer_gst else None
                serializer1_data['Consignee_State_Code'] = consignee_gst[:2] if consignee_gst else None
                serializer1_data['Company_code'] = branch_obj.Branch_GSTIN[:2] if branch_obj.Branch_GSTIN else None 
                sales_executive = serializer1_data.get('Sales_Executive')
                if sales_executive:
                    sales_executive_ph_no = office_details_emp.objects.filter(Emp_Name=sales_executive).values_list('Work_Mobile_Number',flat=True).first()
                serializer1_data['Sales_Executive_Work_Mob']=sales_executive_ph_no
                objs2=Parts_Parent.objects.filter(Document_No=document_no)
                serializer2=PartsParentSerializer(objs2,many=True)
                records=Parts_Parent.objects.filter(Document_No=document_no)
                summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
                                                Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
                                                CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
                                                Total_Amount=Sum('Total_Amount'))
                grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
                grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
                grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
                grouped_cgst_list = list(grouped_cgst_data)
                grouped_sgst_list = list(grouped_sgst_data)
                grouped_igst_list = list(grouped_igst_data)
                parts_data = serializer2.data
                # updated_parts_data = [
                #     {
                #         **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                #         **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                #     }
                #     for item in parts_data
                # ]
                updated_parts_data = []
                for item in parts_data:
                    cgst_amount = item.get('CGST_Amount', 0) or 0
                    sgst_amount = item.get('SGST_Amount', 0) or 0
                    igst_amount = item.get('IGST_Amount', 0) or 0
                    cgst = item.get('CGST', 0) or 0
                    sgst = item.get('SGST', 0) or 0
                    igst = item.get('IGST', 0) or 0

                    if cgst_amount != 0 or sgst_amount != 0:
                        gst = cgst + sgst
                    elif igst_amount != 0:
                        gst = igst
                    else:
                        gst = 0

                    updated_item = {
                        **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                        **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                        "GST": gst
                    }
                    updated_parts_data.append(updated_item)
                Totals={
                    "SUM":summed_data,
                    "Grouped_CGST":grouped_cgst_list,
                    "Grouped_SGST":grouped_sgst_list,
                    "Grouped_IGST":grouped_igst_list
                }
                Quotation_Data={
                    "Parent_Quotation":serializer1_data,
                    "Parts":updated_parts_data,
                    "Total":Totals
                }
                return Response(Quotation_Data)
            except Parent_Quotation.DoesNotExist:
                return Response({"error":'Parent_Quotation  Info for the specified Emp_No does not exist.'},status=404)
        if pre_document_no:
            try:
                objs1 = Parent_Quotation_History.objects.filter(Document_No=pre_document_no)
                objs2 = PartsParentHistory.objects.filter(Document_No=pre_document_no)
                objs3 = Parent_Quotation.objects.filter(Document_No=pre_document_no)
                objs4 = Parts_Parent.objects.filter(Document_No=pre_document_no)
                
                serializer1 = PartsHistorySerializer(objs1, many=True)
                serializer2 = PartsHistorySerializer(objs2, many=True)
                serializer3 = ParentQuotationSerializer(objs3, many=True)
                serializer4 = PartsParentSerializer(objs4, many=True)
                
                grouped_data = defaultdict(lambda: {"Parent_Quotation_History": [], "Parts_History": []})
                
                for item in serializer1.data:
                    version = item.get("Version", "Unknown")
                    grouped_data[version]["Parent_Quotation_History"].append(item)
                
                for item in serializer2.data:
                    version = item.get("Version", "Unknown")
                    grouped_data[version]["Parts_History"].append(item)
                
                for item in serializer3.data:
                    version = item.get("Version", "Unknown")
                    grouped_data[version]["Parent_Quotation_History"].append(item)
                
                for item in serializer4.data:
                    version = item.get("Version", "Unknown")
                    grouped_data[version]["Parts_History"].append(item)
                history_data = [
                    {version: data} for version, data in grouped_data.items()

                ]
                
                return Response(history_data, status=status.HTTP_200_OK)
            
            except PartsParentHistory.DoesNotExist:
                return Response({"error": "No previous parts history available for the given document number."},status=status.HTTP_404_NOT_FOUND)
        else:
            try:
                objs = Parent_Quotation.objects.filter(Division=division,Branch=branch)
                document_nos = objs.values_list('Document_No', flat=True)
                parts_objs = Parts_Parent.objects.filter(Document_No__in=document_nos)
                convert_to_lso_values = parts_objs.values('Document_No', 'Convert_To_Lso')
                convert_to_lso_dict = {item['Document_No']: item['Convert_To_Lso'] for item in convert_to_lso_values}
                paginator = CustomPagination()
                paginated_queryset = paginator.paginate_queryset(objs, request)
                serialized_parent_data = ParentQuotationSerializer(paginated_queryset, many=True)
                # serialized_parent_data = ParentQuotationSerializer(objs, many=True)
                for parent_item in serialized_parent_data.data:
                    document_no = parent_item.get('Document_No')
                    if document_no in convert_to_lso_dict:
                        parent_item['Convert_To_Lso'] = convert_to_lso_dict[document_no]
                    else:
                        parent_item['Convert_To_Lso'] = None 
                return paginator.get_paginated_response(serialized_parent_data.data)
                # return Response(serialized_parent_data.data, status=status.HTTP_200_OK)
            except Parent_Quotation.DoesNotExist:
                return Response({'error': 'Parent_Quotation info does not exist.'}, status=404)
            
def parse_dates(data, date_fields):
    for field in date_fields:
        if field in data and isinstance(data[field], str):
            try:
                data[field] = datetime.strptime(data[field], "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Invalid date format for field '{field}'. Expected 'YYYY-MM-DD'.")
    return data

@api_view(['PATCH'])
def update_parent_quotation(request):
    document_no = request.query_params.get('Document_No')
    if not document_no:
        return Response({"error": "Document_No is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        new_parent_data = request.data.get('Parent_Quotation', {})
        new_parts_data = request.data.get('Parts', [])
        parent_date_fields = ["Document_Date", "Customer_Enq_Date", "Sales_Enq_Date", "Validity_Period_Date", "Dms_Ticket_Date"]
        new_parent_data = parse_dates(new_parent_data, parent_date_fields)
        part_date_fields = ["Document_Date", "Part_Date"]
        for part in new_parts_data:
            part = parse_dates(part, part_date_fields)
        try:
            existing_parent = Parent_Quotation.objects.get(Document_No=document_no)
            previous_parent_data = {
                field.name: getattr(existing_parent, field.name)
                for field in Parent_Quotation._meta.fields
                if field.name != "id" and field.editable
            }
            Parent_Quotation_History.objects.create(**previous_parent_data)
            for key, value in new_parent_data.items():
                setattr(existing_parent, key, value)
            existing_parent.save()
        except Parent_Quotation.DoesNotExist:
            return Response({"error": "Parent_Quotation does not exist"}, status=status.HTTP_404_NOT_FOUND)
        existing_parts = Parts_Parent.objects.filter(Document_No=document_no)
        for part in existing_parts:
            previous_part_data = {
                field.name: getattr(part, field.name)
                for field in Parts_Parent._meta.fields
                if field.name != "id" and field.editable
            }
            PartsParentHistory.objects.create(**previous_part_data)
        existing_parts.delete()
        for part_data in new_parts_data:
            part_data["Serial_No"] = generate_serial_no(document_no)
            Parts_Parent.objects.create(**part_data)
        update_version(Parent_Quotation, document_no)
        update_version(Parts_Parent, document_no)
        response_data = {
            "Parent_Quotation": new_parent_data,
            "Parts": [part for part in new_parts_data]
        }
        return Response(response_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

def generate_serial_no(document_no):
    count = Parts_Parent.objects.filter(Document_No=document_no).count() + 1
    return f"{count}-{document_no}"

def update_version(model, document_no):
    history_model = None
    if model == Parent_Quotation:
        history_model = Parent_Quotation_History
    elif model == Parts_Parent:
        history_model = PartsParentHistory
    latest_history_version = history_model.objects.filter(Document_No=document_no).order_by('-Version').first()
    
    if latest_history_version:
        current_version_number = int(latest_history_version.Version[1:])
        new_version = f"v{current_version_number + 1}"
    else:
        new_version = "v1"
    instances = model.objects.filter(Document_No=document_no)
    instances.update(Version=new_version)


document_no_tracker = {}
@api_view(['GET'])
def Get_Part_No(request):
    is_igst=request.query_params.get('Is_Igst')
    part_no = request.query_params.get('Part_No')
    document_date = request.query_params.get('Document_Date')
    part_date = request.query_params.get('Part_Date')
    document_no = request.query_params.get('Document_No')
    quantity = request.query_params.get('Quantity')
    discount = request.query_params.get('Discount')
    rate_difference = request.query_params.get('Rate_Difference')
    if not part_no:
        data = Master_Parts_Data.objects.values_list('Part_No', flat=True).distinct()
        return Response(data, status=status.HTTP_200_OK)
    if not document_no:
        return Response({"error": "Document_No is required."}, status=status.HTTP_400_BAD_REQUEST)

    if document_no not in document_no_tracker:
        document_no_tracker[document_no] = 1 
    else:
        document_no_tracker[document_no] += 1

    randint={}
    response_document_no = f"{document_no}-{document_no_tracker[document_no]}"
    randint['integer']=response_document_no
    if part_no:
        try:
            effective_date = part_date if part_date and part_date.lower() not in ["null", "undefined"] else document_date

            if not effective_date:
                return Response({"error": "Part_Date or Document_Date must be provided."}, status=status.HTTP_400_BAD_REQUEST)

            part_data = Master_Parts_Data.objects.filter(
                Part_No=part_no,
                Selling_From_Date__lte=effective_date,
                Selling_To_Date__gte=effective_date
            ).union(
                Master_Parts_Data.objects.filter(
                    Part_No=part_no,
                    Selling_From_Date__lte=effective_date,
                    Selling_To_Date__isnull=True
                )
            ).last()

            if not part_data:
                return Response({"error": "No data found for the given Part_No and date range."}, status=status.HTTP_404_NOT_FOUND)

            serialized_data = MasterPartsDataSerializer(part_data)
            serialized_dict = dict(serialized_data.data)
            serialized_dict['Units'] = serialized_dict.pop('Basic_Unit', None)
            serialized_dict['Cess'] = serialized_dict.pop('CESS', None)
            
            sgst = float(serialized_data.data['Selling_SGST']) if serialized_data.data['Selling_SGST'] else 0
            cgst = float(serialized_data.data['Selling_CGST']) if serialized_data.data['Selling_CGST'] else 0
            igst = float(serialized_data.data['Selling_IGST']) if serialized_data.data['Selling_IGST'] else 0
            selling_price = float(serialized_data.data['Selling_Price']) if serialized_data.data['Selling_Price'] else 0
            quan = float(quantity) if quantity else 0
            disc = float(discount) if discount else 0
            rat_diff = float(rate_difference) if rate_difference else 0
            response_data = {}
            Rate = selling_price + rat_diff
            Gross = Rate * quan
            Discount_Amount = (Gross * disc) / 100
            Taxable_Value = Gross - Discount_Amount
            response_data['Rate'] = Rate
            response_data['Gross'] = Gross
            response_data['Discount_Amount'] = Discount_Amount
            response_data['Taxable_Value'] = Taxable_Value
            Tax_Percentage = 0
            if is_igst:
                if is_igst == 'Yes':
                    Tax_Percentage = igst
                    response_data['is_igst'] = is_igst
                    response_data['IGST']= igst
                    response_data['SGST'] = 0
                    response_data['CGST'] = 0
                else:
                    Tax_Percentage = sgst + cgst
                    response_data['is_igst'] = is_igst
                    response_data['SGST'] = sgst
                    response_data['CGST'] = cgst
                    response_data['IGST'] = 0
                response_data['Tax_Percentage'] = Tax_Percentage
            if Tax_Percentage:
                CGST_Amount = (Taxable_Value * cgst) / 100
                SGST_Amount = (Taxable_Value * sgst) / 100
                IGST_Amount = (Taxable_Value * igst) / 100
                Tax_Amount = (Taxable_Value * Tax_Percentage) / 100
                Total_Amount = Tax_Amount + Taxable_Value
                
                if is_igst == 'Yes':
                    response_data['IGST_Amount'] = IGST_Amount
                    response_data['CGST_Amount'] = 0
                    response_data['SGST_Amount'] = 0
                else:
                    response_data['CGST_Amount'] = CGST_Amount
                    response_data['SGST_Amount'] = SGST_Amount
                    response_data['IGST_Amount'] = 0
                response_data['Tax_Amount']=Tax_Amount
                response_data['Total_Amount']=Total_Amount
            Ltrs=serialized_data.data['ltrs']*quan
            response_data['Ltrs']=Ltrs
            response_data['document_date']=document_date
            # response_data['Part_Date']=document_date
            response_data['Part_Date'] = None if not part_date or part_date.lower() in ["null", "undefined"] else part_date
            # combine_data = {**serialized_data.data, **response_data, **randint}
            combine_data = {**serialized_dict, **response_data, **randint}

            data = {
                "Part_Data": combine_data
            }
            return Response(data, status=status.HTTP_200_OK)
        except Master_Parts_Data.DoesNotExist:
            return Response({"error": "Part not found."}, status=status.HTTP_404_NOT_FOUND)

@api_view(['GET'])
def generate_document_number(request):
    date_str = request.GET.get("Date")
    branch = request.GET.get("Branch")
    division = request.GET.get("Division")
    if not date_str or not branch or not division:
        return Response({"error": "Missing required parameters: Date, Branch, or Division."}, status=400)
    try:
        date_obj = datetime.strptime(date_str, "%Y-%m-%d").date()
    except ValueError:
        return Response({"error": "Invalid date format. Expected YYYY-MM-DD."}, status=400)
    if date_obj.month >= 4:
        academic_year = int(f'{date_obj.year % 100}{(date_obj.year + 1) % 100}')
    else:
        academic_year = int(f'{(date_obj.year - 1) % 100}{date_obj.year % 100}')
    try:
        branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
        branch_code = branch_code_obj.Branch
    except Master_Branch.DoesNotExist:
        return Response({"error": f"Branch '{branch}' not found in Master_Branch."}, status=404)
    try:
        division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
        division_code = division_code_obj.Division_Code
    except Master_Company_Division.DoesNotExist:
        return Response({"error": f"Division '{division}' not found in Master_Company_Division."}, status=404)
    count = (Parent_Quotation.objects.filter(Academic_Year=academic_year).aggregate(Max('Document_No'))['Document_No__max'])
    if count:
        last_number = int(count[-4:])  
        next_number = f'{last_number + 1:04}'
    else:
        next_number = '0001'
    document_no = f'GQ{division_code}{branch_code}{academic_year}{next_number}'

    return Response({"Document_No": document_no}, status=200)


import random
from datetime import date

daily_unique_numbers = {}

unique_numbers=set()
@api_view(['GET'])
def generate_unique_random_number(request):
    while True:
        random_number = random.randint(1,10**18)
        unique_number = f"quote-{random_number}"
        if unique_number not in unique_numbers:
            unique_numbers.add(unique_number)
            break
    return Response({"unique_random_number":unique_number},status=status.HTTP_200_OK)



@api_view(['POST', 'GET' , 'DELETE'])
def Temp_Parts_Data(request):
    if request.method == 'POST':
        quote_no = request.data.get('Temp_quote_Number')
        item_no = request.data.get('item_no')
        temp_id = request.data.get('temp_id')
        if not quote_no or not item_no or not temp_id:
            return Response({"Error": "quote_no,itemno and temp_id are required fields"},status=status.HTTP_400_BAD_REQUEST)
        existing_record = Temp_Parts.objects.filter(Temp_quote_Number=quote_no, item_no=item_no).first()
        if existing_record:
            serializer = TempPartsSerializers(existing_record, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        else:
            serializer = TempPartsSerializers(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'GET':
        quote_no = request.query_params.get('Quote_No')
        if not quote_no:
            return Response({"Error": "Quote_No is required as a query parameter"}, status=status.HTTP_400_BAD_REQUEST)
        records = Temp_Parts.objects.filter(Temp_quote_Number=quote_no)
        if not records.exists():
            return Response({"Error": "No records found for the provided Quote_No"}, status=status.HTTP_404_NOT_FOUND)
        summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
                                        Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
                                        CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
                                        Total_Amount=Sum('Total_Amount'))
        grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
        grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
        grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
        grouped_cgst_list = list(grouped_cgst_data)
        grouped_sgst_list = list(grouped_sgst_data)
        grouped_igst_list = list(grouped_igst_data)
        return Response({"Quote_No": quote_no, "Summed_Data": summed_data,"Grouped_CGST":grouped_cgst_list,"Grouped_SGST":grouped_sgst_list,"Grouped_IGST":grouped_igst_list}, status=status.HTTP_200_OK)
    elif request.method == "DELETE":
        quote_no = request.query_params.get('Quote_No')
        temp_id = request.query_params.get('temp_id')
        if not quote_no:
            return Response({"Error": "Quote_No is required as a query parameter"}, status=status.HTTP_400_BAD_REQUEST)
        quote_data=Temp_Parts.objects.filter(temp_id=temp_id,Temp_quote_Number=quote_no)
        if not quote_data.exists():
            return Response({"Error": "No records found for the provided Quote_No"}, status=status.HTTP_400_BAD_REQUEST)
        quote_data.delete()
        return Response({"message": "Record deleted successfully"}, status=status.HTTP_200_OK)
    return Response({"Error": "Invalid Method"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET','POST','PATCH'])
def Terms_Conditions(request):
    if request.method == 'POST':
        serializer=MasterTermsConditionsSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'PATCH':
        serializer=MasterTermsConditionsSerializer(data=request.data,partial=True) 
        if serializer.is_valid():   
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'GET':
        division=request.query_params.get('Division')
        company=request.query_params.get('Company')
        voucher_type=request.query_params.get('Voucher_Type')
        template_name=request.query_params.get('Template_Name')
        if division and company and voucher_type and template_name:
            terms1 = Master_Terms_Conditions.objects.filter(Division=division,Template_Name=template_name,Company=company,Voucher_Type=voucher_type).exclude(Template_Name="Notepad").values('Terms_Conditions')
            return Response(terms1, status=status.HTTP_200_OK)
        elif division and company and voucher_type:
            terms2 = Master_Terms_Conditions.objects.filter(Division=division, Company=company, Voucher_Type=voucher_type).values_list('Template_Name', flat=True).distinct()
            template_names = list(terms2)
            return Response(template_names, status=status.HTTP_200_OK)
        else:
            return Response({'Error':'Parametrs are required'},status=status.HTTP_400_BAD_REQUEST)




@api_view(['GET'])
def get_Quotation_No(request):
    search = request.query_params.get('Search')
    if search is not None:
        results=Parent_Quotation.objects.filter(Document_No__icontains=search).values_list('Document_No')
        response=list(results)
        return Response(response,status=status.HTTP_200_OK)
    elif search is None:
        result1=list(Parent_Quotation.objects.values_list('Document_No',flat=True))
        return Response(result1,status=status.HTTP_200_OK)
    return Response({"Error":"Search Parameter is required"},status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
def Quotation_History(request):
    pre_document_no=request.query_params.get('Document_No')
    if pre_document_no:
        try:
            objs1 = Parent_Quotation_History.objects.filter(Document_No=pre_document_no)
            objs2 = PartsParentHistory.objects.filter(Document_No=pre_document_no)
            objs3 = Parent_Quotation.objects.filter(Document_No=pre_document_no)
            objs4 = Parts_Parent.objects.filter(Document_No=pre_document_no)
            
            serializer1 = ParentQuotationHistorySerializers(objs1, many=True)
            serializer2 = PartsHistorySerializer(objs2, many=True)
            serializer3 = ParentQuotationSerializer(objs3, many=True)
            serializer4 = PartsParentSerializer(objs4, many=True)
            

            grouped_data = defaultdict(lambda: {"Parent_Quotation_History": [], "Parts_History": []})
            
    
            for item in serializer1.data:
                version = item.get("Version", "Unknown")
                grouped_data[version]["Parent_Quotation_History"].append(item)
            
            for item in serializer2.data:
                version = item.get("Version", "Unknown")
                grouped_data[version]["Parts_History"].append(item)
            
            for item in serializer3.data:
                version = item.get("Version", "Unknown")
                grouped_data[version]["Parent_Quotation_History"].append(item)
            
            for item in serializer4.data:
                version = item.get("Version", "Unknown")
                grouped_data[version]["Parts_History"].append(item)
            
            response_data = {
                "Document_No": pre_document_no,
                "Versions": {
                    version: data for version, data in grouped_data.items()
                }
            }
            
            return Response(response_data, status=status.HTTP_200_OK)
        
        except PartsParentHistory.DoesNotExist:return Response({"error": "No previous parts history available for the given document number."},status=status.HTTP_404_NOT_FOUND)
    else:
        try:

            objs1 = Parent_Quotation_History.objects.all()
            objs2 = PartsParentHistory.objects.all()
            objs3 = Parent_Quotation.objects.all()
            objs4 = Parts_Parent.objects.all()

            serializer1 = ParentQuotationHistorySerializers(objs1, many=True)
            serializer2 = PartsHistorySerializer(objs2, many=True)
            serializer3 = ParentQuotationSerializer(objs3, many=True)
            serializer4 = PartsParentSerializer(objs4, many=True)
            

            grouped_data = defaultdict(lambda: defaultdict(lambda: {"Parent_Quotation_History": [], "Parts_History": []}))
            

            for item in serializer1.data:
                document_no = item.get("Document_No", "Unknown")
                version = item.get("Version", "Unknown")
                grouped_data[document_no][version]["Parent_Quotation_History"].append(item)
            
            for item in serializer2.data:
                document_no = item.get("Document_No", "Unknown")
                version = item.get("Version", "Unknown")
                grouped_data[document_no][version]["Parts_History"].append(item)
            
            for item in serializer3.data:
                document_no = item.get("Document_No", "Unknown")
                version = item.get("Version", "Unknown")
                grouped_data[document_no][version]["Parent_Quotation_History"].append(item)
            
            for item in serializer4.data:
                document_no = item.get("Document_No", "Unknown")
                version = item.get("Version", "Unknown")
                grouped_data[document_no][version]["Parts_History"].append(item)
            
            response_data = []
            for document_no, versions in grouped_data.items():
                response_data.append({
                    "Document_No": document_no,
                    "Versions": {
                        version: data for version, data in versions.items()
                    }
                })
            
            return Response(response_data, status=status.HTTP_200_OK)
        
        except PartsParentHistory.DoesNotExist:return Response({"error": "No parts history data available."},status=status.HTTP_404_NOT_FOUND)



@api_view(['GET'])
def Get_Parts_Doc(request):
    document_no=request.query_params.get("Document_No")
    try:
        obj=Parts_Parent.objects.filter(Document_No=document_no)
        serializer=PartsParentSerializer(obj,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)
    except Parts_Parent.DoesNotExist:
        return Response({"error": "No parts data available"},status=status.HTTP_404_NOT_FOUND)

@api_view(['PATCH'])
def Patch_Line_Item(request):
    document_no = request.query_params.get("Document_No")
    if not document_no:
        return Response({"error": "Document_No parameter is required."}, status=status.HTTP_400_BAD_REQUEST)
    objects = Parts_Parent.objects.filter(Document_No=document_no)
    if not objects.exists():
        return Response({"error": "No records found with the given Document_No."}, status=status.HTTP_404_NOT_FOUND)
    response_data = []
    for obj in objects:
        serializer = PartsParentSerializer(obj, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            response_data.append(serializer.data)
        else:
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    return Response(response_data, status=status.HTTP_200_OK)


from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist

@api_view(['GET'])
def Quotation_Get(request):
    document_no = request.query_params.get('Document_No')
    
    if document_no:
        try:
            quotation_parent = Parent_Quotation.objects.get(Document_No=document_no)
            serializer1 = ParentQuotationSerializer(quotation_parent)
            quotation_parts = Parts_Parent.objects.filter(Document_No=document_no)
            serializer2 = PartsParentSerializer(quotation_parts, many=True)
            billing_customer_code = serializer1.data.get('Customer_Code')
            consignee_customer_code = serializer1.data.get('Consignee_Customer_Code')
            try:
                quotation_billing_customer = Master_Customer_Billing.objects.get(Customer_Code=billing_customer_code)
                serializer3 = MasterBillingSerializer(quotation_billing_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error": f"Billing Customer with Customer_Code {billing_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            try:
                quotation_consignee_customer = Master_Customer_Billing.objects.get(Customer_Code=consignee_customer_code)
                serializer4 = MasterBillingSerializer(quotation_consignee_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error": f"Consignee Customer with Customer_Code {consignee_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            filtered_parts=[]
            for part in serializer2.data:
                part_no = part['item']
                serial_no = part['Serial_No']
                balance_data = Quotation_Balance_Quantity.objects.filter(Quotation_No=document_no, Part_No=part_no, Serial_No=serial_no).first()
                if balance_data and balance_data.Quotation_Balance_Quantity != 0:
                    quantity = balance_data.Quotation_Balance_Quantity - balance_data.Lso
                    if quantity >0:
                        part['Quantity'] = quantity
                        filtered_parts.append(part)
                # if balance_data and balance_data.Quotation_Balance_Quantity != 0:
                #     part['Quantity'] = (balance_data.Quotation_Balance_Quantity - balance_data.Lso)
            return Response({
                "Parent_Quotation": serializer1.data,
                "Parts": filtered_parts,
                "Billing_Customer": serializer3.data,
                "Consignee_Customer": serializer4.data,
            })
        except Parent_Quotation.DoesNotExist:
            return Response({"error": "Quotation Parent not found"}, status=status.HTTP_404_NOT_FOUND)
    else:
        quotation_parent = Parent_Quotation.objects.all()
        serializer1 = ParentQuotationSerializer(quotation_parent, many=True)
        return Response(serializer1.data, status=status.HTTP_200_OK)


def generate_lso_serial_no(lso_number):
    count = Lso_Parts.objects.filter(Lso_Number=lso_number).count() + 1
    return f"{count}-{lso_number}"

from rest_framework.parsers import MultiPartParser, FormParser
import json

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def Lso_Post(request):
    if request.method == 'POST':
        Lso_parent_data = {
            key: value for key, value in request.data.items() if key != 'Lso_parts_parent'
        }
        Lso_parts_data = request.data.getlist('Lso_parts_parent')
        Lso_parent_serializer = LSOParentSerializer(data=Lso_parent_data)

        if Lso_parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = Lso_parent_serializer.save()
                    parent_instance.Lso_Number = generate_lso_number(
                        branch=parent_instance.Branch,
                        division=parent_instance.Division,
                        date=parent_instance.Lso_Date
                    )
                    parent_instance.save()
                    parts_errors = []
                    saved_parts = []

                    for part in Lso_parts_data:
                        try:
                            part_data = json.loads(part)
                            part_data['Document_No'] = parent_instance.Document_No
                            part_data['Lso_Number'] = parent_instance.Lso_Number
                            part_data['Lso_Serial_No'] = generate_lso_serial_no(parent_instance.Lso_Number)
                            Lso_parts_serializer = LSOPartSerializer(data=part_data)
                            if Lso_parts_serializer.is_valid():
                                saved_parts.append(Lso_parts_serializer.save())
                            else:
                                parts_errors.append(Lso_parts_serializer.errors)
                        except json.JSONDecodeError as e:
                            parts_errors.append({"error": f"Invalid JSON: {str(e)}"})

                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)

                    return Response({
                        "Lso_parent_quotation": LSOParentSerializer(parent_instance).data,
                        "Lso_parts_parent": [LSOPartSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)

            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "parent_quotation_errors": Lso_parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


def generate_lso_number(branch, division, date):
    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""


    latest_lso_number = (
        Lso_Parent.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Lso_Number'))
    )

    if latest_lso_number['max_count']:
        numeric_part = latest_lso_number['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    lso_number = f'L{division_code}{branch_code}{academic_year}{formatted_count}'

    return lso_number

@api_view(['GET'])
def Lso_Get(request):
    lso_number=request.query_params.get('Lso_Number')
    branch=request.query_params.get('Branch')
    division=request.query_params.get("Division") 
    if lso_number:
        try:
            lso_parent=Lso_Parent.objects.get(Lso_Number=lso_number)
            serializer1=LSOParentSerializer(lso_parent)
            lso_parts=Lso_Parts.objects.filter(Lso_Number=lso_number)
            serializer2=LSOPartSerializer(lso_parts,many=True)
            billing_customer_code = serializer1.data.get('Customer_Code')
            consignee_customer_code = serializer1.data.get('Consignee_Customer_Code')
            try:
                quotation_billing_customer=Master_Customer_Billing.objects.get(Customer_Code=billing_customer_code)
                serializer3 = MasterBillingSerializer(quotation_billing_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error":f"Billing Customer with Custoner_Code{billing_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            try:
                quotation_consignee_customer=Master_Customer_Billing.objects.get(Customer_Code=consignee_customer_code)
                serializer4 = MasterBillingSerializer(quotation_consignee_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error": f"Consignee Customer with Customer_Code {consignee_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            filtered_parts=[]
            for part in serializer2.data:
                part_no = part['item']
                serial_no = part['Lso_Serial_No']
                balance_data = Invoice_Balance_Quantity.objects.filter(Lso_No=lso_number, Part_No=part_no,Lso_Serial_No=serial_no).first()
                if balance_data and balance_data.Invoice_Balance_Quantity != 0:
                    quantity = balance_data.Invoice_Balance_Quantity-balance_data.Invoice-balance_data.Dc
                    if quantity>0:
                        part['Quantity'] = quantity
                        filtered_parts.append(part)
                # if balance_data and balance_data.Invoice_Balance_Quantity != 0:
                #     part['Quantity'] = balance_data.Invoice_Balance_Quantity-balance_data.Invoice
            return Response({
                "Lso_parent_quotation": serializer1.data,
                "Lso_parts_parent": filtered_parts,
                "Billing_Customer": serializer3.data,
                "Consignee_Customer": serializer4.data,
            })
        except Lso_Parent.DoesNotExist:
            return Response({"error":"Lso Parent not found"},status=status.HTTP_404_NOT_FOUND)
    else:
        lso_parent=Lso_Parent.objects.filter(Division=division,Branch=branch)
        paginator=CustomPagination()
        paginated_queryset=paginator.paginate_queryset(lso_parent,request)
        serializer1=LSOParentSerializer(paginated_queryset,many=True)
        return paginator.get_paginated_response(serializer1.data)
        # serializer1=LSOParentSerializer(lso_parent,many=True)
        # return Response(serializer1.data,status=status.HTTP_200_OK)
def generate_invoice_serial_no(invoice_number):
    count = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).count() + 1
    return f"{count}-{invoice_number}"


from rest_framework.parsers import MultiPartParser, FormParser
import json

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def Invoice_Post(request):
    if request.method == 'POST':
        Invoice_parent_data = {
            key: value for key, value in request.data.items() if key != 'Invoice_parts_parent'
        }
        Invoice_parts_data = request.data.getlist('Invoice_parts_parent')
        invoice_date = Invoice_parent_data.get('Invoice_Date')
        if invoice_date:
            invoice_date = datetime.strptime(invoice_date, '%Y-%m-%d').date()  # Adjust format if needed
        else:
            return Response({"error": "Invoice_Date is required"}, status=400)
        
        
        lso_approved_id = Invoice_parent_data.get('Lso_Approved_Id')
        if lso_approved_id:
            try:
                approval = Lso_Invoice_Approval.objects.get(Lso_Invoice_Approval_Id=lso_approved_id)
                if approval.Status != "Approved":
                    return Response({"error": "LSO is not approved"}, status=400)
                approved_amount = approval.Level2_Amount if approval.Level2_Amount else approval.Level1_Amount
                if not approved_amount or approved_amount <= 0:
                    return Response({"error": "No valid approved amount found"}, status=400)
                total_parts_amount = 0
                for part in Invoice_parts_data:
                    try:
                        part_data = json.loads(part)
                        total_parts_amount += float(part_data.get('Total_Amount', 0))
                    except (json.JSONDecodeError, ValueError):
                        return Response({"error": "Invalid part data"}, status=400)
                existing_invoices = Invoice_Parent.objects.filter(Lso_Approved_Id=lso_approved_id).exclude(Invoice_Number=Invoice_parent_data.get('Invoice_Number')).values_list('Invoice_Number', flat=True)
                existing_amount = 0
                if existing_invoices:
                    existing_amount = Invoice_Parts.objects.filter(Invoice_Number__in=existing_invoices).aggregate(total=Sum('Total_Amount'))['total'] or 0
                combined_total = existing_amount + total_parts_amount
                if combined_total > approved_amount:
                    return Response({
                        "error": f"Limit value exceeding. Approved: {approved_amount}, Combined total: {combined_total}",
                        "approved_amount": approved_amount,
                        "existing_invoices_amount": existing_amount,
                        "new_invoice_amount": total_parts_amount,
                        "combined_total": combined_total,
                        "exceeded_by": combined_total - approved_amount
                    }, status=400)
                
            except Lso_Invoice_Approval.DoesNotExist:
                return Response({"error": "LSO approval record not found"}, status=400)

        Invoice_parent_data['Invoice_Number'] = generate_invoice_number(
            branch=Invoice_parent_data.get('Branch'),
            division=Invoice_parent_data.get('Division'),
            date=invoice_date
        )  

        Invoice_parent_serializer = InvoiceParentSerializer(data=Invoice_parent_data)

        if Invoice_parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = Invoice_parent_serializer.save()

                    # parent_instance.Invoice_Number = generate_invoice_number(
                    #     branch=parent_instance.Branch,
                    #     division=parent_instance.Division,
                    #     date=parent_instance.Invoice_Date
                    # )
                    # parent_instance.save()
                    # print(f"Parent instance Lso_Number after save: {parent_instance.Lso_Number}")

                    parts_errors = []
                    saved_parts = []

                    for part in Invoice_parts_data:
                        try:
                            part_data = json.loads(part)
                            part_data['Document_No'] = parent_instance.Document_No
                            part_data['Lso_Number'] = parent_instance.Lso_Number
                            part_data['Invoice_Number'] = parent_instance.Invoice_Number
                            part_data['Invoice_Serial_No'] = generate_invoice_serial_no(parent_instance.Invoice_Number)
                            Invoice_parts_serializer = InvoicePartSerializer(data=part_data)

                            if Invoice_parts_serializer.is_valid():
                                saved_parts.append(Invoice_parts_serializer.save())
                            else:
                                parts_errors.append(Invoice_parts_serializer.errors)
                        except json.JSONDecodeError as e:
                            parts_errors.append({"error": f"Invalid JSON: {str(e)}"})

                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)

                    return Response({
                        "Invoice_parent_quotation": InvoiceParentSerializer(parent_instance).data,
                        "Invoice_parts_parent": [InvoicePartSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)

            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "parent_invoice_errors": Invoice_parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

def generate_invoice_number(branch, division, date):

    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_invoice_number = (
        Invoice_Parent.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Invoice_Number'))
    )

    if latest_invoice_number['max_count']:
        numeric_part = latest_invoice_number['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    invoice_number = f'I{division_code}{branch_code}{academic_year}{formatted_count}'

    return invoice_number
@api_view(['GET'])
def Invoice_Get(request):
    invoice_number=request.query_params.get('Invoice_Number')
    branch = request.query_params.get('Branch')
    division = request.query_params.get('Division')
    if invoice_number:
        try:
            invoice_parent=Invoice_Parent.objects.get(Invoice_Number=invoice_number)
            serializer1=InvoiceParentSerializer(invoice_parent)
            invoice_parts=Invoice_Parts.objects.filter(Invoice_Number=invoice_number)
            serializer2=InvoicePartSerializer(invoice_parts,many=True)
            return Response({"Invoice_parent_quotation":serializer1.data,"Invoice_parts_parent":serializer2.data})
        except Invoice_Parent.DoesNotExist:
            return Response({"error":"Invoice Parent not found"},status=status.HTTP_404_NOT_FOUND)
    else:
        invoice_parents = Invoice_Parent.objects.filter(Division=division,Branch=branch)
        paginator = CustomPagination()
        paginated_invoices = paginator.paginate_queryset(invoice_parents, request)
        serialized_invoices = []
        for invoice in paginated_invoices:
        # for invoice in invoice_parents:
            serializer1 = InvoiceParentSerializer(invoice)
            invoice_number = invoice.Invoice_Number
            invoice_amount_sum = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(total_amount=Sum('Total_Amount'))['total_amount'] or 0
            invoice_data = serializer1.data
            invoice_data["Total_Invoice_Amount"] = invoice_amount_sum
            serialized_invoices.append(invoice_data)
        return paginator.get_paginated_response(serialized_invoices)
        # return Response(serialized_invoices, status=status.HTTP_200_OK)
    # else:
    #     invoice_parent=Invoice_Parent.objects.all()
    #     serializer1=InvoiceParentSerializer(invoice_parent,many=True)
    #     return Response(serializer1.data,status=status.HTTP_200_OK)

@api_view(['GET'])
def Lso_Data_Get(request):
    document_no = request.query_params.get('Document_No')
    if document_no:
        try:
            lso_data = Lso_Parts.objects.filter(Document_No=document_no)
            if not lso_data.exists():
                return Response([], status=status.HTTP_200_OK)
            grouped_data = defaultdict(list)
            for part in lso_data:
                grouped_data[part.Lso_Number].append({
                    "Lso_Serial_No": part.Lso_Serial_No,
                    "Quantity": part.Quantity,
                    "Part_No":part.item
                })
            response_data = [
                {
                    "Lso_Number": lso_number,
                    "Parts": parts
                }
                for lso_number, parts in grouped_data.items()
            ]
            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    else:
        return Response({"error": "Document_No parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
    

@api_view(['GET'])
def Invoice_Data_Get(request):
    lso_number = request.query_params.get('Lso_Number')
    if lso_number:
        try:
            invoice_data = Invoice_Parts.objects.filter(Lso_Number=lso_number)
            challan_data = Delivery_Challan_Parts.objects.filter(Lso_Number=lso_number)
            if not invoice_data.exists() and not challan_data.exists():
                return Response({"Invoice": [], "Delivery_Challan": []}, status=status.HTTP_200_OK)
            grouped_data = defaultdict(list)
            for part in invoice_data:
                grouped_data[part.Invoice_Number].append({
                    "Invoice_Serial_No": part.Invoice_Serial_No,
                    "Quantity": part.Quantity,
                    "Part_No": part.item
                })
            response_data = [
                {
                    "Invoice_Number": Invoice_Number,
                    "Parts": parts
                }
                for Invoice_Number, parts in grouped_data.items()
            ]
            challan_grouped = defaultdict(list)
            for part in challan_data:
                challan_grouped[part.Delivery_Challan_No].append({
                    "Delivery_Challan_Serial_No": part.Delivery_Challan_Serial_No,
                    "Quantity": part.Quantity,
                    "Part_No": part.item
                })
            challan_response = [
                {
                    "Delivery_Challan_No": challan_no,
                    "Parts": parts
                }
                for challan_no, parts in challan_grouped.items()
            ]
            return Response({"Invoice": response_data, "Delivery_Challan": challan_response}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    else:
        return Response({"error": "Lso_Number parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
    
# @api_view(['GET'])
# def Invoice_Data_Get(request):
#     lso_number = request.query_params.get('Lso_Number')
#     if lso_number:
#         try:
#             invoice_data=Invoice_Parts.objects.filter(Lso_Number=lso_number)
#             if not invoice_data.exists():
#                 return Response([], status=status.HTTP_200_OK)
#             grouped_data = defaultdict(list)
#             for part in invoice_data:
#                 grouped_data[part.Invoice_Number].append({
#                     "Invoice_Serial_No": part.Invoice_Serial_No,
#                     "Quantity": part.Quantity,
#                     "Part_No":part.item
#                 })
#             response_data = [
#                 {
#                 "Invoice_Number":Invoice_Number,
#                 "Parts": parts
#                 }
#                 for Invoice_Number, parts in grouped_data.items()
#             ]
#             return Response(response_data, status=status.HTTP_200_OK)
#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
#     else:
#         return Response({"error": "Lso_Number parameter is required"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH','GET'])
def Update_Invoice(request):
    invoice_number = request.query_params.get('Invoice_Number')
    if request.method == 'PATCH':
        try:
            invoice_parent = Invoice_Parts.objects.filter(Invoice_Number=invoice_number)
            if not invoice_parent.exists():
                return Response({"error": "No records found for the given Invoice_Number"}, status=status.HTTP_404_NOT_FOUND)
            data = request.data
            for record in invoice_parent:
                serializer = InvoicePartSerializer(record, partial=True, data=data)
                if serializer.is_valid():
                    serializer.save()
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            return Response({"message": "Records updated successfully."}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['PATCH'])
def patch_invoice(request):
    invoice_number = request.query_params.get('invoice_number')
    if not invoice_number:
        return Response({"error": "'invoice_number' query parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
    response_data = {}
    if 'invoice_parent' in request.data:
        invoice_parent_data = request.data.get('invoice_parent', {})
        try:
            invoice_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
        except Invoice_Parent.DoesNotExist:
            return Response({"error": "Invoice parent not found for the given Invoice Number"}, status=status.HTTP_404_NOT_FOUND)
        parent_serializer = InvoiceParentSerializer(invoice_parent, data=invoice_parent_data, partial=True)
        if parent_serializer.is_valid():
            parent_serializer.save()
            response_data['invoice_parent'] = parent_serializer.data
        else:
            return Response({"invoice_parent_errors": parent_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
    if 'invoice_parts' in request.data:
        invoice_parts_data = request.data.get('invoice_parts', [])
        if not isinstance(invoice_parts_data, list) or not invoice_parts_data:
            return Response({"error": "'invoice_parts' must be a non-empty list"}, status=status.HTTP_400_BAD_REQUEST)
        updated_parts = []
        for part_data in invoice_parts_data:
            part_id = part_data.get('id')
            if not part_id:
                return Response({"error": "Each item in 'invoice_parts' must include an 'id'"}, status=status.HTTP_400_BAD_REQUEST)
            try:
                invoice_part = Invoice_Parts.objects.get(pk=part_id, Invoice_Number=invoice_number)
            except Invoice_Parts.DoesNotExist:
                return Response({"error": f"Invoice part with ID {part_id} and Invoice Number {invoice_number} not found"}, status=status.HTTP_404_NOT_FOUND)
            part_serializer = InvoicePartSerializer(invoice_part, data=part_data, partial=True)
            if part_serializer.is_valid():
                part_serializer.save()
                updated_parts.append(part_serializer.data)
            else:
                return Response({"invoice_parts_errors": part_serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
        response_data['invoice_parts'] = updated_parts
    if not response_data:
        return Response({"error": "Request must include either 'invoice_parent' or 'invoice_parts' data"}, status=status.HTTP_400_BAD_REQUEST)

    return Response(response_data, status=status.HTTP_200_OK)




# @api_view(['POST'])
# @parser_classes([MultiPartParser, FormParser])
# def Recepit_View(request):
#     if request.method == 'POST':
#         receipt_parent_data = {
#             key: value for key, value in request.data.items() if key != 'receipt_part[]'
#         }
#         receipt_Part_data = request.data.getlist('receipt_part[]')
#         parsed_parts = []
#         for part in receipt_Part_data:
#             try:
#                 part_data = json.loads(part)
#                 parsed_parts.append(part_data)
#             except json.JSONDecodeError as e:
#                 print(f"Error parsing part data: {str(e)}")
#         parent_serializer = ReceiptParentSerializer(data=receipt_parent_data)
#         if parent_serializer.is_valid():
#             try:
#                 with transaction.atomic():
#                     parent_instance = parent_serializer.save()
#                     if parent_instance.Type == "Cash":
#                         parent_instance.Receipt_No = generate_receipt_no_cash(
#                             branch=parent_instance.Branch,
#                             division=parent_instance.Division,
#                             academic_year=parent_instance.Academic_Year
#                             # date=parent_instance.Receipt_Date
#                         )
#                     else:
#                         parent_instance.Receipt_No = generate_receipt_no(
#                             branch=parent_instance.Branch,
#                             division=parent_instance.Division,
#                             academic_year=parent_instance.Academic_Year
#                             # date=parent_instance.Receipt_Date
#                         )
#                     # parent_instance.Receipt_No = generate_receipt_no(
#                     #     branch=parent_instance.Branch,
#                     #     division=parent_instance.Division,
#                     #     academic_year=parent_instance.Academic_Year
#                     #     # date=parent_instance.Receipt_Date
#                     # )
#                     parent_instance.save()
#                     parts_errors = []
#                     saved_parts = []
#                     for part in parsed_parts:
#                         try:
#                             part['Receipt_No'] = parent_instance.Receipt_No
#                             part['Receipt_Date'] = parent_instance.Receipt_Date
#                             part['Utr_Ref'] = parent_instance.Utr_Ref
#                             parts_serializer = ReceiptPartsSerializer(data=part)
#                             if parts_serializer.is_valid():
#                                 saved_parts.append(parts_serializer.save())
#                             else:
#                                 parts_errors.append(parts_serializer.errors)
#                         except Exception as e:
#                             parts_errors.append({"error": f"Error processing part: {str(e)}"})
#                     if parts_errors:
#                         raise ValueError("Parts validation failed", parts_errors)
#                     return Response({
#                         "receipt_parent": ReceiptParentSerializer(parent_instance).data,
#                         "receipt_parts": [ReceiptPartsSerializer(part).data for part in saved_parts]
#                     }, status=status.HTTP_201_CREATED)
#             except Exception as e:
#                 return Response({
#                     "error": "Transaction failed. Rolling back.",
#                     "details": str(e)
#                 }, status=status.HTTP_400_BAD_REQUEST)
#         return Response({
#             "receipt_parent_errors": parent_serializer.errors
#         }, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def Recepit_View(request):
    if request.method == 'POST':
        receipt_parent_data = {
            key: value for key, value in request.data.items() if key != 'receipt_part[]'
        }
        receipt_Part_data = request.data.getlist('receipt_part[]')
        parsed_parts = []
        for part in receipt_Part_data:
            try:
                part_data = json.loads(part)
                parsed_parts.append(part_data)
            except json.JSONDecodeError as e:
                print(f"Error parsing part data: {str(e)}")
        parent_serializer = ReceiptParentSerializer(data=receipt_parent_data)
        if parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = parent_serializer.save()
                    if parent_instance.Type == "Cash":
                        parent_instance.Receipt_No = generate_receipt_no_cash(
                            branch=parent_instance.Branch,
                            division=parent_instance.Division,
                            academic_year=parent_instance.Academic_Year
                            # date=parent_instance.Receipt_Date
                        )
                    else:
                        parent_instance.Receipt_No = generate_receipt_no(
                            branch=parent_instance.Branch,
                            division=parent_instance.Division,
                            academic_year=parent_instance.Academic_Year
                            # date=parent_instance.Receipt_Date
                        )
                    # parent_instance.Receipt_No = generate_receipt_no(
                    #     branch=parent_instance.Branch,
                    #     division=parent_instance.Division,
                    #     academic_year=parent_instance.Academic_Year
                    #     # date=parent_instance.Receipt_Date
                    # )
                    parent_instance.save()
                    # # Save parts manually to ensure Reference is passed
                    # parts_errors = []
                    # saved_parts = []

                    # for part in parsed_parts:
                    #     try:
                    #         part['Receipt_No'] = parent_instance.Receipt_No
                    #         part['Receipt_Date'] = parent_instance.Receipt_Date
                    #         part['Utr_Ref'] = parent_instance.Utr_Ref

                    #         # ✅ Parse Reference field if it's a string
                    #         raw_reference = part.get('Reference')
                    #         if isinstance(raw_reference, str):
                    #             try:
                    #                 part['Reference'] = json.loads(raw_reference)
                    #             except json.JSONDecodeError:
                    #                 part['Reference'] = []

                    #         receipt_part_obj = Receipt_Parts_Bank.objects.create(
                    #             Receipt_No=part['Receipt_No'],
                    #             Receipt_Date=part['Receipt_Date'],
                    #             Utr_Ref=part['Utr_Ref'],
                    #             Cost_Center=part.get('Cost_Center'),
                    #             Customer_Name=part.get('Customer_Name'),
                    #             Amount=part.get('Amount'),
                    #             Reference=part.get('Reference'),  # ✅ Now a list
                    #             New_Reference=part.get('New_Reference'),
                    #             On_Account=part.get('On_Account'),
                    #             Remarks=part.get('Remarks'),
                    #             Part_Serial_No=part.get('Part_Serial_No')
                    #         )

                    #         # ✅ Update OB
                    #         update_opening_balance_references(receipt_part_obj)
                    #         saved_parts.append(receipt_part_obj)

                    #     except Exception as e:
                    #         parts_errors.append({"error": f"Error processing part: {str(e)}"})

                    parts_errors = []
                    saved_parts = []
                    for part in parsed_parts:
                        try:
                            part['Receipt_No'] = parent_instance.Receipt_No
                            part['Receipt_Date'] = parent_instance.Receipt_Date
                            part['Utr_Ref'] = parent_instance.Utr_Ref
                            parts_serializer = ReceiptPartsSerializer(data=part)
                            if parts_serializer.is_valid():
                                receipt_part = parts_serializer.save()
                                saved_parts.append(receipt_part)
                                # ✅ Update OB reference
                                update_opening_balance_references(receipt_part)
                            else:
                                parts_errors.append(parts_serializer.errors)
                        except Exception as e:
                            parts_errors.append({"error": f"Error processing part: {str(e)}"})
                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)
                    return Response({
                        "receipt_parent": ReceiptParentSerializer(parent_instance).data,
                        "receipt_parts": [ReceiptPartsSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)
            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)
        return Response({
            "receipt_parent_errors": parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)



def generate_receipt_no(branch, division, academic_year):
    # if date.month >= 4:
    #     academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    # else:
    #     academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')
    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""
    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""
    latest_receipt_no = (
        Receipt_Parent_Bank.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division,
            Receipt_No__startswith="BR"
        ).aggregate(max_count=Max('Receipt_No'))
    )
    if latest_receipt_no['max_count']:
        numeric_part = latest_receipt_no['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1
    formatted_count = f'{count:04}'
    receipt_no = f'BR{division_code}{branch_code}{academic_year}{formatted_count}'
    return receipt_no

def generate_receipt_no_cash(branch, division, academic_year):
    # if date.month >= 4:
    #     academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    # else:
    #     academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')
    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""
    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""
    latest_receipt_no = (
        Receipt_Parent_Bank.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division,
            Receipt_No__startswith="CR"
        ).aggregate(max_count=Max('Receipt_No'))
    )
    if latest_receipt_no['max_count']:
        numeric_part = latest_receipt_no['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1
    formatted_count = f'{count:04}'
    receipt_no = f'CR{division_code}{branch_code}{academic_year}{formatted_count}'
    return receipt_no 

# @api_view(['POST'])
# def Update_Receipt_View(request):
#     receipt_no = request.query_params.get('Receipt_No')
    
#     if request.method == "POST":
#         try:
#             receipt_parts = request.data.getlist('receipt_part[]')  
#             if not receipt_parts:
#                 return Response({"error": "No receipt data provided."}, status=status.HTTP_400_BAD_REQUEST)
#             existing_receipts = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_no)
#             if existing_receipts.exists():
#                 existing_receipts.delete()
#             for receipt_data_str in receipt_parts:
#                 try:
#                     receipt_data = json.loads(receipt_data_str)
#                 except json.JSONDecodeError:
#                     return Response({"error": "Invalid JSON format in receipt part."}, status=status.HTTP_400_BAD_REQUEST)
#                 receipt_data['Receipt_No'] = receipt_no
#                 serializer = ReceiptPartsSerializer(data=receipt_data)
#                 if serializer.is_valid():
#                     serializer.save()
#                 else:
#                     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#             return Response({"message": "Receipts created and old ones replaced successfully."}, status=status.HTTP_201_CREATED)

#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)

# @api_view(['POST'])
# def Update_Receipt_View(request):
#     receipt_no = request.query_params.get('Receipt_No')
    
#     if request.method == "POST":
#         try:
#             receipt_parts = request.data.getlist('receipt_part[]')
#             if not receipt_parts:
#                 return Response({"error": "No receipt data provided."}, status=status.HTTP_400_BAD_REQUEST)
#             existing_receipts = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_no)
#             if existing_receipts.exists():
#                 existing_receipts.delete()
#             for receipt_data_str in receipt_parts:
#                 try:
#                     receipt_data = json.loads(receipt_data_str)
#                 except json.JSONDecodeError:
#                     return Response({"error": "Invalid JSON format in receipt part."}, status=status.HTTP_400_BAD_REQUEST)
#                 receipt_data['Receipt_No'] = receipt_no
#                 serializer = ReceiptPartsSerializer(data=receipt_data)
#                 if serializer.is_valid():
#                     serializer.save()
#                 else:
#                     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#             parent_data = request.data.dict()
#             parent_data.pop('receipt_part[]', None)
#             parent_data['Receipt_No'] = receipt_no
#             existing_parent = Receipt_Parent_Bank.objects.filter(Receipt_No=receipt_no)
#             if existing_parent.exists():
#                 existing_parent.delete()
#             parent_serializer = ReceiptParentSerializer(data=parent_data)
#             if parent_serializer.is_valid():
#                 parent_serializer.save()
#             else:
#                 return Response(parent_serializer.errors, status=status.HTTP_400_BAD_REQUEST)
#             return Response({"message": "Receipts updated successfully in both tables."}, status=status.HTTP_201_CREATED)
#         except Exception as e:
#             return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# @api_view(['GET'])
# def Search_Master_Customer(request):
#     search = request.query_params.get('Search', '').strip()
#     division = request.query_params.get("Division")
#     if request.method == 'GET':
#         try:
#             customers = Master_Customer_Billing.objects.filter (Q(Customer_Name__icontains=search)|Q(Customer_Code__icontains=search)) if search else Master_Customer_Billing.objects.all()
            
#             if not customers.exists():
#                 return Response({"error": "No customers found."}, status=status.HTTP_404_NOT_FOUND)

#             customer_names = customers.values_list('Customer_Name', flat=True)
#             invoices = Invoice_Parent.objects.filter(Customer_Name__in=customer_names)
#             response_data = []

#             for customer in customers:
#                 customer_data = {
#                     "Customer_Name": customer.Customer_Name,
#                     "Customer_Code": customer.Customer_Code,
#                     "Division" : customer.Division,
#                     "Invoices_With_Due": []
#                 }

#                 customer_invoices = invoices.filter(Customer_Name=customer.Customer_Name)

#                 for invoice in customer_invoices:
#                     invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice.Invoice_Number).aggregate(total_amount=Sum('Total_Amount'))
#                     invoice_amount = invoice_data['total_amount'] or 0

#                     receipt_entries = Receipt_Parts_Bank.objects.filter(Reference__icontains=invoice.Invoice_Number)
#                     total_received = 0

#                     for entry in receipt_entries:
#                         try:
#                             for reference in entry.Reference:
#                                 if reference.get('Invoice_Number') == invoice.Invoice_Number:
#                                     total_received += reference.get('amount', 0)
#                         except Exception:
#                             continue

#                     due_amount = invoice_amount - total_received

#                     if due_amount > 0:
#                         customer_data["Invoices_With_Due"].append({
#                             "Invoice_Number": invoice.Invoice_Number,
#                             "Due_Amount": due_amount
#                         })
#                 response_data.append(customer_data)

#             return Response(response_data, status=status.HTTP_200_OK)

#         except Exception as e:
#             return Response(
#                 {"error": "An unexpected error occurred.", "details": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )


@api_view(['GET'])
def Search_Master_Customer(request):
    search = request.query_params.get('Search', '').strip()
    division = request.query_params.get("Division")
    if request.method == 'GET':
        try:
            customers = Master_Customer_Billing.objects.filter (Q(Customer_Name__icontains=search)|Q(Customer_Code__icontains=search)) if search else Master_Customer_Billing.objects.all()
            
            if not customers.exists():
                return Response({"error": "No customers found."}, status=status.HTTP_404_NOT_FOUND)

            customer_names = customers.values_list('Customer_Name', flat=True)
            invoices = Invoice_Parent.objects.filter(Customer_Name__in=customer_names)
            response_data = []

            for customer in customers:
                customer_data = {
                    "Customer_Name": customer.Customer_Name,
                    "Customer_Code": customer.Customer_Code,
                    "Division" : customer.Division,
                    "Invoices_With_Due": []
                }

                # Step 1: Add invoices with due
                customer_invoices = invoices.filter(Customer_Name=customer.Customer_Name)

                for invoice in customer_invoices:
                    invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice.Invoice_Number).aggregate(total_amount=Sum('Total_Amount'))
                    invoice_amount = invoice_data['total_amount'] or 0

                    receipt_entries = Receipt_Parts_Bank.objects.filter(Reference__icontains=invoice.Invoice_Number)
                    total_received = 0

                    for entry in receipt_entries:
                        try:
                            for reference in entry.Reference:
                                if reference.get('Invoice_Number') == invoice.Invoice_Number:
                                    total_received += reference.get('amount', 0)
                        except Exception:
                            continue

                    due_amount = invoice_amount - total_received
                    due_amount = round(due_amount, 2)

                    if due_amount > 0:
                        customer_data["Invoices_With_Due"].append({
                            "Invoice_Number": invoice.Invoice_Number,
                            "Due_Amount": due_amount,
                            "Type": "Invoice"
                        })
                # ✅ Step 2: Add OB due
                ob_sales = Opening_Balance_Sales.objects.filter(
                    Customer_Name=customer.Customer_Name,
                    Opb_Amount__gt=0
                )

                for ob in ob_sales:
                    invoice_display_number = f"{ob.Invoice_No} ({ob.Document_No})"
                    original_amount = ob.Opb_Amount or ob.Amount or 0
                    total_adjusted = 0

                    all_receipts = Receipt_Parts_Bank.objects.filter(Customer_Name=customer.Customer_Name)
                    for receipt in all_receipts:
                        # if receipt.Receipt_No == part.Receipt_No:
                        #         continue  # skip current receipt
                        # for r in receipt.Reference or []:
                        #     if r.get("Invoice_Number") == invoice_number:
                        #         total_received += r.get("amount", 0)
                        try:
                            for ref in receipt.Reference:
                                if ref.get("Invoice_Number") == invoice_display_number:
                                    total_adjusted += ref.get("amount", 0)
                        except Exception:
                            continue

                    due_amount = original_amount - total_adjusted
                    due_amount = round(due_amount, 2)

                    if due_amount > 0:
                        customer_data["Invoices_With_Due"].append({
                            "Invoice_Number": invoice_display_number,
                            "Due_Amount": due_amount,
                            "Type": "Opening_Balance",
                            "Opening_Balance_ID": ob.id
                        })
                response_data.append(customer_data)

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred.", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



# @api_view(['GET'])
# def Search_Master_Customer(request):
#     search = request.query_params.get('Search', '').strip()
#     if request.method == 'GET':
#         try:
#             if search:
#                 customers = Master_Customer_Billing.objects.filter(Customer_Name__icontains=search)
#             else:
#                 customers = Master_Customer_Billing.objects.all()
#             if not customers.exists():
#                 return Response({"error": "No customers found."}, status=status.HTTP_404_NOT_FOUND)
#             customer_names = customers.values_list('Customer_Name', flat=True)
#             invoices = Invoice_Parent.objects.filter(Customer_Name__in=customer_names)
#             response_data = []
#             for customer in customers:
#                 customer_data = {
#                     "Customer_Name": customer.Customer_Name,
#                     "Invoices_With_Due": []
#                 }
#                 customer_invoices = invoices.filter(Customer_Name=customer.Customer_Name)
#                 for invoice in customer_invoices:
#                     invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice.Invoice_Number).aggregate(
#                         total_amount=Sum('Total_Amount')
#                     )
#                     invoice_amount = invoice_data['total_amount'] or 0
#                     receipt_entries = Receipt_Parts_Bank.objects.filter(
#                         Reference__icontains=invoice.Invoice_Number
#                     )
#                     total_received = 0
#                     if receipt_entries.exists():
#                         for entry in receipt_entries:
#                             try:
#                                 for reference in entry.Reference:
#                                     if reference.get('Invoice_Number') == invoice.Invoice_Number:
#                                         total_received += reference.get('amount', 0)
#                             except Exception as e:
#                                 continue
#                     due_amount = invoice_amount - total_received
#                     if due_amount > 0:
#                         customer_data["Invoices_With_Due"].append({
#                             "Invoice_Number": invoice.Invoice_Number,
#                             "Due_Amount": due_amount
#                         })
#                 if customer_data["Invoices_With_Due"]:
#                     response_data.append(customer_data)
#             return Response(response_data, status=status.HTTP_200_OK)
#         except Exception as e:
#             return Response(
#                 {"error": "An unexpected error occurred.", "details": str(e)},
#                 status=status.HTTP_500_INTERNAL_SERVER_ERROR
#             )

# @api_view(['GET'])
# def get_receipt_details(request):
#     receipt_parents = Receipt_Parent_Bank.objects.all()
#     result = []
#     for parent in receipt_parents:
#         receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=parent.Receipt_No)
#         result.append({
#             "receipt_parent": {
#                 "id": parent.id,
#                 "Receipt_Date": parent.Receipt_Date,
#                 "Receipt_No": parent.Receipt_No,
#                 "Bank_Cash": parent.Bank_Cash,
#                 "Branch": parent.Branch,
#                 "Check_Date": parent.Check_Date,
#                 "Check_No": parent.Check_No,
#                 "Division": parent.Division,
#                 "Narration": parent.Narration,
#                 "Utr_Ref": parent.Utr_Ref,
#                 "Academic_Year": parent.Academic_Year,
#                 "Attachment": parent.Attachment.url if parent.Attachment else None,
#             },
#             "receipt_parts": [
#                 {
#                     "id": part.id,
#                     "Receipt_Date": part.Receipt_Date,
#                     "Receipt_No": part.Receipt_No,
#                     "Cost_Center": part.Cost_Center,
#                     "Utr_Ref":part.Utr_Ref,
#                     "Customer_Name": part.Customer_Name,
#                     "Amount": part.Amount,
#                     "Reference": part.Reference,
#                     "New_Reference": part.New_Reference,
#                     "On_Account": part.On_Account,
#                     "Remarks": part.Remarks,
#                     "Part_Serial_No":part.Part_Serial_No
#                 }
#                 for part in receipt_parts
#             ]
#         })
#     return Response(result)

# @api_view(['GET'])
# def get_receipt_details(request):
#     receipt_parents = Receipt_Parent_Bank.objects.all()
#     result = []

#     for parent in receipt_parents:
#         receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=parent.Receipt_No)

#         receipt_parts_data = []
#         for part in receipt_parts:
#             invoices = Invoice_Parent.objects.filter(Customer_Name=part.Customer_Name)
#             due_amounts = {}

#             for invoice in invoices:
#                 invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice.Invoice_Number).aggregate(
#                     total_amount=Sum('Total_Amount')
#                 )
#                 invoice_amount = invoice_data['total_amount'] or 0
#                 total_received = 0
#                 receipt_entries = Receipt_Parts_Bank.objects.filter(Reference__icontains=invoice.Invoice_Number)
                
#                 for entry in receipt_entries:
#                     try:
#                         reference_list = entry.Reference 
#                         if isinstance(reference_list, list): 
#                             for reference in reference_list:
#                                 if reference.get('Invoice_Number') == invoice.Invoice_Number:
#                                     total_received += reference.get('amount', 0)
#                     except Exception as e:
#                         continue
#                 due_amounts[invoice.Invoice_Number] = invoice_amount - total_received
#             modified_reference = []
#             try:
#                 if isinstance(part.Reference, list):
#                     for ref in part.Reference:
#                         invoice_number = ref.get('Invoice_Number')
#                         if invoice_number in due_amounts:
#                             ref['Due_Amount'] = due_amounts[invoice_number]
#                         modified_reference.append(ref)
#             except Exception as e:
#                 modified_reference = part.Reference
#             receipt_parts_data.append({
#                 "id": part.id,
#                 "Receipt_Date": part.Receipt_Date,
#                 "Receipt_No": part.Receipt_No,
#                 "Cost_Center": part.Cost_Center,
#                 "Utr_Ref": part.Utr_Ref,
#                 "Customer_Name": part.Customer_Name,
#                 "Amount": part.Amount,
#                 "Reference": modified_reference,
#                 "New_Reference": part.New_Reference,
#                 "On_Account": part.On_Account,
#                 "Remarks": part.Remarks,
#                 "Part_Serial_No": part.Part_Serial_No
#             })

#         result.append({
#             "receipt_parent": {
#                 "id": parent.id,
#                 "Receipt_Date": parent.Receipt_Date,
#                 "Receipt_No": parent.Receipt_No,
#                 "Bank_Cash": parent.Bank_Cash,
#                 "Branch": parent.Branch,
#                 "Check_Date": parent.Check_Date,
#                 "Check_No": parent.Check_No,
#                 "Division": parent.Division,
#                 "Narration": parent.Narration,
#                 "Utr_Ref": parent.Utr_Ref,
#                 "Academic_Year": parent.Academic_Year,
#                 "Attachment": parent.Attachment.url if parent.Attachment else None,
#             },
#             "receipt_parts": receipt_parts_data
#         })

#     return Response(result)

# @api_view(['GET'])
# def get_receipt_details(request):
#     receipt_parents = Receipt_Parent_Bank.objects.all()
#     result = []

#     for parent in receipt_parents:
#         receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=parent.Receipt_No)
        
#         receipt_amount = receipt_parts.aggregate(total_amount=Sum('Amount'))['total_amount'] or 0

#         receipt_parts_data = []
#         for part in receipt_parts:
#             invoices = Invoice_Parent.objects.filter(Customer_Name=part.Customer_Name)
#             due_amounts = {}

#             for invoice in invoices:
#                 invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice.Invoice_Number).aggregate(
#                     total_amount=Sum('Total_Amount')
#                 )
#                 invoice_amount = invoice_data['total_amount'] or 0
#                 total_received = 0
#                 receipt_entries = Receipt_Parts_Bank.objects.filter(Reference__icontains=invoice.Invoice_Number).exclude(Receipt_No=part.Receipt_No)
                
#                 for entry in receipt_entries:
#                     try:
#                         reference_list = entry.Reference 
#                         if isinstance(reference_list, list): 
#                             for reference in reference_list:
#                                 if reference.get('Invoice_Number') == invoice.Invoice_Number:
#                                     total_received += reference.get('amount', 0)
#                     except Exception as e:
#                         continue
#                 due_amounts[invoice.Invoice_Number] = invoice_amount - total_received
#             modified_reference = []
#             try:
#                 if isinstance(part.Reference, list):
#                     for ref in part.Reference:
#                         invoice_number = ref.get('Invoice_Number')
#                         if invoice_number in due_amounts:
#                             ref['Due_Amount'] = due_amounts[invoice_number]
#                         modified_reference.append(ref)
#             except Exception as e:
#                 modified_reference = part.Reference
#             receipt_parts_data.append({
#                 "id": part.id,
#                 "Receipt_Date": part.Receipt_Date,
#                 "Receipt_No": part.Receipt_No,
#                 "Cost_Center": part.Cost_Center,
#                 "Utr_Ref": part.Utr_Ref,
#                 "Customer_Name": part.Customer_Name,
#                 "Amount": part.Amount,
#                 "Reference": modified_reference,
#                 "New_Reference": part.New_Reference,
#                 "On_Account": part.On_Account,
#                 "Remarks": part.Remarks,
#                 "Part_Serial_No": part.Part_Serial_No
#             })

#         result.append({
#             "receipt_parent": {
#                 "id": parent.id,
#                 "Receipt_Date": parent.Receipt_Date,
#                 "Receipt_No": parent.Receipt_No,
#                 "Bank_Cash": parent.Bank_Cash,
#                 "Branch": parent.Branch,
#                 "Check_Date": parent.Check_Date,
#                 "Check_No": parent.Check_No,
#                 "Division": parent.Division,
#                 "Narration": parent.Narration,
#                 "Utr_Ref": parent.Utr_Ref,
#                 "Academic_Year": parent.Academic_Year,
#                 "Attachment": parent.Attachment.url if parent.Attachment else None,
#                 'Receipt_Amount':receipt_amount
#             },
#             "receipt_parts": receipt_parts_data
#         })

#     return Response(result)

# @api_view(['GET'])
# def get_receipt_details(request):
#     receipt_no = request.query_params.get('Receipt_No', '').strip()
#     division = request.query_params.get('Division', '').strip()
#     branch = request.query_params.get('Branch', '').strip()
#     receipt_type = request.query_params.get('Type', '').strip()

#     filters = {}
#     if receipt_no:
#         filters['Receipt_No'] = receipt_no
#     if division:
#         filters['Division'] = division
#     if branch:
#         filters['Branch'] = branch
#     if receipt_type:
#         filters['Type'] = receipt_type

#     receipt_parents = Receipt_Parent_Bank.objects.filter(**filters)
#     result = []

#     for parent in receipt_parents:
#         receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=parent.Receipt_No)
#         receipt_amount = receipt_parts.aggregate(total_amount=Sum('Amount'))['total_amount'] or 0

#         receipt_parts_data = []
#         for part in receipt_parts:
#             invoices = Invoice_Parent.objects.filter(Customer_Name=part.Customer_Name)
#             due_amounts = {}

#             for invoice in invoices:
#                 invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice.Invoice_Number).aggregate(
#                     total_amount=Sum('Total_Amount')
#                 )
#                 invoice_amount = invoice_data['total_amount'] or 0
#                 total_received = 0
#                 receipt_entries = Receipt_Parts_Bank.objects.filter(Reference__icontains=invoice.Invoice_Number).exclude(Receipt_No=part.Receipt_No)
                
#                 for entry in receipt_entries:
#                     try:
#                         reference_list = entry.Reference 
#                         if isinstance(reference_list, list): 
#                             for reference in reference_list:
#                                 if reference.get('Invoice_Number') == invoice.Invoice_Number:
#                                     total_received += reference.get('amount', 0)
#                     except Exception:
#                         continue
#                 due_amounts[invoice.Invoice_Number] = invoice_amount - total_received
#             modified_reference = []
#             existing_invoice_numbers = set()
#             try:
#                 if isinstance(part.Reference, list):
#                     for ref in part.Reference:
#                         invoice_number = ref.get('Invoice_Number')
#                         if invoice_number in due_amounts:
#                             ref['Due_Amount'] = due_amounts[invoice_number]
#                         modified_reference.append(ref)
#                         existing_invoice_numbers.add(invoice_number)
#             except Exception:
#                 modified_reference = part.Reference
#             all_invoices = Invoice_Parent.objects.filter(Customer_Name=part.Customer_Name)
#             for invoice in all_invoices:
#                 invoice_number = invoice.Invoice_Number
#                 if invoice_number in existing_invoice_numbers:
#                     continue
#                 invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(total_amount=Sum('Total_Amount'))
#                 invoice_amount = invoice_data['total_amount'] or 0
#                 total_received = 0
#                 receipt_entries = Receipt_Parts_Bank.objects.filter(Reference__icontains=invoice_number)
#                 for entry in receipt_entries:
#                     try:
#                         for reference in entry.Reference:
#                             if reference.get('Invoice_Number') == invoice_number:
#                                 total_received += reference.get('amount', 0)
#                     except Exception:
#                         continue
#                 due_amount = invoice_amount - total_received
#                 if due_amount > 0:
#                     modified_reference.append({
#                         "Invoice_Number": invoice_number,
#                         "Due_Amount": due_amount
#                     })
#             receipt_parts_data.append({
#                 "id": part.id,
#                 "Receipt_Date": part.Receipt_Date,
#                 "Receipt_No": part.Receipt_No,
#                 "Cost_Center": part.Cost_Center,
#                 "Utr_Ref": part.Utr_Ref,
#                 "Customer_Name": part.Customer_Name,
#                 "Amount": part.Amount,
#                 "Reference": modified_reference,
#                 "New_Reference": part.New_Reference,
#                 "On_Account": part.On_Account,
#                 "Remarks": part.Remarks,
#                 "Part_Serial_No": part.Part_Serial_No
#             })

#         result.append({
#             "receipt_parent": {
#                 "id": parent.id,
#                 "Receipt_Date": parent.Receipt_Date,
#                 "Receipt_No": parent.Receipt_No,
#                 "Bank_Cash": parent.Bank_Cash,
#                 "Branch": parent.Branch,
#                 "Check_Date": parent.Check_Date,
#                 "Check_No": parent.Check_No,
#                 "Division": parent.Division,
#                 "Narration": parent.Narration,
#                 "Utr_Ref": parent.Utr_Ref,
#                 "Academic_Year": parent.Academic_Year,
#                 "Attachment": parent.Attachment.url if parent.Attachment else None,
#                 'Receipt_Amount': receipt_amount
#             },
#             "receipt_parts": receipt_parts_data
#         })

#     return Response(result)



def remove_receipt_from_opening_balance(receipt_no, customer_name):
    parts = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_no, Customer_Name=customer_name)

    for part in parts:
        for ref in part.Reference or []:
            invoice_full = ref.get("Invoice_Number")
            if not invoice_full:
                continue

            invoice_no = invoice_full.split(" ")[0]

            try:
                ob = Opening_Balance_Sales.objects.get(Invoice_No=invoice_no)
                try:
                    references = json.loads(ob.Reference or "[]")
                except:
                    references = []

                updated_refs = []
                for r in references:
                    if r.get("Receipt_No") == receipt_no:
                        due_amount_before_delete = Decimal(str(r.get("Due_Amount", 0)))
                        add_to_ob_history(
                            ob, action="DELETE", receipt_no=receipt_no,
                            old=Decimal(str(r.get("Amount", 0))),
                            due_amount=due_amount_before_delete
                        )
                        continue
                    updated_refs.append(r)

                ob.Reference = json.dumps(updated_refs, cls=DecimalEncoder)
                used_total = sum(Decimal(str(r.get("Amount", 0))) for r in updated_refs)
                ob.Amount = max(Decimal("0.00"), (ob.Opb_Amount or Decimal("0.00")) - used_total)
                ob.save()

            except Opening_Balance_Sales.DoesNotExist:
                continue


@api_view(['GET'])
def get_receipt_details(request):
    receipt_no = request.query_params.get('Receipt_No', '').strip()
    division = request.query_params.get('Division', '').strip()
    branch = request.query_params.get('Branch', '').strip()
    receipt_type = request.query_params.get('Type', '').strip()

    filters = {}
    if receipt_no:
        filters['Receipt_No'] = receipt_no
    if division:
        filters['Division'] = division
    if branch:
        filters['Branch'] = branch
    if receipt_type:
        filters['Type'] = receipt_type

    receipt_parents = Receipt_Parent_Bank.objects.filter(**filters)
    result = []

    for parent in receipt_parents:
        receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=parent.Receipt_No)
        receipt_amount = receipt_parts.aggregate(total_amount=Sum('Amount'))['total_amount'] or 0
        receipt_parts_data = []

        for part in receipt_parts:
            modified_reference = []
            existing_invoice_numbers = set()

            # --- Handle previously saved references (OB or Invoice) ---
            if isinstance(part.Reference, list):
                for ref in part.Reference:
                    invoice_number = ref.get("Invoice_Number")
                    if not invoice_number:
                        continue
                    amount_in_ref = ref.get("amount", 0)

                    # Try to identify as Opening Balance by parsing invoice number
                    invoice_base_no = invoice_number.split(" ")[0].strip()  # e.g. GISHPAB24250262
                    document_no = ""
                    if "(" in invoice_number:
                        document_no = invoice_number.split("(")[-1].replace(")", "").strip()

                    ob_qs = Opening_Balance_Sales.objects.filter(Invoice_No=invoice_base_no)
                    if document_no:
                        ob_qs = ob_qs.filter(Document_No=document_no)

                    if ob_qs.exists():
                        ob = ob_qs.first()
                        invoice_display_number = f"{ob.Invoice_No} ({ob.Document_No})"
                        original_amount = ob.Opb_Amount or ob.Amount or 0
                        total_adjusted = 0
                        all_receipts = Receipt_Parts_Bank.objects.filter(Customer_Name=part.Customer_Name)

                        for receipt in all_receipts:
                            if receipt.Receipt_No == part.Receipt_No:
                                continue
                            for r in receipt.Reference or []:
                                if r.get("Invoice_Number") == invoice_display_number:
                                    total_adjusted += r.get("amount", 0)

                        due_amount = original_amount - total_adjusted
                        ref["Due_Amount"] = due_amount
                        ref["Opb_Amount"] = original_amount
                        ref["Type"] = "Opening_Balance"
                        ref["Opening_Balance_ID"] = ob.id
                        ref["Editable"] = True
                    else:
                        # Handle normal invoice reference
                        invoice = Invoice_Parent.objects.filter(Invoice_Number=invoice_number).first()
                        if invoice:
                            invoice_parts = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(
                                total_amount=Sum("Total_Amount")
                            )
                            invoice_amount = invoice_parts["total_amount"] or 0
                            total_received = 0
                            all_receipts = Receipt_Parts_Bank.objects.filter(Customer_Name=part.Customer_Name)
                            for receipt in all_receipts:
                                if receipt.Receipt_No == part.Receipt_No:
                                    continue
                                for r in receipt.Reference or []:
                                    if r.get("Invoice_Number") == invoice_number:
                                        total_received += r.get("amount", 0)

                            due_amount = invoice_amount - total_received
                            ref["Due_Amount"] = due_amount
                            ref["Editable"] = True

                    modified_reference.append(ref)
                    existing_invoice_numbers.add(invoice_number)

            # --- Handle OBs not already present in this receipt ---
            ob_sales = Opening_Balance_Sales.objects.filter(Customer_Name=part.Customer_Name, Opb_Amount__gt=0)

            for ob in ob_sales:
                invoice_display_number = f"{ob.Invoice_No} ({ob.Document_No})"
                if invoice_display_number in existing_invoice_numbers:
                    continue  # skip duplicates

                original_amount = ob.Opb_Amount or ob.Amount or 0
                total_adjusted = 0
                all_receipts = Receipt_Parts_Bank.objects.filter(Customer_Name=part.Customer_Name)

                for receipt in all_receipts:
                    for r in receipt.Reference or []:
                        if r.get("Invoice_Number") == invoice_display_number:
                            total_adjusted += r.get("amount", 0)

                due_amount = original_amount - total_adjusted

                if due_amount > 0:
                    modified_reference.append({
                        "Invoice_Number": invoice_display_number,
                        "Due_Amount": due_amount,
                        "Opb_Amount": original_amount,
                        "Type": "Opening_Balance",
                        "Opening_Balance_ID": ob.id,
                        "Editable": True
                    })

            # --- Final result per part ---
            receipt_parts_data.append({
                "id": part.id,
                "Receipt_Date": part.Receipt_Date,
                "Receipt_No": part.Receipt_No,
                "Cost_Center": part.Cost_Center,
                "Utr_Ref": part.Utr_Ref,
                "Customer_Name": part.Customer_Name,
                "Amount": part.Amount,
                "Reference": modified_reference,
                "New_Reference": part.New_Reference,
                "On_Account": part.On_Account,
                "Remarks": part.Remarks,
                "Part_Serial_No": part.Part_Serial_No
            })

        attachment_url = (
            request._request.build_absolute_uri(parent.Attachment.url)
            if parent.Attachment else None
        )

        result.append({
            "receipt_parent": {
                "id": parent.id,
                "Receipt_Date": parent.Receipt_Date,
                "Receipt_No": parent.Receipt_No,
                "Bank_Cash": parent.Bank_Cash,
                "Branch": parent.Branch,
                "Check_Date": parent.Check_Date,
                "Check_No": parent.Check_No,
                "Division": parent.Division,
                "Narration": parent.Narration,
                "Utr_Ref": parent.Utr_Ref,
                "Academic_Year": parent.Academic_Year,
                "Attachment": attachment_url,
                "Receipt_Amount": receipt_amount
            },
            "receipt_parts": receipt_parts_data
        })

    return Response(result)


@api_view(['POST'])
def Update_Receipt_View(request):
    receipt_no = request.query_params.get('Receipt_No')

    if request.method == "POST":
        try:
            receipt_parts = request.data.getlist('receipt_part[]')
            if not receipt_parts:
                return Response({"error": "No receipt data provided."}, status=status.HTTP_400_BAD_REQUEST)

            # Step 1: Remove existing Receipt_Parts & their OB links
            existing_receipts = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_no)
            for old_part in existing_receipts:
                remove_receipt_from_opening_balance(old_part.Receipt_No, old_part.Customer_Name)
            existing_receipts.delete()

            # Step 2: Save new Receipt_Parts & update OB
            for receipt_data_str in receipt_parts:
                try:
                    receipt_data = json.loads(receipt_data_str)
                except json.JSONDecodeError:
                    return Response({"error": "Invalid JSON format in receipt part."}, status=status.HTTP_400_BAD_REQUEST)

                receipt_data['Receipt_No'] = receipt_no
                serializer = ReceiptPartsSerializer(data=receipt_data)
                if serializer.is_valid():
                    receipt_part = serializer.save()
                    update_opening_balance_references(receipt_part)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            # Step 3: Replace existing Receipt_Parent
            parent_data = request.data.dict()
            parent_data.pop('receipt_part[]', None)
            parent_data['Receipt_No'] = receipt_no
            Receipt_Parent_Bank.objects.filter(Receipt_No=receipt_no).delete()

            parent_serializer = ReceiptParentSerializer(data=parent_data)
            if parent_serializer.is_valid():
                parent_serializer.save()
            else:
                return Response(parent_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            return Response({"message": "Receipts updated successfully in both tables and OB references."}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def update_opening_balance_references(receipt_part):
    references = receipt_part.Reference or []
    receipt_no = receipt_part.Receipt_No
    receipt_date = receipt_part.Receipt_Date

    for ref in references:
        invoice_full = ref.get("Invoice_Number")
        adjust_amount = Decimal(str(ref.get("amount", 0)))

        if not invoice_full or adjust_amount <= 0:
            continue

        invoice_no = invoice_full.split(" ")[0]  # e.g., GISHPAB24250262

        try:
            ob = Opening_Balance_Sales.objects.get(Invoice_No=invoice_no)

            # Load existing reference JSON
            try:
                existing_refs = json.loads(ob.Reference or "[]")
            except:
                existing_refs = []

            used_total = sum(Decimal(str(r.get("Amount", 0))) for r in existing_refs if r.get("Receipt_No") != receipt_no)
            due_amount = (ob.Opb_Amount or Decimal("0.00")) - used_total

            # Check if already added
            updated = False
            for item in existing_refs:
                if item["Receipt_No"] == receipt_no:
                    old_amount = Decimal(str(item["Amount"]))
                    if old_amount != adjust_amount:
                        add_to_ob_history(
                            ob, action="EDIT", receipt_no=receipt_no,
                            old=old_amount, new=adjust_amount,
                            due_amount=due_amount
                        )
                    item["Amount"] = float(adjust_amount)
                    item["Receipt_Date"] = str(receipt_date)
                    item["Due_Amount"] = float(due_amount)
                    item["Timestamp"] = timezone.now().strftime("%Y-%m-%d %H:%M:%S")
                    updated = True
                    break

            if not updated:
                new_entry = {
                    "Receipt_No": receipt_no,
                    "Receipt_Date": str(receipt_date),
                    "Amount": float(adjust_amount),
                    "Due_Amount": float(due_amount),
                    "Timestamp": timezone.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                existing_refs.append(new_entry)
                add_to_ob_history(
                    ob, action="ADD", receipt_no=receipt_no,
                    new=adjust_amount, due_amount=due_amount
                )

            ob.Reference = json.dumps(existing_refs, cls=DecimalEncoder)
            used_total = sum(Decimal(str(r.get("Amount", 0))) for r in existing_refs if r.get("Amount") is not None)
            ob.Amount = max(Decimal("0.00"), (ob.Opb_Amount or Decimal("0.00")) - used_total)
            ob.save()

        except Opening_Balance_Sales.DoesNotExist:
            continue

def add_to_ob_history(ob, action, receipt_no, old=None, new=None, due_amount=None):
    try:
        history = json.loads(ob.history_reference or "[]")
    except:
        history = []

    history.append({
        "action": action,
        "receipt_no": receipt_no,
        "timestamp": timezone.now().strftime("%Y-%m-%d %H:%M:%S"),
        "old_amount": float(old) if old is not None else None,
        "new_amount": float(new) if new is not None else None,
        "due_amount": float(due_amount) if due_amount is not None else None
    })

    ob.history_reference = json.dumps(history, cls=DecimalEncoder)
    ob.save()



@api_view(['GET'])
def get_payment_details(request):
    invoice_number = request.query_params.get('Invoice_Number')
    if not invoice_number:
        return Response({'error': 'Invoice_Number is required'}, status=status.HTTP_400_BAD_REQUEST)
    try:
        invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(
            total_amount=Sum('Total_Amount')
        )
        invoice_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
        invoice_date = invoice_parent.Invoice_Date
        credit_days = int(invoice_parent.Cerdit_Days)
        due_date = invoice_date + timedelta(days=credit_days)
        due_days = (due_date - datetime.now().date()).days
        invoice_amount = invoice_data['total_amount'] or 0
        receipt_entries = Receipt_Parts_Bank.objects.filter(
            Reference__icontains=invoice_number
        )
        total_received = 0
        receipt_details = []
        for entry in receipt_entries:
            try:
                for reference in entry.Reference:
                    if reference.get('Invoice_Number') == invoice_number:
                        received_amount = reference.get('amount', 0)
                        if received_amount == 0 :
                            continue
                        total_received += received_amount
                        receipt_parent = Receipt_Parent_Bank.objects.filter(Receipt_No=entry.Receipt_No).first()
                        attachment_url = receipt_parent.Attachment.url if receipt_parent and receipt_parent.Attachment else None

                        receipt_details.append({
                            f'Receipt_No{len(receipt_details)+1}': entry.Receipt_No,
                            f'Received_Amount{len(receipt_details)+1}': received_amount,
                            f'Utr{len(receipt_details)+1}': entry.Utr_Ref,
                            f'Received_Amount{len(receipt_details)+1}_Date': entry.Receipt_Date.strftime('%Y-%m-%d'),
                            f'Attachment{len(receipt_details)+1}': attachment_url
                        })
            except Exception as e:
                print(f"Error processing entry: {entry.Receipt_No}, Error: {e}")
                continue
        due_amount = invoice_amount - total_received
        if due_amount == 0:
            Payment_Status = 'clear'
            due_days = 0
        elif due_amount > 0:
            if due_days >= 0:
                Payment_Status = 'due'
            else:
                Payment_Status = 'overdue'
        return Response({
            'Invoice_Number': invoice_number,
            'Invoice_Amount': invoice_amount,
            'Recieved_Amount': total_received,
            'Due_Amount': due_amount,
            'Due_Days': due_days,
            "Due_Date": due_date,
            "Payment_Status": Payment_Status,
            'Receipt_Details': receipt_details
        })
    except Invoice_Parent.DoesNotExist:
        return Response({'error': 'Invoice_Number not found in Invoice_Parent table'}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
# @api_view(['GET'])
# def get_payment_details(request):
#     invoice_number = request.query_params.get('Invoice_Number')
#     if not invoice_number:
#         return Response({'error': 'Invoice_Number is required'}, status=status.HTTP_400_BAD_REQUEST)
#     try:
#         invoice_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
#         invoice_date = invoice_parent.Invoice_Date
#         credit_days = int(invoice_parent.Cerdit_Days)
#         due_date = invoice_date + timedelta(days=credit_days)
#         due_days = (due_date - datetime.now().date()).days
#         if due_days > 0:
#             Payment_Status = 'due'
#         elif due_days < 0:
#             Payment_Status = 'overdue'
#         else:
#             Payment_Status = 'clear'
#             due_days = 0
#         invoice_data = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(
#             total_amount=Sum('Total_Amount')
#         )
#         invoice_amount = invoice_data['total_amount'] or 0
#         receipt_entries = Receipt_Parts_Bank.objects.filter(
#             Reference__icontains=invoice_number
#         )

#         total_received = 0
#         receipt_details = []
#         for entry in receipt_entries:
#             try:
#                 print(f"Raw Reference (Before Processing): {entry.Reference}")
#                 for reference in entry.Reference:
#                     print(f"Processing Reference: {reference}")
#                     if reference.get('Invoice_Number') == invoice_number:
#                         received_amount = reference.get('amount', 0)
#                         total_received += received_amount
#                         receipt_details.append({
#                             f'Receipt_No{len(receipt_details)+1}': entry.Receipt_No,
#                             f'Received_Amount{len(receipt_details)+1}': received_amount,
#                             f'Utr{len(receipt_details)+1}': entry.Utr_Ref,
#                             f'Received_Amount{len(receipt_details)+1}_Date': entry.Receipt_Date.strftime('%Y-%m-%d')
#                         })
#             except Exception as e:
#                 print(f"Error processing entry: {entry.Receipt_No}, Error: {e}")
#                 continue
#         return Response({
#             'Invoice_Number': invoice_number,
#             'Invoice_Amount': invoice_amount,
#             'Recieved_Amount': total_received,
#             'Due_Amount': invoice_amount - total_received,
#             'Due_Days': due_days,
#             "Due_Date": due_date,
#             "Payment_Status": Payment_Status,
#             'Receipt_Details': receipt_details
#         })
#     except Invoice_Parent.DoesNotExist:
#         return Response({'error': 'Invoice_Number not found in Invoice_Parent table'}, status=status.HTTP_404_NOT_FOUND)
#     except Exception as e:
#         return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def Get_Branch_Data(request):
    branch = request.query_params.get('Branch')
    billing_state = request.query_params.get('Billing_STATE')

    if branch and billing_state:
        try:
            branch_data = Master_Branch.objects.get(Branch_Name=branch)
            serialized_data1 = BranchMasterSerializer(branch_data)

            branch_state = serialized_data1.data['Branch_State_Name']

            if billing_state.strip().lower() == branch_state.strip().lower():
                Is_Igst = "No"
            else:
                Is_Igst = "Yes"

            response_data = serialized_data1.data
            response_data['Is_Igst'] = Is_Igst
            return Response(response_data, status=status.HTTP_200_OK)

        except Master_Branch.DoesNotExist:
            return Response({"error": "Branch not found."}, status=status.HTTP_404_NOT_FOUND)

    return Response({"error": "Branch parameter is required."}, status=status.HTTP_400_BAD_REQUEST)


# @api_view(['GET'])
# def display_generate_receipt_no(request):
#     branch = request.query_params.get("Branch")
#     division = request.query_params.get("Division")
#     date = request.query_params.get("Date")
#     if not branch or not division or not date:
#         return Response({"error": "Please provide Branch, Division, and Date."}, status=status.HTTP_400_BAD_REQUEST)
#     try:
#         date_obj = datetime.strptime(date, "%Y-%m-%d").date()
#     except ValueError:
#         return Response({"error": "Invalid date format. Use YYYY-MM-DD."}, status=status.HTTP_400_BAD_REQUEST)
#     receipt_no = generate_receipt_no(branch, division, date_obj)
#     return Response({"Receipt_No": receipt_no}, status=status.HTTP_200_OK)

@api_view(['GET'])
def display_generate_receipt_no(request):
    branch = request.query_params.get("Branch")
    division = request.query_params.get("Division")
    academic_year = request.query_params.get("Academic_Year")
    if not branch or not division or not academic_year:
        return Response({"error": "Please provide Branch, Division, and Academic_Year."}, status=status.HTTP_400_BAD_REQUEST)
    receipt_no = generate_receipt_no(branch, division, academic_year)
    return Response({"Receipt_No": receipt_no}, status=status.HTTP_200_OK)


@api_view(['GET'])
def Search_Sales_Account(request):
    search = request.query_params.get('Search', '')
    if request.method == 'GET':
        try:
            results = Master_Customer_Billing.objects.filter(
                Q(Customer_Name__icontains=search) | 
                Q(Customer_Code__icontains=search) | 
                Q(Sub_Code__icontains=search) | 
                Q(Address1__icontains=search) | 
                Q(City__icontains=search) | 
                Q(Pin_Code__icontains=search) | 
                Q(State__icontains=search) | 
                Q(Business_Type__icontains=search) | 
                Q(pan_number__icontains=search) | 
                Q(gst__icontains=search) | 
                Q(email__icontains=search) | 
                Q(Contact_Number__icontains=search) | 
                Q(Contact_Person__icontains=search) | 
                Q(Country__icontains=search)|                
                Q(Contact_Number2__icontains=search) |
                Q(Contact_Person2__icontains=search)
            ).exclude(Account__in=["Sundry Debtors", "Sundry Creditors"])
            serializer = MasterBillingSerializer(results, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred.", "details": str(e)}, 
                status=status.HTTP_400_BAD_REQUEST
            )

from django.http import JsonResponse
from django.views.decorators.http import require_GET
from django.utils.dateparse import parse_date
from .models import Master_Customer_Billing, Accounts_Debit_Credit
from decimal import Decimal, ROUND_HALF_UP

@api_view(['GET'])
@require_GET
def ledger_search(request):
    account_name = request.GET.get('account', None)
    from_date = request.GET.get('from', None)
    to_date = request.GET.get('to', None)
    
    filters = {}
    if from_date:
        filters['Document_Date__gte'] = parse_date(from_date)
    if to_date:
        filters['Document_Date__lte'] = parse_date(to_date)
    
    if account_name:
        matching_customers = Master_Customer_Billing.objects.filter(models.Q(Account__iexact=account_name) | models.Q(Group_Code__iexact=account_name)).values_list('Customer_Name', flat=True)
        if matching_customers:
            ledger_entries = Accounts_Debit_Credit.objects.filter(Account__in=matching_customers, **filters)
        else:
            ledger_entries = Accounts_Debit_Credit.objects.filter(Account__iexact=account_name, **filters)
    else:
        ledger_entries = Accounts_Debit_Credit.objects.filter(**filters)
    
    if not ledger_entries.exists():
        return JsonResponse({"message": "No ledger entries found"}, status=200)

    results = []
    document_numbers = ledger_entries.values_list('Document_No', flat=True).distinct()
    
    running_balance = Decimal('0.00')
    sorted_entries = Accounts_Debit_Credit.objects.filter(Document_No__in=document_numbers, **filters).order_by('Document_Date')

    for entry in sorted_entries:
        debit = Decimal(str(entry.Debit)) if entry.Debit is not None else Decimal('0.00')
        credit = Decimal(str(entry.Credit)) if entry.Credit is not None else Decimal('0.00')

        if Accounts_Debit_Credit.objects.filter(Document_No=entry.Document_No, Account__iexact=account_name, Debit__gt=0).exists():
            if credit <= 0:
                continue
        else:
            if debit <= 0:
                continue

        running_balance += debit - credit
        running_balance = running_balance.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

        balance_str = f"{running_balance} {'Cr' if running_balance >= 0 else 'Dr'}"
        if entry.Voucher_Type.strip() == "JV":
            balance_str = f"{abs(running_balance)} {'Dr' if running_balance >= 0 else 'Cr'}"

        results.append({
            "Voucher_Type": entry.Voucher_Type,
            "Document_No": entry.Document_No,
            "Document_Date": entry.Document_Date.strftime('%d-%m-%Y') if entry.Document_Date else None,
            "Account": entry.Account,
            "Debit": str(credit) if entry.Voucher_Type.strip() != "JV" else str(debit),
            "Credit": str(debit) if entry.Voucher_Type.strip() != "JV" else str(credit),
            "Balance": balance_str,
        })

    return JsonResponse({"ledger_entries": results}, safe=False)



@api_view(['GET'])
def get_accounts(request):
    search_term = request.GET.get('search', '').strip()

    if not search_term:
        return Response({"error": "Please provide a 'search' parameter."}, status=400)

    query = Q(Account__icontains=search_term)

    matching_accounts = Accounts_Debit_Credit.objects.filter(query).values_list("Account", flat=True).distinct()

    billing_query = Q(Account__icontains=search_term) | Q(Group_Code__icontains=search_term)
    matching_billing_accounts = Master_Customer_Billing.objects.filter(billing_query).values_list("Account", "Group_Code").distinct()

    # Format results
    results = [{"Account": account} for account in matching_accounts]
    results += [{"Account": account, "Group_Code": group_code} for account, group_code in matching_billing_accounts]

    if results:
        return Response(results)

    return Response({"message": "No account found matching the search criteria."}, status=404)



from rest_framework.decorators import api_view
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .models import JournalVoucher, Accounts_Debit_Credit
from django.shortcuts import get_object_or_404
from decimal import Decimal

@api_view(['POST', 'GET', 'PATCH'])
@require_http_methods(['POST', 'GET', 'PATCH'])
def journal_voucher(request, document_no=None):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)  
            if not isinstance(data, list):
                return JsonResponse({"error": "Expected a list of rows in the request body."}, status=400)

            branch = data[0].get('Branch', '')
            division = data[0].get('Division', '')
            document_date = data[0].get('Document_Date', '')
            new_document_no = Generate_Journal_Voucher_No(branch, division, document_date)

            total_debit = Decimal('0.00')
            total_credit = Decimal('0.00')

            for row in data:
                debit = Decimal(str(row.get('Debit', 0.00)))
                credit = Decimal(str(row.get('Credit', 0.00)))
                total_debit += debit
                total_credit += credit

            if total_debit != total_credit:
                return JsonResponse({"error": "Total debit and credit must be equal for the voucher."}, status=400)

            for row in data:
                document_no = new_document_no
                account = row.get('Account')
                debit = Decimal(str(row.get('Debit', 0.00)))
                credit = Decimal(str(row.get('Credit', 0.00)))
                narration = row.get('Narration', '')
                created_emp_no = row.get('Created_Emp_No', '')
                reference = row.get('Reference', '')

                branch = row.get('Branch', '')
                division = row.get('Division', '')

                if not document_no or not document_date or not account:
                    return JsonResponse({"error": "Document_No, Document_Date, and Account are required for each row."}, status=400)

                if isinstance(reference, dict):  
                    reference = [reference]    

                elif isinstance(reference, list):  
                    reference = reference  

                elif isinstance(reference, str):  
                    try:
                        parsed_ref = json.loads(reference)  
                        if isinstance(parsed_ref, dict):  
                            reference = [parsed_ref]  
                        elif isinstance(parsed_ref, list):  
                            reference = parsed_ref  
                        else:  
                            reference = []  
                    except json.JSONDecodeError:  
                        reference = []  

                jv_entry = JournalVoucher(
                    Document_No=document_no,
                    Document_Date=document_date,
                    Account=account,
                    Debit=debit,
                    Credit=credit,
                    Narration=narration,
                    Created_Emp_No=created_emp_no,
                    Reference=reference,  
                    Branch=branch,
                    Division=division
                )
                jv_entry.save()

                acc_entry = Accounts_Debit_Credit(
                    Voucher_Type="JV",
                    Document_No=document_no,
                    Document_Date=document_date,
                    Account=account,
                    Debit=debit,
                    Credit=credit,
                )
                acc_entry.save()
                print("Reference Before Saving:", reference)

            return JsonResponse({"message": "Journal Voucher created successfully."}, status=201)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)
        
    # elif request.method == 'GET':
    #     try:
    #         jv_entries = JournalVoucher.objects.all()  

    #         debit_entries = []  

    #         for entry in jv_entries:
    #             if isinstance(entry.Reference, str):
    #                 try:
    #                     reference = json.loads(entry.Reference)
    #                 except json.JSONDecodeError:
    #                     reference = []
    #             elif isinstance(entry.Reference, list):
    #                 reference = entry.Reference
    #             else:
    #                 reference = []

    #             if float(entry.Debit) > 0:
    #                 debit_entry = {
    #                     "Voucher_Type": entry.Voucher_Type,
    #                     "Document_No": entry.Document_No,
    #                     "Document_Date": entry.Document_Date.strftime('%d-%m-%Y'),
    #                     "Account": entry.Account,
    #                     "Debit": str(entry.Debit),
    #                     "Credit": str(entry.Credit),
    #                     "Narration": entry.Narration,
    #                     "Reference": reference,  
    #                     "Invoice_Data": []  
    #                 }

    #                 debit_receipt_no = reference[0]["Receipt_No"] if reference else None

    #                 invoice_data = []
    #                 for credit_entry in jv_entries:
    #                     if float(credit_entry.Credit) > 0:
    #                         try:
    #                             credit_reference = json.loads(credit_entry.Reference) if isinstance(credit_entry.Reference, str) else credit_entry.Reference
    #                         except json.JSONDecodeError:
    #                             credit_reference = []
    #                         if isinstance(credit_entry.Info, str):
    #                             try:
    #                                 credit_info = json.loads(credit_entry.Info)
    #                             except json.JSONDecodeError:
    #                                 credit_info = []
    #                         elif isinstance(credit_entry.Info, list):
    #                             credit_info = credit_entry.Info
    #                         else:
    #                             credit_info = []
    #                         for info_item in credit_info:
    #                             if info_item.get("Receipt_No") == debit_receipt_no:
    #                                 invoice_data.append({
    #                                     "credit_amount": credit_reference[0].get("credit_amount", 0) if credit_reference else 0,
    #                                     "Invoice_Number": credit_reference[0].get("Invoice_Number", "") if credit_reference else "",
    #                                     "Account": credit_entry.Account
    #                                 })

    #                 debit_entry["Invoice_Data"] = invoice_data
    #                 debit_entries.append(debit_entry)  # Add this debit entry to the list

    #         return JsonResponse(debit_entries, safe=False, status=200)

    #     except Exception as e:
    #         return JsonResponse({"error": str(e)}, status=500)
    #     # try:
    #     #     jv_entries = JournalVoucher.objects.all()

    #     #     response_data = []
    #     #     for entry in jv_entries:
    #     #         response_data.append({
    #     #             "Voucher_Type": entry.Voucher_Type,
    #     #             "Document_No": entry.Document_No,
    #     #             "Document_Date": entry.Document_Date.strftime('%d-%m-%Y'),
    #     #             "Account": entry.Account,
    #     #             "Debit": str(entry.Debit),
    #     #             "Credit": str(entry.Credit),
    #     #             "Narration": entry.Narration,
    #     #             "Reference": entry.Reference,
    #     #         })

    #     #     return JsonResponse(response_data, safe=False, status=200)

    #     # except Exception as e:
    #     #     return JsonResponse({"error": str(e)}, status=500)
    elif request.method == 'GET':
        try:
            jv_entries = JournalVoucher.objects.all()

            debit_entries = []

            for entry in jv_entries:
                if isinstance(entry.Reference, str):
                    try:
                        reference = json.loads(entry.Reference)
                    except json.JSONDecodeError:
                        print(f"Could not decode Reference for debit entry {entry.pk}")
                        reference = []
                elif isinstance(entry.Reference, list):
                    reference = entry.Reference
                else:
                    reference = []

                if float(entry.Debit) > 0:
                    debit_entry = {
                        "Voucher_Type": entry.Voucher_Type,
                        "Document_No": entry.Document_No,
                        "Document_Date": entry.Document_Date.strftime('%d-%m-%Y'),
                        "Account": entry.Account,
                        "Debit": str(entry.Debit),
                        "Credit": str(entry.Credit),
                        "Narration": entry.Narration,
                        "Reference": reference,
                        "Invoice_Data": []
                    }

                    invoice_data = []

                    for credit_entry in jv_entries:
                        if float(credit_entry.Credit) > 0:
                            if isinstance(credit_entry.Reference, str):
                                try:
                                    credit_reference = json.loads(credit_entry.Reference)
                                except json.JSONDecodeError:
                                    credit_reference = []
                            elif isinstance(credit_entry.Reference, list):
                                credit_reference = credit_entry.Reference
                            else:
                                credit_reference = []

                            if credit_entry.Document_No == entry.Document_No:
                                for ref_item in credit_reference:
                                    invoice_data.append({
                                        "credit_amount": ref_item.get("credit_amount", 0),
                                        "Invoice_Number": ref_item.get("Invoice_Number", ""),
                                        "Account": credit_entry.Account
                                    })

                    debit_entry["Invoice_Data"] = invoice_data
                    debit_entries.append(debit_entry)

            return JsonResponse(debit_entries, safe=False, status=200)

        except Exception as e:
            import traceback
            return JsonResponse({"error": str(e)}, status=500)
    
    elif request.method == 'PATCH':
        try:
            data = request.data
            if not isinstance(data, list):
                return JsonResponse({"error": "Expected a list of rows in the request body."}, status=400)

            total_debit = Decimal('0.00')
            total_credit = Decimal('0.00')

            for row in data:
                debit = Decimal(str(row.get('Debit', 0.00)))
                credit = Decimal(str(row.get('Credit', 0.00)))
                total_debit += debit
                total_credit += credit

            if total_debit != total_credit:
                return JsonResponse({"error": "Total debit and credit must be equal for the voucher."}, status=400)

            document_no = data[0].get('Document_No')
            if not document_no:
                return JsonResponse({"error": "Document_No is required in the request body."}, status=400)

            JournalVoucher.objects.filter(Document_No=document_no).delete()
            Accounts_Debit_Credit.objects.filter(Document_No=document_no, Voucher_Type="JV").delete()

            for row in data:
                document_date = row.get('Document_Date')
                account = row.get('Account')
                debit = row.get('Debit', 0.00)
                credit = row.get('Credit', 0.00)
                narration = row.get('Narration', '')
                created_emp_no = row.get('Created_Emp_No', '')
                reference = row.get('Reference', '')
                branch = row.get('Branch', '')
                division = row.get('Division', '')

                if not document_date or not account:
                    return JsonResponse({"error": "Document_Date and Account are required for each row."}, status=400)

                if isinstance(reference, dict):
                    reference = [reference]  
                elif isinstance(reference, list):
                    reference = reference  
                elif isinstance(reference, str):
                    try:
                        parsed_ref = json.loads(reference)
                        if isinstance(parsed_ref, dict):
                            reference = [parsed_ref]  
                        elif isinstance(parsed_ref, list):
                            reference = parsed_ref  
                        else:
                            reference = []  
                    except json.JSONDecodeError:
                        reference = []  

                jv_entry = JournalVoucher(
                    Document_No=document_no,
                    Document_Date=document_date,
                    Account=account,
                    Debit=debit,
                    Credit=credit,
                    Narration=narration,
                    Created_Emp_No=created_emp_no,
                    Reference=reference,  
                    Branch=branch,
                    Division=division
                )
                jv_entry.save()

                acc_entry = Accounts_Debit_Credit(
                    Voucher_Type="JV",
                    Document_No=document_no,
                    Document_Date=document_date,
                    Account=account,
                    Debit=debit,
                    Credit=credit,
                )
                acc_entry.save()

            return JsonResponse({"message": "Journal Voucher updated successfully."}, status=200)

        except Exception as e:
            return JsonResponse({"error": str(e)}, status=500)


def Generate_Journal_Voucher_No(branch, division, date):
    if isinstance(date, str):
        try:
            date = datetime.strptime(date, "%Y-%m-%d")
        except ValueError:
            return {"error": "Invalid date format. Expected YYYY-MM-DD."}
    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')
    branch_code = ""
    if branch:
        try:
            branch_code = Master_Branch.objects.get(Branch_Name=branch).Branch
        except ObjectDoesNotExist:
            branch_code = ""
    division_code = ""
    if division:
        try:
            division_code = Master_Company_Division.objects.get(Company_Division=division).Division_Code
        except ObjectDoesNotExist:
            division_code = ""
    latest_document_no = (
        JournalVoucher.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Document_No'))
    )
    if latest_document_no['max_count']:
        numeric_part = latest_document_no['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1
    formatted_count = f'{count:04}'
    document_no = f'JV{division_code}{branch_code}{academic_year}{formatted_count}'
    return document_no



import ast  

@api_view(['GET'])
def get_reference_amount(request):
    if request.method == 'GET':
        receipts = Receipt_Parts_Bank.objects.exclude(New_Reference__isnull=True).exclude(New_Reference=0).values(
            'New_Reference', 'Receipt_No', 'Customer_Name'
        )

        results = []
        total_new_reference = 0
        total_used_amount = 0

        for receipt in receipts:
            receipt_no = receipt['Receipt_No']
            new_reference = float(receipt['New_Reference'])
            total_new_reference += new_reference

            status = "Unused"
            used_amount = 0

            journal_entries = JournalVoucher.objects.exclude(Reference__isnull=True).values_list('Reference', flat=True)

            for entry in journal_entries:
                try:
                    reference_data = ast.literal_eval(entry) if isinstance(entry, str) else entry

                    if isinstance(reference_data, list):
                        for ref in reference_data:
                            if isinstance(ref, dict) and ref.get("Receipt_No") == receipt_no:
                                used_amount += float(ref.get("Amount", 0))
                                status = "Used"

                except Exception as e:
                    print(f"Error processing reference: {e} - Data: {entry}")

            total_used_amount += used_amount

            results.append({
                "New_Reference": new_reference,
                "Receipt_No": receipt_no,
                "Customer_Name": receipt['Customer_Name'],
                "Status": status,
                "Used_Amount": used_amount,
                "Available_Amount": new_reference - used_amount
            })

        summary = {
            "Total_Amount": total_new_reference,
            "Total_Used_Amount": total_used_amount,
            "Total_Available_Amount": total_new_reference - total_used_amount
        }

        return Response({"data": results, "summary": summary})




@api_view(['GET'])
def search_quotation(request):
    search=request.query_params.get('Search')
    company_name = request.query_params.get('Company_Name')
    division = request.query_params.get('Division')
    try:
        if search =="null" or search.strip()=="":
            result1 = Parent_Quotation.objects.filter(Customer_Name=company_name)
            serializer=ParentQuotationSerializer(result1,many=True)
            quotation_datas=serializer.data
            document_nos=[quotation['Document_No'] for quotation in quotation_datas]
            total_amounts=Parts_Parent.objects.filter(Document_No__in=document_nos).values('Document_No').annotate(Total_Amount_Sum=Sum('Total_Amount'))
            total_amount_map = {entry['Document_No']: entry['Total_Amount_Sum'] for entry in total_amounts}
            for quotation in quotation_datas:
                quotation['Total_Amount_Sum'] = total_amount_map.get(quotation['Document_No'], 0)
            return Response(quotation_datas, status=status.HTTP_200_OK)
        results = Parent_Quotation.objects.filter(
            Q(Document_No__icontains=search) |
            Q(Document_Date__icontains=search) |
            Q(Customer_Name__icontains=search) |
            Q(Customer_Code__icontains=search) |
            Q(Customer_Sub_Code__icontains=search) |
            Q(Customer_Address__icontains=search) |
            Q(Customer_City__icontains=search) |
            Q(Customer_Pin_Code__icontains=search) |
            Q(Customer_State__icontains=search) |
            Q(Customer_Gst__icontains=search) |
            Q(Customer_Email__icontains=search) |
            Q(Customer_Contact_Person__icontains=search) |
            Q(Customer_Mobile_Number__icontains=search) |
            Q(Customer_Group_Code__icontains=search) |
            Q(Consignee_Customer_Code__icontains=search) |
            Q(Consignee_Sub_Code__icontains=search) |
            Q(Consignee_Address__icontains=search) |
            Q(Consignee_City__icontains=search) |
            Q(Consignee_Pin_Code__icontains=search) |
            Q(Consignee_State__icontains=search) |
            Q(Consignee_Gst__icontains=search) |
            Q(Consignee_Email__icontains=search) |
            Q(Consignee_Contact_Person__icontains=search) |
            Q(Consignee_Mobile_Number__icontains=search) |
            Q(Branch__icontains=search) |
            Q(Branch_GST__icontains=search) |
            Q(Branch_Email__icontains=search) |
            Q(Branch_Address__icontains=search) |
            Q(Company_Name__icontains=search) |
            Q(Cost_Center__icontains=search) |
            Q(Branch_Code__icontains=search) |
            Q(Branch_Region__icontains=search) |
            Q(Division__icontains=search) |
            Q(Sales_Executive__icontains=search) |
            Q(Narration__icontains=search) |
            Q(Customer_Enq_Ref__icontains=search) |
            Q(Customer_Enq_Date__icontains=search) |
            Q(Contact_Person__icontains=search) |
            Q(Sales_Enq_No__icontains=search) |
            Q(Sales_Enq_Date__icontains=search) |
            Q(Validity_Period__icontains=search) |
            Q(Validity_Period_Date__icontains=search) |
            Q(Academic_Year__icontains=search) |
            Q(Payment_Terms__icontains=search) |
            Q(Cp_Mobile_No__icontains=search) |
            Q(Dms_Ticket_No__icontains=search) |
            Q(Dms_Ticket_Date__icontains=search) |
            Q(Is_Igst__icontains=search) |
            Q(Place_Of_Supply__icontains=search) |
            Q(Es_En_No__icontains=search) |
            Q(Shipping_Instructions__icontains=search),
            Division=division)
        quotation_serializer=ParentQuotationSerializer(results,many=True)
        quotation_data=quotation_serializer.data
        document_nos=[quotation['Document_No'] for quotation in quotation_data]
        total_amounts=Parts_Parent.objects.filter(Document_No__in=document_nos).values('Document_No').annotate(Total_Amount_Sum=Sum('Total_Amount'))
        total_amount_map = {entry['Document_No']: entry['Total_Amount_Sum'] for entry in total_amounts}
        for quotation in quotation_data:
            quotation['Total_Amount_Sum'] = total_amount_map.get(quotation['Document_No'], 0)
        return Response(quotation_data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
def search_lso(request):
    search = request.query_params.get('Search')
    document_no = request.query_params.get('Document_No')
    if not document_no:
        return Response({'error': 'Document_No is required'}, status=status.HTTP_400_BAD_REQUEST)
    document_no_list = document_no.split(',')
    try:
        if search =="null" or search.strip()=="":
            result1 = Lso_Parent.objects.filter(Document_No__in=document_no_list)
            serializer = LSOParentSerializer(result1, many=True)
            lso_data = serializer.data
            lso_numbers = [lso['Lso_Number'] for lso in lso_data]
            total_amounts = Lso_Parts.objects.filter(Lso_Number__in=lso_numbers).values('Lso_Number').annotate(Total_Amount_Sum=Sum('Total_Amount'))
            total_amount_map = {entry['Lso_Number']: entry['Total_Amount_Sum'] for entry in total_amounts}
            for lso in lso_data:
                lso['Total_Amount_Sum'] = total_amount_map.get(lso['Lso_Number'], 0)
            return Response(lso_data, status=status.HTTP_200_OK)
        results = Lso_Parent.objects.filter(
            Q(Document_No__icontains=search) |
            Q(Document_Date__icontains=search) |
            Q(Customer_Name__icontains=search) |
            Q(Customer_Code__icontains=search) |
            Q(Customer_Sub_Code__icontains=search) |
            Q(Customer_Address__icontains=search) |
            Q(Customer_City__icontains=search) |
            Q(Customer_Pin_Code__icontains=search) |
            Q(Customer_State__icontains=search) |
            Q(Customer_Gst__icontains=search) |
            Q(Customer_Email__icontains=search) |
            Q(Customer_Contact_Person__icontains=search) |
            Q(Customer_Mobile_Number__icontains=search) |
            Q(Customer_Group_Code__icontains=search) |
            Q(Consignee_Customer_Code__icontains=search) |
            Q(Consignee_Sub_Code__icontains=search) |
            Q(Consignee_Address__icontains=search) |
            Q(Consignee_City__icontains=search) |
            Q(Consignee_Pin_Code__icontains=search) |
            Q(Consignee_State__icontains=search) |
            Q(Consignee_Gst__icontains=search) |
            Q(Consignee_Email__icontains=search) |
            Q(Consignee_Contact_Person__icontains=search) |
            Q(Consignee_Mobile_Number__icontains=search) |
            Q(Branch__icontains=search) |
            Q(Branch_GST__icontains=search) |
            Q(Branch_Email__icontains=search) |
            Q(Branch_Address__icontains=search) |
            Q(Company_Name__icontains=search) |
            Q(Cost_Center__icontains=search) |
            Q(Branch_Code__icontains=search) |
            Q(Branch_Region__icontains=search) |
            Q(Division__icontains=search) |
            Q(Sales_Executive__icontains=search) |
            Q(Narration__icontains=search) |
            Q(Customer_Enq_Ref__icontains=search) |
            Q(Customer_Enq_Date__icontains=search) |
            Q(Contact_Person__icontains=search) |
            Q(Sales_Enq_No__icontains=search) |
            Q(Sales_Enq_Date__icontains=search) |
            Q(Validity_Period__icontains=search) |
            Q(Validity_Period_Date__icontains=search) |
            Q(Academic_Year__icontains=search) |
            Q(Payment_Terms__icontains=search) |
            Q(Cp_Mobile_No__icontains=search) |
            Q(Dms_Ticket_No__icontains=search) |
            Q(Dms_Ticket_Date__icontains=search) |
            Q(Is_Igst__icontains=search) |
            Q(Place_Of_Supply__icontains=search) |
            Q(Es_En_No__icontains=search) |
            Q(Shipping_Instructions__icontains=search) |
            Q(Po_Date__icontains=search) |
            Q(Po_Amount__icontains=search) |
            Q(Po_Number__icontains=search) |
            Q(Lso_Number__icontains=search) |
            Q(Lso_Date__icontains=search),
            Document_No__in=document_no_list
        )
        serializer = LSOParentSerializer(results, many=True)
        lso_data = serializer.data
        lso_numbers = [lso['Lso_Number'] for lso in lso_data]
        total_amounts = Lso_Parts.objects.filter(Lso_Number__in=lso_numbers).values('Lso_Number').annotate(Total_Amount_Sum=Sum('Total_Amount'))
        total_amount_map = {entry['Lso_Number']: entry['Total_Amount_Sum'] for entry in total_amounts}
        for lso in lso_data:
            lso['Total_Amount_Sum'] = total_amount_map.get(lso['Lso_Number'], 0)
        return Response(lso_data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def search_invoice(request):
    search = request.query_params.get('Search')
    lso_number = request.query_params.get('Lso_Number')
    
    if not lso_number:
        return Response({'error': 'Lso_Number is required'}, status=status.HTTP_400_BAD_REQUEST)
    
    lso_number_list = lso_number.split(',')
    
    try:
        if not search or search.strip().lower() in ["", "null"]:
            result1 = Invoice_Parent.objects.filter(Lso_Number__in=lso_number_list)
            serializer = InvoiceParentSerializer(result1, many=True)
            invoice_data = serializer.data
            
            invoice_numbers = [invoice['Invoice_Number'] for invoice in invoice_data]
            total_amounts = Invoice_Parts.objects.filter(Invoice_Number__in=invoice_numbers)
            total_amounts = total_amounts.values('Invoice_Number').annotate(Total_Amount_Sum=Sum('Total_Amount'))
            
            total_amount_map = {entry['Invoice_Number']: entry['Total_Amount_Sum'] for entry in total_amounts}
            
            for invoice in invoice_data:
                invoice['Total_Amount_Sum'] = total_amount_map.get(invoice['Invoice_Number'], 0)
            
            return Response(invoice_data, status=status.HTTP_200_OK)
        
        results = Invoice_Parent.objects.filter(
            Q(Document_No__icontains=search) |
            Q(Document_Date__icontains=search) |
            Q(Customer_Name__icontains=search) |
            Q(Customer_Code__icontains=search) |
            Q(Customer_Sub_Code__icontains=search) |
            Q(Customer_Address__icontains=search) |
            Q(Customer_City__icontains=search) |
            Q(Customer_Pin_Code__icontains=search) |
            Q(Customer_State__icontains=search) |
            Q(Customer_Gst__icontains=search) |
            Q(Customer_Email__icontains=search) |
            Q(Customer_Contact_Person__icontains=search) |
            Q(Customer_Mobile_Number__icontains=search) |
            Q(Customer_Group_Code__icontains=search) |
            Q(Consignee_Customer_Code__icontains=search) |
            Q(Consignee_Sub_Code__icontains=search) |
            Q(Consignee_Address__icontains=search) |
            Q(Consignee_City__icontains=search) |
            Q(Consignee_Pin_Code__icontains=search) |
            Q(Consignee_State__icontains=search) |
            Q(Consignee_Gst__icontains=search) |
            Q(Consignee_Email__icontains=search) |
            Q(Consignee_Contact_Person__icontains=search) |
            Q(Consignee_Mobile_Number__icontains=search) |
            Q(Branch__icontains=search) |
            Q(Branch_GST__icontains=search) |
            Q(Branch_Email__icontains=search) |
            Q(Branch_Address__icontains=search) |
            Q(Company_Name__icontains=search) |
            Q(Cost_Center__icontains=search) |
            Q(Branch_Code__icontains=search) |
            Q(Branch_Region__icontains=search) |
            Q(Division__icontains=search) |
            Q(Sales_Executive__icontains=search) |
            Q(Narration__icontains=search) |
            Q(Payment_Terms__icontains=search) |
            Q(Invoice_Number__icontains=search) |
            Q(Invoice_Date__icontains=search),
            Lso_Number__in=lso_number_list
        )
        
        serializer = InvoiceParentSerializer(results, many=True)
        invoice_data = serializer.data
        
        invoice_numbers = [invoice['Invoice_Number'] for invoice in invoice_data]
        total_amounts = Invoice_Parts.objects.filter(Invoice_Number__in=invoice_numbers)
        total_amounts = total_amounts.values('Invoice_Number').annotate(Total_Amount_Sum=Sum('Total_Amount'))
        
        total_amount_map = {entry['Invoice_Number']: entry['Total_Amount_Sum'] for entry in total_amounts}
        
        for invoice in invoice_data:
            invoice['Total_Amount_Sum'] = total_amount_map.get(invoice['Invoice_Number'], 0)
        
        return Response(invoice_data, status=status.HTTP_200_OK)
    
    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PATCH'])
def Update_Lead_Opprtunity(request):
    lead_id = request.query_params.get("Lead_Id")
    try:
        if request.method == "PATCH":
            lead_obj = Lead_Opportunity.objects.get(Lead_OPP_Id=lead_id)
            serializer=LeadOpportunitySerializer(lead_obj,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def Get_Lead_Data(request):
    lead_id = request.query_params.get('Lead_ID')
    emp_no = request.query_params.get('Emp_No')
    visit_no = request.query_params.get('Visit_No')
    if not lead_id:
        return Response({"error": "Lead_ID and Emp_No  parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        obj1 = Lead_Opportunity.objects.get(Lead_OPP_Id=lead_id)
        serializer1 = LeadOpportunitySerializer(obj1)
        obj2 = Sales.objects.filter(Lead_ID=lead_id).order_by('-id')
        second_last_obj = obj2[1] if obj2.count() > 1 else None
        specified_fields = [
            'Prospect_Status', 'Equipment_model', 'Call_Type', 'Lead_Type', 'Customer_type',
            'Company_Name', 'District', 'Email', 'Customer_Contact_Name',
            'Customer_Contact_Number', 'Working_segment', 'Lead_From'
        ]
        response_data = serializer1.data
        if second_last_obj:
            sales_data = Sales.objects.filter(id=second_last_obj.id).values(*specified_fields).first()
            if sales_data:
                response_data.update(sales_data)
        obj3 = Sales.objects.filter(Lead_ID=lead_id,visit=visit_no).values('Visit_Date', 'visit').first()
        if obj3:
            response_data["Visit_Date"] = obj3.get("Visit_Date")
            response_data["Visit"] = obj3.get("visit")
        Conversion_Status = []
        if not response_data.get("Lead_Quotation") and not response_data.get("Lead_Lso") and not response_data.get("Lead_Invoice"):
            quotation_view = Conversion_Drop_Down.objects.filter(Conversion_Drop_Down_Name="All")
            if quotation_view:
                Conversion_Status.extend([
                    {"id": index + 1, "Type_Of_Conversion_Status": status}
                    for index, status in enumerate(quotation_view.values_list('values_list', flat=True)[0])
                ])
        
        elif response_data.get("Lead_Quotation") and not response_data.get("Lead_Lso") and not response_data.get("Lead_Invoice"):
            quotation_view = Conversion_Drop_Down.objects.filter(Conversion_Drop_Down_Name="Quotation")
            if quotation_view:
                Conversion_Status.extend([
                    {"id": index + 1, "Type_Of_Conversion_Status": status}
                    for index, status in enumerate(quotation_view.values_list('values_list', flat=True)[0])
                ])
        
        elif response_data.get("Lead_Quotation") and response_data.get("Lead_Lso") and not response_data.get("Lead_Invoice"):
            lso_view = Conversion_Drop_Down.objects.filter(Conversion_Drop_Down_Name='Lso')
            if lso_view:
                Conversion_Status.extend([
                    {"id": index + 1, "Type_Of_Conversion_Status": status}
                    for index, status in enumerate(lso_view.values_list('values_list', flat=True)[0])
                ])
        
        elif response_data.get("Lead_Quotation") and response_data.get("Lead_Lso") and response_data.get("Lead_Invoice"):
            invoice_view = Conversion_Drop_Down.objects.filter(Conversion_Drop_Down_Name='Invoice')
            if invoice_view:
                Conversion_Status.extend([
                    {"id": index + 1, "Type_Of_Conversion_Status": status}
                    for index, status in enumerate(invoice_view.values_list('values_list', flat=True)[0])
                ])
        division=response_data.get("Divison")
        is_assigned = Assign_Opportunity.objects.filter(
            Lead_OPP_Id=lead_id, 
            Assign_Emp_No=emp_no, 
            Assign_Status__isnull=True
        ).exists()
        if is_assigned:
            response_data["Lead_Type"] = "Assigned Leads"
        else:
            lead_count = Sales.objects.filter(Lead_ID=lead_id).count()
            if lead_count == 1:
                response_data["Lead_Type"] = "New Lead Enquiry"
            elif lead_count > 1:
                response_data["Lead_Type"] = "Old Lead Follow Up"
            else:
                response_data["Lead_Type"] = "New Lead Enquiry"
            # lead_exists = Sales.objects.filter(Lead_ID=lead_id).exists()
            # response_data["Lead_Type"] = "Old Lead Follow Up" if lead_exists else "New Lead Enquiry"
        return Response({"Lead_Data": response_data,"Conversion_Status": Conversion_Status}, status=status.HTTP_200_OK)
    except Lead_Opportunity.DoesNotExist:
        return Response({"error": "Lead Opportunity not found"}, status=status.HTTP_404_NOT_FOUND)
    except Exception as e:
        return Response({"error": "An unexpected error occurred", "details": str(e)}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def search_all(request):
    search = request.query_params.get('Search')
    company_name = request.query_params.get('Company_Name')
    division = request.query_params.get('Division')
    document_nos = request.query_params.get('Document_No')
    lso_numbers = request.query_params.get('Lso_Number')

    try:
        # Fetch Quotation Data
        if search and search.lower() != "null":
            search_values = search.split(",")
            quotations = Parent_Quotation.objects.filter(
                Q(Document_No__in=search_values) |
                Q(Customer_Name__icontains=search) |
                Q(Customer_Email__icontains=search) |
                Q(Customer_Gst__icontains=search) |
                Q(Division__icontains=search),
                Division=division
            )
        else:
            quotations = Parent_Quotation.objects.filter(Customer_Name=company_name)

        quotation_serializer = ParentQuotationSerializer(quotations, many=True)
        quotation_data = quotation_serializer.data

        # 🔹 Fetch Total Amount for each Quotation
        doc_nos = [q['Document_No'] for q in quotation_data]
        total_amounts_quot = Parts_Parent.objects.filter(Document_No__in=doc_nos).values('Document_No').annotate(Total_Amount_Sum=Sum('Total_Amount'))
        total_amount_quot_map = {entry['Document_No']: entry['Total_Amount_Sum'] for entry in total_amounts_quot}

        for q in quotation_data:
            q['Total_Amount_Sum'] = total_amount_quot_map.get(q['Document_No'], 0)

        # Fetch LSO Data if Document_No is provided
        lso_data = []
        if document_nos:
            document_no_list = document_nos.split(",")
            lso_results = Lso_Parent.objects.filter(Document_No__in=document_no_list)
            lso_serializer = LSOParentSerializer(lso_results, many=True)
            lso_data = lso_serializer.data

            # 🔹 Fetch Total Amount for each LSO
            lso_nos = [lso['Lso_Number'] for lso in lso_data]
            total_amounts_lso = Lso_Parts.objects.filter(Lso_Number__in=lso_nos).values('Lso_Number').annotate(Total_Amount_Sum=Sum('Total_Amount'))
            total_amount_lso_map = {entry['Lso_Number']: entry['Total_Amount_Sum'] for entry in total_amounts_lso}

            for lso in lso_data:
                lso['Total_Amount_Sum'] = total_amount_lso_map.get(lso['Lso_Number'], 0)

        # Fetch Invoice Data if Lso_Number is provided
        invoice_data = []
        if lso_numbers:
            lso_number_list = lso_numbers.split(",")
            invoices = Invoice_Parent.objects.filter(Lso_Number__in=lso_number_list)
            invoice_serializer = InvoiceParentSerializer(invoices, many=True)
            invoice_data = invoice_serializer.data

            # 🔹 Fetch Total Amount for each Invoice
            invoice_nos = [inv['Invoice_Number'] for inv in invoice_data]
            total_amounts_inv = Invoice_Parts.objects.filter(Invoice_Number__in=invoice_nos).values('Invoice_Number').annotate(Total_Amount_Sum=Sum('Total_Amount'))
            total_amount_inv_map = {entry['Invoice_Number']: entry['Total_Amount_Sum'] for entry in total_amounts_inv}

            for inv in invoice_data:
                inv['Total_Amount_Sum'] = total_amount_inv_map.get(inv['Invoice_Number'], 0)

        return Response({
            "Quotations": quotation_data,
            "LSOs": lso_data,
            "Invoices": invoice_data
        }, status=status.HTTP_200_OK)

    except Exception as e:
        return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)

@api_view(['POST'])
def Discussion_End_Post(request):
    if request.method == 'POST':
        serializer = DiscussionEndDataSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def display_generate_receipt_no_cash(request):
    branch = request.query_params.get("Branch")
    division = request.query_params.get("Division")
    academic_year = request.query_params.get("Academic_Year")
    if not branch or not division or not academic_year:
        return Response({"error": "Please provide Branch, Division, and Academic_Year."}, status=status.HTTP_400_BAD_REQUEST)
    receipt_no = generate_receipt_no_cash(branch, division, academic_year)
    return Response({"Receipt_No": receipt_no}, status=status.HTTP_200_OK)

def _update_lead_visit_date(lead_id, visit_date):
    """
    Mirror the next visit date onto the Lead.visit_date (date) and Lead.Date (datetime)
    columns so list views and follow-up cards can show date & time.
    """
    if not lead_id or not visit_date:
        return
    try:
        visit_date_only = visit_date.date() if hasattr(visit_date, 'date') else visit_date
        lead_obj = Lead.objects.filter(Lead_Id=lead_id).first()
        if lead_obj and visit_date_only:
            lead_obj.visit_date = visit_date_only
            try:
                lead_obj.Date = visit_date  # keep full datetime for time display
            except Exception:
                pass
            lead_obj.save(update_fields=['visit_date', 'Date'])
    except Exception as e:
        # Do not block the main flow; just log.
        print(f"Failed to mirror visit date to Lead: {e}")


@api_view(['POST'])
def Next_Visit_Date(request):
    if request.method == 'POST':
        lead_id = request.data.get('Lead_ID')
        next_visit_date = request.data.get('Next_Visit_Date')
        
        # Check if a follow-up with the same lead & date already exists
        if lead_id and next_visit_date:
            try:
                from django.utils.dateparse import parse_datetime
                
                # Parse the datetime string to datetime object (handles both date and datetime)
                if isinstance(next_visit_date, str):
                    # Try parsing as datetime first, then as date if that fails
                    visit_date = parse_datetime(next_visit_date)
                    if not visit_date:
                        from django.utils.dateparse import parse_date
                        date_obj = parse_date(next_visit_date)
                        if date_obj:
                            # Convert date to datetime at midnight
                            from datetime import datetime
                            visit_date = datetime.combine(date_obj, datetime.min.time())
                else:
                    visit_date = next_visit_date
                
                if visit_date:
                    # For comparison, we'll match by date only (not time) to find existing follow-ups
                    from django.utils import timezone
                    visit_date_only = visit_date.date() if hasattr(visit_date, 'date') else visit_date
                    
                    existing_followup = Updated_Next_Visit_Date.objects.filter(
                        Lead_ID=lead_id,
                        Next_Visit_Date__date=visit_date_only
                    ).first()
                    
                    if existing_followup:
                        # Update existing follow-up
                        serializer = UpdatedNextVisitDateSerializer(existing_followup, data=request.data, partial=True)
                        if serializer.is_valid():
                            serializer.save()
                            _update_lead_visit_date(lead_id, visit_date)
                            return Response(serializer.data, status=status.HTTP_200_OK)
                        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
            except Exception as e:
                # If parsing fails, continue with create
                import traceback
                print(f"Error parsing next visit date: {e}")
                print(traceback.format_exc())
                pass
        
        # Create new follow-up
        serializer = UpdatedNextVisitDateSerializer(data=request.data)
        if serializer.is_valid():
            follow_up = serializer.save()
            # Try mirroring to Lead table if we have a parsed date
            try:
                from django.utils.dateparse import parse_datetime, parse_date
                visit_date = None
                if isinstance(next_visit_date, str):
                    visit_date = parse_datetime(next_visit_date)
                    if not visit_date:
                        date_obj = parse_date(next_visit_date)
                        if date_obj:
                            from datetime import datetime
                            visit_date = datetime.combine(date_obj, datetime.min.time())
                else:
                    visit_date = next_visit_date
                if visit_date:
                    _update_lead_visit_date(lead_id, visit_date)
            except Exception as e:
                print(f"Failed to parse/mirror visit date on create: {e}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def Parent_Lso_View(request):
    if request.method == 'GET':
        lso_no = request.query_params.get('Lso_No')
        if lso_no:
            try:
                objs1=Lso_Parent.objects.get(Lso_Number=lso_no)
                serializer1=LSOParentSerializer(objs1)
                serializer1_data=serializer1.data.copy()
                branch_name = serializer1_data.get('Branch')
                try:
                    branch_obj = Master_Branch.objects.get(Branch_Name=branch_name)
                    serializer1_data['company_address_line1']=branch_obj.Branch_Address
                    serializer1_data['company_city']=branch_obj.Branch_City
                    serializer1_data['company_gstin']=branch_obj.Branch_GSTIN
                    serializer1_data['company_email']=branch_obj.Branch_Contact_Email
                    serializer1_data['documentType']="Sales Order"
                    serializer1_data['company_pan']=branch_obj.Branch_PAN_No
                    serializer1_data['bank_name']=branch_obj.Branch_Bank_Name
                    serializer1_data['bank_account_number']=branch_obj.Branch_Bank_Account_No
                    serializer1_data['bank_branch']=branch_obj.Branch_Bank_Branch
                    serializer1_data['bank_ifsc']=branch_obj.Branch_Bank_IFSC_Code
                except Master_Branch.DoesNotExist:
                    serializer1_data['company_address_line1']=None
                    serializer1_data['company_city']=None
                    serializer1_data['company_gstin']=None
                    serializer1_data['company_email']=None
                    serializer1_data['documentType']=None
                    serializer1_data['company_pan']=None
                    serializer1_data['bank_name']=None
                    serializer1_data['bank_account_number']=None
                    serializer1_data['bank_branch']=None
                    serializer1_data['bank_ifsc']=None
                terms_condition_text = serializer1_data.get("Terms_Condition", "").strip()
                split_terms = re.split(r'(?=\d+\.\s)', terms_condition_text)
                terms_list = []

                for term in split_terms:
                    term = term.strip()
                    if term:
                        match = re.match(r'^\d+\.\s*(.*)', term)
                        if match:
                            content = match.group(1)
                            terms_list.append(content)

                serializer1_data["Terms_Condition"] = terms_list
                customer_gst = serializer1_data.get('Customer_Gst','')
                consignee_gst = serializer1_data.get('Consignee_Gst','')
                serializer1_data['Customer_State_Code'] = customer_gst[:2] if customer_gst else None
                serializer1_data['Consignee_State_Code'] = consignee_gst[:2] if consignee_gst else None
                serializer1_data['Company_code'] = branch_obj.Branch_GSTIN[:2] if branch_obj.Branch_GSTIN else None 
                sales_executive = serializer1_data.get('Sales_Executive')
                if sales_executive:
                    sales_executive_ph_no = office_details_emp.objects.filter(Emp_Name=sales_executive).values_list('Work_Mobile_Number',flat=True).first()
                serializer1_data['Sales_Executive_Work_Mob']=sales_executive_ph_no
                objs2=Lso_Parts.objects.filter(Lso_Number=lso_no)
                serializer2=LSOPartSerializer(objs2,many=True)
                records=Lso_Parts.objects.filter(Lso_Number=lso_no)
                summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
                                                Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
                                                CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
                                                Total_Amount=Sum('Total_Amount'))
                grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
                grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
                grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
                grouped_cgst_list = list(grouped_cgst_data)
                grouped_sgst_list = list(grouped_sgst_data)
                grouped_igst_list = list(grouped_igst_data)
                parts_data = serializer2.data
                # updated_parts_data = [
                #     {
                #         **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                #         **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                #     }
                #     for item in parts_data
                # ]
                updated_parts_data = []
                for item in parts_data:
                    cgst_amount = item.get('CGST_Amount', 0) or 0
                    sgst_amount = item.get('SGST_Amount', 0) or 0
                    igst_amount = item.get('IGST_Amount', 0) or 0
                    cgst = item.get('CGST', 0) or 0
                    sgst = item.get('SGST', 0) or 0
                    igst = item.get('IGST', 0) or 0

                    if cgst_amount != 0 or sgst_amount != 0:
                        gst = cgst + sgst
                    elif igst_amount != 0:
                        gst = igst
                    else:
                        gst = 0

                    updated_item = {
                        **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                        **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                        "GST": gst
                    }
                    updated_parts_data.append(updated_item)
                Totals={
                    "SUM":summed_data,
                    "Grouped_CGST":grouped_cgst_list,
                    "Grouped_SGST":grouped_sgst_list,
                    "Grouped_IGST":grouped_igst_list
                }
                Quotation_Data={
                    "Parent_Quotation":serializer1_data,
                    "Parts":updated_parts_data,
                    "Total":Totals
                }
                return Response(Quotation_Data)
            except Parent_Quotation.DoesNotExist:
                return Response({"error":'Lso_Quotation Info for the specified Lso_No does not exist.'},status=404)


@api_view(['GET'])
def Parent_Invoice_View(request):
    if request.method == 'GET':
        invoice_no = request.query_params.get('Invoice_No')
        if invoice_no:
            try:
                objs1=Invoice_Parent.objects.get(Invoice_Number=invoice_no)
                serializer1=InvoiceParentSerializer(objs1)
                serializer1_data=serializer1.data.copy()
                branch_name = serializer1_data.get('Branch')
                try:
                    branch_obj = Master_Branch.objects.get(Branch_Name=branch_name)
                    serializer1_data['company_address_line1']=branch_obj.Branch_Address
                    serializer1_data['company_city']=branch_obj.Branch_City
                    serializer1_data['company_gstin']=branch_obj.Branch_GSTIN
                    serializer1_data['company_email']=branch_obj.Branch_Contact_Email
                    serializer1_data['documentType']="Invoice"
                    serializer1_data['company_pan']=branch_obj.Branch_PAN_No
                    serializer1_data['bank_name']=branch_obj.Branch_Bank_Name
                    serializer1_data['bank_account_number']=branch_obj.Branch_Bank_Account_No
                    serializer1_data['bank_branch']=branch_obj.Branch_Bank_Branch
                    serializer1_data['bank_ifsc']=branch_obj.Branch_Bank_IFSC_Code
                except Master_Branch.DoesNotExist:
                    serializer1_data['company_address_line1']=None
                    serializer1_data['company_city']=None
                    serializer1_data['company_gstin']=None
                    serializer1_data['company_email']=None
                    serializer1_data['documentType']=None
                    serializer1_data['company_pan']=None
                    serializer1_data['bank_name']=None
                    serializer1_data['bank_account_number']=None
                    serializer1_data['bank_branch']=None
                    serializer1_data['bank_ifsc']=None
                terms_condition_text = serializer1_data.get("Terms_Condition", "").strip()
                split_terms = re.split(r'(?=\d+\.\s)', terms_condition_text)
                terms_list = []

                for term in split_terms:
                    term = term.strip()
                    if term:
                        match = re.match(r'^\d+\.\s*(.*)', term)
                        if match:
                            content = match.group(1)
                            terms_list.append(content)

                serializer1_data["Terms_Condition"] = terms_list
                customer_gst = serializer1_data.get('Customer_Gst','')
                consignee_gst = serializer1_data.get('Consignee_Gst','')
                serializer1_data['Customer_State_Code'] = customer_gst[:2] if customer_gst else None
                serializer1_data['Consignee_State_Code'] = consignee_gst[:2] if consignee_gst else None
                serializer1_data['Company_code'] = branch_obj.Branch_GSTIN[:2] if branch_obj.Branch_GSTIN else None 
                sales_executive = serializer1_data.get('Sales_Executive')
                if sales_executive:
                    sales_executive_ph_no = office_details_emp.objects.filter(Emp_Name=sales_executive).values_list('Work_Mobile_Number',flat=True).first()
                serializer1_data['Sales_Executive_Work_Mob']=sales_executive_ph_no
                objs2=Invoice_Parts.objects.filter(Invoice_Number=invoice_no)
                serializer2=InvoicePartSerializer(objs2,many=True)
                records=Invoice_Parts.objects.filter(Invoice_Number=invoice_no)
                summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
                                                Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
                                                CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
                                                Total_Amount=Sum('Total_Amount'))
                grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
                grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
                grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
                grouped_cgst_list = list(grouped_cgst_data)
                grouped_sgst_list = list(grouped_sgst_data)
                grouped_igst_list = list(grouped_igst_data)
                parts_data = serializer2.data
                # updated_parts_data = [
                #     {
                #         **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                #         **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                #     }
                #     for item in parts_data
                # ]
                updated_parts_data = []
                for item in parts_data:
                    cgst_amount = item.get('CGST_Amount', 0) or 0
                    sgst_amount = item.get('SGST_Amount', 0) or 0
                    igst_amount = item.get('IGST_Amount', 0) or 0
                    cgst = item.get('CGST', 0) or 0
                    sgst = item.get('SGST', 0) or 0
                    igst = item.get('IGST', 0) or 0

                    if cgst_amount != 0 or sgst_amount != 0:
                        gst = cgst + sgst
                    elif igst_amount != 0:
                        gst = igst
                    else:
                        gst = 0

                    updated_item = {
                        **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                        **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                        "GST": gst
                    }
                    updated_parts_data.append(updated_item)
                Totals={
                    "SUM":summed_data,
                    "Grouped_CGST":grouped_cgst_list,
                    "Grouped_SGST":grouped_sgst_list,
                    "Grouped_IGST":grouped_igst_list
                }
                Quotation_Data={
                    "Parent_Quotation":serializer1_data,
                    "Parts":updated_parts_data,
                    "Total":Totals
                }
                return Response(Quotation_Data)
            except Parent_Quotation.DoesNotExist:
                return Response({"error":'Invoice_Quotation Info for the specified Invoice_No does not exist.'},status=404)



# def generate_delivery_challan_serial_no(delivery_challan_no):
#     count = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no).count() + 1
#     return f"{count}-{delivery_challan_no}"
# from rest_framework.parsers import MultiPartParser, FormParser
# import json

# @api_view(['POST'])
# @parser_classes([MultiPartParser, FormParser])
# def Delivery_Challan_Post(request):
#     if request.method == 'POST':
#         Delivery_Challan_parent_data = {
#             key: value for key, value in request.data.items() if key != 'Delivery_Challan_parts_parent'
#         }
#         Delivery_Challan_parts_data = request.data.getlist('Delivery_Challan_parts_parent')  

#         Delivery_Challan_parent_serializer = DeliveryChallanParentSerializer(data=Delivery_Challan_parent_data)

#         if Delivery_Challan_parent_serializer.is_valid():
#             try:
#                 with transaction.atomic():
#                     parent_instance = Delivery_Challan_parent_serializer.save()

#                     parent_instance.Delivery_Challan_No = generate_delivery_challan_number(
#                         branch=parent_instance.Branch,
#                         division=parent_instance.Division,
#                         date=parent_instance.Delivery_Challan_Date
#                     )
#                     parent_instance.save()
#                     print(f"Parent instance Lso_Number after save: {parent_instance.Lso_Number}")

#                     parts_errors = []
#                     saved_parts = []

#                     for part in Delivery_Challan_parts_data:
#                         try:
#                             part_data = json.loads(part)
#                             part_data['Document_No'] = parent_instance.Document_No
#                             part_data['Lso_Number'] = parent_instance.Lso_Number
#                             part_data['Delivery_Challan_No'] = parent_instance.Delivery_Challan_No
#                             part_data['Delivery_Challan_Serial_No'] = generate_delivery_challan_serial_no(parent_instance.Delivery_Challan_No)
#                             Delivery_Challan_parts_serializer = DeliveryChallanPartsSerializer(data=part_data)

#                             if Delivery_Challan_parts_serializer.is_valid():
#                                 saved_parts.append(Delivery_Challan_parts_serializer.save())
#                             else:
#                                 parts_errors.append(Delivery_Challan_parts_serializer.errors)
#                         except json.JSONDecodeError as e:
#                             parts_errors.append({"error": f"Invalid JSON: {str(e)}"})

#                     if parts_errors:
#                         raise ValueError("Parts validation failed", parts_errors)

#                     return Response({
#                         "Delivery_Challan_parent_quotation": DeliveryChallanParentSerializer(parent_instance).data,
#                         "Delivery_Challan_parts_parent": [DeliveryChallanPartsSerializer(part).data for part in saved_parts]
#                     }, status=status.HTTP_201_CREATED)

#             except Exception as e:
#                 return Response({
#                     "error": "Transaction failed. Rolling back.",
#                     "details": str(e)
#                 }, status=status.HTTP_400_BAD_REQUEST)

#         return Response({
#             "parent_delivery_challan_errors": Delivery_Challan_parent_serializer.errors
#         }, status=status.HTTP_400_BAD_REQUEST)

# def generate_delivery_challan_number(branch, division, date):

#     if date.month >= 4:
#         academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
#     else:
#         academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

#     branch_code = ""
#     if branch:
#         try:
#             branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
#             branch_code = branch_code_obj.Branch
#         except ObjectDoesNotExist:
#             branch_code = ""

#     division_code = ""
#     if division:
#         try:
#             division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
#             division_code = division_code_obj.Division_Code
#         except ObjectDoesNotExist:
#             division_code = ""

#     latest_delivery_challan_number = (
#         Delivery_Challan_Parent.objects.filter(
#             Academic_Year=academic_year,
#             Branch=branch,
#             Division=division
#         ).aggregate(max_count=Max('Delivery_Challan_No'))
#     )

#     if latest_delivery_challan_number['max_count']:
#         numeric_part = latest_delivery_challan_number['max_count'][-4:]
#         count = int(numeric_part) + 1
#     else:
#         count = 1

#     formatted_count = f'{count:04}'
#     delivery_challan_number = f'D{division_code}{branch_code}{academic_year}{formatted_count}'

#     return delivery_challan_number

def generate_delivery_challan_serial_no(delivery_challan_no):
    count = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no).count() + 1
    return f"{count}-{delivery_challan_no}"
from rest_framework.parsers import MultiPartParser, FormParser
import json

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def Delivery_Challan_Post(request):
    if request.method == 'POST':
        Delivery_Challan_parent_data = {
            key: value for key, value in request.data.items() if key != 'Delivery_Challan_parts_parent'
        }
        Delivery_Challan_parts_data = request.data.getlist('Delivery_Challan_parts_parent') 
        delivery_challan_date = Delivery_Challan_parent_data.get('Delivery_Challan_Date')
        if delivery_challan_date:
            try:
                delivery_challan_date = datetime.strptime(delivery_challan_date, '%Y-%m-%d').date()
            except ValueError:
                return Response({"error": "Invalid Delivery_Challan_Date format"}, status=400)
        else:
            return Response({"error": "Delivery_Challan_Date is required"}, status=400)

        delivery_challan_no = generate_delivery_challan_number(
            branch=Delivery_Challan_parent_data.get('Branch'),
            division=Delivery_Challan_parent_data.get('Division'),
            date=delivery_challan_date
        )
        Delivery_Challan_parent_data['Delivery_Challan_No'] = delivery_challan_no
        lso_approved_id = Delivery_Challan_parent_data.get('Lso_Approved_Id')
        if lso_approved_id:
            try:
                approval = Lso_Invoice_Approval.objects.get(Lso_Invoice_Approval_Id=lso_approved_id)
                if approval.Status != "Approved":
                    return Response({"error": "LSO is not approved"}, status=400)
                
                approved_amount = approval.Level2_Amount if approval.Level2_Amount else approval.Level1_Amount
                if not approved_amount or approved_amount <= 0:
                    return Response({"error": "No valid approved amount found"}, status=400)
                total_parts_amount = 0
                for part in Delivery_Challan_parts_data:
                    try:
                        part_data = json.loads(part)
                        total_parts_amount += float(part_data.get('Total_Amount', 0))
                    except (json.JSONDecodeError, ValueError):
                        return Response({"error": "Invalid part data"}, status=400)
                existing_dcs = Delivery_Challan_Parent.objects.filter(Lso_Approved_Id=lso_approved_id).exclude(Delivery_Challan_No=Delivery_Challan_parent_data.get('Delivery_Challan_No')).values_list('Delivery_Challan_No', flat=True)
                existing_amount = 0
                if existing_dcs:
                    existing_amount = Delivery_Challan_Parts.objects.filter(
                        Delivery_Challan_No__in=existing_dcs
                    ).aggregate(total=Sum('Total_Amount'))['total'] or 0
                combined_total = existing_amount + total_parts_amount
                if combined_total > approved_amount:
                    return Response({
                        "error": f"Limit value exceeding. Approved: {approved_amount}, Combined total: {combined_total}",
                        "approved_amount": approved_amount,
                        "existing_dcs_amount": existing_amount,
                        "new_dc_amount": total_parts_amount,
                        "combined_total": combined_total,
                        "exceeded_by": combined_total - approved_amount
                    }, status=400)
            except Lso_Invoice_Approval.DoesNotExist:
                return Response({"error": "LSO approval record not found"}, status=400)

        Delivery_Challan_parent_serializer = DeliveryChallanParentSerializer(data=Delivery_Challan_parent_data)

        if Delivery_Challan_parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = Delivery_Challan_parent_serializer.save()
                    print(f"Parent instance Lso_Number after save: {parent_instance.Lso_Number}")

                    parts_errors = []
                    saved_parts = []

                    for part in Delivery_Challan_parts_data:
                        try:
                            part_data = json.loads(part)
                            part_data['Document_No'] = parent_instance.Document_No
                            part_data['Lso_Number'] = parent_instance.Lso_Number
                            part_data['Delivery_Challan_No'] = parent_instance.Delivery_Challan_No
                            part_data['Delivery_Challan_Serial_No'] = generate_delivery_challan_serial_no(parent_instance.Delivery_Challan_No)
                            Delivery_Challan_parts_serializer = DeliveryChallanPartsSerializer(data=part_data)

                            if Delivery_Challan_parts_serializer.is_valid():
                                saved_parts.append(Delivery_Challan_parts_serializer.save())
                            else:
                                parts_errors.append(Delivery_Challan_parts_serializer.errors)
                        except json.JSONDecodeError as e:
                            parts_errors.append({"error": f"Invalid JSON: {str(e)}"})

                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)

                    return Response({
                        "Delivery_Challan_parent": DeliveryChallanParentSerializer(parent_instance).data,
                        "Delivery_Challan_parts": [DeliveryChallanPartsSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)

            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "delivery_challan_errors": Delivery_Challan_parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

def generate_delivery_challan_number(branch, division, date):

    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_delivery_challan_number = (
        Delivery_Challan_Parent.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Delivery_Challan_No'))
    )

    if latest_delivery_challan_number['max_count']:
        numeric_part = latest_delivery_challan_number['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    delivery_challan_number = f'D{division_code}{branch_code}{academic_year}{formatted_count}'

    return delivery_challan_number


@api_view(['GET'])
def Lso_Get_Dc(request):
    lso_number=request.query_params.get('Lso_Number')
    branch=request.query_params.get('Branch')
    division=request.query_params.get("Division") 
    if lso_number:
        try:
            lso_parent=Lso_Parent.objects.get(Lso_Number=lso_number)
            serializer1=LSOParentSerializer(lso_parent)
            lso_parts=Lso_Parts.objects.filter(Lso_Number=lso_number)
            serializer2=LSOPartSerializer(lso_parts,many=True)
            billing_customer_code = serializer1.data.get('Customer_Code')
            consignee_customer_code = serializer1.data.get('Consignee_Customer_Code')
            try:
                quotation_billing_customer=Master_Customer_Billing.objects.get(Customer_Code=billing_customer_code)
                serializer3 = MasterBillingSerializer(quotation_billing_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error":f"Billing Customer with Custoner_Code{billing_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            try:
                quotation_consignee_customer=Master_Customer_Billing.objects.get(Customer_Code=consignee_customer_code)
                serializer4 = MasterBillingSerializer(quotation_consignee_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error": f"Consignee Customer with Customer_Code {consignee_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            filtered_parts=[]
            for part in serializer2.data:
                part_no = part['item']
                serial_no = part['Lso_Serial_No']
                balance_data = Delivery_Challan_Balance_Quantity.objects.filter(Lso_No=lso_number, Part_No=part_no,Lso_Serial_No=serial_no).first()
                if balance_data and balance_data.Delivery_Challan_Balance_Quantity != 0:
                    quantity =balance_data.Delivery_Challan_Balance_Quantity-balance_data.Delivery_Challan
                    if quantity >0:
                        part['Quantity'] = quantity
                        filtered_parts.append(part)
                # if balance_data and balance_data.Delivery_Challan_Balance_Quantity != 0:
                #     part['Quantity'] = balance_data.Delivery_Challan_Balance_Quantity-balance_data.Delivery_Challan
            return Response({
                "Lso_parent_quotation": serializer1.data,
                "Lso_parts_parent": filtered_parts,
                "Billing_Customer": serializer3.data,
                "Consignee_Customer": serializer4.data,
            })
        except Lso_Parent.DoesNotExist:
            return Response({"error":"Lso Parent not found"},status=status.HTTP_404_NOT_FOUND)
    else:
        lso_parent=Lso_Parent.objects.filter(Division=division,Branch=branch)
        paginator=CustomPagination()
        paginated_queryset=paginator.paginate_queryset(lso_parent,request)
        serializer1=LSOParentSerializer(paginated_queryset,many=True)
        return paginator.get_paginated_response(serializer1.data)
        # serializer1=LSOParentSerializer(lso_parent,many=True)
        # return Response(serializer1.data,status=status.HTTP_200_OK)



@api_view(['GET'])
def DC_Get(request):
    delivery_challan_no=request.query_params.get('Delivery_Challan_No')
    branch=request.query_params.get('Branch')
    division=request.query_params.get("Division") 
    if delivery_challan_no:
        try:
            Delivery_Challan_parent=Delivery_Challan_Parent.objects.get(Delivery_Challan_No=delivery_challan_no)
            serializer1=DeliveryChallanParentSerializer(Delivery_Challan_parent)
            Delivery_Challan_parts=Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no)
            serializer2=DeliveryChallanPartsSerializer(Delivery_Challan_parts,many=True)
            billing_customer_code = serializer1.data.get('Customer_Code')
            consignee_customer_code = serializer1.data.get('Consignee_Customer_Code')
            try:
                quotation_billing_customer=Master_Customer_Billing.objects.get(Customer_Code=billing_customer_code)
                serializer3 = MasterBillingSerializer(quotation_billing_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error":f"Billing Customer with Custoner_Code{billing_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            try:
                quotation_consignee_customer=Master_Customer_Billing.objects.get(Customer_Code=consignee_customer_code)
                serializer4 = MasterBillingSerializer(quotation_consignee_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error": f"Consignee Customer with Customer_Code {consignee_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            filtered_parts=[]
            for part in serializer2.data:
                part_no = part['item']
                serial_no = part['Delivery_Challan_Serial_No']
                balance_data = Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=delivery_challan_no, Part_No=part_no,Delivery_Challan_Serial_No=serial_no).first()
                if balance_data and balance_data.Invoice_DC_Balance_Quantity != 0:
                    quantity = balance_data.Invoice_DC_Balance_Quantity-balance_data.Invoice-balance_data.Cancel_Quantity
                    if quantity >0:
                        part['Quantity'] = quantity
                        filtered_parts.append(part)
                # if balance_data and balance_data.Invoice_DC_Balance_Quantity != 0:
                #     part['Quantity'] = balance_data.Invoice_DC_Balance_Quantity-balance_data.Invoice-balance_data.Cancel_Quantity
            return Response({
                "Delivery_Challan_parent_quotation": serializer1.data,
                "Delivery_Challan_parts_parent": filtered_parts,
                "Billing_Customer": serializer3.data,
                "Consignee_Customer": serializer4.data,
            })
        except Delivery_Challan_Parent.DoesNotExist:
            return Response({"error":"Delivery Challan Parent not found"},status=status.HTTP_404_NOT_FOUND)
    else:
        delivery_challan_parent=Delivery_Challan_Parent.objects.filter(Division=division,Branch=branch)
        paginator=CustomPagination()
        paginated_queryset=paginator.paginate_queryset(delivery_challan_parent,request)
        serializer1=DeliveryChallanParentSerializer(paginated_queryset,many=True)
        return paginator.get_paginated_response(serializer1.data)
        # serializer1=LSOParentSerializer(lso_parent,many=True)
        # return Response(serializer1.data,status=status.HTTP_200_OK)


from rest_framework.parsers import MultiPartParser, FormParser
import json

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def Invoice_DC_Post(request):
    if request.method == 'POST':
        Invoice_parent_data = {
            key: value for key, value in request.data.items() if key != 'Invoice_parts_parent'
        }
        Invoice_parts_data = request.data.getlist('Invoice_parts_parent')  
        invoice_date = Invoice_parent_data.get('Invoice_Date')
        if invoice_date:
            invoice_date = datetime.strptime(invoice_date, '%Y-%m-%d').date()  # Adjust format if needed
        else:
            return Response({"error": "Invoice_Date is required"}, status=400)

        Invoice_parent_data['Invoice_Number'] = generate_invoice_number(
            branch=Invoice_parent_data.get('Branch'),
            division=Invoice_parent_data.get('Division'),
            date=invoice_date
        )
        Invoice_parent_serializer = InvoiceParentSerializer(data=Invoice_parent_data)

        if Invoice_parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = Invoice_parent_serializer.save()

                    # parent_instance.Invoice_Number = generate_invoice_number(
                    #     branch=parent_instance.Branch,
                    #     division=parent_instance.Division,
                    #     date=parent_instance.Invoice_Date
                    # )
                    # parent_instance.save()
                    # print(f"Parent instance Lso_Number after save: {parent_instance.Lso_Number}")

                    parts_errors = []
                    saved_parts = []

                    for part in Invoice_parts_data:
                        try:
                            part_data = json.loads(part)
                            part_data['Document_No'] = parent_instance.Document_No
                            part_data['Lso_Number'] = parent_instance.Lso_Number
                            part_data['Delivery_Challan_No'] = parent_instance.Delivery_Challan_No
                            part_data['Invoice_Number'] = parent_instance.Invoice_Number
                            part_data['Invoice_Serial_No'] = generate_invoice_serial_no(parent_instance.Invoice_Number)
                            Invoice_parts_serializer = InvoicePartSerializer(data=part_data)

                            if Invoice_parts_serializer.is_valid():
                                saved_parts.append(Invoice_parts_serializer.save())
                            else:
                                parts_errors.append(Invoice_parts_serializer.errors)
                        except json.JSONDecodeError as e:
                            parts_errors.append({"error": f"Invalid JSON: {str(e)}"})

                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)

                    return Response({
                        "Invoice_parent_quotation": InvoiceParentSerializer(parent_instance).data,
                        "Invoice_parts_parent": [InvoicePartSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)

            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "parent_invoice_errors": Invoice_parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

def generate_invoice_number(branch, division, date):

    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_invoice_number = (
        Invoice_Parent.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Invoice_Number'))
    )

    if latest_invoice_number['max_count']:
        numeric_part = latest_invoice_number['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    invoice_number = f'I{division_code}{branch_code}{academic_year}{formatted_count}'

    return invoice_number



@api_view(['GET'])
def Parent_Delivery_Challan_View(request):
    if request.method == 'GET':
        delivery_challan_no = request.query_params.get('Delivery_Challan_No')
        if delivery_challan_no:
            try:
                objs1=Delivery_Challan_Parent.objects.get(Delivery_Challan_No=delivery_challan_no)
                serializer1=DeliveryChallanParentSerializer(objs1)
                serializer1_data=serializer1.data.copy()
                branch_name = serializer1_data.get('Branch')
                try:
                    branch_obj = Master_Branch.objects.get(Branch_Name=branch_name)
                    serializer1_data['company_address_line1']=branch_obj.Branch_Address
                    serializer1_data['company_city']=branch_obj.Branch_City
                    serializer1_data['company_gstin']=branch_obj.Branch_GSTIN
                    serializer1_data['company_email']=branch_obj.Branch_Contact_Email
                    serializer1_data['documentType']="Delivery Challan"
                    serializer1_data['company_pan']=branch_obj.Branch_PAN_No
                    serializer1_data['bank_name']=branch_obj.Branch_Bank_Name
                    serializer1_data['bank_account_number']=branch_obj.Branch_Bank_Account_No
                    serializer1_data['bank_branch']=branch_obj.Branch_Bank_Branch
                    serializer1_data['bank_ifsc']=branch_obj.Branch_Bank_IFSC_Code
                except Master_Branch.DoesNotExist:
                    serializer1_data['company_address_line1']=None
                    serializer1_data['company_city']=None
                    serializer1_data['company_gstin']=None
                    serializer1_data['company_email']=None
                    serializer1_data['documentType']=None
                    serializer1_data['company_pan']=None
                    serializer1_data['bank_name']=None
                    serializer1_data['bank_account_number']=None
                    serializer1_data['bank_branch']=None
                    serializer1_data['bank_ifsc']=None
                terms_condition_text = serializer1_data.get("Terms_Condition", "").strip()
                split_terms = re.split(r'(?=\d+\.\s)', terms_condition_text)
                terms_list = []

                for term in split_terms:
                    term = term.strip()
                    if term:
                        match = re.match(r'^\d+\.\s*(.*)', term)
                        if match:
                            content = match.group(1)
                            terms_list.append(content)

                serializer1_data["Terms_Condition"] = terms_list
                customer_gst = serializer1_data.get('Customer_Gst','')
                consignee_gst = serializer1_data.get('Consignee_Gst','')
                serializer1_data['Customer_State_Code'] = customer_gst[:2] if customer_gst else None
                serializer1_data['Consignee_State_Code'] = consignee_gst[:2] if consignee_gst else None
                serializer1_data['Company_code'] = branch_obj.Branch_GSTIN[:2] if branch_obj.Branch_GSTIN else None 
                sales_executive = serializer1_data.get('Sales_Executive')
                if sales_executive:
                    sales_executive_ph_no = office_details_emp.objects.filter(Emp_Name=sales_executive).values_list('Work_Mobile_Number',flat=True).first()
                serializer1_data['Sales_Executive_Work_Mob']=sales_executive_ph_no
                objs2=Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no)
                serializer2=DeliveryChallanPartsSerializer(objs2,many=True)
                records=Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no)
                summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
                                                Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
                                                CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
                                                Total_Amount=Sum('Total_Amount'))
                grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
                grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
                grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
                grouped_cgst_list = list(grouped_cgst_data)
                grouped_sgst_list = list(grouped_sgst_data)
                grouped_igst_list = list(grouped_igst_data)
                parts_data = serializer2.data
                # updated_parts_data = [
                #     {
                #         **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                #         **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                #     }
                #     for item in parts_data
                # ]
                updated_parts_data = []
                for item in parts_data:
                    cgst_amount = item.get('CGST_Amount', 0) or 0
                    sgst_amount = item.get('SGST_Amount', 0) or 0
                    igst_amount = item.get('IGST_Amount', 0) or 0
                    cgst = item.get('CGST', 0) or 0
                    sgst = item.get('SGST', 0) or 0
                    igst = item.get('IGST', 0) or 0

                    if cgst_amount != 0 or sgst_amount != 0:
                        gst = cgst + sgst
                    elif igst_amount != 0:
                        gst = igst
                    else:
                        gst = 0

                    updated_item = {
                        **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                        **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                        "GST": gst
                    }
                    updated_parts_data.append(updated_item)
                Totals={
                    "SUM":summed_data,
                    "Grouped_CGST":grouped_cgst_list,
                    "Grouped_SGST":grouped_sgst_list,
                    "Grouped_IGST":grouped_igst_list
                }
                Quotation_Data={
                    "Parent_Quotation":serializer1_data,
                    "Parts":updated_parts_data,
                    "Total":Totals
                }
                return Response(Quotation_Data)
            except Delivery_Challan_Parent.DoesNotExist:
                return Response({"error":'Invoice_Quotation Info for the specified Invoice_No does not exist.'},status=404)


@api_view(['GET'])
def Dc_Invoice_Data_Get(request):
    delivery_challan_no = request.query_params.get('Delivery_Challan_No')
    if delivery_challan_no:
        try:
            invoice_data = Invoice_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no)
            if not invoice_data.exists():
                return Response([], status=status.HTTP_200_OK)
            grouped_data = defaultdict(list)
            for part in invoice_data:
                grouped_data[part.Invoice_Number].append({
                    "Invoice_Serial_No": part.Invoice_Serial_No,
                    "Quantity": part.Quantity,
                    "Part_No":part.item
                })
            response_data = [
                {
                    "Invoice_Number": Invoice_Number,
                    "Parts": parts
                }
                for Invoice_Number, parts in grouped_data.items()
            ]
            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    else:
        return Response({"error": "Invoice_Number parameter is required"}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET'])
def Dc_Parts_Get_Cancel(request):
    delivery_challan_no = request.query_params.get('Delivery_Challan_No')
    if delivery_challan_no:
        try:
            dc_parts_queryset = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no).values('item', 'Part_Desc', 'Quantity', 'Delivery_Challan_Serial_No')
            dc_parts_data = []
            for idx, record in enumerate(dc_parts_queryset):
                serial_no = record['Delivery_Challan_Serial_No']
                invoice_data = Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_Serial_No=serial_no).first()
                if invoice_data:
                    adjusted_quantity = (record['Quantity'] - invoice_data.Cancel_Quantity - invoice_data.Invoice)
                else:
                    adjusted_quantity = record['Quantity']
                dc_parts_data.append({
                    'id': idx + 1,
                    'item': record['item'],
                    'Part_Desc': record['Part_Desc'],
                    'Delivery_Challan_Serial_No': serial_no,
                    'Quantity': adjusted_quantity
                })
            return Response(dc_parts_data, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)



@api_view(['POST'])
def Dc_Parts_Post_Cancel(request):
    try:
        if not isinstance(request.data, list):
            return Response({"error": "Only list of records is allowed"}, status=status.HTTP_400_BAD_REQUEST)
        serializer = DeliveryChallanCancelSerializer(data=request.data, many=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


# from django.utils.timezone import now
# @api_view(['POST', 'GET', 'PATCH'])
# def Direct_GRN_View(request):
#     if request.method == 'POST':
#         data = request.data.copy()
#         line_items = data.pop("Line_Items", [])

#         if not line_items:
#             return Response({"error": "Line_Items is required."}, status=status.HTTP_400_BAD_REQUEST)

#         # Generate Document_No once
#         today = now().strftime('%Y%m%d')
#         prefix = f"GRN-{today}-"
#         count_today = Direct_GRN.objects.filter(Document_No__startswith=prefix).count() + 1
#         document_no = f"{prefix}{str(count_today).zfill(3)}"

#         created_items = []

#         for item in line_items:
#             grn_data = {
#                 **data,
#                 **item,
#                 "Document_No": document_no
#             }
#             serializer = Direct_GRN_Serializer(data=grn_data)
#             if serializer.is_valid():
#                 serializer.save()
#                 created_items.append(serializer.data)
#             else:
#                 return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

#         return Response({
#             "Document_No": document_no,
#             "created_records": created_items
#         }, status=status.HTTP_201_CREATED)

#     elif request.method == 'GET':
#         division=request.query_params.get('Division')  
#         branch=request.query_params.get('Branch')  
#         voucher_type=request.query_params.get('Voucher_Type')  
#         if division and branch:
#             grns = Direct_GRN.objects.filter(Division=division,Branch=branch,Vocher_Type=voucher_type).order_by('Document_No', 'id')
#             grouped_data = defaultdict(list)

#             for grn in grns:
#                 grouped_data[grn.Document_No].append(grn)

#             result = []

#             for doc_no, records in grouped_data.items():
#                 first = records[0]  # Take shared fields from the first line item
#                 header = {
#                     "Document_No": first.Document_No,
#                     "Date": first.Date,
#                     "Vendor": first.Vendor,
#                     "Branch": first.Branch,
#                     "Cost_Center": first.Cost_Center,
#                     "Warehouse": first.Warehouse,
#                     "Narration": first.Narration,
#                     "Payment_Terms": first.Payment_Terms,
#                     "Mode_Of_Transport": first.Mode_Of_Transport,
#                     "CDOC_Po_Rel": first.CDOC_Po_Rel,
#                     "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
#                     "Division": first.Division,
#                     "Suppiler_Details": first.Suppiler_Details,
#                     "Attachment": first.Attachment.url if first.Attachment else None,
#                     "IS_IGST": first.IS_IGST,
#                     "Place_Of_Supply": first.Place_Of_Supply,
#                     "Preferred_Transport": first.Preferred_Transport,
#                     "Delivery_Terms": first.Delivery_Terms,
#                     "Terms_Conditions": first.Terms_Conditions,
#                     "LR_Date": first.LR_Date,
#                     "Invoice_No": first.Invoice_No,
#                     "Invoice_Date": first.Invoice_Date,
#                     "Vocher_Type": first.Vocher_Type
#                 }

#                 # Line items
#                 line_items = []
#                 for r in records:
#                     line_items.append({
#                         "id": r.id,
#                         "Bin": r.Bin,
#                         "Part_No": r.Part_No,
#                         "Describtion": r.Describtion,
#                         "CSI_Code": r.CSI_Code,
#                         "MOQ": r.MOQ,
#                         "Quantity": r.Quantity,
#                         "Link": r.Link,
#                         "Rate": r.Rate,
#                         "Gross": r.Gross,
#                         "Discount": r.Discount,
#                         "Freight": r.Freight,
#                         "CGST": r.CGST,
#                         "SGST": r.SGST,
#                         "IGST": r.IGST,
#                         "Taxable_Value": r.Taxable_Value,
#                         "Total_Amount": r.Total_Amount,
#                         "Remarks": r.Remarks,
#                         "Type_Of_Purchase": r.Type_Of_Purchase,
#                     })

#                 header["Line_Items"] = line_items
#                 result.append(header)

#             return Response(result)

#         else:
#             grns = Direct_GRN.objects.all().order_by('Document_No', 'id')
#             grouped_data = defaultdict(list)

#             for grn in grns:
#                 grouped_data[grn.Document_No].append(grn)

#             result = []

#             for doc_no, records in grouped_data.items():
#                 first = records[0]  # Take shared fields from the first line item
#                 header = {
#                     "Document_No": first.Document_No,
#                     "Date": first.Date,
#                     "Vendor": first.Vendor,
#                     "Branch": first.Branch,
#                     "Cost_Center": first.Cost_Center,
#                     "Warehouse": first.Warehouse,
#                     "Narration": first.Narration,
#                     "Payment_Terms": first.Payment_Terms,
#                     "Mode_Of_Transport": first.Mode_Of_Transport,
#                     "CDOC_Po_Rel": first.CDOC_Po_Rel,
#                     "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
#                     "Division": first.Division,
#                     "Suppiler_Details": first.Suppiler_Details,
#                     "Attachment": first.Attachment.url if first.Attachment else None,
#                     "IS_IGST": first.IS_IGST,
#                     "Place_Of_Supply": first.Place_Of_Supply,
#                     "Preferred_Transport": first.Preferred_Transport,
#                     "Delivery_Terms": first.Delivery_Terms,
#                     "Terms_Conditions": first.Terms_Conditions,
#                     "LR_Date": first.LR_Date,
#                     "Invoice_No": first.Invoice_No,
#                     "Invoice_Date": first.Invoice_Date,
#                     "Vocher_Type": first.Vocher_Type
#                 }

#                 # Line items
#                 line_items = []
#                 for r in records:
#                     line_items.append({
#                         "id": r.id,
#                         "Bin": r.Bin,
#                         "Part_No": r.Part_No,
#                         "Describtion": r.Describtion,
#                         "CSI_Code": r.CSI_Code,
#                         "MOQ": r.MOQ,
#                         "Quantity": r.Quantity,
#                         "Link": r.Link,
#                         "Rate": r.Rate,
#                         "Gross": r.Gross,
#                         "Discount": r.Discount,
#                         "Freight": r.Freight,
#                         "CGST": r.CGST,
#                         "SGST": r.SGST,
#                         "IGST": r.IGST,
#                         "Taxable_Value": r.Taxable_Value,
#                         "Total_Amount": r.Total_Amount,
#                         "Remarks": r.Remarks,
#                         "Type_Of_Purchase": r.Type_Of_Purchase,
#                     })

#                 header["Line_Items"] = line_items
#                 result.append(header)

#             return Response(result)

#     elif request.method == 'PATCH':
#         document_no=request.query_params.get('Document_No')  
#         try:
#             grn = Direct_GRN.objects.get(Document_No=document_no)
#         except Direct_GRN.DoesNotExist:
#             return Response({'error': 'Direct_GRN not found'}, status=status.HTTP_404_NOT_FOUND)

#         serializer = Direct_GRN_Serializer(grn, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



from django.utils import timezone
from django.utils.timezone import now
@api_view(['POST', 'GET', 'PATCH'])
def Direct_GRN_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        line_items = data.pop("Line_Items", [])

        if not line_items:
            return Response({"error": "Line_Items is required."}, status=status.HTTP_400_BAD_REQUEST)

        # Generate Document_No once
        today = now().strftime('%Y%m%d')
        prefix = f"GRN-{today}-"
        count_today = Direct_GRN.objects.filter(Document_No__startswith=prefix).count() + 1
        document_no = f"{prefix}{str(count_today).zfill(3)}"

        created_items = []

        for item in line_items:
            grn_data = {
                **data,
                **item,
                "Document_No": document_no,
                "Created_AT":timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            serializer = Direct_GRN_Serializer(data=grn_data)
            if serializer.is_valid():
                serializer.save()
                created_items.append(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "Document_No": document_no,
            "created_records": created_items
        }, status=status.HTTP_201_CREATED)

    elif request.method == 'GET':
        division=request.query_params.get('Division')  
        branch=request.query_params.get('Branch')  
        voucher_type=request.query_params.get('Voucher_Type')  
        document_no = request.query_params.get("Document_No")  
        
        if document_no:
            grns = Direct_GRN.objects.filter(Document_No=document_no)
            grouped_data = defaultdict(list)

            for grn in grns:
                grouped_data[grn.Document_No].append(grn)

            result = []

            for doc_no, grn_list in grouped_data.items():
                first = grn_list[0]
                header = {
                    "Document_No": doc_no,
                    "Date": first.Date,
                    "Vendor": first.Vendor,
                    "Branch": first.Branch,
                    "Cost_Center": first.Cost_Center,
                    "Warehouse": first.Warehouse,
                    "Narration": first.Narration,
                    "Payment_Terms": first.Payment_Terms,
                    "Mode_Of_Transport": first.Mode_Of_Transport,
                    "CDOC_Po_Rel": first.CDOC_Po_Rel,
                    "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
                    "Division": first.Division,
                    "Suppiler_Details": first.Suppiler_Details,
                    "Attachment": first.Attachment.url if first.Attachment else None,
                    "IS_IGST": first.IS_IGST,
                    "Place_Of_Supply": first.Place_Of_Supply,
                    "Preferred_Transport": first.Preferred_Transport,
                    "Delivery_Terms": first.Delivery_Terms,
                    "Terms_Conditions": first.Terms_Conditions,
                    "LR_Date": first.LR_Date,
                    "LR_No": first.LR_No,
                    "Invoice_No": first.Invoice_No,
                    "Invoice_Date": first.Invoice_Date,
                    "Vocher_Type": first.Vocher_Type,
                    "Created_By": first.Created_By,
                    "Created_AT": first.Created_AT
                }

                line_items = []
                for r in grn_list:
                    # Aggregate all returned fields from Purchase_Return
                    return_data = Purchase_Return.objects.filter(Line_Item_Id=r.Line_Item_Id).aggregate(
                        total_returned_qty=Sum('Return_Quantity'),
                        returned_discount=Sum('Discount'),
                        returned_cgst=Sum('CGST'),
                        returned_sgst=Sum('SGST'),
                        returned_igst=Sum('IGST'),
                        returned_freight=Sum('Freight'),
                        returned_gross=Sum('Gross')
                    )

                    # Fallback to 0 if any field is None
                    returned_qty = return_data['total_returned_qty'] or 0
                    returned_discount = return_data['returned_discount'] or 0
                    returned_cgst = return_data['returned_cgst'] or 0
                    returned_sgst = return_data['returned_sgst'] or 0
                    returned_igst = return_data['returned_igst'] or 0
                    returned_freight = return_data['returned_freight'] or 0

                    # Calculate adjusted values by subtracting returns
                    adjusted_qty = r.Quantity - returned_qty
                    rate = Decimal(r.Rate or 0)
                    gross = adjusted_qty * rate
                    discount = Decimal(r.Discount or 0) - Decimal(returned_discount or 0)
                    adjusted_cgst = Decimal(r.CGST or 0) - Decimal(returned_cgst or 0)
                    adjusted_sgst = Decimal(r.SGST or 0) - Decimal(returned_sgst or 0)
                    adjusted_igst = Decimal(r.IGST or 0) - Decimal(returned_igst or 0)
                    adjusted_freight = Decimal(r.Freight or 0) - Decimal(returned_freight or 0)

                    # Final calculations
                    taxable_value = gross - discount
                    total_amount = taxable_value + adjusted_cgst + adjusted_sgst + adjusted_igst + adjusted_freight

                    line_items.append({
                        "id": r.id,
                        "Bin": r.Bin,
                        "Part_No": r.Part_No,
                        "Describtion": r.Describtion,
                        "CSI_Code": r.CSI_Code,
                        "MOQ": r.MOQ,
                        "Original_Quantity": r.Quantity,
                        "Returned_Quantity": returned_qty,
                        "Quantity": adjusted_qty,
                        "Link": r.Link,
                        "Rate": r.Rate,
                        "Gross": gross,
                        "Discount": discount,
                        "Freight": adjusted_freight,
                        "CGST": adjusted_cgst,
                        "SGST": adjusted_sgst,
                        "IGST": adjusted_igst,
                        "Taxable_Value": taxable_value,
                        "Total_Amount": total_amount,
                        "Remarks": r.Remarks,
                        "Type_Of_Purchase": r.Type_Of_Purchase,
                        "Line_Item_Id": r.Line_Item_Id,
                        "Voucher_Status": r.Voucher_Status
                    })

                header["Line_Items"] = line_items
                result.append(header)

                return Response(result)
 
        elif division and branch:
            purchase_return_subquery = Purchase_Return.objects.filter(
                Grn_Document_No=OuterRef('Document_No')
            ).values('Grn_Document_No').annotate(
                return_amount=Sum('Total_Amount')
            ).values('return_amount')

            grns = (
                Direct_GRN.objects.filter(
                    Division=division,
                    Branch=branch,
                    Vocher_Type=voucher_type
                )
                .values('Document_No', 'Date', 'Vendor', 'Branch', 'Invoice_No')
                .annotate(
                    grn_amount=Sum('Total_Amount'),
                    return_amount=Subquery(
                        purchase_return_subquery,
                        output_field=DecimalField(max_digits=12, decimal_places=2)
                    ),
                    total_count=Count('id'),
                    done_count=Count('Voucher_Status', filter=Q(Voucher_Status='Done'))
                    # total_count=Count('Voucher_Status'),
                    # done_count=Count('Voucher_Status', filter=Q(Voucher_Status='Done')),
                )
                .annotate(
                    Total_Amount=ExpressionWrapper(
                        F('grn_amount') - Coalesce(F('return_amount'), Value(0.0, output_field=DecimalField())),
                        output_field=DecimalField(max_digits=12, decimal_places=2)
                    ),
                    Voucher_Status=Case(
                        When(Q(total_count=F('done_count')) & Q(total_count__gt=0), then=Value('Completed')),
                        default=Value('Pending'),
                        output_field=CharField()
                    )
                )
                .values(
                    'Document_No',
                    'Date',
                    'Vendor',
                    'Branch',
                    'Invoice_No',
                    'Voucher_Status',
                    'Total_Amount'  
                )
                .order_by('-Document_No')
            )

            return Response(list(grns))
        else:
            grns = Direct_GRN.objects.all().order_by('Document_No', 'id')
            grouped_data = defaultdict(list)

            for grn in grns:
                grouped_data[grn.Document_No].append(grn)

            result = []

            for doc_no, records in grouped_data.items():
                first = records[0]  # Take shared fields from the first line item
                header = {
                    "Document_No": first.Document_No,
                    "Date": first.Date,
                    "Vendor": first.Vendor,
                    "Branch": first.Branch,
                    "Cost_Center": first.Cost_Center,
                    "Warehouse": first.Warehouse,
                    "Narration": first.Narration,
                    "Payment_Terms": first.Payment_Terms,
                    "Mode_Of_Transport": first.Mode_Of_Transport,
                    "CDOC_Po_Rel": first.CDOC_Po_Rel,
                    "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
                    "Division": first.Division,
                    "Suppiler_Details": first.Suppiler_Details,
                    "Attachment": first.Attachment.url if first.Attachment else None,
                    "IS_IGST": first.IS_IGST,
                    "Place_Of_Supply": first.Place_Of_Supply,
                    "Preferred_Transport": first.Preferred_Transport,
                    "Delivery_Terms": first.Delivery_Terms,
                    "Terms_Conditions": first.Terms_Conditions,
                    "LR_Date": first.LR_Date,
                    "Invoice_No": first.Invoice_No,
                    "Invoice_Date": first.Invoice_Date,
                    "Vocher_Type": first.Vocher_Type
                }

                # Line items
                line_items = []
                for r in records:
                    line_items.append({
                        "id": r.id,
                        "Bin": r.Bin,
                        "Part_No": r.Part_No,
                        "Describtion": r.Describtion,
                        "CSI_Code": r.CSI_Code,
                        "MOQ": r.MOQ,
                        "Quantity": r.Quantity,
                        "Link": r.Link,
                        "Rate": r.Rate,
                        "Gross": r.Gross,
                        "Discount": r.Discount,
                        "Discount_Type": r.Discount_Type,
                        "Freight": r.Freight,
                        "CGST": r.CGST,
                        "SGST": r.SGST,
                        "IGST": r.IGST,
                        "Taxable_Value": r.Taxable_Value,
                        "Total_Amount": r.Total_Amount,
                        "Remarks": r.Remarks,
                        "Type_Of_Purchase": r.Type_Of_Purchase,
                        "Line_Item_Id": r.Line_Item_Id
                    })

                header["Line_Items"] = line_items
                result.append(header)

            return Response(result)
        
        # if document_no:
        #     grns = Direct_GRN.objects.filter(Document_No=document_no)
        #     grouped_data = defaultdict(list)

        #     for grn in grns:
        #         grouped_data[grn.Document_No].append(grn)

        #     result = []

        #     for doc_no, grn_list in grouped_data.items():
        #         first = grn_list[0]  
        #         header = {
        #             "Document_No": doc_no,
        #             "Date": first.Date,
        #             "Vendor": first.Vendor,
        #             "Branch": first.Branch,
        #             "Cost_Center": first.Cost_Center,
        #             "Warehouse": first.Warehouse,
        #             "Narration": first.Narration,
        #             "Payment_Terms": first.Payment_Terms,
        #             "Mode_Of_Transport": first.Mode_Of_Transport,
        #             "CDOC_Po_Rel": first.CDOC_Po_Rel,
        #             "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
        #             "Division": first.Division,
        #             "Suppiler_Details": first.Suppiler_Details,
        #             "Attachment": first.Attachment.url if first.Attachment else None,
        #             "IS_IGST": first.IS_IGST,
        #             "Place_Of_Supply": first.Place_Of_Supply,
        #             "Preferred_Transport": first.Preferred_Transport,
        #             "Delivery_Terms": first.Delivery_Terms,
        #             "Terms_Conditions": first.Terms_Conditions,
        #             "LR_Date": first.LR_Date,
        #             "LR_No": first.LR_No,
        #             "Invoice_No": first.Invoice_No,
        #             "Invoice_Date": first.Invoice_Date,
        #             "Vocher_Type": first.Vocher_Type,
        #             "Created_By": first.Created_By,
        #         }

        #         line_items = []
        #         for r in grn_list:
        #             line_items.append({
        #                 "id": r.id,
        #                 "Bin": r.Bin,
        #                 "Part_No": r.Part_No,
        #                 "Describtion": r.Describtion,
        #                 "CSI_Code": r.CSI_Code,
        #                 "MOQ": r.MOQ,
        #                 "Quantity": r.Quantity,
        #                 "Link": r.Link,
        #                 "Rate": r.Rate,
        #                 "Gross": r.Gross,
        #                 "Discount": r.Discount,
        #                 "Discount_Type": r.Discount_Type,
        #                 "Freight": r.Freight,
        #                 "CGST": r.CGST,
        #                 "SGST": r.SGST,
        #                 "IGST": r.IGST,
        #                 "Taxable_Value": r.Taxable_Value,
        #                 "Total_Amount": r.Total_Amount,
        #                 "Remarks": r.Remarks,
        #                 "Type_Of_Purchase": r.Type_Of_Purchase,
        #                 "Line_Item_Id": r.Line_Item_Id
        #             })

        #         header["Line_Items"] = line_items
        #         result.append(header)

        #     return Response(result)
        # elif division and branch:
        #     grns = (
        #         Direct_GRN.objects.filter(
        #             Division=division,
        #             Branch=branch,
        #             Vocher_Type=voucher_type
        #         )
        #         .values('Document_No', 'Date', 'Vendor', 'Branch', 'Invoice_No')
        #         .annotate(Total_Amount=Sum('Total_Amount'))
        #         .order_by('-Document_No')  
        #     )

        #     return Response(list(grns)) 
        # else:
        #     grns = Direct_GRN.objects.all().order_by('Document_No', 'id')
        #     grouped_data = defaultdict(list)

        #     for grn in grns:
        #         grouped_data[grn.Document_No].append(grn)

        #     result = []

        #     for doc_no, records in grouped_data.items():
        #         first = records[0]  # Take shared fields from the first line item
        #         header = {
        #             "Document_No": first.Document_No,
        #             "Date": first.Date,
        #             "Vendor": first.Vendor,
        #             "Branch": first.Branch,
        #             "Cost_Center": first.Cost_Center,
        #             "Warehouse": first.Warehouse,
        #             "Narration": first.Narration,
        #             "Payment_Terms": first.Payment_Terms,
        #             "Mode_Of_Transport": first.Mode_Of_Transport,
        #             "CDOC_Po_Rel": first.CDOC_Po_Rel,
        #             "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
        #             "Division": first.Division,
        #             "Suppiler_Details": first.Suppiler_Details,
        #             "Attachment": first.Attachment.url if first.Attachment else None,
        #             "IS_IGST": first.IS_IGST,
        #             "Place_Of_Supply": first.Place_Of_Supply,
        #             "Preferred_Transport": first.Preferred_Transport,
        #             "Delivery_Terms": first.Delivery_Terms,
        #             "Terms_Conditions": first.Terms_Conditions,
        #             "LR_Date": first.LR_Date,
        #             "Invoice_No": first.Invoice_No,
        #             "Invoice_Date": first.Invoice_Date,
        #             "Vocher_Type": first.Vocher_Type
        #         }

        #         # Line items
        #         line_items = []
        #         for r in records:
        #             line_items.append({
        #                 "id": r.id,
        #                 "Bin": r.Bin,
        #                 "Part_No": r.Part_No,
        #                 "Describtion": r.Describtion,
        #                 "CSI_Code": r.CSI_Code,
        #                 "MOQ": r.MOQ,
        #                 "Quantity": r.Quantity,
        #                 "Link": r.Link,
        #                 "Rate": r.Rate,
        #                 "Gross": r.Gross,
        #                 "Discount": r.Discount,
        #                 "Discount_Type": r.Discount_Type,
        #                 "Freight": r.Freight,
        #                 "CGST": r.CGST,
        #                 "SGST": r.SGST,
        #                 "IGST": r.IGST,
        #                 "Taxable_Value": r.Taxable_Value,
        #                 "Total_Amount": r.Total_Amount,
        #                 "Remarks": r.Remarks,
        #                 "Type_Of_Purchase": r.Type_Of_Purchase,
        #                 "Line_Item_Id": r.Line_Item_Id
        #             })

        #         header["Line_Items"] = line_items
        #         result.append(header)

        #     return Response(result)
    
    elif request.method == 'PATCH':
        document_no = request.query_params.get('Document_No')
        line_item_id = request.query_params.get('Line_Item_Id')
        if document_no:
            grns = Direct_GRN.objects.filter(Document_No=document_no)
            if not grns.exists():
                return Response({'error': 'No Direct_GRN entries found'}, status=status.HTTP_404_NOT_FOUND)

            errors = []

            for grn in grns:
                old_data = {field: getattr(grn, field) for field in request.data.keys() if hasattr(grn, field)}
                serializer = Direct_GRN_Serializer(grn, data=request.data, partial=True)

                if serializer.is_valid():
                    serializer.save()

                    changes = []
                    for field in request.data.keys():
                        old = old_data.get(field)
                        new = request.data.get(field)
                        if old != new:
                            changes.append(f"{field}: '{old}' → '{new}'")

                    if changes:
                        timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                        changes_text = "; ".join(changes)
                        timeline_entry = f"{{Updated on {timestamp}, changes: {changes_text}}}"

                        if grn.Timeline:
                            grn.Timeline = grn.Timeline.rstrip(', ') + ', ' + timeline_entry
                        else:
                            grn.Timeline = timeline_entry

                        grn.save(update_fields=["Timeline"])
                else:
                    errors.append(serializer.errors)

            if errors:
                return Response({'message': 'Partial update completed with some errors', 'errors': errors},
                                status=status.HTTP_207_MULTI_STATUS)

            return Response({'message': 'Updated successfully'}, status=status.HTTP_200_OK)

        elif line_item_id:
            try:
                grn = Direct_GRN.objects.get(Line_Item_Id=line_item_id)
            except Direct_GRN.DoesNotExist:
                return Response({'error': 'Direct_GRN not found'}, status=status.HTTP_404_NOT_FOUND)

            old_data = {field: getattr(grn, field, None) for field in request.data.keys()}

            serializer = Direct_GRN_Serializer(grn, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()

                # Compare and log changes
                changes = []
                for field in request.data.keys():
                    old = old_data.get(field)
                    new = request.data.get(field)
                    if old != new:
                        changes.append(f"{field}: '{old}' → '{new}'")

                if changes:
                    timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                    changes_text = "; ".join(changes)
                    timeline_entry = f"{{Updated on {timestamp}, changes: {changes_text}}}"

                    if grn.Timeline:
                        grn.Timeline = grn.Timeline.rstrip(', ') + ', ' + timeline_entry
                    else:
                        grn.Timeline = timeline_entry

                    grn.save(update_fields=["Timeline"])

                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



from decimal import Decimal, InvalidOperation
@api_view(['GET'])
def get_grn_amount_view(request):
    try:
        rate = Decimal(request.GET.get('Rate', '0'))
        quantity = Decimal(request.GET.get('Quantity', '0'))
        discount_raw = request.GET.get('Discount', '0')

        gross = rate * quantity

        # Calculate discount
        if discount_raw.endswith('%'):
            percent = Decimal(discount_raw.strip('%'))
            discount = (rate * quantity) * (percent / Decimal(100))
        else:
            discount = Decimal(discount_raw)

        taxable_value = (rate * quantity) - discount

        return Response({
            "Rate": str(rate),
            "Quantity": str(quantity),
            "Gross": str(gross),
            "Discount": str(discount),
            "Taxable_Value": str(taxable_value)
        })

    except (InvalidOperation, ValueError) as e:
        return Response({"error": "Invalid input: " + str(e)}, status=400)
@api_view(['GET'])
def get_igst_view(request):
    try:
        branch = request.GET.get('Branch')
        customer_code = request.GET.get('Customer_Code')
        part_no = request.GET.get('Part_No')

        if not all([branch, customer_code, part_no]):
            return Response({"error": "branch, Customer_Code, and part_no are required."}, status=400)

        customer = Master_Customer_Billing.objects.get(Customer_Code=customer_code)
        branch = Master_Branch.objects.get(Branch_Name=branch)
        # part = Master_Parts_Data.objects.get(Part_No=part_no)
        part = Master_Parts_Data.objects.filter(Part_No=part_no).latest('id')

        customer_state = customer.State.strip().lower()
        branch_state = branch.Branch_State_Name.strip().lower()

        if customer_state == branch_state:
            sgst = part.Purchase_SGST or Decimal('0.00')
            cgst = part.Purchase_CGST or Decimal('0.00')
            igst = Decimal('0.00')
        else:
            igst = part.Purchase_IGST or Decimal('0.00')
            sgst = Decimal('0.00')
            cgst = Decimal('0.00')

        return Response({
            "part_no": part.Part_No,
            "Description": part.Part_Desc,
            "Customer_State": customer.State,
            "Branch_State": branch.Branch_State_Name,
            "SGST": str(sgst),
            "CGST": str(cgst),
            "IGST": str(igst)
        })

    except Exception as e:
        return Response({"error": str(e)}, status=500)
    
@api_view(['POST'])
def Excel_directgrn_import(request):
    if request.method == 'POST':
        if 'Directgrn' in request.FILES:
            uploaded_file = request.FILES['Directgrn']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_directgrn_excel(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)

from clientapp.models import Master_Parts_Data 
part_desc_cache = {}

def get_part_desc(part_no):
    part_no = part_no.strip()
    if part_no in part_desc_cache:
        return part_desc_cache[part_no]
    try:
        part = Master_Parts_Data.objects.filter(Part_No=part_no).latest('id')
        desc = part.Part_Desc or ""
        part_desc_cache[part_no] = desc
        return desc
    except Master_Parts_Data.DoesNotExist:
            pass

    # Try fallback from Direct_GRN
    grn = Direct_GRN.objects.filter(Part_No__iexact=part_no, Describtion__isnull=False).order_by('-Date').first()
    if grn and grn.Describtion:
        part_desc_cache[part_no] = grn.Describtion
        return grn.Describtion
    openings = Opening_Balance_Purcharse.objects.filter(Part_No__iexact=part_no, Part_Desc__isnull=False).order_by('-Date').first()
    if openings and openings.Part_Desc:
        part_desc_cache[part_no] = openings.Part_Desc
        return openings.Part_Desc

    # Try fallback from Invoice_Parts
    inv = Invoice_Parts.objects.filter(item__iexact=part_no).exclude(Part_Desc__isnull=True).order_by('-Document_Date').first()
    if inv and inv.Part_Desc:
        part_desc_cache[part_no] = inv.Part_Desc
        return inv.Part_Desc

    # Try fallback from Delivery_Challan_Parts
    ch = Delivery_Challan_Parts.objects.filter(item__iexact=part_no).exclude(Part_Desc__isnull=True).order_by('-Document_Date').first()
    if ch and ch.Part_Desc:
        part_desc_cache[part_no] = ch.Part_Desc
        return ch.Part_Desc

    part_desc_cache[part_no] = None
    return None

    
from collections import deque
# @api_view(['GET'])

# def get_stock_ledger(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')  # Optional part number filter

#         if not start_date or not end_date:
#             return Response({"error": "start_date and end_date are required"}, status=400)

#         start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#         end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

#         part_data = defaultdict(lambda: {"In": [], "Out": []})
#         grn_parts = set()

#         # ===== Step 1: Calculate Opening Stock =====
#         opening_data = defaultdict(lambda: deque())

#         grns_before = Direct_GRN.objects.filter(Date__lt=start_date)
#         if filter_part_no:
#             grns_before = grns_before.filter(Part_No__iexact=filter_part_no)

#         for grn in grns_before:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip()
#             opening_data[part_no].append({"Quantity": float(grn.Quantity), "Rate": float(grn.Rate)})

#         for part_no in opening_data:
#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__lt=start_date
#             )
#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__lt=start_date
#             )

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             out_qty = total_invoice_qty
#             if total_challan_qty > total_invoice_qty:
#                 out_qty += (total_challan_qty - total_invoice_qty)

#             queue = opening_data[part_no]

#             while out_qty > 0 and queue:
#                 batch = queue[0]
#                 if batch["Quantity"] <= out_qty:
#                     out_qty -= batch["Quantity"]
#                     queue.popleft()
#                 else:
#                     batch["Quantity"] -= out_qty
#                     out_qty = 0
           
                        
#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             for batch in queue:
#                 part_data[part_no]["In"].append({
#                     "Date": start_date.strftime('%Y-%m-%d'),
#                     "Part_No": part_no,
#                     "Part_Des": part_desc,
#                     "Quantity": batch["Quantity"],
#                     "Rate": batch["Rate"],
#                     "Taxable_Value": round(batch["Quantity"] * batch["Rate"], 2),
#                     "Type": "Opening"
#                 })
#                 grn_parts.add(part_no)
        

#         # ===== Ensure parts with NO opening stock show zero opening =====
#         if filter_part_no:
#             parts_to_check = [filter_part_no.strip()]
#         else:
#             parts_to_check = set()
#             # All parts with GRNs or transactions before or inside date range
#             parts_to_check.update(Direct_GRN.objects.filter(Date__lte=end_date).values_list('Part_No', flat=True))
#             parts_to_check.update(Invoice_Parts.objects.filter(Document_Date__lte=end_date).values_list('item', flat=True))
#             parts_to_check.update(Delivery_Challan_Parts.objects.filter(Document_Date__lte=end_date).values_list('item', flat=True))
#             parts_to_check = {p.strip() for p in parts_to_check if p}

#         for part_no in parts_to_check:
#             part_desc = get_part_desc(part_no) or "Opening Stock"
            
#             if part_no not in part_data or not any(e for e in part_data[part_no]["In"] if e["Type"] == "Opening"):
#                 part_data[part_no]["In"].insert(0, {
#                     "Date": start_date.strftime('%Y-%m-%d'),
#                     "Part_No": part_no,
#                     "Part_Des": part_desc,
#                     "Quantity": 0.0,
#                     "Rate": 0.0,
#                     "Taxable_Value": 0.0,
#                     "Type": "Opening"
#                 })
#                 grn_parts.add(part_no)

#         # ===== Step 2: Process GRNs in Date Range =====
#         grns_qs = Direct_GRN.objects.filter(Date__range=(start_date, end_date))
#         if filter_part_no:
#             grns_qs = grns_qs.filter(Part_No__iexact=filter_part_no)
       

#         for grn in grns_qs:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip()
#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             part_no = grn.Part_No.strip()
#             grn_parts.add(part_no)
#             part_data[part_no]["In"].append({
#                 "Date": grn.Date.strftime('%Y-%m-%d'),
#                 "Part_No": part_no,
#                 # "Part_Des": grn.Describtion,
#                 "Part_Des": part_desc,
#                 "Quantity": float(grn.Quantity),
#                 "Rate": float(grn.Rate),
#                 "Taxable_Value": float(grn.Taxable_Value),
#                 "Type": "In"
#             })
        

#         # ===== Step 3: Process Out (Invoices and Challans) =====
#         for part_no in grn_parts:
#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__range=(start_date, end_date)
#             )
#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__range=(start_date, end_date)
#             )

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             for inv in invoice_qs:
#                 part_desc = get_part_desc(part_no) or "Opening Stock"
                
#                 part_data[part_no]["Out"].append({
#                     "Date": inv.Document_Date.strftime('%Y-%m-%d'),
#                     "Part_No": part_no,
#                     # "Part_Des": inv.Part_Desc,
#                     "Part_Des": part_desc,
#                     "Quantity": float(inv.Quantity),
#                     "Rate": float(inv.Rate),
#                     "Taxable_Value": float(inv.Taxable_Value),
#                     "Invoice_Number": inv.Invoice_Number,
#                     "Source": "Invoice",
#                     "Type": "Out"
#                 })

#             if total_challan_qty > total_invoice_qty:
#                 remaining = total_challan_qty - total_invoice_qty
#                 for ch in challan_qs:
#                     # Get part desc
#                     part_desc = get_part_desc(part_no) or "Opening Stock"
                    
#                     ch_qty = float(ch.Quantity)
#                     if remaining <= 0:
#                         break
#                     used_qty = min(remaining, ch_qty)
#                     part_data[part_no]["Out"].append({
#                         "Date": ch.Document_Date.strftime('%Y-%m-%d'),
#                         "Part_No": part_no,
#                         # "Part_Des": ch.Part_Desc,
#                         "Part_Des": part_desc,
#                         "Quantity": used_qty,
#                         "Rate": float(ch.Rate),
#                         "Taxable_Value": round(used_qty * float(ch.Rate), 2),
#                         "Source": "Challan",
#                         "Type": "Out"
#                     })
#                     remaining -= used_qty

#         # ===== Step 4: Consolidate Balance =====
#         def consolidate_balance(in_queue):
#             consolidated = defaultdict(float)
#             for batch in in_queue:
#                 consolidated[batch["Rate"]] += batch["Quantity"]

#             return [
#                 {
#                     "Quantity": round(qty, 2),
#                     "Rate": rate,
#                     "Amount": round(qty * rate, 2)
#                 }
#                 for rate, qty in consolidated.items()
#                 if round(qty, 2) != 0 
#             ]

#         result = {}
#         for part_no, data in part_data.items():
#             in_queue = deque()
#             combined = data["In"] + data["Out"]
#             combined.sort(key=lambda x: datetime.strptime(x["Date"], "%Y-%m-%d"))

#             entries = []
#             for entry in combined:
#                 entry_copy = dict(entry)

#                 if entry["Type"] in ["In", "Opening"]:
#                     in_queue.append({"Quantity": entry["Quantity"], "Rate": entry["Rate"]})
#                 elif entry["Type"] == "Out":
#                     out_qty = entry["Quantity"]
#                     while out_qty > 0 and in_queue:
#                         batch = in_queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             in_queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     # If still quantity left after emptying the in_queue => negative stock
#                     if out_qty > 0:
#                         # Assume negative stock rate is taken from last known rate or 0
#                         last_rate = entry["Rate"] if entry["Rate"] else 0.0
#                         in_queue.appendleft({"Quantity": -out_qty, "Rate": last_rate})

#                 balance_list = consolidate_balance(in_queue)
#                 entry_copy["Balance"] = balance_list
#                 entry_copy["Balance_Quantity"] = sum(b["Quantity"] for b in balance_list)
#                 entry_copy["Balance_Amount"] = round(sum(b["Amount"] for b in balance_list), 2)
#                 entries.append(entry_copy)

#             result[part_no] = entries

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)

#Without Filters
# @api_view(['GET'])
# def get_stock_ledger(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')  
#         filter_warehouse = request.GET.get('warehouse')

#         if not start_date or not end_date:
#             return Response({"error": "start_date and end_date are required"}, status=400)

#         start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#         end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

#         part_data = defaultdict(lambda: {"In": [], "Out": []})
#         grn_parts_by_warehouse = defaultdict(set)
#         opening_data = defaultdict(lambda: deque())

#         # ===== Step 1: Calculate Opening Stock =====
#         grns_before = Direct_GRN.objects.filter(Date__lt=start_date)
#         if filter_part_no:
#             grns_before = grns_before.filter(Part_No__iexact=filter_part_no)
#         if filter_warehouse:
#             grns_before = grns_before.filter(Warehouse__iexact=filter_warehouse)

#         for grn in grns_before:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip()
#             warehouse = grn.Warehouse
#             grn_parts_by_warehouse[warehouse].add(part_no)
#             opening_data[part_no].append({
#                 "Quantity": float(grn.Quantity),
#                 "Rate": float(grn.Rate),
#                 "Warehouse": warehouse
#             })

#         for part_no in opening_data:
#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__lt=start_date
#             )
#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__lt=start_date
#             )

#             if filter_warehouse:
#                 invoice_nos = Invoice_Parent.objects.filter(Ware_House=filter_warehouse).values_list('Invoice_Number', flat=True)
#                 challan_nos = Delivery_Challan_Parent.objects.filter(Ware_House=filter_warehouse).values_list('Delivery_Challan_No', flat=True)
#                 invoice_qs = invoice_qs.filter(Invoice_Number__in=invoice_nos)
#                 challan_qs = challan_qs.filter(Delivery_Challan_No__in=challan_nos)

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             out_qty = total_invoice_qty
#             if total_challan_qty > total_invoice_qty:
#                 out_qty += (total_challan_qty - total_invoice_qty)

#             queue = opening_data[part_no]
#             while out_qty > 0 and queue:
#                 batch = queue[0]
#                 if batch["Quantity"] <= out_qty:
#                     out_qty -= batch["Quantity"]
#                     queue.popleft()
#                 else:
#                     batch["Quantity"] -= out_qty
#                     out_qty = 0

#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             for batch in queue:
#                 part_data[part_no]["In"].append({
#                     "Date": start_date.strftime('%Y-%m-%d'),
#                     "Part_No": part_no,
#                     "Part_Des": part_desc,
#                     "Warehouse": batch.get("Warehouse", ""),
#                     "Quantity": batch["Quantity"],
#                     "Rate": batch["Rate"],
#                     "Taxable_Value": round(batch["Quantity"] * batch["Rate"], 2),
#                     "Type": "Opening"
#                 })

#         # ===== Step 1.5: Ensure zero-opening for parts with no stock =====
#         if filter_part_no:
#             parts_to_check = [filter_part_no.strip()]
#         else:
#             parts_to_check = set()
#             parts_to_check.update(Direct_GRN.objects.filter(Date__lte=end_date).values_list('Part_No', flat=True))
#             parts_to_check.update(Invoice_Parts.objects.filter(Document_Date__lte=end_date).values_list('item', flat=True))
#             parts_to_check.update(Delivery_Challan_Parts.objects.filter(Document_Date__lte=end_date).values_list('item', flat=True))
#             parts_to_check = {p.strip() for p in parts_to_check if p}

#         for part_no in parts_to_check:
#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             if part_no not in part_data or not any(e for e in part_data[part_no]["In"] if e["Type"] == "Opening"):
#                 part_data[part_no]["In"].insert(0, {
#                     "Date": start_date.strftime('%Y-%m-%d'),
#                     "Part_No": part_no,
#                     "Part_Des": part_desc,
#                     "Warehouse": filter_warehouse or "",
#                     "Quantity": 0.0,
#                     "Rate": 0.0,
#                     "Taxable_Value": 0.0,
#                     "Type": "Opening"
#                 })

#         # ===== Step 2: Process GRNs in Date Range =====
#         grns_qs = Direct_GRN.objects.filter(Date__range=(start_date, end_date))
#         if filter_part_no:
#             grns_qs = grns_qs.filter(Part_No__iexact=filter_part_no)
#         if filter_warehouse:
#             grns_qs = grns_qs.filter(Warehouse__iexact=filter_warehouse)

#         for grn in grns_qs:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip()
#             warehouse = grn.Warehouse
#             grn_parts_by_warehouse[warehouse].add(part_no)
#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             part_data[part_no]["In"].append({
#                 "Date": grn.Date.strftime('%Y-%m-%d'),
#                 "Warehouse": warehouse,
#                 "Part_No": part_no,
#                 "Part_Des": part_desc,
#                 "Quantity": float(grn.Quantity),
#                 "Rate": float(grn.Rate),
#                 "Taxable_Value": float(grn.Taxable_Value),
#                 "Type": "In"
#             })

#         # ===== Step 3: Process Out based on warehouse-wise invoice filtering =====
#         for warehouse, part_nos in grn_parts_by_warehouse.items():
#             if filter_warehouse and warehouse != filter_warehouse:
#                 continue

#             invoice_nos = Invoice_Parent.objects.filter(Ware_House=warehouse).values_list('Invoice_Number', flat=True)
#             challan_nos = Delivery_Challan_Parent.objects.filter(Ware_House=warehouse).values_list('Delivery_Challan_No', flat=True)

#             for part_no in part_nos:
#                 part_desc = get_part_desc(part_no) or "Opening Stock"

#                 invoice_qs = Invoice_Parts.objects.filter(
#                     item__iexact=part_no,
#                     Invoice_Number__in=invoice_nos,
#                     Document_Date__range=(start_date, end_date)
#                 )
#                 challan_qs = Delivery_Challan_Parts.objects.filter(
#                     item__iexact=part_no,
#                     Delivery_Challan_No__in=challan_nos,
#                     Document_Date__range=(start_date, end_date)
#                 )

#                 total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#                 total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#                 for inv in invoice_qs:
#                     part_data[part_no]["Out"].append({
#                         "Date": inv.Document_Date.strftime('%Y-%m-%d'),
#                         "Part_No": part_no,
#                         "Warehouse": warehouse,
#                         "Part_Des": part_desc,
#                         "Quantity": float(inv.Quantity),
#                         "Rate": float(inv.Rate),
#                         "Taxable_Value": float(inv.Taxable_Value),
#                         "Invoice_Number": inv.Invoice_Number,
#                         "Source": "Invoice",
#                         "Type": "Out"
#                     })

#                 if total_challan_qty > total_invoice_qty:
#                     remaining = total_challan_qty - total_invoice_qty
#                     for ch in challan_qs:
#                         if remaining <= 0:
#                             break
#                         ch_qty = float(ch.Quantity)
#                         used_qty = min(remaining, ch_qty)
#                         part_data[part_no]["Out"].append({
#                             "Date": ch.Document_Date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Warehouse": warehouse,
#                             "Part_Des": part_desc,
#                             "Quantity": used_qty,
#                             "Rate": float(ch.Rate),
#                             "Taxable_Value": round(used_qty * float(ch.Rate), 2),
#                             "Source": "Challan",
#                             "Type": "Out"
#                         })
#                         remaining -= used_qty

#         # ===== Step 4: Consolidate Balance =====
#         def consolidate_balance(in_queue):
#             consolidated = defaultdict(float)
#             for batch in in_queue:
#                 consolidated[batch["Rate"]] += batch["Quantity"]
#             return [
#                 {
#                     "Quantity": round(qty, 2),
#                     "Rate": rate,
#                     "Amount": round(qty * rate, 2)
#                 }
#                 for rate, qty in consolidated.items()
#                 if round(qty, 2) != 0
#             ]

#         result = {}
#         for part_no, data in part_data.items():
#             in_queue = deque()
#             combined = data["In"] + data["Out"]
#             combined.sort(key=lambda x: datetime.strptime(x["Date"], "%Y-%m-%d"))

#             entries = []
#             for entry in combined:
#                 entry_copy = dict(entry)
#                 if entry["Type"] in ["In", "Opening"]:
#                     in_queue.append({"Quantity": entry["Quantity"], "Rate": entry["Rate"]})
#                 elif entry["Type"] == "Out":
#                     out_qty = entry["Quantity"]
#                     while out_qty > 0 and in_queue:
#                         batch = in_queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             in_queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     if out_qty > 0:
#                         last_rate = entry["Rate"] if entry["Rate"] else 0.0
#                         in_queue.appendleft({"Quantity": -out_qty, "Rate": last_rate})

#                 balance_list = consolidate_balance(in_queue)
#                 entry_copy["Balance"] = balance_list
#                 entry_copy["Balance_Quantity"] = sum(b["Quantity"] for b in balance_list)
#                 entry_copy["Balance_Amount"] = round(sum(b["Amount"] for b in balance_list), 2)
#                 entries.append(entry_copy)

#             result[part_no] = entries

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)

#With Filters

# @api_view(['GET'])
# def get_stock_ledger(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')
#         filter_warehouse = request.GET.get('warehouse')

#         if not start_date or not end_date:
#             return Response({"error": "start_date and end_date are required"}, status=400)

#         start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#         end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

#         part_data = defaultdict(lambda: {"In": [], "Out": []})
#         opening_data = defaultdict(lambda: defaultdict(deque))

#         all_parts = Master_Parts_Data.objects.filter(Purchase_With_Effect_From__lte=end_date)
#         if filter_part_no:
#             all_parts = all_parts.filter(Part_No__iexact=filter_part_no)

#         for part in all_parts:
#             part_no = part.Part_No.strip()
#             if filter_warehouse:
#                 has_grn = Direct_GRN.objects.filter(Part_No=part_no, Warehouse=filter_warehouse).exists()

#                 invoice_numbers = Invoice_Parent.objects.filter(Ware_House=filter_warehouse).values_list("Invoice_Number", flat=True)
#                 has_invoice = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=invoice_numbers).exists()

#                 challan_numbers = Delivery_Challan_Parent.objects.filter(Ware_House=filter_warehouse).values_list("Delivery_Challan_No", flat=True)
#                 has_challan = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=challan_numbers).exists()

#                 creditnote_numbers = Cr_Note_Parent.objects.filter(Ware_House=filter_warehouse).values_list("Cr_Note_No", flat=True)
#                 has_credit_note = Cr_Note_Parts.objects.filter(item=part_no, Cr_Note_No__in=creditnote_numbers).exists()
#                 has_opening_purchase = Opening_Balance_Purcharse.objects.filter(
#                     Part_No=part_no,
#                     Warehouse=filter_warehouse
#                 ).exists()

#                 if not (has_grn or has_invoice or has_challan or has_credit_note or has_opening_purchase):
#                     continue 
                
#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             warehouses = set()

#             grns = Direct_GRN.objects.filter(Part_No=part_no)
#             openings = Opening_Balance_Purcharse.objects.filter(Part_No=part_no)
            
#             if filter_warehouse:
#                 grns = grns.filter(Warehouse=filter_warehouse)
#             warehouses.update(grns.values_list('Warehouse', flat=True))
#             warehouses.update(openings.values_list('Warehouse', flat=True))

#             invoices = Invoice_Parts.objects.filter(item=part_no)
#             challans = Delivery_Challan_Parts.objects.filter(item=part_no)
#             creditnotes = Cr_Note_Parts.objects.filter(item=part_no)
            

#             if filter_warehouse:
#                 invoice_parents = Invoice_Parent.objects.filter(Ware_House=filter_warehouse)
#                 challan_parents = Delivery_Challan_Parent.objects.filter(Ware_House=filter_warehouse)
#                 creditnote_parents = Cr_Note_Parent.objects.filter(Ware_House=filter_warehouse)
#             else:
#                 invoice_parents = Invoice_Parent.objects.filter(
#                     Invoice_Number__in=invoices.values_list("Invoice_Number", flat=True)
#                 )
#                 challan_parents = Delivery_Challan_Parent.objects.filter(
#                     Delivery_Challan_No__in=challans.values_list("Delivery_Challan_No", flat=True)
#                 )
#                 creditnote_parents = Cr_Note_Parent.objects.filter(
#                     Cr_Note_No__in=creditnotes.values_list("Cr_Note_No", flat=True)
#                 )

#             warehouses.update(invoice_parents.values_list('Ware_House', flat=True))
#             warehouses.update(challan_parents.values_list('Ware_House', flat=True))
#             warehouses.update(creditnote_parents.values_list('Ware_House', flat=True))

#             for warehouse in warehouses:
#                 key = f"{part_no}::{warehouse}"
#                 part_data[key] = {"In": [], "Out": []}

#                 opening_grns = Direct_GRN.objects.filter(
#                     Part_No=part_no,
#                     Warehouse=warehouse,
#                     Invoice_Date__lt=start_date
#                 )
#                 for grn in opening_grns:
#                     opening_data[part_no][warehouse].append({
#                         "Quantity": float(grn.Quantity),
#                         "Rate": float(grn.Rate)
#                     })

#                 queue = opening_data[part_no][warehouse]

#                 invoice_nos = invoice_parents.filter(Ware_House=warehouse, Invoice_Date__lt=start_date).values_list('Invoice_Number', flat=True)
#                 challan_nos = challan_parents.filter(Ware_House=warehouse, Delivery_Challan_Date__lt=start_date).values_list('Delivery_Challan_No', flat=True)

#                 invoice_qs = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=invoice_nos)
#                 challan_qs = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=challan_nos)

#                 out_qty = sum(float(i.Quantity) for i in invoice_qs)
#                 ch_qty = sum(float(c.Quantity) for c in challan_qs)
#                 if ch_qty > out_qty:
#                     out_qty += (ch_qty - out_qty)

#                 while out_qty > 0 and queue:
#                     batch = queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#                 in_found = Direct_GRN.objects.filter(
#                     Part_No=part_no, Warehouse=warehouse, Invoice_Date=start_date
#                 ).exists() or Opening_Balance_Purcharse.objects.filter(
#                     Part_No=part_no, Warehouse=warehouse, Invoice_Date=start_date
#                 ).exists()

#                 if not in_found:
#                     part_effected_date = part.Purchase_With_Effect_From.strftime('%Y-%m-%d') if part.Purchase_With_Effect_From else None
#                     if queue:
#                         for batch in queue:
#                             part_data[key]["In"].append({
#                                 "Date": start_date.strftime('%Y-%m-%d'),
#                                 "Part_No": part_no,
#                                 "Part_Des": part_desc,
#                                 "Warehouse": warehouse,
#                                 "Quantity": batch["Quantity"],
#                                 "Rate": batch["Rate"],
#                                 "Taxable_Value": round(batch["Quantity"] * batch["Rate"], 2),
#                                 "Type": "Opening",
#                                 "Part_Effected_Date": part_effected_date
#                             })
#                     else:
#                         part_data[key]["In"].append({
#                             "Date": start_date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Part_Des": part_desc,
#                             "Warehouse": warehouse,
#                             "Quantity": 0,
#                             "Rate": 0,
#                             "Taxable_Value": 0,
#                             "Type": "Opening",
#                             "Part_Effected_Date": part_effected_date
#                         })

#                 # grns_qs = Direct_GRN.objects.annotate(grn_date=TruncDate('Invoice_Date')).filter(
#                 #     Part_No=part_no,
#                 #     Warehouse=warehouse,
#                 #     grn_date__range=(start_date, end_date)
#                 # )
#                 grns_qs = Direct_GRN.objects.filter(
#                     Part_No=part_no,
#                     Warehouse=warehouse,
#                     Invoice_Date__range=(start_date, end_date)
#                 )

#                 for grn in grns_qs:
#                     part_data[key]["In"].append({
#                         "Date": grn.Invoice_Date.strftime('%Y-%m-%d'),
#                         "Warehouse": warehouse,
#                         "Part_No": part_no,
#                         "Part_Des": part_desc,
#                         "Quantity": float(grn.Quantity),
#                         "Rate": float(grn.Rate),
#                         "Taxable_Value": float(grn.Taxable_Value),
#                         "Type": "In",
#                         "Invoice_Number": grn.Invoice_No,
#                         "Source": "GRN"
#                     })
                
#                 opening_purchases = Opening_Balance_Purcharse.objects.filter(
#                     Part_No=part_no,
#                     Warehouse=warehouse,
#                     Invoice_Date__range=(start_date, end_date)
#                 )
#                 for op in opening_purchases:
#                     part_data[key]["In"].append({
#                         "Date": op.Invoice_Date.strftime('%Y-%m-%d'),
#                         "Warehouse": warehouse,
#                         "Part_No": part_no,
#                         "Part_Des": part_desc,
#                         "Quantity": float(op.Qty or 0),
#                         "Rate": float(op.Rate or 0),
#                         "Taxable_Value": float(op.Taxable_Value or 0),
#                         "Invoice_Number": op.Invoice_No,
#                         "Source": "Opening Balance Purchase",
#                         "Type": "In"
#                     })
                    

#                 creditnote_nos_in_range = creditnote_parents.filter(
#                     Ware_House=warehouse, Invoice_Date__range=(start_date, end_date)
#                 ).values_list('Cr_Note_No', flat=True)

#                 filtered_cr_note_parents = creditnote_parents.filter(Cr_Note_No__in=creditnote_nos_in_range)
#                 cr_note_dates = dict(filtered_cr_note_parents.values_list("Cr_Note_No", "Cr_Note_Date"))

#                 creditnote_qs = Cr_Note_Parts.objects.filter(
#                     item=part_no,
#                     Cr_Note_No__in=creditnote_nos_in_range
#                 )

#                 for cr in creditnote_qs:
#                     invoice_date = cr_note_dates.get(cr.Cr_Note_No)
#                     if invoice_date:
#                         part_data[key]["In"].append({
#                             "Date": invoice_date.strftime('%Y-%m-%d'),
#                             "Warehouse": warehouse,
#                             "Part_No": part_no,
#                             "Part_Des": part_desc,
#                             "Quantity": float(cr.Quantity),
#                             "Rate": float(cr.Rate),
#                             "Taxable_Value": round(float(cr.Quantity) * float(cr.Rate), 2),
#                             "Invoice_Number": cr.Invoice_Number,
#                             "Source": "Credit Note",
#                             "Type": "In"
#                         })

#                 invoice_nos_in_range = invoice_parents.filter(
#                     Ware_House=warehouse, Invoice_Date__range=(start_date, end_date)
#                 ).values_list('Invoice_Number', flat=True)

#                 challan_nos_in_range = challan_parents.filter(
#                     Ware_House=warehouse, Delivery_Challan_Date__range=(start_date, end_date)
#                 ).values_list('Delivery_Challan_No', flat=True)

#                 invoice_qs = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=invoice_nos_in_range)
#                 challan_qs = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=challan_nos_in_range)

#                 cancelled_qs = Delivery_Challan_Cancel.objects.filter(
#                     Delivery_Challan_No__in=challan_nos_in_range,
#                     item=part_no,
#                     Cancel_Date__range=(start_date, end_date)
#                 )
#                 cancelled_qty_map = defaultdict(float)
#                 cancelled_date_map = {}
#                 for cancel in cancelled_qs:
#                     cancelled_qty_map[cancel.Delivery_Challan_No] += float(cancel.Cancel_Quantity)
#                     cancelled_date_map[cancel.Delivery_Challan_No] = cancel.Cancel_Date

#                 invoice_qty_map = defaultdict(float)
#                 for inv in invoice_qs:
#                     if hasattr(inv, 'Delivery_Challan_No'):
#                         invoice_qty_map[inv.Delivery_Challan_No] += float(inv.Quantity)

#                 challan_rate_map = {}
#                 for ch in challan_qs:
#                     challan_rate_map[(ch.Delivery_Challan_No, ch.item)] = float(ch.Rate)

#                 invoice_dates = dict(invoice_parents.values_list("Invoice_Number", "Invoice_Date"))
#                 for inv in invoice_qs:
#                     invoice_date = invoice_dates.get(inv.Invoice_Number)
#                     if invoice_date:
#                         part_data[key]["Out"].append({
#                             "Date": invoice_date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Warehouse": warehouse,
#                             "Part_Des": part_desc,
#                             "Quantity": float(inv.Quantity),
#                             "Rate": float(inv.Rate),
#                             "Taxable_Value": float(inv.Taxable_Value),
#                             "Invoice_Number": inv.Invoice_Number,
#                             "Source": "Invoice",
#                             "Type": "Out"
#                         })

#                 challan_dates = dict(challan_parents.values_list("Delivery_Challan_No", "Delivery_Challan_Date"))
#                 for ch in challan_qs:
#                     ch_no = ch.Delivery_Challan_No
#                     ch_qty = float(ch.Quantity)
#                     inv_qty = invoice_qty_map.get(ch_no, 0)
#                     can_qty = cancelled_qty_map.get(ch_no, 0)
#                     ch_date = challan_dates.get(ch_no)
#                     remaining = ch_qty - inv_qty 
#                     if remaining > 0 and ch_date:
#                         part_data[key]["Out"].append({
#                             "Date": ch_date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Warehouse": warehouse,
#                             "Part_Des": part_desc,
#                             "Quantity": remaining,
#                             "Rate": float(ch.Rate),
#                             "Invoice_Number": ch_no,
#                             "Taxable_Value": round(remaining * float(ch.Rate), 2),
#                             "Source": "Challan",
#                             "Type": "Out"
#                         })

#                 for cancel in cancelled_qs:
#                     ch_no = cancel.Delivery_Challan_No
#                     cancel_qty = float(cancel.Cancel_Quantity)
#                     cancel_date = cancelled_date_map.get(ch_no, cancel.Cancel_Date)
#                     cancel_rate = challan_rate_map.get((ch_no, part_no), 0)
#                     part_data[key]["In"].append({
#                         "Date": cancel_date.strftime('%Y-%m-%d'),
#                         "Warehouse": warehouse,
#                         "Part_No": part_no,
#                         "Part_Des": part_desc,
#                         "Quantity": cancel_qty,
#                         "Rate": cancel_rate,
#                         "Invoice_Number": ch_no,
#                         "Taxable_Value": round(cancel_qty * cancel_rate, 2),
#                         "Source": "Cancelled Challan",
#                         "Type": "In"
#                     })

#         global_part_transactions = defaultdict(list)
#         for key, data in part_data.items():
#             part_no, warehouse = key.split("::")
#             combined = data["In"] + data["Out"]
#             for entry in combined:
#                 entry["Warehouse"] = warehouse
#                 global_part_transactions[f"{part_no}::{warehouse}"].append(entry)

#         result = {}
#         for part_warehouse_key, transactions in global_part_transactions.items():
#             transactions.sort(key=lambda x: datetime.strptime(x["Date"], "%Y-%m-%d"))

#             in_queue = deque()
#             entries = []

#             for entry in transactions:
#                 e = dict(entry)
#                 qty = entry["Quantity"]
#                 rate = entry.get("Rate", 0)

#                 if entry["Type"] in ["In", "Opening"]:
#                     in_queue.append({"Quantity": qty, "Rate": rate})
#                 else:
#                     out_qty = qty
#                     while out_qty > 0 and in_queue:
#                         batch = in_queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             in_queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     if out_qty > 0:
#                         in_queue.appendleft({"Quantity": -out_qty, "Rate": rate})

#                 consolidated = defaultdict(float)
#                 for batch in in_queue:
#                     consolidated[batch["Rate"]] += batch["Quantity"]

#                 balance = [
#                     {"Quantity": round(q, 2), "Rate": r, "Amount": round(q * r, 2)}
#                     for r, q in consolidated.items() if round(q, 2) != 0
#                 ]

#                 e["Balance"] = balance
#                 e["Balance_Quantity"] = sum(b["Quantity"] for b in balance)
#                 e["Balance_Amount"] = round(sum(b["Amount"] for b in balance), 2)

#                 entries.append(e)
#             all_opening = all(e["Type"] == "Opening" for e in entries)
#             total_qty = sum(e["Quantity"] for e in entries)
#             if not (all_opening and total_qty == 0):
#                 result[part_warehouse_key] = entries

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)


# @api_view(['GET'])
# def get_stock_ledger(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')
#         filter_warehouse = request.GET.get('warehouse')

#         if not start_date or not end_date:
#             return Response({"error": "start_date and end_date are required"}, status=400)

#         start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#         end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

#         part_data = defaultdict(lambda: {"In": [], "Out": []})
#         opening_data = defaultdict(lambda: defaultdict(deque))

#         all_parts = Master_Parts_Data.objects.filter(Purchase_With_Effect_From__lte=end_date)
#         if filter_part_no:
#             all_parts = all_parts.filter(Part_No__iexact=filter_part_no)

#         for part in all_parts:
#             part_no = part.Part_No.strip()
#             part_desc = get_part_desc(part_no) or "Opening Stock"
#             warehouses = set()

#             grns = Direct_GRN.objects.filter(Part_No=part_no)
#             if filter_warehouse:
#                 grns = grns.filter(Warehouse=filter_warehouse)
#             warehouses.update(grns.values_list('Warehouse', flat=True))

#             invoices = Invoice_Parts.objects.filter(item=part_no)
#             challans = Delivery_Challan_Parts.objects.filter(item=part_no)
#             creditnotes = Cr_Note_Parts.objects.filter(item=part_no)

#             if filter_warehouse:
#                 invoice_parents = Invoice_Parent.objects.filter(Ware_House=filter_warehouse)
#                 challan_parents = Delivery_Challan_Parent.objects.filter(Ware_House=filter_warehouse)
#                 creditnote_parents = Cr_Note_Parent.objects.filter(Ware_House=filter_warehouse)
#             else:
#                 invoice_parents = Invoice_Parent.objects.filter(
#                     Invoice_Number__in=invoices.values_list("Invoice_Number", flat=True)
#                 )
#                 challan_parents = Delivery_Challan_Parent.objects.filter(
#                     Delivery_Challan_No__in=challans.values_list("Delivery_Challan_No", flat=True)
#                 )
#                 creditnote_parents = Cr_Note_Parent.objects.filter(
#                     Cr_Note_No__in=creditnotes.values_list("Cr_Note_No", flat=True)
#                 )

#             warehouses.update(invoice_parents.values_list('Ware_House', flat=True))
#             warehouses.update(challan_parents.values_list('Ware_House', flat=True))
#             warehouses.update(creditnote_parents.values_list('Ware_House', flat=True))

#             for warehouse in warehouses:
#                 key = f"{part_no}::{warehouse}"
#                 part_data[key] = {"In": [], "Out": []}

#                 opening_grns = Direct_GRN.objects.filter(
#                     Part_No=part_no,
#                     Warehouse=warehouse,
#                     Invoice_Date__lt=start_date
#                 )
#                 for grn in opening_grns:
#                     opening_data[part_no][warehouse].append({
#                         "Quantity": float(grn.Quantity),
#                         "Rate": float(grn.Rate)
#                     })

#                 queue = opening_data[part_no][warehouse]

#                 invoice_nos = invoice_parents.filter(Ware_House=warehouse, Invoice_Date__lt=start_date).values_list('Invoice_Number', flat=True)
#                 challan_nos = challan_parents.filter(Ware_House=warehouse, Delivery_Challan_Date__lt=start_date).values_list('Delivery_Challan_No', flat=True)

#                 invoice_qs = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=invoice_nos)
#                 challan_qs = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=challan_nos)

#                 out_qty = sum(float(i.Quantity) for i in invoice_qs)
#                 ch_qty = sum(float(c.Quantity) for c in challan_qs)
#                 if ch_qty > out_qty:
#                     out_qty += (ch_qty - out_qty)

#                 while out_qty > 0 and queue:
#                     batch = queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#                 in_found = Direct_GRN.objects.filter(
#                     Part_No=part_no, Warehouse=warehouse, Invoice_Date=start_date
#                 ).exists()

#                 if not in_found:
#                     part_effected_date = part.Purchase_With_Effect_From.strftime('%Y-%m-%d') if part.Purchase_With_Effect_From else None
#                     if queue:
#                         for batch in queue:
#                             part_data[key]["In"].append({
#                                 "Date": start_date.strftime('%Y-%m-%d'),
#                                 "Part_No": part_no,
#                                 "Part_Des": part_desc,
#                                 "Warehouse": warehouse,
#                                 "Quantity": batch["Quantity"],
#                                 "Rate": batch["Rate"],
#                                 "Taxable_Value": round(batch["Quantity"] * batch["Rate"], 2),
#                                 "Type": "Opening",
#                                 "Part_Effected_Date": part_effected_date
#                             })
#                     else:
#                         part_data[key]["In"].append({
#                             "Date": start_date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Part_Des": part_desc,
#                             "Warehouse": warehouse,
#                             "Quantity": 0,
#                             "Rate": 0,
#                             "Taxable_Value": 0,
#                             "Type": "Opening",
#                             "Part_Effected_Date": part_effected_date
#                         })
#                 grns_qs = Direct_GRN.objects.filter(
#                     Part_No=part_no,
#                     Warehouse=warehouse,
#                     Invoice_Date__range=(start_date, end_date)
#                 )
#                 # grns_qs = Direct_GRN.objects.annotate(grn_date=TruncDate('Invoice_Date')).filter(
#                 #     Part_No=part_no,
#                 #     Warehouse=warehouse,
#                 #     grn_date__range=(start_date, end_date)
#                 # )
#                 for grn in grns_qs:
#                     part_data[key]["In"].append({
#                         "Date": grn.Invoice_Date.strftime('%Y-%m-%d'),
#                         "Warehouse": warehouse,
#                         "Part_No": part_no,
#                         "Part_Des": part_desc,
#                         "Quantity": float(grn.Quantity),
#                         "Rate": float(grn.Rate),
#                         "Taxable_Value": float(grn.Taxable_Value),
#                         "Type": "In"
#                     })

#                 creditnote_nos_in_range = creditnote_parents.filter(
#                     Ware_House=warehouse, Invoice_Date__range=(start_date, end_date)
#                 ).values_list('Cr_Note_No', flat=True)

#                 filtered_cr_note_parents = creditnote_parents.filter(Cr_Note_No__in=creditnote_nos_in_range)
#                 cr_note_dates = dict(filtered_cr_note_parents.values_list("Cr_Note_No", "Invoice_Date"))

#                 creditnote_qs = Cr_Note_Parts.objects.filter(
#                     item=part_no,
#                     Cr_Note_No__in=creditnote_nos_in_range
#                 )

#                 for cr in creditnote_qs:
#                     invoice_date = cr_note_dates.get(cr.Cr_Note_No)
#                     if invoice_date:
#                         part_data[key]["In"].append({
#                             "Date": invoice_date.strftime('%Y-%m-%d'),
#                             "Warehouse": warehouse,
#                             "Part_No": part_no,
#                             "Part_Des": part_desc,
#                             "Quantity": float(cr.Quantity),
#                             "Rate": float(cr.Rate),
#                             "Taxable_Value": round(float(cr.Quantity) * float(cr.Rate), 2),
#                             "Source": "Credit Note",
#                             "Type": "In"
#                         })

#                 invoice_nos_in_range = invoice_parents.filter(
#                     Ware_House=warehouse, Invoice_Date__range=(start_date, end_date)
#                 ).values_list('Invoice_Number', flat=True)

#                 challan_nos_in_range = challan_parents.filter(
#                     Ware_House=warehouse, Delivery_Challan_Date__range=(start_date, end_date)
#                 ).values_list('Delivery_Challan_No', flat=True)

#                 invoice_qs = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=invoice_nos_in_range)
#                 challan_qs = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=challan_nos_in_range)

#                 cancelled_qs = Delivery_Challan_Cancel.objects.filter(
#                     Delivery_Challan_No__in=challan_nos_in_range,
#                     item=part_no,
#                     Cancel_Date__range=(start_date, end_date)
#                 )
#                 cancelled_qty_map = defaultdict(float)
#                 cancelled_date_map = {}
#                 for cancel in cancelled_qs:
#                     cancelled_qty_map[cancel.Delivery_Challan_No] += float(cancel.Cancel_Quantity)
#                     cancelled_date_map[cancel.Delivery_Challan_No] = cancel.Cancel_Date

#                 invoice_qty_map = defaultdict(float)
#                 for inv in invoice_qs:
#                     if hasattr(inv, 'Delivery_Challan_No'):
#                         invoice_qty_map[inv.Delivery_Challan_No] += float(inv.Quantity)

#                 challan_rate_map = {}
#                 for ch in challan_qs:
#                     challan_rate_map[(ch.Delivery_Challan_No, ch.item)] = float(ch.Rate)

#                 invoice_dates = dict(invoice_parents.values_list("Invoice_Number", "Invoice_Date"))
#                 for inv in invoice_qs:
#                     invoice_date = invoice_dates.get(inv.Invoice_Number)
#                     if invoice_date:
#                         part_data[key]["Out"].append({
#                             "Date": invoice_date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Warehouse": warehouse,
#                             "Part_Des": part_desc,
#                             "Quantity": float(inv.Quantity),
#                             "Rate": float(inv.Rate),
#                             "Taxable_Value": float(inv.Taxable_Value),
#                             "Invoice_Number": inv.Invoice_Number,
#                             "Source": "Invoice",
#                             "Type": "Out"
#                         })

#                 challan_dates = dict(challan_parents.values_list("Delivery_Challan_No", "Delivery_Challan_Date"))
#                 for ch in challan_qs:
#                     ch_no = ch.Delivery_Challan_No
#                     ch_qty = float(ch.Quantity)
#                     inv_qty = invoice_qty_map.get(ch_no, 0)
#                     can_qty = cancelled_qty_map.get(ch_no, 0)
#                     ch_date = challan_dates.get(ch_no)
#                     remaining = ch_qty - inv_qty 
#                     if remaining > 0 and ch_date:
#                         part_data[key]["Out"].append({
#                             "Date": ch_date.strftime('%Y-%m-%d'),
#                             "Part_No": part_no,
#                             "Warehouse": warehouse,
#                             "Part_Des": part_desc,
#                             "Quantity": remaining,
#                             "Rate": float(ch.Rate),
#                             "Invoice_Number": ch_no,
#                             "Taxable_Value": round(remaining * float(ch.Rate), 2),
#                             "Source": "Challan",
#                             "Type": "Out"
#                         })

#                 for cancel in cancelled_qs:
#                     ch_no = cancel.Delivery_Challan_No
#                     cancel_qty = float(cancel.Cancel_Quantity)
#                     cancel_date = cancelled_date_map.get(ch_no, cancel.Cancel_Date)
#                     cancel_rate = challan_rate_map.get((ch_no, part_no), 0)
#                     part_data[key]["In"].append({
#                         "Date": cancel_date.strftime('%Y-%m-%d'),
#                         "Warehouse": warehouse,
#                         "Part_No": part_no,
#                         "Part_Des": part_desc,
#                         "Quantity": cancel_qty,
#                         "Rate": cancel_rate,
#                         "Invoice_Number": ch_no,
#                         "Taxable_Value": round(cancel_qty * cancel_rate, 2),
#                         "Source": "Cancelled Challan",
#                         "Type": "In"
#                     })

#         global_part_transactions = defaultdict(list)
#         for key, data in part_data.items():
#             part_no, warehouse = key.split("::")
#             combined = data["In"] + data["Out"]
#             for entry in combined:
#                 entry["Warehouse"] = warehouse
#                 global_part_transactions[part_no].append(entry)

#         result = {}
#         for part_no, transactions in global_part_transactions.items():
#             transactions.sort(key=lambda x: datetime.strptime(x["Date"], "%Y-%m-%d"))

#             in_queue = deque()
#             entries = []

#             for entry in transactions:
#                 e = dict(entry)
#                 qty = entry["Quantity"]
#                 rate = entry.get("Rate", 0)

#                 if entry["Type"] in ["In", "Opening"]:
#                     in_queue.append({"Quantity": qty, "Rate": rate})
#                 else:
#                     out_qty = qty
#                     while out_qty > 0 and in_queue:
#                         batch = in_queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             in_queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     if out_qty > 0:
#                         in_queue.appendleft({"Quantity": -out_qty, "Rate": rate})

#                 consolidated = defaultdict(float)
#                 for batch in in_queue:
#                     consolidated[batch["Rate"]] += batch["Quantity"]

#                 balance = [
#                     {"Quantity": round(q, 2), "Rate": r, "Amount": round(q * r, 2)}
#                     for r, q in consolidated.items() if round(q, 2) != 0
#                 ]

#                 e["Balance"] = balance
#                 e["Balance_Quantity"] = sum(b["Quantity"] for b in balance)
#                 e["Balance_Amount"] = round(sum(b["Amount"] for b in balance), 2)

#                 entries.append(e)

#             result[part_no] = entries

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)



@api_view(['GET'])
def get_stock_ledger(request):
    try:
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        part_nos = request.GET.getlist('part_no')        
        warehouses_filter = request.GET.getlist('warehouse')  

        if not start_date or not end_date:
            return Response({"error": "start_date and end_date are required"}, status=400)

        start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
        end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

        part_data = defaultdict(lambda: {"In": [], "Out": []})
        opening_data = defaultdict(lambda: defaultdict(deque))

        all_parts_qs = Master_Parts_Data.objects.filter(Purchase_With_Effect_From__lte=end_date)
        if part_nos:
            all_parts_qs = all_parts_qs.filter(Part_No__in=part_nos)

        # always collect available filter options
        all_part_nos = set()
        all_warehouses = set()

        # GRN within date range
        grn_qs = Direct_GRN.objects.filter(Invoice_Date__range=(start_date, end_date))
        all_part_nos.update(grn_qs.values_list('Part_No', flat=True))
        all_warehouses.update(grn_qs.values_list('Warehouse', flat=True))

        # Invoices
        inv_parents_qs = Invoice_Parent.objects.filter(Invoice_Date__range=(start_date, end_date))
        invoice_numbers = inv_parents_qs.values_list('Invoice_Number', flat=True)
        invoice_parts_qs = Invoice_Parts.objects.filter(Invoice_Number__in=invoice_numbers)
        all_part_nos.update(invoice_parts_qs.values_list('item', flat=True))
        all_warehouses.update(inv_parents_qs.values_list('Ware_House', flat=True))

        # Delivery Challans
        chal_parents_qs = Delivery_Challan_Parent.objects.filter(Delivery_Challan_Date__range=(start_date, end_date))
        challan_nos = chal_parents_qs.values_list('Delivery_Challan_No', flat=True)
        chal_parts_qs = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No__in=challan_nos)
        all_part_nos.update(chal_parts_qs.values_list('item', flat=True))
        all_warehouses.update(chal_parents_qs.values_list('Ware_House', flat=True))

        # Credit Notes
        cred_parents_qs = Cr_Note_Parent.objects.filter(Invoice_Date__range=(start_date, end_date))
        cred_nos = cred_parents_qs.values_list('Cr_Note_No', flat=True)
        cred_parts_qs = Cr_Note_Parts.objects.filter(Cr_Note_No__in=cred_nos)
        all_part_nos.update(cred_parts_qs.values_list('item', flat=True))
        all_warehouses.update(cred_parents_qs.values_list('Ware_House', flat=True))

        # Opening Balance Purchases
        opening_qs = Opening_Balance_Purcharse.objects.filter(Invoice_Date__range=(start_date, end_date))
        all_part_nos.update(opening_qs.values_list('Part_No', flat=True))
        all_warehouses.update(opening_qs.values_list('Warehouse', flat=True))

        for part in all_parts_qs:
            part_no = part.Part_No.strip()
            if warehouses_filter:
                has_grn = Direct_GRN.objects.filter(Part_No=part_no, Warehouse__in=warehouses_filter).exists()
                invoice_nos = Invoice_Parent.objects.filter(Ware_House__in=warehouses_filter).values_list("Invoice_Number", flat=True)
                has_invoice = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=invoice_nos).exists()
                challan_nos = Delivery_Challan_Parent.objects.filter(Ware_House__in=warehouses_filter).values_list("Delivery_Challan_No", flat=True)
                has_challan = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=challan_nos).exists()
                creditnote_nos = Cr_Note_Parent.objects.filter(Ware_House__in=warehouses_filter).values_list("Cr_Note_No", flat=True)
                has_credit = Cr_Note_Parts.objects.filter(item=part_no, Cr_Note_No__in=creditnote_nos).exists()
                has_opening = Opening_Balance_Purcharse.objects.filter(Part_No=part_no, Warehouse__in=warehouses_filter).exists()
                if not (has_grn or has_invoice or has_challan or has_credit or has_opening):
                    continue

            part_desc = get_part_desc(part_no) or "Opening Stock"
            ware_set = set()

            grns = Direct_GRN.objects.filter(Part_No=part_no)
            openings = Opening_Balance_Purcharse.objects.filter(Part_No=part_no)
            if warehouses_filter:
                grns = grns.filter(Warehouse__in=warehouses_filter)
                openings = openings.filter(Warehouse__in=warehouses_filter)

            ware_set |= set(grns.values_list('Warehouse', flat=True))
            ware_set |= set(openings.values_list('Warehouse', flat=True))

            invoices = Invoice_Parts.objects.filter(item=part_no)
            challans = Delivery_Challan_Parts.objects.filter(item=part_no)
            credits = Cr_Note_Parts.objects.filter(item=part_no)

            if warehouses_filter:
                inv_parents = Invoice_Parent.objects.filter(Ware_House__in=warehouses_filter)
                chal_parents = Delivery_Challan_Parent.objects.filter(Ware_House__in=warehouses_filter)
                cred_parents = Cr_Note_Parent.objects.filter(Ware_House__in=warehouses_filter)
            else:
                inv_parents = Invoice_Parent.objects.filter(Invoice_Number__in=invoices.values_list("Invoice_Number", flat=True))
                chal_parents = Delivery_Challan_Parent.objects.filter(Delivery_Challan_No__in=challans.values_list("Delivery_Challan_No", flat=True))
                cred_parents = Cr_Note_Parent.objects.filter(Cr_Note_No__in=credits.values_list("Cr_Note_No", flat=True))

            ware_set |= set(inv_parents.values_list('Ware_House', flat=True))
            ware_set |= set(chal_parents.values_list('Ware_House', flat=True))
            ware_set |= set(cred_parents.values_list('Ware_House', flat=True))

            if warehouses_filter:
                ware_set &= set(warehouses_filter)

            for wh in ware_set:
                key = f"{part_no}::{wh}"
                part_data[key] = {"In": [], "Out": []}

                # PREVIOUS opening balancing logic remained exactly as-is...
                opening_grns = Direct_GRN.objects.filter(Part_No=part_no, Warehouse=wh, Invoice_Date__lt=start_date)
                for g in opening_grns:
                    opening_data[part_no][wh].append({"Quantity": float(g.Quantity), "Rate": float(g.Rate)})

                queue = opening_data[part_no][wh]

                inv_before = inv_parents.filter(Ware_House=wh, Invoice_Date__lt=start_date).values_list("Invoice_Number", flat=True)
                chal_before = chal_parents.filter(Ware_House=wh, Delivery_Challan_Date__lt=start_date).values_list("Delivery_Challan_No", flat=True)
                qty_out = sum(float(i.Quantity) for i in Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=inv_before))
                qty_out2 = sum(float(c.Quantity) for c in Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=chal_before))
                if qty_out2 > qty_out:
                    qty_out += qty_out2 - qty_out
                # consume FIFO...
                while qty_out > 0 and queue:
                    b = queue[0]
                    if b["Quantity"] <= qty_out:
                        qty_out -= b["Quantity"]
                        queue.popleft()
                    else:
                        b["Quantity"] -= qty_out
                        qty_out = 0

                # Opening entry if none found on start_date
                in_on_date = Direct_GRN.objects.filter(Part_No=part_no, Warehouse=wh, Invoice_Date=start_date).exists() \
                    or Opening_Balance_Purcharse.objects.filter(Part_No=part_no, Warehouse=wh, Invoice_Date=start_date).exists()
                if not in_on_date:
                    effected = part.Purchase_With_Effect_From.strftime('%Y-%m-%d') if part.Purchase_With_Effect_From else None
                    if queue:
                        for b in queue:
                            part_data[key]["In"].append({
                                "Date": start_date.strftime('%Y-%m-%d'), "Part_No": part_no, "Part_Des": part_desc,
                                "Warehouse": wh, "Quantity": b["Quantity"], "Rate": b["Rate"],
                                "Taxable_Value": round(b["Quantity"] * b["Rate"], 2),
                                "Type": "Opening", "Part_Effected_Date": effected
                            })
                    else:
                        part_data[key]["In"].append({
                            "Date": start_date.strftime('%Y-%m-%d'), "Part_No": part_no, "Part_Des": part_desc,
                            "Warehouse": wh, "Quantity": 0, "Rate": 0, "Taxable_Value": 0,
                            "Type": "Opening", "Part_Effected_Date": effected
                        })

                # In transactions between start and end...
                for g in Direct_GRN.objects.filter(Part_No=part_no, Warehouse=wh, Invoice_Date__range=(start_date, end_date)):
                    part_data[key]["In"].append({
                        "Date": g.Invoice_Date.strftime('%Y-%m-%d'), "Warehouse": wh, "Part_No": part_no,
                        "Part_Des": part_desc, "Quantity": float(g.Quantity), "Rate": float(g.Rate),
                        "Taxable_Value": float(g.Taxable_Value), "Invoice_Number": g.Invoice_No,
                        "Source": "GRN", "Type": "In"
                    })
                for op in Opening_Balance_Purcharse.objects.filter(Part_No=part_no, Warehouse=wh, Invoice_Date__range=(start_date, end_date)):
                    part_data[key]["In"].append({
                        "Date": op.Invoice_Date.strftime('%Y-%m-%d'), "Warehouse": wh, "Part_No": part_no,
                        "Part_Des": part_desc, "Quantity": float(op.Qty or 0), "Rate": float(op.Rate or 0),
                        "Taxable_Value": float(op.Taxable_Value or 0), "Invoice_Number": op.Invoice_No,
                        "Source": "Opening Balance Purchase", "Type": "In"
                    })

                # credit notes in range
                cred_nos = cred_parents.filter(Ware_House=wh, Invoice_Date__range=(start_date, end_date)).values_list('Cr_Note_No', flat=True)
                cred_dates = dict(cred_parents.filter(Cr_Note_No__in=cred_nos).values_list("Cr_Note_No", "Cr_Note_Date"))
                for c in Cr_Note_Parts.objects.filter(item=part_no, Cr_Note_No__in=cred_nos):
                    dt = cred_dates.get(c.Cr_Note_No)
                    if dt:
                        part_data[key]["In"].append({
                            "Date": dt.strftime('%Y-%m-%d'), "Warehouse": wh, "Part_No": part_no,
                            "Part_Des": part_desc, "Invoice_Number": c.Invoice_Number,
                            "Quantity": float(c.Quantity), "Rate": float(c.Rate),
                            "Taxable_Value": round(float(c.Quantity) * float(c.Rate), 2),
                            "Source": "Credit Note", "Type": "In"
                        })

                # Out transactions (invoice & challan)
                inv_nos = inv_parents.filter(Ware_House=wh, Invoice_Date__range=(start_date, end_date)).values_list('Invoice_Number', flat=True)
                chal_nos = chal_parents.filter(Ware_House=wh, Delivery_Challan_Date__range=(start_date, end_date)).values_list('Delivery_Challan_No', flat=True)

                inv_q = Invoice_Parts.objects.filter(item=part_no, Invoice_Number__in=inv_nos)
                chal_q = Delivery_Challan_Parts.objects.filter(item=part_no, Delivery_Challan_No__in=chal_nos)

                canc_q = Delivery_Challan_Cancel.objects.filter(Delivery_Challan_No__in=chal_nos, item=part_no, Cancel_Date__range=(start_date, end_date))
                canc_map = defaultdict(float)
                canc_date_map = {}
                for cc in canc_q:
                    canc_map[cc.Delivery_Challan_No] += float(cc.Cancel_Quantity)
                    canc_date_map[cc.Delivery_Challan_No] = cc.Cancel_Date

                inv_cmap = defaultdict(float)
                for i in inv_q:
                    if hasattr(i, 'Delivery_Challan_No'):
                        inv_cmap[i.Delivery_Challan_No] += float(i.Quantity)

                chal_rate_map = { (ch.Delivery_Challan_No, ch.item): float(ch.Rate) for ch in chal_q }
                inv_dates_map = dict(inv_parents.values_list("Invoice_Number", "Invoice_Date"))
                for inv in inv_q:
                    dt = inv_dates_map.get(inv.Invoice_Number)
                    if dt:
                        part_data[key]["Out"].append({
                            "Date": dt.strftime('%Y-%m-%d'), "Part_No": part_no,
                            "Warehouse": wh, "Part_Des": part_desc, "Quantity": float(inv.Quantity),
                            "Rate": float(inv.Rate), "Taxable_Value": float(inv.Taxable_Value),
                            "Invoice_Number": inv.Invoice_Number, "Source": "Invoice", "Type": "Out"
                        })
                chal_dates_map = dict(chal_parents.values_list("Delivery_Challan_No", "Delivery_Challan_Date"))
                for ch in chal_q:
                    no = ch.Delivery_Challan_No
                    qty = float(ch.Quantity)
                    inv_qty = inv_cmap.get(no, 0)
                    cancel_qty = canc_map.get(no, 0)
                    remain = qty - inv_qty
                    dt = chal_dates_map.get(no)
                    if remain > 0 and dt:
                        part_data[key]["Out"].append({
                            "Date": dt.strftime('%Y-%m-%d'), "Part_No": part_no,
                            "Warehouse": wh, "Part_Des": part_desc, "Quantity": remain,
                            "Rate": float(ch.Rate), "Invoice_Number": no,
                            "Taxable_Value": round(remain * float(ch.Rate), 2),
                            "Source": "Challan", "Type": "Out"
                        })
                for cc in canc_q:
                    cancel_qty = float(cc.Cancel_Quantity)
                    cancel_dt = canc_date_map.get(cc.Delivery_Challan_No)
                    cancel_rate = chal_rate_map.get((cc.Delivery_Challan_No, part_no), 0)
                    part_data[key]["In"].append({
                        "Date": cancel_dt.strftime('%Y-%m-%d'), "Warehouse": wh, "Part_No": part_no,
                        "Part_Des": part_desc, "Quantity": cancel_qty, "Rate": cancel_rate,
                        "Invoice_Number": cc.Delivery_Challan_No,
                        "Taxable_Value": round(cancel_qty * cancel_rate, 2),
                        "Source": "Cancelled Challan", "Type": "In"
                    })

        # Consolidate and calculate balances
        global_tx = defaultdict(list)
        for k, data in part_data.items():
            p, w = k.split("::")
            for entr in data["In"] + data["Out"]:
                entr["Warehouse"] = w
                global_tx[k].append(entr)

        final_result = {}
        for key, tx_list in global_tx.items():
            tx_list.sort(key=lambda x: datetime.strptime(x["Date"], "%Y-%m-%d"))
            in_queue = deque()
            entries = []
            for e in tx_list:
                e2 = dict(e)
                qty = e["Quantity"]
                rate = e.get("Rate", 0)
                if e["Type"] in ["In", "Opening"]:
                    in_queue.append({"Quantity": qty, "Rate": rate})
                else:
                    out_qty = qty
                    while out_qty > 0 and in_queue:
                        b = in_queue[0]
                        if b["Quantity"] <= out_qty:
                            out_qty -= b["Quantity"]
                            in_queue.popleft()
                        else:
                            b["Quantity"] -= out_qty
                            out_qty = 0
                    if out_qty > 0:
                        in_queue.appendleft({"Quantity": -out_qty, "Rate": rate})

                consolidated = defaultdict(float)
                for b in in_queue:
                    consolidated[b["Rate"]] += b["Quantity"]

                balance = [
                    {"Quantity": round(q, 2), "Rate": r, "Amount": round(q * r, 2)}
                    for r, q in consolidated.items() if round(q, 2) != 0
                ]
                e2["Balance"] = balance
                e2["Balance_Quantity"] = sum(b["Quantity"] for b in balance)
                e2["Balance_Amount"] = round(sum(b["Amount"] for b in balance), 2)
                entries.append(e2)

            if not (all(x["Type"] == "Opening" for x in entries) and sum(x["Quantity"] for x in entries) == 0):
                final_result[key] = entries
        part_number_list = sorted([
            f"{get_part_desc(part_no) or 'N/A'}(part:{part_no})"
            for part_no in all_part_nos
        ])

        paginator = CustomPagination()
        page = paginator.paginate_queryset(list(final_result.items()), request)
        paginated_data = [
            {
                "part_warehouse_key": k,
                "transactions": v
            } for k, v in page
        ]
        available_warehouses = sorted({w for w in all_warehouses if w})

        return paginator.get_paginated_response({
            "ledger": paginated_data,
            "available_part_numbers": part_number_list ,
            "available_warehouses": available_warehouses
        })

    except Exception as e:
        return Response({"error": str(e)}, status=500)



from calendar import monthrange
def human_readable_date_diff(start_date, end_date):
    years = end_date.year - start_date.year
    months = end_date.month - start_date.month
    days = end_date.day - start_date.day

    if days < 0:
        months -= 1

        # Safely get days in previous month
        if end_date.month == 1:
            prev_month = 12
            prev_year = end_date.year - 1
        else:
            prev_month = end_date.month - 1
            prev_year = end_date.year

        days_in_prev_month = monthrange(prev_year, prev_month)[1]
        days += days_in_prev_month

    if months < 0:
        years -= 1
        months += 12

    parts = []
    if years > 0:
        parts.append(f"{years} year{'s' if years != 1 else ''}")
    if months > 0:
        parts.append(f"{months} month{'s' if months != 1 else ''}")
    if days > 0:
        parts.append(f"{days} day{'s' if days != 1 else ''}")

    return " ".join(parts) if parts else "0 days"



# @api_view(['GET'])
# def get_stock_aging(request):
#     try:
#         balance_date_str = request.GET.get('balance_date')
#         division = request.GET.get('division')

#         if not balance_date_str:
#             return Response({"error": "balance_date is required"}, status=400)

#         balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

#         # Get all GRNs up to the date, optionally by division
#         grns_qs = Direct_GRN.objects.filter(Date__lte=balance_date)
#         if division:
#             grns_qs = grns_qs.filter(Division__iexact=division)

#         if not grns_qs.exists():
#             return Response([])

#         part_nos = set(grns_qs.values_list('Part_No', flat=True))

#         # Group result by Part_No
#         grouped_result = defaultdict(lambda: {"Part_No": "", "Part_Desc": "", "Data": []})

#         for part_no in part_nos:
#             if not part_no:
#                 continue

#             part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Date")
#             part_desc = part_grns.first().Describtion or ""

#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__lte=balance_date
#             )
#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Document_Date__lte=balance_date
#             )

#             if division:
#                 invoice_qs = invoice_qs.filter(Division__iexact=division)
#                 challan_qs = challan_qs.filter(Division__iexact=division)

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             in_queue = deque()

#             for grn in part_grns:
#                 in_queue.append({
#                     "Date": grn.Date.strftime('%Y-%m-%d'),
#                     "Quantity": float(grn.Quantity),
#                     "Rate": float(grn.Rate)
#                 })

#             # Process invoice out
#             for inv in invoice_qs.order_by("Document_Date"):
#                 out_qty = float(inv.Quantity)
#                 while out_qty > 0 and in_queue:
#                     batch = in_queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         in_queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#             # Process extra challan out
#             if total_challan_qty > total_invoice_qty:
#                 remaining = total_challan_qty - total_invoice_qty
#                 for ch in challan_qs.order_by("Document_Date"):
#                     ch_qty = float(ch.Quantity)
#                     if remaining <= 0:
#                         break
#                     used_qty = min(remaining, ch_qty)
#                     out_qty = used_qty
#                     while out_qty > 0 and in_queue:
#                         batch = in_queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             in_queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     remaining -= used_qty

#             # Group batches by Rate and Date
#             grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0})
#             for batch in in_queue:
#                 key = (batch["Rate"], batch["Date"])  # Group by Rate AND Date separately
#                 grouped_batches[key]["Quantity"] += batch["Quantity"]
#                 grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]

#             # Add to grouped_result for this part_no
#             grouped_result[part_no]["Part_No"] = part_no
#             grouped_result[part_no]["Part_Desc"] = part_desc

#             for (rate, date_str), data in grouped_batches.items():
#                 batch_date = datetime.strptime(date_str, '%Y-%m-%d').date()
#                 age_str = human_readable_date_diff(batch_date, balance_date)
#                 grouped_result[part_no]["Data"].append({
#                     "Date": date_str,
#                     "Quantity": round(data["Quantity"], 2),
#                     "Rate": rate,
#                     "Amount": round(data["Amount"], 2),
#                     "Age": age_str
#                 })

#         # Convert grouped_result dict to list for the response
#         # final_result = list(grouped_result.values())
#         final_result = [item for item in grouped_result.values() if item["Data"]]

#         return Response(final_result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)


#without Filters
# @api_view(['GET'])
# def get_stock_aging(request):
#     try:
#         balance_date_str = request.GET.get('balance_date')
#         division = request.GET.get('division')
#         filter_warehouse = request.GET.get('warehouse')  # optional warehouse filter

#         if not balance_date_str:
#             return Response({"error": "balance_date is required"}, status=400)

#         balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

#         # Filter GRNs by date and division
#         grns_qs = Direct_GRN.objects.filter(Date__lte=balance_date)
#         if division:
#             grns_qs = grns_qs.filter(Division__iexact=division)

#         if not grns_qs.exists():
#             return Response([])

#         # Apply warehouse filter on GRNs if provided
#         if filter_warehouse:
#             grns_qs = grns_qs.filter(Warehouse__iexact=filter_warehouse)
#             if not grns_qs.exists():
#                 return Response([])

#         # Get unique warehouses from filtered GRNs for filtering invoice/challan parents
#         warehouses = grns_qs.values_list('Warehouse', flat=True).distinct()

#         # Get unique Part_Nos from filtered GRNs
#         part_nos = set(grns_qs.values_list('Part_No', flat=True))

#         # Filter Invoice_Parent and Delivery_Challan_Parent by warehouses
#         invoice_parents_qs = Invoice_Parent.objects.filter(Ware_House__in=warehouses)
#         challan_parents_qs = Delivery_Challan_Parent.objects.filter(Ware_House__in=warehouses)

#         if division:
#             invoice_parents_qs = invoice_parents_qs.filter(Division__iexact=division)
#             challan_parents_qs = challan_parents_qs.filter(Division__iexact=division)

#         invoice_nos = invoice_parents_qs.values_list('Invoice_Number', flat=True)
#         challan_nos = challan_parents_qs.values_list('Delivery_Challan_No', flat=True)

#         grouped_result = defaultdict(lambda: {"Part_No": "", "Part_Desc": "", "Data": []})

#         for part_no in part_nos:
#             if not part_no:
#                 continue

#             part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Date")
#             part_desc = part_grns.first().Describtion or ""

#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Invoice_Number__in=invoice_nos,
#                 Document_Date__lte=balance_date
#             )

#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Delivery_Challan_No__in=challan_nos,
#                 Document_Date__lte=balance_date
#             )

#             if division:
#                 invoice_qs = invoice_qs.filter(Division__iexact=division)
#                 challan_qs = challan_qs.filter(Division__iexact=division)

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             in_queue = deque()

#             for grn in part_grns:
#                 in_queue.append({
#                     "Date": grn.Date.strftime('%Y-%m-%d'),
#                     "Quantity": float(grn.Quantity),
#                     "Rate": float(grn.Rate),
#                     "Warehouse": grn.Warehouse or ""
#                 })

#             # Process invoice out
#             for inv in invoice_qs.order_by("Document_Date"):
#                 out_qty = float(inv.Quantity)
#                 while out_qty > 0 and in_queue:
#                     batch = in_queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         in_queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#             # Process extra challan out
#             if total_challan_qty > total_invoice_qty:
#                 remaining = total_challan_qty - total_invoice_qty
#                 for ch in challan_qs.order_by("Document_Date"):
#                     ch_qty = float(ch.Quantity)
#                     if remaining <= 0:
#                         break
#                     used_qty = min(remaining, ch_qty)
#                     out_qty = used_qty
#                     while out_qty > 0 and in_queue:
#                         batch = in_queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             in_queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     remaining -= used_qty

#             # Group batches by Rate and Date
#             grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0, "Warehouses": set()})
#             for batch in in_queue:
#                 key = (batch["Rate"], batch["Date"])
#                 grouped_batches[key]["Quantity"] += batch["Quantity"]
#                 grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]
#                 grouped_batches[key]["Warehouses"].add(batch["Warehouse"])

#             grouped_result[part_no]["Part_No"] = part_no
#             grouped_result[part_no]["Part_Desc"] = part_desc

#             for (rate, date_str), data in grouped_batches.items():
#                 batch_date = datetime.strptime(date_str, '%Y-%m-%d').date()
#                 age_str = human_readable_date_diff(batch_date, balance_date)
#                 grouped_result[part_no]["Data"].append({
#                     "Date": date_str,
#                     "Quantity": round(data["Quantity"], 2),
#                     "Rate": rate,
#                     "Warehouse": ", ".join(sorted(data["Warehouses"])) if data["Warehouses"] else "",
#                     "Amount": round(data["Amount"], 2),
#                     "Age": age_str
#                 })

#         final_result = [item for item in grouped_result.values() if item["Data"]]

#         return Response(final_result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)

# #With Filters
# @api_view(['GET'])
# def get_stock_aging(request):
#     try:
#         balance_date_str = request.GET.get('balance_date')
#         division = request.GET.get('division')
#         filter_warehouse = request.GET.get('warehouse')
#         filter_part_no = request.GET.get('part_no')

#         if not balance_date_str:
#             return Response({"error": "balance_date is required"}, status=400)

#         balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

#         master_parts_query = Master_Parts_Data.objects.all()
#         if filter_part_no:
#             master_parts_query = master_parts_query.filter(Part_No__iexact=filter_part_no)

#         valid_part_nos = list(master_parts_query.values_list('Part_No', flat=True))
#         if not valid_part_nos:
#             return Response({"error": "No parts found in Master_Parts_Data"}, status=404)

#         grns_qs = Direct_GRN.objects.filter(
#             Invoice_Date__lte=balance_date,
#             Part_No__in=valid_part_nos
#         )
#         if division:
#             grns_qs = grns_qs.filter(Division__iexact=division)

#         cr_note_parents_qs = Cr_Note_Parent.objects.filter(Invoice_Date__lte=balance_date)
#         if division:
#             cr_note_parents_qs = cr_note_parents_qs.filter(Division__iexact=division)
#         if filter_warehouse:
#             cr_note_parents_qs = cr_note_parents_qs.filter(Ware_House__iexact=filter_warehouse)

#         cr_note_nos = cr_note_parents_qs.values_list('Cr_Note_No', flat=True)
#         cr_note_warehouses = {p.Cr_Note_No: p.Ware_House for p in cr_note_parents_qs}
#         cr_note_dates = {p.Cr_Note_No: p.Invoice_Date for p in cr_note_parents_qs}

#         cr_parts_qs = Cr_Note_Parts.objects.filter(
#             Cr_Note_No__in=cr_note_nos,
#             item__in=valid_part_nos
#         )

#         grn_warehouses = set(grns_qs.values_list('Warehouse', flat=True).distinct()) if grns_qs.exists() else set()
#         cr_warehouses = set(cr_note_warehouses.values()) if cr_parts_qs.exists() else set()

#         all_warehouses = grn_warehouses.union(cr_warehouses)
#         if filter_warehouse:
#             all_warehouses = {wh for wh in all_warehouses if wh and wh.upper() == filter_warehouse.upper()}
#             grns_qs = grns_qs.filter(Warehouse__iexact=filter_warehouse)

#         if not all_warehouses and not grns_qs.exists() and not cr_parts_qs.exists():
#             return Response([])

#         grn_part_nos = set(grns_qs.values_list('Part_No', flat=True)) if grns_qs.exists() else set()
#         cr_part_nos = set(cr_parts_qs.values_list('item', flat=True)) if cr_parts_qs.exists() else set()
#         part_nos = grn_part_nos.union(cr_part_nos)

#         invoice_parents_qs = Invoice_Parent.objects.filter(
#             Ware_House__in=all_warehouses,
#             Invoice_Date__lte=balance_date
#         )
#         challan_parents_qs = Delivery_Challan_Parent.objects.filter(
#             Ware_House__in=all_warehouses,
#             Delivery_Challan_Date__lte=balance_date
#         )
#         if division:
#             invoice_parents_qs = invoice_parents_qs.filter(Division__iexact=division)
#             challan_parents_qs = challan_parents_qs.filter(Division__iexact=division)

#         invoice_nos = invoice_parents_qs.values_list('Invoice_Number', flat=True)
#         challan_nos = challan_parents_qs.values_list('Delivery_Challan_No', flat=True)

#         invoice_dates = {p.Invoice_Number: p.Invoice_Date for p in invoice_parents_qs}
#         challan_dates = {c.Delivery_Challan_No: c.Delivery_Challan_Date for c in challan_parents_qs}
#         challan_warehouses = {c.Delivery_Challan_No: c.Ware_House for c in challan_parents_qs}

#         # Prepare GRN map for rate lookup
#         grn_map = defaultdict(list)
#         for gr in grns_qs:
#             grn_map[(gr.Part_No, gr.Warehouse)].append(gr)

#         grouped_result = defaultdict(lambda: {"Part_No": "", "Part_Desc": "", "Data": []})

#         for part_no in part_nos:
#             if not part_no:
#                 continue

#             part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Invoice_Date")
#             part_desc = part_grns.first().Describtion if part_grns.exists() else ""

#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 item__in=valid_part_nos,
#                 Invoice_Number__in=invoice_nos
#             )
#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 item__in=valid_part_nos,
#                 Delivery_Challan_No__in=challan_nos
#             )
#             if division:
#                 invoice_qs = invoice_qs.filter(Division__iexact=division)
#                 challan_qs = challan_qs.filter(Division__iexact=division)

#             invoice_qs = sorted(invoice_qs, key=lambda i: invoice_dates.get(i.Invoice_Number) or balance_date)
#             challan_qs = sorted(challan_qs, key=lambda c: challan_dates.get(c.Delivery_Challan_No) or balance_date)

#             in_transactions = []

#             # GRNs
#             for grn in part_grns:
#                 in_transactions.append({
#                     "Date": grn.Invoice_Date,
#                     "Quantity": float(grn.Quantity),
#                     "Rate": float(grn.Rate),
#                     "Warehouse": grn.Warehouse or "",
#                     "Type": "GRN"
#                 })

#             # CR Notes
#             cr_parts_for_part = cr_parts_qs.filter(item__iexact=part_no)
#             for cr_part in cr_parts_for_part:
#                 cr_warehouse = cr_note_warehouses.get(cr_part.Cr_Note_No, "")
#                 if filter_warehouse and cr_warehouse.upper() != filter_warehouse.upper():
#                     continue
#                 in_transactions.append({
#                     "Date": cr_note_dates.get(cr_part.Cr_Note_No, balance_date),
#                     "Quantity": float(cr_part.Quantity),
#                     "Rate": float(cr_part.Rate),
#                     "Warehouse": cr_warehouse,
#                     "Type": "CR_NOTE"
#                 })

#             # Cancelled Challans as IN
#             cancels = Delivery_Challan_Cancel.objects.filter(
#                 item__iexact=part_no,
#                 Delivery_Challan_No__in=challan_nos,
#                 Cancel_Date__lte=balance_date
#             )
#             print(f"Cancelled entries for part {part_no}: {cancels.count()}")
#             for cancel in cancels:
#                 warehouse = challan_warehouses.get(cancel.Delivery_Challan_No, "")
#                 if filter_warehouse and warehouse.upper() != filter_warehouse.upper():
#                     continue
#                 key = (part_no, warehouse)
#                 rate = 0.0
#                 if grn_map.get(key):
#                     sorted_grns = sorted(grn_map[key], key=lambda g: g.Invoice_Date, reverse=True)
#                     rate = float(sorted_grns[0].Rate)
#                 print(f"Cancel IN for {part_no} - Qty: {cancel.Cancel_Quantity}, Rate: {rate}, WH: {warehouse}")
#                 in_transactions.append({
#                     "Date": cancel.Cancel_Date,
#                     "Quantity": float(cancel.Cancel_Quantity),
#                     "Rate": rate,
#                     "Warehouse": warehouse,
#                     "Type": "CHALLAN_CANCEL"
#                 })

#             # Sort IN transactions
#             in_transactions.sort(key=lambda x: x["Date"])
#             in_queue = deque()
#             for trans in in_transactions:
#                 in_queue.append({
#                     "Date": trans["Date"].strftime('%Y-%m-%d'),
#                     "Quantity": trans["Quantity"],
#                     "Rate": trans["Rate"],
#                     "Warehouse": trans["Warehouse"]
#                 })

#             # OUT: Invoice
#             for inv in invoice_qs:
#                 out_qty = float(inv.Quantity)
#                 while out_qty > 0 and in_queue:
#                     batch = in_queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         in_queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#             # OUT: Delivery Challans
#             for ch in challan_qs:
#                 challan_qty = float(ch.Quantity)

#                 # Find how much was invoiced from this challan
#                 invoiced_qty = Invoice_Parts.objects.filter(
#                     item=ch.item,
#                     Delivery_Challan_No=ch.Delivery_Challan_No
#                 ).aggregate(total=models.Sum('Quantity'))['total'] or 0

#                 net_qty = challan_qty - invoiced_qty 

#                 if net_qty <= 0:
#                     continue  # Nothing left to deduct

#                 out_qty = net_qty

#                 while out_qty > 0 and in_queue:
#                     batch = in_queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         in_queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#             # Group remaining stock
#             grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0, "Warehouses": set()})
#             for batch in in_queue:
#                 key = (batch["Rate"], batch["Date"])
#                 grouped_batches[key]["Quantity"] += batch["Quantity"]
#                 grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]
#                 grouped_batches[key]["Warehouses"].add(batch["Warehouse"])

#             if grouped_batches:
#                 grouped_result[part_no]["Part_No"] = part_no
#                 grouped_result[part_no]["Part_Desc"] = part_desc

#                 for (rate, date_str), data in grouped_batches.items():
#                     batch_date = datetime.strptime(date_str, '%Y-%m-%d').date()
#                     age_str = human_readable_date_diff(batch_date, balance_date)
#                     grouped_result[part_no]["Data"].append({
#                         "Date": date_str,
#                         "Quantity": round(data["Quantity"], 2),
#                         "Rate": rate,
#                         "Warehouse": ", ".join(sorted(data["Warehouses"])) if data["Warehouses"] else "",
#                         "Amount": round(data["Amount"], 2),
#                         "Age": age_str
#                     })

#         final_result = [item for item in grouped_result.values() if item["Data"]]
#         # print("Final Result Count:", len(final_result))
#         return Response(final_result)

#     except Exception as e:
#         # print("Error in get_stock_aging:", str(e))
#         return Response({"error": str(e)}, status=500)



# # @api_view(['GET'])
# # def get_stock_balance_as_of_date(request):
# #     try:
# #         balance_date_str = request.GET.get('balance_date')
# #         division = request.GET.get('division')

# #         if not balance_date_str:
# #             return Response({"error": "balance_date is required"}, status=400)

# #         balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

# #         grns_qs = Direct_GRN.objects.filter(Date__lte=balance_date)
# #         if division:
# #             grns_qs = grns_qs.filter(Division__iexact=division)

# #         if not grns_qs.exists():
# #             return Response([])

# #         part_nos = set(grns_qs.values_list('Part_No', flat=True))

# #         part_bucket_result = {}

# #         for part_no in part_nos:
# #             if not part_no:
# #                 continue

# #             part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Date")
# #             part_desc = part_grns.first().Describtion or ""

# #             invoice_qs = Invoice_Parts.objects.filter(
# #                 item__iexact=part_no,
# #                 Document_Date__lte=balance_date
# #             )
# #             challan_qs = Delivery_Challan_Parts.objects.filter(
# #                 item__iexact=part_no,
# #                 Document_Date__lte=balance_date
# #             )

# #             if division:
# #                 invoice_qs = invoice_qs.filter(Division__iexact=division)
# #                 challan_qs = challan_qs.filter(Division__iexact=division)

# #             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
# #             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

# #             in_queue = deque()

# #             for grn in part_grns:
# #                 in_queue.append({
# #                     "Date": grn.Date.strftime('%Y-%m-%d'),
# #                     "Quantity": float(grn.Quantity),
# #                     "Rate": float(grn.Rate)
# #                 })

# #             for inv in invoice_qs.order_by("Document_Date"):
# #                 out_qty = float(inv.Quantity)
# #                 while out_qty > 0 and in_queue:
# #                     batch = in_queue[0]
# #                     if batch["Quantity"] <= out_qty:
# #                         out_qty -= batch["Quantity"]
# #                         in_queue.popleft()
# #                     else:
# #                         batch["Quantity"] -= out_qty
# #                         out_qty = 0

# #             if total_challan_qty > total_invoice_qty:
# #                 remaining = total_challan_qty - total_invoice_qty
# #                 for ch in challan_qs.order_by("Document_Date"):
# #                     ch_qty = float(ch.Quantity)
# #                     if remaining <= 0:
# #                         break
# #                     used_qty = min(remaining, ch_qty)
# #                     out_qty = used_qty
# #                     while out_qty > 0 and in_queue:
# #                         batch = in_queue[0]
# #                         if batch["Quantity"] <= out_qty:
# #                             out_qty -= batch["Quantity"]
# #                             in_queue.popleft()
# #                         else:
# #                             batch["Quantity"] -= out_qty
# #                             out_qty = 0
# #                     remaining -= used_qty

# #             grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0})
# #             for batch in in_queue:
# #                 key = (batch["Rate"], batch["Date"])
# #                 grouped_batches[key]["Quantity"] += batch["Quantity"]
# #                 grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]

# #             # Aging buckets: group by Rate and Age
# #             aging_buckets = defaultdict(lambda: defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0}))
# #             for (rate, date_str), data in grouped_batches.items():
# #                 entry_date = datetime.strptime(date_str, "%Y-%m-%d").date()
# #                 age_days = (balance_date - entry_date).days

# #                 if age_days < 30:
# #                     bucket = "<30"
# #                 elif age_days < 60:
# #                     bucket = "<60"
# #                 elif age_days < 90:
# #                     bucket = "<90"
# #                 elif age_days < 180:
# #                     bucket = "<180"
# #                 elif age_days < 365:
# #                     bucket = "<365"
# #                 else:
# #                     bucket = ">365"

# #                 aging_buckets[bucket][rate]["Quantity"] += round(data["Quantity"], 2)
# #                 aging_buckets[bucket][rate]["Amount"] += round(data["Amount"], 2)

# #             # Format and remove empty buckets
# #             filtered_buckets = {}
# #             for bucket, rates_data in aging_buckets.items():
# #                 bucket_entries = []
# #                 for rate, values in rates_data.items():
# #                     bucket_entries.append({
# #                         "Rate": rate,
# #                         "Quantity": round(values["Quantity"], 2),
# #                         "Amount": round(values["Amount"], 2)
# #                     })
# #                 if bucket_entries:
# #                     filtered_buckets[bucket] = bucket_entries

# #             if filtered_buckets:
# #                 part_bucket_result[part_no] = filtered_buckets

# #         # return Response(part_bucket_result)
# #         filtered_part_bucket_result = {}

# #         for part_no, buckets in part_bucket_result.items():
# #             # Check if any bucket has any quantity > 0
# #             keep = False
# #             for bucket_entries in buckets.values():
# #                 if any(entry["Quantity"] > 0 for entry in bucket_entries):
# #                     keep = True
# #                     break
# #             if keep:
# #                 filtered_part_bucket_result[part_no] = buckets

# #         return Response(filtered_part_bucket_result)

# #     except Exception as e:
# #         return Response({"error": str(e)}, status=500)

# #without filter
# # @api_view(['GET'])
# # def get_stock_balance_as_of_date(request):
#     # try:
#     #     balance_date_str = request.GET.get('balance_date')
#     #     division = request.GET.get('division')
#     #     warehouse = request.GET.get('warehouse')

#     #     if not balance_date_str:
#     #         return Response({"error": "balance_date is required"}, status=400)

#     #     balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

#     #     grns_qs = Direct_GRN.objects.filter(Date__lte=balance_date)
#     #     if division:
#     #         grns_qs = grns_qs.filter(Division__iexact=division)
#     #     if warehouse:
#     #         grns_qs = grns_qs.filter(Warehouse__iexact=warehouse)

#     #     if not grns_qs.exists():
#     #         return Response([])

#     #     part_nos = set(grns_qs.values_list('Part_No', flat=True))
#     #     part_bucket_result = {}

#     #     for part_no in part_nos:
#     #         if not part_no:
#     #             continue

#     #         part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Date")
#     #         part_desc = part_grns.first().Describtion or ""
#     #         part_warehouses = part_grns.values_list('Warehouse', flat=True).distinct()

#     #         invoice_nos = Invoice_Parent.objects.filter(Ware_House__in=part_warehouses).values_list('Invoice_Number', flat=True)
#     #         challan_nos = Delivery_Challan_Parent.objects.filter(Ware_House__in=part_warehouses).values_list('Delivery_Challan_No', flat=True)

#     #         invoice_qs = Invoice_Parts.objects.filter(
#     #             item__iexact=part_no,
#     #             Invoice_Number__in=invoice_nos,
#     #             Document_Date__lte=balance_date
#     #         )
#     #         challan_qs = Delivery_Challan_Parts.objects.filter(
#     #             item__iexact=part_no,
#     #             Delivery_Challan_No__in=challan_nos,
#     #             Document_Date__lte=balance_date
#     #         )

#     #         if division:
#     #             invoice_qs = invoice_qs.filter(Division__iexact=division)
#     #             challan_qs = challan_qs.filter(Division__iexact=division)

#     #         total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#     #         total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#     #         in_queue = deque()
#     #         for grn in part_grns:
#     #             in_queue.append({
#     #                 "Date": grn.Date.strftime('%Y-%m-%d'),
#     #                 "Quantity": float(grn.Quantity),
#     #                 "Rate": float(grn.Rate),
#     #                 "Warehouse": grn.Warehouse
#     #             })

#     #         for inv in invoice_qs.order_by("Document_Date"):
#     #             out_qty = float(inv.Quantity)
#     #             while out_qty > 0 and in_queue:
#     #                 batch = in_queue[0]
#     #                 if batch["Quantity"] <= out_qty:
#     #                     out_qty -= batch["Quantity"]
#     #                     in_queue.popleft()
#     #                 else:
#     #                     batch["Quantity"] -= out_qty
#     #                     out_qty = 0

#     #         if total_challan_qty > total_invoice_qty:
#     #             remaining = total_challan_qty - total_invoice_qty
#     #             for ch in challan_qs.order_by("Document_Date"):
#     #                 ch_qty = float(ch.Quantity)
#     #                 if remaining <= 0:
#     #                     break
#     #                 used_qty = min(remaining, ch_qty)
#     #                 out_qty = used_qty
#     #                 while out_qty > 0 and in_queue:
#     #                     batch = in_queue[0]
#     #                     if batch["Quantity"] <= out_qty:
#     #                         out_qty -= batch["Quantity"]
#     #                         in_queue.popleft()
#     #                     else:
#     #                         batch["Quantity"] -= out_qty
#     #                         out_qty = 0
#     #                 remaining -= used_qty

#     #         # Group by Rate & Date & Track Warehouses
#     #         grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0, "Warehouse": set()})
#     #         for batch in in_queue:
#     #             key = (batch["Rate"], batch["Date"])
#     #             grouped_batches[key]["Quantity"] += batch["Quantity"]
#     #             grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]
#     #             grouped_batches[key]["Warehouse"].add(batch["Warehouse"])

#     #         # Group by warehouse and bucket
#     #         warehouse_aging_buckets = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))

#     #         for (rate, date_str), data in grouped_batches.items():
#     #             entry_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#     #             age_days = (balance_date - entry_date).days

#     #             if age_days < 30:
#     #                 bucket = "<30"
#     #             elif age_days < 60:
#     #                 bucket = "<60"
#     #             elif age_days < 90:
#     #                 bucket = "<90"
#     #             elif age_days < 180:
#     #                 bucket = "<180"
#     #             elif age_days < 365:
#     #                 bucket = "<365"
#     #             else:
#     #                 bucket = ">365"

#     #             for wh in data["Warehouse"]:
#     #                 warehouse_aging_buckets[wh][bucket][rate] += data["Quantity"]

#     #         if warehouse_aging_buckets:
#     #             part_bucket_result[part_no] = {
#     #                 "Part_Dec": part_desc,
#     #                 "Warehouses": {}
#     #             }
#     #             for wh, bucket_dict in warehouse_aging_buckets.items():
#     #                 part_bucket_result[part_no]["Warehouses"][wh] = {}
#     #                 for bucket, rate_dict in bucket_dict.items():
#     #                     bucket_entries = []
#     #                     for rate, qty in rate_dict.items():
#     #                         amount = round(qty * rate, 2)
#     #                         bucket_entries.append({
#     #                             "Rate": rate,
#     #                             "Quantity": round(qty, 2),
#     #                             "Amount": amount
#     #                         })
#     #                     if bucket_entries:
#     #                         part_bucket_result[part_no]["Warehouses"][wh][bucket] = bucket_entries

#     #     return Response(part_bucket_result)

#     # except Exception as e:
#     #     return Response({"error": str(e)}, status=500)

# @api_view(['GET'])
# def get_stock_balance_as_of_date(request):
#     try:
#         balance_date_str = request.GET.get('balance_date')
#         division = request.GET.get('division')
#         filter_warehouse = request.GET.get('warehouse')
#         filter_part_no = request.GET.get('part_no')

#         if not balance_date_str:
#             return Response({"error": "balance_date is required"}, status=400)

#         balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

#         master_parts_query = Master_Parts_Data.objects.all()
#         if filter_part_no:
#             master_parts_query = master_parts_query.filter(Part_No__iexact=filter_part_no)

#         valid_part_nos = list(master_parts_query.values_list('Part_No', flat=True))

#         if not valid_part_nos:
#             return Response({"error": "No parts found in Master_Parts_Data"}, status=404)

#         grns_qs = Direct_GRN.objects.filter(
#             Invoice_Date__lte=balance_date,
#             Part_No__in=valid_part_nos
#         )
#         if division:
#             grns_qs = grns_qs.filter(Division__iexact=division)

#         cr_note_parents_qs = Cr_Note_Parent.objects.filter(Invoice_Date__lte=balance_date)
#         if division:
#             cr_note_parents_qs = cr_note_parents_qs.filter(Division__iexact=division)
#         if filter_warehouse:
#             cr_note_parents_qs = cr_note_parents_qs.filter(Ware_House__iexact=filter_warehouse)

#         cr_note_nos = cr_note_parents_qs.values_list('Cr_Note_No', flat=True)
#         cr_note_warehouses = {p.Cr_Note_No: p.Ware_House for p in cr_note_parents_qs}
#         cr_note_dates = {p.Cr_Note_No: p.Invoice_Date for p in cr_note_parents_qs}

#         cr_parts_qs = Cr_Note_Parts.objects.filter(
#             Cr_Note_No__in=cr_note_nos,
#             item__in=valid_part_nos
#         )

#         grn_warehouses = set(grns_qs.values_list('Warehouse', flat=True)) if grns_qs.exists() else set()
#         cr_warehouses = set(cr_note_warehouses.values()) if cr_parts_qs.exists() else set()

#         all_warehouses = grn_warehouses.union(cr_warehouses)

#         if filter_warehouse:
#             all_warehouses = {wh for wh in all_warehouses if wh and wh.upper() == filter_warehouse.upper()}
#             grns_qs = grns_qs.filter(Warehouse__iexact=filter_warehouse)

#         if not all_warehouses and not grns_qs.exists() and not cr_parts_qs.exists():
#             return Response([])

#         grn_part_nos = set(grns_qs.values_list('Part_No', flat=True)) if grns_qs.exists() else set()
#         cr_part_nos = set(cr_parts_qs.values_list('item', flat=True)) if cr_parts_qs.exists() else set()
#         part_nos = grn_part_nos.union(cr_part_nos)

#         invoice_parents_qs = Invoice_Parent.objects.filter(
#             Ware_House__in=all_warehouses,
#             Invoice_Date__lte=balance_date
#         )
#         challan_parents_qs = Delivery_Challan_Parent.objects.filter(
#             Ware_House__in=all_warehouses,
#             Delivery_Challan_Date__lte=balance_date
#         )
#         if division:
#             invoice_parents_qs = invoice_parents_qs.filter(Division__iexact=division)
#             challan_parents_qs = challan_parents_qs.filter(Division__iexact=division)

#         invoice_nos = invoice_parents_qs.values_list('Invoice_Number', flat=True)
#         challan_nos = challan_parents_qs.values_list('Delivery_Challan_No', flat=True)

#         invoice_dates = {p.Invoice_Number: p.Invoice_Date for p in invoice_parents_qs}
#         challan_dates = {c.Delivery_Challan_No: c.Delivery_Challan_Date for c in challan_parents_qs}
#         challan_warehouses = {c.Delivery_Challan_No: c.Ware_House for c in challan_parents_qs}

#         grn_map = defaultdict(list)
#         for gr in grns_qs:
#             grn_map[(gr.Part_No, gr.Warehouse)].append(gr)

#         grouped_result = defaultdict(lambda: {"Part_No": "", "Part_Desc": "", "Data": []})
#         part_bucket_result = {}

#         for part_no in part_nos:
#             if not part_no:
#                 continue

#             part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Invoice_Date")
#             part_desc = part_grns.first().Describtion if part_grns.exists() else ""

#             invoice_qs = Invoice_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Invoice_Number__in=invoice_nos
#             )
#             challan_qs = Delivery_Challan_Parts.objects.filter(
#                 item__iexact=part_no,
#                 Delivery_Challan_No__in=challan_nos
#             )
#             if division:
#                 invoice_qs = invoice_qs.filter(Division__iexact=division)
#                 challan_qs = challan_qs.filter(Division__iexact=division)

#             invoice_qs = sorted(invoice_qs, key=lambda i: invoice_dates.get(i.Invoice_Number) or balance_date)
#             challan_qs = sorted(challan_qs, key=lambda c: challan_dates.get(c.Delivery_Challan_No) or balance_date)

#             in_transactions = []

#             for grn in part_grns:
#                 in_transactions.append({
#                     "Date": grn.Invoice_Date,
#                     "Quantity": float(grn.Quantity),
#                     "Rate": float(grn.Rate),
#                     "Warehouse": grn.Warehouse or "",
#                     "Type": "GRN"
#                 })

#             cr_parts_for_part = cr_parts_qs.filter(item__iexact=part_no)
#             for cr_part in cr_parts_for_part:
#                 cr_warehouse = cr_note_warehouses.get(cr_part.Cr_Note_No, "")
#                 if filter_warehouse and cr_warehouse.upper() != filter_warehouse.upper():
#                     continue
#                 in_transactions.append({
#                     "Date": cr_note_dates.get(cr_part.Cr_Note_No, balance_date),
#                     "Quantity": float(cr_part.Quantity),
#                     "Rate": float(cr_part.Rate),
#                     "Warehouse": cr_warehouse,
#                     "Type": "CR_NOTE"
#                 })

#             cancels = Delivery_Challan_Cancel.objects.filter(
#                 item__iexact=part_no,
#                 Delivery_Challan_No__in=challan_nos,
#                 Cancel_Date__lte=balance_date
#             )
#             for cancel in cancels:
#                 warehouse = challan_warehouses.get(cancel.Delivery_Challan_No, "")
#                 if filter_warehouse and warehouse.upper() != filter_warehouse.upper():
#                     continue
#                 key = (part_no, warehouse)
#                 rate = 0.0
#                 if grn_map.get(key):
#                     sorted_grns = sorted(grn_map[key], key=lambda g: g.Invoice_Date, reverse=True)
#                     rate = float(sorted_grns[0].Rate)
#                 in_transactions.append({
#                     "Date": cancel.Cancel_Date,
#                     "Quantity": float(cancel.Cancel_Quantity),
#                     "Rate": rate,
#                     "Warehouse": warehouse,
#                     "Type": "CHALLAN_CANCEL"
#                 })

#             in_transactions.sort(key=lambda x: x["Date"])
#             in_queue = deque()
#             for trans in in_transactions:
#                 in_queue.append({
#                     "Date": trans["Date"].strftime('%Y-%m-%d'),
#                     "Quantity": trans["Quantity"],
#                     "Rate": trans["Rate"],
#                     "Warehouse": trans["Warehouse"]
#                 })

#             for inv in invoice_qs:
#                 out_qty = float(inv.Quantity)
#                 while out_qty > 0 and in_queue:
#                     batch = in_queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         in_queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#             for ch in challan_qs:
#                 challan_qty = float(ch.Quantity)
#                 invoiced_qty = Invoice_Parts.objects.filter(
#                     item=ch.item,
#                     Delivery_Challan_No=ch.Delivery_Challan_No
#                 ).aggregate(total=models.Sum('Quantity'))['total'] or 0
#                 net_qty = challan_qty - invoiced_qty
#                 if net_qty <= 0:
#                     continue
#                 out_qty = net_qty
#                 while out_qty > 0 and in_queue:
#                     batch = in_queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         in_queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0

#             grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0, "Warehouse": set()})
#             for batch in in_queue:
#                 key = (batch["Rate"], batch["Date"])
#                 grouped_batches[key]["Quantity"] += batch["Quantity"]
#                 grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]
#                 grouped_batches[key]["Warehouse"].add(batch["Warehouse"])

#             warehouse_aging_buckets = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
#             for (rate, date_str), data in grouped_batches.items():
#                 entry_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#                 age_days = (balance_date - entry_date).days

#                 if age_days < 30:
#                     bucket = "<30"
#                 elif age_days < 60:
#                     bucket = "<60"
#                 elif age_days < 90:
#                     bucket = "<90"
#                 elif age_days < 180:
#                     bucket = "<180"
#                 elif age_days < 365:
#                     bucket = "<365"
#                 else:
#                     bucket = ">365"

#                 for wh in data["Warehouse"]:
#                     warehouse_aging_buckets[wh][bucket][rate] += data["Quantity"]

#             if warehouse_aging_buckets:
#                 part_bucket_result[part_no] = {
#                     "Part_Dec": part_desc,
#                     "Warehouses": {}
#                 }
#                 for wh, bucket_dict in warehouse_aging_buckets.items():
#                     part_bucket_result[part_no]["Warehouses"][wh] = {}
#                     for bucket, rate_dict in bucket_dict.items():
#                         entries = []
#                         for rate, qty in rate_dict.items():
#                             entries.append({
#                                 "Rate": rate,
#                                 "Quantity": round(qty, 2),
#                                 "Amount": round(qty * rate, 2)
#                             })
#                         part_bucket_result[part_no]["Warehouses"][wh][bucket] = entries

#         if not part_bucket_result:
#             return Response({"message": "No stock found for selected filters and date."})

#         return Response(part_bucket_result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)



@api_view(['GET'])
def get_stock_aging(request):
    try:
        balance_date_str = request.GET.get('balance_date')
        division = request.GET.get('division')
        filter_warehouse = request.GET.get('warehouse')
        filter_part_no = request.GET.get('part_no')

        if not balance_date_str:
            return Response({"error": "balance_date is required"}, status=400)

        balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

        master_parts_query = Master_Parts_Data.objects.all()
        if filter_part_no:
            master_parts_query = master_parts_query.filter(Part_No__iexact=filter_part_no)

        valid_part_nos = list(master_parts_query.values_list('Part_No', flat=True))
        if not valid_part_nos:
            return Response({"error": "No parts found in Master_Parts_Data"}, status=404)

        grns_qs = Direct_GRN.objects.filter(
            Invoice_Date__lte=balance_date,
            Part_No__in=valid_part_nos
        )
        if division:
            grns_qs = grns_qs.filter(Division__iexact=division)

        # Opening Balance Purchases
        obp_qs = Opening_Balance_Purcharse.objects.filter(
            Invoice_Date__lte=balance_date,
            Part_No__in=valid_part_nos
        )
        if division:
            obp_qs = obp_qs.filter(Division__iexact=division)
        if filter_warehouse:
            obp_qs = obp_qs.filter(Warehouse__iexact=filter_warehouse)

        cr_note_parents_qs = Cr_Note_Parent.objects.filter(Invoice_Date__lte=balance_date)
        if division:
            cr_note_parents_qs = cr_note_parents_qs.filter(Division__iexact=division)
        if filter_warehouse:
            cr_note_parents_qs = cr_note_parents_qs.filter(Ware_House__iexact=filter_warehouse)

        cr_note_nos = cr_note_parents_qs.values_list('Cr_Note_No', flat=True)
        cr_note_warehouses = {p.Cr_Note_No: p.Ware_House for p in cr_note_parents_qs}
        cr_note_dates = {p.Cr_Note_No: p.Invoice_Date for p in cr_note_parents_qs}

        cr_parts_qs = Cr_Note_Parts.objects.filter(
            Cr_Note_No__in=cr_note_nos,
            item__in=valid_part_nos
        )

        grn_warehouses = set(grns_qs.values_list('Warehouse', flat=True).distinct()) if grns_qs.exists() else set()
        obp_warehouses = set(obp_qs.values_list('Warehouse', flat=True).distinct()) if obp_qs.exists() else set()
        cr_warehouses = set(cr_note_warehouses.values()) if cr_parts_qs.exists() else set()

        all_warehouses = grn_warehouses.union(obp_warehouses).union(cr_warehouses)
        if filter_warehouse:
            all_warehouses = {wh for wh in all_warehouses if wh and wh.upper() == filter_warehouse.upper()}
            grns_qs = grns_qs.filter(Warehouse__iexact=filter_warehouse)

        if not all_warehouses and not grns_qs.exists() and not cr_parts_qs.exists() and not obp_qs.exists():
            return Response([])

        grn_part_nos = set(grns_qs.values_list('Part_No', flat=True)) if grns_qs.exists() else set()
        obp_part_nos = set(obp_qs.values_list('Part_No', flat=True)) if obp_qs.exists() else set()
        cr_part_nos = set(cr_parts_qs.values_list('item', flat=True)) if cr_parts_qs.exists() else set()
        part_nos = grn_part_nos.union(cr_part_nos).union(obp_part_nos)

        invoice_parents_qs = Invoice_Parent.objects.filter(
            Ware_House__in=all_warehouses,
            Invoice_Date__lte=balance_date
        )
        challan_parents_qs = Delivery_Challan_Parent.objects.filter(
            Ware_House__in=all_warehouses,
            Delivery_Challan_Date__lte=balance_date
        )
        if division:
            invoice_parents_qs = invoice_parents_qs.filter(Division__iexact=division)
            challan_parents_qs = challan_parents_qs.filter(Division__iexact=division)

        invoice_nos = invoice_parents_qs.values_list('Invoice_Number', flat=True)
        challan_nos = challan_parents_qs.values_list('Delivery_Challan_No', flat=True)

        invoice_dates = {p.Invoice_Number: p.Invoice_Date for p in invoice_parents_qs}
        challan_dates = {c.Delivery_Challan_No: c.Delivery_Challan_Date for c in challan_parents_qs}
        challan_warehouses = {c.Delivery_Challan_No: c.Ware_House for c in challan_parents_qs}

        grn_map = defaultdict(list)
        for gr in grns_qs:
            grn_map[(gr.Part_No, gr.Warehouse)].append(gr)
        for obp in obp_qs:
            grn_map[(obp.Part_No, obp.Warehouse)].append(obp)

        grouped_result = defaultdict(lambda: {"Part_No": "", "Part_Desc": "", "Data": []})

        for part_no in part_nos:
            if not part_no:
                continue

            part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Invoice_Date")
            part_desc = get_part_desc(part_no)

            invoice_qs = Invoice_Parts.objects.filter(
                item__iexact=part_no,
                item__in=valid_part_nos,
                Invoice_Number__in=invoice_nos
            )
            challan_qs = Delivery_Challan_Parts.objects.filter(
                item__iexact=part_no,
                item__in=valid_part_nos,
                Delivery_Challan_No__in=challan_nos
            )
            if division:
                invoice_qs = invoice_qs.filter(Division__iexact=division)
                challan_qs = challan_qs.filter(Division__iexact=division)

            invoice_qs = sorted(invoice_qs, key=lambda i: invoice_dates.get(i.Invoice_Number) or balance_date)
            challan_qs = sorted(challan_qs, key=lambda c: challan_dates.get(c.Delivery_Challan_No) or balance_date)

            in_transactions = []

            # GRNs
            for grn in part_grns:
                in_transactions.append({
                    "Date": grn.Invoice_Date,
                    "Quantity": float(grn.Quantity),
                    "Rate": float(grn.Rate),
                    "Warehouse": grn.Warehouse or "",
                    "Type": "GRN"
                })

            # OBP
            part_obps = obp_qs.filter(Part_No__iexact=part_no)
            for obp in part_obps:
                in_transactions.append({
                    "Date": obp.Invoice_Date,
                    "Quantity": float(obp.Qty),
                    "Rate": float(obp.Rate),
                    "Warehouse": obp.Warehouse or "",
                    "Type": "OBP"
                })

            # CR Notes
            cr_parts_for_part = cr_parts_qs.filter(item__iexact=part_no)
            for cr_part in cr_parts_for_part:
                cr_warehouse = cr_note_warehouses.get(cr_part.Cr_Note_No, "")
                if filter_warehouse and cr_warehouse.upper() != filter_warehouse.upper():
                    continue
                in_transactions.append({
                    "Date": cr_note_dates.get(cr_part.Cr_Note_No, balance_date),
                    "Quantity": float(cr_part.Quantity),
                    "Rate": float(cr_part.Rate),
                    "Warehouse": cr_warehouse,
                    "Type": "CR_NOTE"
                })

            # Cancelled Challans as IN
            cancels = Delivery_Challan_Cancel.objects.filter(
                item__iexact=part_no,
                Delivery_Challan_No__in=challan_nos,
                Cancel_Date__lte=balance_date
            )
            for cancel in cancels:
                warehouse = challan_warehouses.get(cancel.Delivery_Challan_No, "")
                if filter_warehouse and warehouse.upper() != filter_warehouse.upper():
                    continue
                key = (part_no, warehouse)
                rate = 0.0
                if grn_map.get(key):
                    sorted_grns = sorted(grn_map[key], key=lambda g: g.Invoice_Date if hasattr(g, 'Invoice_Date') else g.Invoice_Date, reverse=True)
                    rate = float(sorted_grns[0].Rate)
                in_transactions.append({
                    "Date": cancel.Cancel_Date,
                    "Quantity": float(cancel.Cancel_Quantity),
                    "Rate": rate,
                    "Warehouse": warehouse,
                    "Type": "CHALLAN_CANCEL"
                })

            # Sort IN transactions
            in_transactions.sort(key=lambda x: x["Date"])
            in_queue = deque()
            for trans in in_transactions:
                in_queue.append({
                    "Date": trans["Date"].strftime('%Y-%m-%d'),
                    "Quantity": trans["Quantity"],
                    "Rate": trans["Rate"],
                    "Warehouse": trans["Warehouse"]
                })

            # OUT: Invoice
            for inv in invoice_qs:
                out_qty = float(inv.Quantity)
                while out_qty > 0 and in_queue:
                    batch = in_queue[0]
                    if batch["Quantity"] <= out_qty:
                        out_qty -= batch["Quantity"]
                        in_queue.popleft()
                    else:
                        batch["Quantity"] -= out_qty
                        out_qty = 0

            # OUT: Delivery Challans
            for ch in challan_qs:
                challan_qty = float(ch.Quantity)
                invoiced_qty = Invoice_Parts.objects.filter(
                    item=ch.item,
                    Delivery_Challan_No=ch.Delivery_Challan_No
                ).aggregate(total=models.Sum('Quantity'))['total'] or 0
                net_qty = challan_qty - invoiced_qty
                if net_qty <= 0:
                    continue
                out_qty = net_qty
                while out_qty > 0 and in_queue:
                    batch = in_queue[0]
                    if batch["Quantity"] <= out_qty:
                        out_qty -= batch["Quantity"]
                        in_queue.popleft()
                    else:
                        batch["Quantity"] -= out_qty
                        out_qty = 0

            # Group remaining stock
            grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0, "Warehouses": set()})
            for batch in in_queue:
                key = (batch["Rate"], batch["Date"])
                grouped_batches[key]["Quantity"] += batch["Quantity"]
                grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]
                grouped_batches[key]["Warehouses"].add(batch["Warehouse"])

            if grouped_batches:
                grouped_result[part_no]["Part_No"] = part_no
                grouped_result[part_no]["Part_Desc"] = part_desc
                for (rate, date_str), data in grouped_batches.items():
                    batch_date = datetime.strptime(date_str, '%Y-%m-%d').date()
                    age_str = human_readable_date_diff(batch_date, balance_date)
                    grouped_result[part_no]["Data"].append({
                        "Date": date_str,
                        "Quantity": round(data["Quantity"], 2),
                        "Rate": rate,
                        "Warehouse": ", ".join(sorted(data["Warehouses"])) if data["Warehouses"] else "",
                        "Amount": round(data["Amount"], 2),
                        "Age": age_str
                    })

        final_result = [item for item in grouped_result.values() if item["Data"]]
        return Response(final_result)

    except Exception as e:
        return Response({"error": str(e)}, status=500)



@api_view(['GET'])
def get_stock_balance_as_of_date(request):
    try:
        balance_date_str = request.GET.get('balance_date')
        division = request.GET.get('division')
        filter_warehouse = request.GET.get('warehouse')
        filter_part_no = request.GET.get('part_no')

        if not balance_date_str:
            return Response({"error": "balance_date is required"}, status=400)

        balance_date = datetime.strptime(balance_date_str, "%Y-%m-%d").date()

        master_parts_query = Master_Parts_Data.objects.all()
        if filter_part_no:
            master_parts_query = master_parts_query.filter(Part_No__iexact=filter_part_no)

        valid_part_nos = list(master_parts_query.values_list('Part_No', flat=True))
        if not valid_part_nos:
            return Response({"error": "No parts found in Master_Parts_Data"}, status=404)

        grns_qs = Direct_GRN.objects.filter(
            Invoice_Date__lte=balance_date,
            Part_No__in=valid_part_nos
        )
        if division:
            grns_qs = grns_qs.filter(Division__iexact=division)

        # Opening Balance Purchases
        obp_qs = Opening_Balance_Purcharse.objects.filter(
            Invoice_Date__lte=balance_date,
            Part_No__in=valid_part_nos
        )
        if division:
            obp_qs = obp_qs.filter(Division__iexact=division)
        if filter_warehouse:
            obp_qs = obp_qs.filter(Warehouse__iexact=filter_warehouse)

        cr_note_parents_qs = Cr_Note_Parent.objects.filter(Invoice_Date__lte=balance_date)
        if division:
            cr_note_parents_qs = cr_note_parents_qs.filter(Division__iexact=division)
        if filter_warehouse:
            cr_note_parents_qs = cr_note_parents_qs.filter(Ware_House__iexact=filter_warehouse)

        cr_note_nos = cr_note_parents_qs.values_list('Cr_Note_No', flat=True)
        cr_note_warehouses = {p.Cr_Note_No: p.Ware_House for p in cr_note_parents_qs}
        cr_note_dates = {p.Cr_Note_No: p.Invoice_Date for p in cr_note_parents_qs}

        cr_parts_qs = Cr_Note_Parts.objects.filter(
            Cr_Note_No__in=cr_note_nos,
            item__in=valid_part_nos
        )

        grn_warehouses = set(grns_qs.values_list('Warehouse', flat=True).distinct()) if grns_qs.exists() else set()
        obp_warehouses = set(obp_qs.values_list('Warehouse', flat=True).distinct()) if obp_qs.exists() else set()
        cr_warehouses = set(cr_note_warehouses.values()) if cr_parts_qs.exists() else set()

        all_warehouses = grn_warehouses.union(obp_warehouses).union(cr_warehouses)
        if filter_warehouse:
            all_warehouses = {wh for wh in all_warehouses if wh and wh.upper() == filter_warehouse.upper()}
            grns_qs = grns_qs.filter(Warehouse__iexact=filter_warehouse)

        if not all_warehouses and not grns_qs.exists() and not cr_parts_qs.exists() and not obp_qs.exists():
            return Response([])

        grn_part_nos = set(grns_qs.values_list('Part_No', flat=True)) if grns_qs.exists() else set()
        obp_part_nos = set(obp_qs.values_list('Part_No', flat=True)) if obp_qs.exists() else set()
        cr_part_nos = set(cr_parts_qs.values_list('item', flat=True)) if cr_parts_qs.exists() else set()
        part_nos = grn_part_nos.union(cr_part_nos).union(obp_part_nos)

        invoice_parents_qs = Invoice_Parent.objects.filter(
            Ware_House__in=all_warehouses,
            Invoice_Date__lte=balance_date
        )
        challan_parents_qs = Delivery_Challan_Parent.objects.filter(
            Ware_House__in=all_warehouses,
            Delivery_Challan_Date__lte=balance_date
        )
        if division:
            invoice_parents_qs = invoice_parents_qs.filter(Division__iexact=division)
            challan_parents_qs = challan_parents_qs.filter(Division__iexact=division)

        invoice_nos = invoice_parents_qs.values_list('Invoice_Number', flat=True)
        challan_nos = challan_parents_qs.values_list('Delivery_Challan_No', flat=True)

        invoice_dates = {p.Invoice_Number: p.Invoice_Date for p in invoice_parents_qs}
        challan_dates = {c.Delivery_Challan_No: c.Delivery_Challan_Date for c in challan_parents_qs}
        challan_warehouses = {c.Delivery_Challan_No: c.Ware_House for c in challan_parents_qs}

        part_bucket_result = {}

        grn_map = defaultdict(list)
        for gr in grns_qs:
            grn_map[(gr.Part_No, gr.Warehouse)].append(gr)
        for obp in obp_qs:
            grn_map[(obp.Part_No, obp.Warehouse)].append(obp)

        grouped_result = defaultdict(lambda: {"Part_No": "", "Part_Desc": "", "Data": []})

        for part_no in part_nos:
            if not part_no:
                continue

            part_grns = grns_qs.filter(Part_No__iexact=part_no).order_by("Invoice_Date")
            part_desc = get_part_desc(part_no)

            invoice_qs = Invoice_Parts.objects.filter(
                item__iexact=part_no,
                item__in=valid_part_nos,
                Invoice_Number__in=invoice_nos
            )
            challan_qs = Delivery_Challan_Parts.objects.filter(
                item__iexact=part_no,
                item__in=valid_part_nos,
                Delivery_Challan_No__in=challan_nos
            )
            if division:
                invoice_qs = invoice_qs.filter(Division__iexact=division)
                challan_qs = challan_qs.filter(Division__iexact=division)

            invoice_qs = sorted(invoice_qs, key=lambda i: invoice_dates.get(i.Invoice_Number) or balance_date)
            challan_qs = sorted(challan_qs, key=lambda c: challan_dates.get(c.Delivery_Challan_No) or balance_date)

            in_transactions = []

            # GRNs
            for grn in part_grns:
                in_transactions.append({
                    "Date": grn.Invoice_Date,
                    "Quantity": float(grn.Quantity),
                    "Rate": float(grn.Rate),
                    "Warehouse": grn.Warehouse or "",
                    "Type": "GRN"
                })

            # OBP
            part_obps = obp_qs.filter(Part_No__iexact=part_no)
            for obp in part_obps:
                in_transactions.append({
                    "Date": obp.Invoice_Date,
                    "Quantity": float(obp.Qty),
                    "Rate": float(obp.Rate),
                    "Warehouse": obp.Warehouse or "",
                    "Type": "OBP"
                })

            # CR Notes
            cr_parts_for_part = cr_parts_qs.filter(item__iexact=part_no)
            for cr_part in cr_parts_for_part:
                cr_warehouse = cr_note_warehouses.get(cr_part.Cr_Note_No, "")
                if filter_warehouse and cr_warehouse.upper() != filter_warehouse.upper():
                    continue
                in_transactions.append({
                    "Date": cr_note_dates.get(cr_part.Cr_Note_No, balance_date),
                    "Quantity": float(cr_part.Quantity),
                    "Rate": float(cr_part.Rate),
                    "Warehouse": cr_warehouse,
                    "Type": "CR_NOTE"
                })

            # Cancelled Challans as IN
            cancels = Delivery_Challan_Cancel.objects.filter(
                item__iexact=part_no,
                Delivery_Challan_No__in=challan_nos,
                Cancel_Date__lte=balance_date
            )
            for cancel in cancels:
                warehouse = challan_warehouses.get(cancel.Delivery_Challan_No, "")
                if filter_warehouse and warehouse.upper() != filter_warehouse.upper():
                    continue
                key = (part_no, warehouse)
                rate = 0.0
                if grn_map.get(key):
                    sorted_grns = sorted(grn_map[key], key=lambda g: g.Invoice_Date if hasattr(g, 'Invoice_Date') else g.Invoice_Date, reverse=True)
                    rate = float(sorted_grns[0].Rate)
                in_transactions.append({
                    "Date": cancel.Cancel_Date,
                    "Quantity": float(cancel.Cancel_Quantity),
                    "Rate": rate,
                    "Warehouse": warehouse,
                    "Type": "CHALLAN_CANCEL"
                })

            # Sort IN transactions
            in_transactions.sort(key=lambda x: x["Date"])
            in_queue = deque()
            for trans in in_transactions:
                in_queue.append({
                    "Date": trans["Date"].strftime('%Y-%m-%d'),
                    "Quantity": trans["Quantity"],
                    "Rate": trans["Rate"],
                    "Warehouse": trans["Warehouse"]
                })

            # OUT: Invoice
            for inv in invoice_qs:
                out_qty = float(inv.Quantity)
                while out_qty > 0 and in_queue:
                    batch = in_queue[0]
                    if batch["Quantity"] <= out_qty:
                        out_qty -= batch["Quantity"]
                        in_queue.popleft()
                    else:
                        batch["Quantity"] -= out_qty
                        out_qty = 0

            # OUT: Delivery Challans
            for ch in challan_qs:
                challan_qty = float(ch.Quantity)
                invoiced_qty = Invoice_Parts.objects.filter(
                    item=ch.item,
                    Delivery_Challan_No=ch.Delivery_Challan_No
                ).aggregate(total=models.Sum('Quantity'))['total'] or 0
                net_qty = challan_qty - invoiced_qty
                if net_qty <= 0:
                    continue
                out_qty = net_qty
                while out_qty > 0 and in_queue:
                    batch = in_queue[0]
                    if batch["Quantity"] <= out_qty:
                        out_qty -= batch["Quantity"]
                        in_queue.popleft()
                    else:
                        batch["Quantity"] -= out_qty
                        out_qty = 0

            grouped_batches = defaultdict(lambda: {"Quantity": 0.0, "Amount": 0.0, "Warehouse": set()})
            for batch in in_queue:
                key = (batch["Rate"], batch["Date"])
                grouped_batches[key]["Quantity"] += batch["Quantity"]
                grouped_batches[key]["Amount"] += batch["Quantity"] * batch["Rate"]
                grouped_batches[key]["Warehouse"].add(batch["Warehouse"])

            warehouse_aging_buckets = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
            for (rate, date_str), data in grouped_batches.items():
                entry_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                age_days = (balance_date - entry_date).days

                if age_days < 30:
                    bucket = "<30"
                elif age_days < 60:
                    bucket = "<60"
                elif age_days < 90:
                    bucket = "<90"
                elif age_days < 180:
                    bucket = "<180"
                elif age_days < 365:
                    bucket = "<365"
                else:
                    bucket = ">365"

                for wh in data["Warehouse"]:
                    warehouse_aging_buckets[wh][bucket][rate] += data["Quantity"]

            if warehouse_aging_buckets:
                part_bucket_result[part_no] = {
                    "Part_Dec": part_desc,
                    "Warehouses": {}
                }
                for wh, bucket_dict in warehouse_aging_buckets.items():
                    part_bucket_result[part_no]["Warehouses"][wh] = {}
                    for bucket, rate_dict in bucket_dict.items():
                        entries = []
                        for rate, qty in rate_dict.items():
                            entries.append({
                                "Rate": rate,
                                "Quantity": round(qty, 2),
                                "Amount": round(qty * rate, 2)
                            })
                        part_bucket_result[part_no]["Warehouses"][wh][bucket] = entries

        if not part_bucket_result:
            return Response({"message": "No stock found for selected filters and date."})

        return Response(part_bucket_result)

    except Exception as e:
        return Response({"error": str(e)}, status=500)



@api_view(['GET'])
def get_closing_stock(request):
    try:
        start_date = request.GET.get('start_date')
        end_date = request.GET.get('end_date')
        filter_part_no = request.GET.get('part_no')
        date_str = request.GET.get('date')
        filter_warehouse = request.GET.get('warehouse')

        if date_str:
            try:
                end_date = datetime.strptime(date_str, "%Y-%m-%d").date()
                start_date = None
            except ValueError:
                return Response({"error": "Invalid format for 'date'. Use YYYY-MM-DD."}, status=400)
        elif start_date and end_date:
            try:
                start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
                end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
            except ValueError:
                return Response({"error": "Invalid format for 'start_date' or 'end_date'. Use YYYY-MM-DD."}, status=400)
        else:
            return Response({"error": "Provide either 'date' or both 'start_date' and 'end_date'."}, status=400)

        master_parts_query = Master_Parts_Data.objects.all()
        if filter_part_no:
            master_parts_query = master_parts_query.filter(Part_No__iexact=filter_part_no)

        valid_part_nos = list(master_parts_query.values_list('Part_No', flat=True))
        if not valid_part_nos:
            return Response({"error": "No parts found in Master_Parts_Data"}, status=404)

        part_warehouse_data = defaultdict(lambda: defaultdict(deque))

        # Direct GRNs
        grns = Direct_GRN.objects.filter(
            Invoice_Date__lte=end_date,
            Part_No__in=valid_part_nos
        )
        if filter_warehouse:
            grns = grns.filter(Warehouse__iexact=filter_warehouse)

        for grn in grns:
            if not grn.Part_No:
                continue
            part_no = grn.Part_No.strip().upper()
            warehouse = grn.Warehouse
            qty = float(grn.Quantity)
            rate = float(grn.Rate)
            part_warehouse_data[part_no][warehouse].append({"Quantity": qty, "Rate": rate})

        # Opening Balance as IN
        opening_balances = Opening_Balance_Purcharse.objects.filter(
            Part_No__in=valid_part_nos,
            Invoice_Date__lte=end_date
        )
        if filter_warehouse:
            opening_balances = opening_balances.filter(Warehouse__iexact=filter_warehouse)

        for ob in opening_balances:
            if not ob.Part_No:
                continue
            part_no = ob.Part_No.strip().upper()
            warehouse = ob.Warehouse
            qty = float(ob.Qty)
            rate = float(ob.Rate)
            if qty > 0:
                part_warehouse_data[part_no][warehouse].append({
                    "Quantity": qty,
                    "Rate": rate
                })

        # CR Notes
        cr_note_nos = Cr_Note_Parent.objects.filter(Invoice_Date__lte=end_date)
        if filter_warehouse:
            cr_note_nos = cr_note_nos.filter(Ware_House__iexact=filter_warehouse)
        cr_note_nos = cr_note_nos.values('Cr_Note_No', 'Ware_House')
        cr_note_map = {c['Cr_Note_No']: c['Ware_House'] for c in cr_note_nos}

        cr_parts = Cr_Note_Parts.objects.filter(
            Cr_Note_No__in=cr_note_map.keys(),
            item__in=valid_part_nos
        )

        for cr in cr_parts:
            part_no = cr.item.strip().upper()
            cr_no = cr.Cr_Note_No
            warehouse = cr_note_map.get(cr_no)
            if not warehouse:
                continue
            qty = float(cr.Quantity)
            rate = float(cr.Rate)
            part_warehouse_data[part_no][warehouse].append({"Quantity": qty, "Rate": rate})

        # Process outgoing stock
        for part_no, warehouse_queues in part_warehouse_data.items():
            for warehouse, queue in warehouse_queues.items():
                invoice_parents = Invoice_Parent.objects.filter(
                    Ware_House=warehouse,
                    Invoice_Date__lte=end_date
                )

                invoice_parts = Invoice_Parts.objects.filter(
                    item__iexact=part_no,
                    item__in=valid_part_nos,
                    Invoice_Number__in=invoice_parents.values_list("Invoice_Number", flat=True)
                )

                challan_parents = Delivery_Challan_Parent.objects.filter(
                    Ware_House=warehouse,
                    Delivery_Challan_Date__lte=end_date
                )

                challan_parts = Delivery_Challan_Parts.objects.filter(
                    item__iexact=part_no,
                    item__in=valid_part_nos,
                    Delivery_Challan_No__in=challan_parents.values_list("Delivery_Challan_No", flat=True)
                )

                challan_cancel_parts = Delivery_Challan_Cancel.objects.filter(
                    Cancel_Date__lte=end_date,
                    item__iexact=part_no,
                    item__in=valid_part_nos,
                    Delivery_Challan_No__in=challan_parents.values_list("Delivery_Challan_No", flat=True)
                )

                invoice_to_challan = dict(
                    invoice_parents.values_list("Invoice_Number", "Delivery_Challan_No")
                )

                challan_invoiced_qty = defaultdict(float)
                for inv in invoice_parts:
                    challan_no = invoice_to_challan.get(inv.Invoice_Number)
                    if challan_no:
                        challan_invoiced_qty[challan_no] += float(inv.Quantity)

                total_issued_qty = sum(float(inv.Quantity) for inv in invoice_parts)

                for challan in challan_parts:
                    challan_no = challan.Delivery_Challan_No
                    total_qty = float(challan.Quantity)
                    invoiced_qty = challan_invoiced_qty.get(challan_no, 0)
                    remaining_qty = total_qty - invoiced_qty
                    if remaining_qty > 0:
                        total_issued_qty += remaining_qty

                for cancel in challan_cancel_parts:
                    qty = float(cancel.Cancel_Quantity)
                    if qty > 0:
                        part_warehouse_data[part_no][warehouse].appendleft({
                            "Quantity": qty,
                            "Rate": 0.0
                        })

                out_qty = total_issued_qty
                while out_qty > 0:
                    if queue:
                        batch = queue[0]
                        if batch["Quantity"] <= out_qty:
                            out_qty -= batch["Quantity"]
                            queue.popleft()
                        else:
                            batch["Quantity"] -= out_qty
                            out_qty = 0
                    else:
                        queue.appendleft({"Quantity": -out_qty, "Rate": 0.0})
                        out_qty = 0

        def consolidate_balance(queue):
            consolidated = defaultdict(float)
            for batch in queue:
                consolidated[batch["Rate"]] += batch["Quantity"]
            return [
                {
                    "Rate": rate,
                    "Quantity": round(qty, 2),
                    "Amount": round(qty * rate, 2)
                }
                for rate, qty in consolidated.items() if qty != 0
            ]

        result = {}
        for part_no, warehouse_data in part_warehouse_data.items():
            part_desc = get_part_desc(part_no) or "Stock Description"
            part_result = {"Part_Dec": part_desc, "Warehouses": {}}

            for warehouse, queue in warehouse_data.items():
                balance = consolidate_balance(queue)
                if balance:
                    wh_qty = sum(b["Quantity"] for b in balance)
                    wh_amt = round(sum(b["Amount"] for b in balance), 2)
                    part_result["Warehouses"][warehouse] = {
                        "Balance": balance,
                        "Balance_Quantity": round(wh_qty, 2),
                        "Balance_Amount": wh_amt
                    }

            if part_result["Warehouses"]:
                result[part_no] = part_result

        return Response(result)

    except Exception as e:
        return Response({"error": str(e)}, status=500)


# @api_view(['GET'])
# def get_closing_stock(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')

#         if not start_date or not end_date:
#             return Response({"error": "start_date and end_date are required"}, status=400)

#         start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#         end_date = datetime.strptime(end_date, "%Y-%m-%d").date()

#         opening_data = defaultdict(lambda: deque())
#         grn_parts = set()

#         # Get GRNs before start_date to simulate opening stock
#         grns_before = Direct_GRN.objects.filter(Date__lt=start_date)
#         if filter_part_no:
#             grns_before = grns_before.filter(Part_No__iexact=filter_part_no)

#         for grn in grns_before:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip()
#             opening_data[part_no].append({"Quantity": float(grn.Quantity), "Rate": float(grn.Rate)})

#         # Subtract issues before start_date
#         for part_no in opening_data:
#             invoice_qs = Invoice_Parts.objects.filter(item__iexact=part_no, Document_Date__lt=start_date)
#             challan_qs = Delivery_Challan_Parts.objects.filter(item__iexact=part_no, Document_Date__lt=start_date)

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             out_qty = total_invoice_qty
#             if total_challan_qty > total_invoice_qty:
#                 out_qty += (total_challan_qty - total_invoice_qty)

#             queue = opening_data[part_no]
#             while out_qty > 0 and queue:
#                 batch = queue[0]
#                 if batch["Quantity"] <= out_qty:
#                     out_qty -= batch["Quantity"]
#                     queue.popleft()
#                 else:
#                     batch["Quantity"] -= out_qty
#                     out_qty = 0
            

#         # Add GRNs in date range
#         grns_qs = Direct_GRN.objects.filter(Date__range=(start_date, end_date))
#         if filter_part_no:
#             grns_qs = grns_qs.filter(Part_No__iexact=filter_part_no)

#         for grn in grns_qs:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip()
#             grn_parts.add(part_no)
#             opening_data[part_no].append({"Quantity": float(grn.Quantity), "Rate": float(grn.Rate)})

#         # Subtract issues in date range
#         for part_no in grn_parts.union(opening_data.keys()):
#             invoice_qs = Invoice_Parts.objects.filter(item__iexact=part_no, Document_Date__range=(start_date, end_date))
#             challan_qs = Delivery_Challan_Parts.objects.filter(item__iexact=part_no, Document_Date__range=(start_date, end_date))

#             total_invoice_qty = sum(float(i.Quantity) for i in invoice_qs)
#             total_challan_qty = sum(float(c.Quantity) for c in challan_qs)

#             out_qty = total_invoice_qty
#             if total_challan_qty > total_invoice_qty:
#                 out_qty += (total_challan_qty - total_invoice_qty)

#             queue = opening_data[part_no]
#             while out_qty > 0 :
#                 if queue:
#                     batch = queue[0]
#                     if batch["Quantity"] <= out_qty:
#                         out_qty -= batch["Quantity"]
#                         queue.popleft()
#                     else:
#                         batch["Quantity"] -= out_qty
#                         out_qty = 0
#                 else:
#                     # If no stock available, allow negative entry
#                     queue.appendleft({"Quantity": -out_qty, "Rate": 0.0})  # You can choose how to treat Rate
#                     out_qty = 0

#         # Consolidate closing balances
#         def consolidate_balance(in_queue):
#             consolidated = defaultdict(float)
#             for batch in in_queue:
#                 consolidated[batch["Rate"]] += batch["Quantity"]
#             return [
#                 {
#                     "Quantity": round(qty, 2),
#                     "Rate": rate,
#                     "Amount": round(qty * rate, 2)
#                 }
#                 for rate, qty in consolidated.items() if qty != 0
#             ]

#         result = {}
        
#         for part_no, queue in opening_data.items():
#             balance = consolidate_balance(queue)
#             total_qty = sum(b["Quantity"] for b in balance)
#             total_amt = round(sum(b["Amount"] for b in balance), 2)
#             part_desc = get_part_desc(part_no) or "Opening Stock"
            

#             if total_qty != 0 or any(b["Quantity"] < 0 for b in balance):
#                 result[part_no] = {
#                     "Balance": balance,
#                     "Balance_Quantity": total_qty,
#                     "Balance_Amount": total_amt,
#                     # "Part_Dec":grn.Describtion
#                     "Part_Dec": part_desc,

#                 }

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)

#without Filters
# @api_view(['GET'])
# def get_closing_stock(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')
#         date_str = request.GET.get('date')
#         filter_warehouse = request.GET.get('warehouse')  # <-- Warehouse filter

#         if date_str:
#             try:
#                 end_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#                 start_date = None
#             except ValueError:
#                 return Response({"error": "Invalid format for 'date'. Use YYYY-MM-DD."}, status=400)
#         elif start_date and end_date:
#             try:
#                 start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#                 end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
#             except ValueError:
#                 return Response({"error": "Invalid format for 'start_date' or 'end_date'. Use YYYY-MM-DD."}, status=400)
#         else:
#             return Response({"error": "Provide either 'date' or both 'start_date' and 'end_date'."}, status=400)

#         part_warehouse_data = defaultdict(lambda: defaultdict(deque))

#         # Fetch GRNs
#         grns = Direct_GRN.objects.filter(Date__lte=end_date)
#         if filter_part_no:
#             grns = grns.filter(Part_No__iexact=filter_part_no)
#         if filter_warehouse:
#             grns = grns.filter(Warehouse__iexact=filter_warehouse)

#         for grn in grns:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip().upper()
#             warehouse = grn.Warehouse
#             qty = float(grn.Quantity)
#             rate = float(grn.Rate)
#             part_warehouse_data[part_no][warehouse].append({"Quantity": qty, "Rate": rate})

#         # FIFO issue deduction
#         for part_no, warehouse_queues in part_warehouse_data.items():
#             for warehouse, queue in warehouse_queues.items():
#                 invoice_nos = Invoice_Parent.objects.filter(Ware_House=warehouse).values_list('Invoice_Number', flat=True)
#                 challan_nos = Delivery_Challan_Parent.objects.filter(Ware_House=warehouse).values_list('Delivery_Challan_No', flat=True)

#                 invoice_qs = Invoice_Parts.objects.filter(
#                     item__iexact=part_no,
#                     Invoice_Number__in=invoice_nos,
#                     Document_Date__lte=end_date
#                 )
#                 challan_qs = Delivery_Challan_Parts.objects.filter(
#                     item__iexact=part_no,
#                     Delivery_Challan_No__in=challan_nos,
#                     Document_Date__lte=end_date
#                 )

#                 total_issued_qty = sum(float(i.Quantity) for i in invoice_qs) + sum(float(c.Quantity) for c in challan_qs)

#                 out_qty = total_issued_qty
#                 while out_qty > 0:
#                     if queue:
#                         batch = queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     else:
#                         queue.appendleft({"Quantity": -out_qty, "Rate": 0.0})
#                         out_qty = 0

#         def consolidate_balance(queue):
#             consolidated = defaultdict(float)
#             for batch in queue:
#                 consolidated[batch["Rate"]] += batch["Quantity"]
#             return [
#                 {
#                     "Rate": rate,
#                     "Quantity": round(qty, 2),
#                     "Amount": round(qty * rate, 2)
#                 }
#                 for rate, qty in consolidated.items() if qty != 0
#             ]

#         result = {}

#         for part_no, warehouse_data in part_warehouse_data.items():
#             part_desc = get_part_desc(part_no) or "Stock Description"
#             part_result = {"Part_Dec": part_desc, "Warehouses": {}}
#             total_qty = 0
#             total_amt = 0
#             last_wh = None

#             for warehouse, queue in warehouse_data.items():
#                 balance = consolidate_balance(queue)
#                 if balance:
#                     part_result["Warehouses"][warehouse] = {
#                         "Balance": balance
#                     }
#                     wh_qty = sum(b["Quantity"] for b in balance)
#                     wh_amt = round(sum(b["Amount"] for b in balance), 2)
#                     total_qty += wh_qty
#                     total_amt += wh_amt
#                     last_wh = warehouse

#             # Add overall total to last warehouse
#             if last_wh:
#                 part_result["Warehouses"][last_wh]["Balance_Quantity"] = round(total_qty, 2)
#                 part_result["Warehouses"][last_wh]["Balance_Amount"] = round(total_amt, 2)

#             if part_result["Warehouses"]:
#                 result[part_no] = part_result

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)

# @api_view(['GET'])
# def get_closing_stock(request):
#     try:
#         start_date = request.GET.get('start_date')
#         end_date = request.GET.get('end_date')
#         filter_part_no = request.GET.get('part_no')
#         date_str = request.GET.get('date')
#         filter_warehouse = request.GET.get('warehouse')

#         if date_str:
#             try:
#                 end_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#                 start_date = None
#             except ValueError:
#                 return Response({"error": "Invalid format for 'date'. Use YYYY-MM-DD."}, status=400)
#         elif start_date and end_date:
#             try:
#                 start_date = datetime.strptime(start_date, "%Y-%m-%d").date()
#                 end_date = datetime.strptime(end_date, "%Y-%m-%d").date()
#             except ValueError:
#                 return Response({"error": "Invalid format for 'start_date' or 'end_date'. Use YYYY-MM-DD."}, status=400)
#         else:
#             return Response({"error": "Provide either 'date' or both 'start_date' and 'end_date'."}, status=400)

#         master_parts_query = Master_Parts_Data.objects.all()
#         if filter_part_no:
#             master_parts_query = master_parts_query.filter(Part_No__iexact=filter_part_no)

#         valid_part_nos = list(master_parts_query.values_list('Part_No', flat=True))
#         if not valid_part_nos:
#             return Response({"error": "No parts found in Master_Parts_Data"}, status=404)

#         part_warehouse_data = defaultdict(lambda: defaultdict(deque))

#         grns = Direct_GRN.objects.filter(
#             Invoice_Date__lte=end_date,
#             Part_No__in=valid_part_nos
#         )
#         if filter_warehouse:
#             grns = grns.filter(Warehouse__iexact=filter_warehouse)

#         for grn in grns:
#             if not grn.Part_No:
#                 continue
#             part_no = grn.Part_No.strip().upper()
#             warehouse = grn.Warehouse
#             qty = float(grn.Quantity)
#             rate = float(grn.Rate)
#             part_warehouse_data[part_no][warehouse].append({"Quantity": qty, "Rate": rate})

#         cr_note_nos = Cr_Note_Parent.objects.filter(Invoice_Date__lte=end_date)
#         if filter_warehouse:
#             cr_note_nos = cr_note_nos.filter(Ware_House__iexact=filter_warehouse)
#         cr_note_nos = cr_note_nos.values('Cr_Note_No', 'Ware_House')
#         cr_note_map = {c['Cr_Note_No']: c['Ware_House'] for c in cr_note_nos}

#         cr_parts = Cr_Note_Parts.objects.filter(
#             Cr_Note_No__in=cr_note_map.keys(),
#             item__in=valid_part_nos
#         )

#         for cr in cr_parts:
#             part_no = cr.item.strip().upper()
#             cr_no = cr.Cr_Note_No
#             warehouse = cr_note_map.get(cr_no)
#             if not warehouse:
#                 continue
#             qty = float(cr.Quantity)
#             rate = float(cr.Rate)
#             part_warehouse_data[part_no][warehouse].append({"Quantity": qty, "Rate": rate})

#         for part_no, warehouse_queues in part_warehouse_data.items():
#             for warehouse, queue in warehouse_queues.items():
#                 invoice_parents = Invoice_Parent.objects.filter(
#                     Ware_House=warehouse,
#                     Invoice_Date__lte=end_date
#                 )

#                 invoice_parts = Invoice_Parts.objects.filter(
#                     item__iexact=part_no,
#                     item__in=valid_part_nos,
#                     Invoice_Number__in=invoice_parents.values_list("Invoice_Number", flat=True)
#                 )

#                 challan_parents = Delivery_Challan_Parent.objects.filter(
#                     Ware_House=warehouse,
#                     Delivery_Challan_Date__lte=end_date
#                 )

#                 challan_parts = Delivery_Challan_Parts.objects.filter(
#                     item__iexact=part_no,
#                     item__in=valid_part_nos,
#                     Delivery_Challan_No__in=challan_parents.values_list("Delivery_Challan_No", flat=True)
#                 )

#                 # New: Fetch cancel entries
#                 challan_cancel_parts = Delivery_Challan_Cancel.objects.filter(
#                     Cancel_Date__lte=end_date,
#                     item__iexact=part_no,
#                     item__in=valid_part_nos,
#                     Delivery_Challan_No__in=challan_parents.values_list("Delivery_Challan_No", flat=True)
#                 )

#                 # Map Invoice_Number -> Delivery_Challan_No
#                 invoice_to_challan = dict(
#                     invoice_parents.values_list("Invoice_Number", "Delivery_Challan_No")
#                 )

#                 # Build challan -> invoiced quantity
#                 challan_invoiced_qty = defaultdict(float)
#                 for inv in invoice_parts:
#                     challan_no = invoice_to_challan.get(inv.Invoice_Number)
#                     if challan_no:
#                         challan_invoiced_qty[challan_no] += float(inv.Quantity)

#                 total_issued_qty = sum(float(inv.Quantity) for inv in invoice_parts)

#                 for challan in challan_parts:
#                     challan_no = challan.Delivery_Challan_No
#                     total_qty = float(challan.Quantity)
#                     invoiced_qty = challan_invoiced_qty.get(challan_no, 0)
#                     remaining_qty = total_qty - invoiced_qty
#                     if remaining_qty > 0:
#                         total_issued_qty += remaining_qty

#                 # Process canceled quantities as IN
#                 for cancel in challan_cancel_parts:
#                     qty = float(cancel.Cancel_Quantity)
#                     if qty > 0:
#                         part_warehouse_data[part_no][warehouse].appendleft({
#                             "Quantity": qty,
#                             "Rate": 0.0  # Adjust if rate logic is available
#                         })

#                 # Deduct outgoing quantities using FIFO
#                 out_qty = total_issued_qty
#                 while out_qty > 0:
#                     if queue:
#                         batch = queue[0]
#                         if batch["Quantity"] <= out_qty:
#                             out_qty -= batch["Quantity"]
#                             queue.popleft()
#                         else:
#                             batch["Quantity"] -= out_qty
#                             out_qty = 0
#                     else:
#                         queue.appendleft({"Quantity": -out_qty, "Rate": 0.0})
#                         out_qty = 0

#         def consolidate_balance(queue):
#             consolidated = defaultdict(float)
#             for batch in queue:
#                 consolidated[batch["Rate"]] += batch["Quantity"]
#             return [
#                 {
#                     "Rate": rate,
#                     "Quantity": round(qty, 2),
#                     "Amount": round(qty * rate, 2)
#                 }
#                 for rate, qty in consolidated.items() if qty != 0
#             ]

#         result = {}
#         for part_no, warehouse_data in part_warehouse_data.items():
#             part_desc = get_part_desc(part_no) or "Stock Description"
#             part_result = {"Part_Dec": part_desc, "Warehouses": {}}
#             total_qty = 0
#             total_amt = 0
#             last_wh = None

#             # for warehouse, queue in warehouse_data.items():
#             #     balance = consolidate_balance(queue)
#             #     if balance:
#             #         part_result["Warehouses"][warehouse] = {
#             #             "Balance": balance
#             #         }
#             #         wh_qty = sum(b["Quantity"] for b in balance)
#             #         wh_amt = round(sum(b["Amount"] for b in balance), 2)
#             #         total_qty += wh_qty
#             #         total_amt += wh_amt
#             #         last_wh = warehouse
#             for warehouse, queue in warehouse_data.items():
#                 balance = consolidate_balance(queue)
#                 if balance:
#                     wh_qty = sum(b["Quantity"] for b in balance)
#                     wh_amt = round(sum(b["Amount"] for b in balance), 2)
#                     part_result["Warehouses"][warehouse] = {
#                         "Balance": balance,
#                         "Balance_Quantity": round(wh_qty, 2),
#                         "Balance_Amount": wh_amt
#                     }


#             if last_wh:
#                 part_result["Warehouses"][last_wh]["Balance_Quantity"] = round(total_qty, 2)
#                 part_result["Warehouses"][last_wh]["Balance_Amount"] = round(total_amt, 2)

#             if part_result["Warehouses"]:
#                 result[part_no] = part_result

#         return Response(result)

#     except Exception as e:
#         return Response({"error": str(e)}, status=500)



def generate_cr_note_serial_no(cr_note_no):
    count = Cr_Note_Parts.objects.filter(Cr_Note_No=cr_note_no).count() + 1
    return f"{count}-{cr_note_no}"

from rest_framework.parsers import MultiPartParser, FormParser
import json

@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser])
def Cr_Note_Post(request):
    if request.method == 'POST':
        Cr_Note_parent_data = {
            key: value for key, value in request.data.items() if key != 'Cr_Note_parts_parent'
        }
        Cr_Note_parts_data = request.data.getlist('Cr_Note_parts_parent')
        cr_note_date = Cr_Note_parent_data.get('Cr_Note_Date')
        if cr_note_date:
            cr_note_date = datetime.strptime(cr_note_date, '%Y-%m-%d').date()
        else:
            return Response({"error": "Cr_Note_Date is required"}, status=400)

        Cr_Note_parent_data['Cr_Note_No'] = generate_cr_note_number(
            branch=Cr_Note_parent_data.get('Branch'),
            division=Cr_Note_parent_data.get('Division'),
            date=cr_note_date
        )  

        Cr_Note_parent_serializer = CrNoteParentSerializer(data=Cr_Note_parent_data)

        if Cr_Note_parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = Cr_Note_parent_serializer.save()

                    # parent_instance.Invoice_Number = generate_invoice_number(
                    #     branch=parent_instance.Branch,
                    #     division=parent_instance.Division,
                    #     date=parent_instance.Invoice_Date
                    # )
                    # parent_instance.save()
                    # print(f"Parent instance Lso_Number after save: {parent_instance.Lso_Number}")

                    parts_errors = []
                    saved_parts = []

                    for part in Cr_Note_parts_data:
                        try:
                            part_data = json.loads(part)
                            part_data['Document_No'] = parent_instance.Document_No
                            part_data['Lso_Number'] = parent_instance.Lso_Number
                            part_data['Invoice_Number'] = parent_instance.Invoice_Number
                            part_data['Delivery_Challan_No'] = parent_instance.Delivery_Challan_No
                            part_data['Cr_Note_No'] = parent_instance.Cr_Note_No
                            part_data['Cr_Note_Serial_No'] = generate_cr_note_serial_no(parent_instance.Cr_Note_No)
                            Cr_Note_parts_serializer = CrNotePartsSerializer(data=part_data)

                            if Cr_Note_parts_serializer.is_valid():
                                saved_parts.append(Cr_Note_parts_serializer.save())
                            else:
                                parts_errors.append(Cr_Note_parts_serializer.errors)
                        except json.JSONDecodeError as e:
                            parts_errors.append({"error": f"Invalid JSON: {str(e)}"})

                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)

                    return Response({
                        "Cr_Note_parent_quotation": CrNoteParentSerializer(parent_instance).data,
                        "Cr_Note_parts_parent": [CrNotePartsSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)

            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "parent_cr_note_errors": Cr_Note_parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)

def generate_cr_note_number(branch, division, date):

    if date.month >= 4:
        academic_year = int(f'{date.year % 100}{(date.year + 1) % 100}')
    else:
        academic_year = int(f'{(date.year - 1) % 100}{date.year % 100}')

    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_cr_note_number = (
        Cr_Note_Parent.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division
        ).aggregate(max_count=Max('Cr_Note_No'))
    )

    if latest_cr_note_number['max_count']:
        numeric_part = latest_cr_note_number['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    cr_note_number = f'C{division_code}{branch_code}{academic_year}{formatted_count}'

    return cr_note_number



@api_view(['GET'])
def Invoice_Get_Cr_Note(request):
    invoice_number=request.query_params.get('Invoice_Number')
    branch=request.query_params.get('Branch')
    division=request.query_params.get("Division") 
    if invoice_number:
        try:
            Invoice_parent=Invoice_Parent.objects.get(Invoice_Number=invoice_number)
            serializer1=InvoiceParentSerializer(Invoice_parent)
            Invoice_parts=Invoice_Parts.objects.filter(Invoice_Number=invoice_number)
            serializer2=InvoicePartSerializer(Invoice_parts,many=True)
            billing_customer_code = serializer1.data.get('Customer_Code')
            consignee_customer_code = serializer1.data.get('Consignee_Customer_Code')
            try:
                quotation_billing_customer=Master_Customer_Billing.objects.get(Customer_Code=billing_customer_code)
                serializer3 = MasterBillingSerializer(quotation_billing_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error":f"Billing Customer with Custoner_Code{billing_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            try:
                quotation_consignee_customer=Master_Customer_Billing.objects.get(Customer_Code=consignee_customer_code)
                serializer4 = MasterBillingSerializer(quotation_consignee_customer)
            except Master_Customer_Billing.DoesNotExist:
                return Response({"error": f"Consignee Customer with Customer_Code {consignee_customer_code} not found"},status=status.HTTP_404_NOT_FOUND)
            filtered_parts = []
            for part in serializer2.data:
                part_no = part['item']
                serial_no = part['Invoice_Serial_No']
                balance_data = Cr_Note_Balance_Quantity.objects.filter(Invoice_Number=invoice_number, Part_No=part_no,Invoice_Serial_No=serial_no).first()
                # if balance_data and balance_data.Invoice_DC_Balance_Quantity != 0:
                #     part['Quantity'] = balance_data.Invoice_DC_Balance_Quantity-balance_data.Invoice-balance_data.Cancel_Quantity
                if balance_data and balance_data.Cr_Note_Balance_Quantity != 0:
                    quantity = balance_data.Cr_Note_Balance_Quantity-balance_data.Cr_Note
                    if quantity >0:
                        part['Quantity'] = quantity
                        filtered_parts.append(part)
            return Response({
                "Invoice_parent_quotation": serializer1.data,
                "Invoice_parts_parent": filtered_parts,
                "Billing_Customer": serializer3.data,
                "Consignee_Customer": serializer4.data,
            })
        except Invoice_Parent.DoesNotExist:
            return Response({"error":"Invoice Parent not found"},status=status.HTTP_404_NOT_FOUND)
    else:
        invoice_parents = Invoice_Parent.objects.filter(Division=division,Branch=branch)
        paginator = CustomPagination()
        paginated_invoices = paginator.paginate_queryset(invoice_parents, request)
        serialized_invoices = []
        for invoice in paginated_invoices:
        # for invoice in invoice_parents:
            serializer1 = InvoiceParentSerializer(invoice)
            invoice_number = invoice.Invoice_Number
            invoice_amount_sum = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(total_amount=Sum('Total_Amount'))['total_amount'] or 0
            invoice_data = serializer1.data
            invoice_data["Total_Invoice_Amount"] = invoice_amount_sum
            serialized_invoices.append(invoice_data)
        return paginator.get_paginated_response(serialized_invoices)
        # serializer1=LSOParentSerializer(lso_parent,many=True)
        # return Response(serializer1.data,status=status.HTTP_200_OK)



@api_view(['GET'])
def Cr_Note_Get(request):
    cr_note_no=request.query_params.get('Cr_Note_No')
    branch = request.query_params.get('Branch')
    division = request.query_params.get('Division')
    if cr_note_no:
        try:
            cr_note_parent=Cr_Note_Parent.objects.get(Cr_Note_No=cr_note_no)
            serializer1=CrNoteParentSerializer(cr_note_parent)
            cr_note_parts=Cr_Note_Parts.objects.filter(Cr_Note_No=cr_note_no)
            serializer2=CrNotePartsSerializer(cr_note_parts,many=True)
            return Response({"Cr_Note_parent_quotation":serializer1.data,"Cr_Note_parts_parent":serializer2.data})
        except Cr_Note_Parent.DoesNotExist:
            return Response({"error":"Cr Note Parent not found"},status=status.HTTP_404_NOT_FOUND)
    else:
        cr_note_parents = Cr_Note_Parent.objects.filter(Division=division,Branch=branch)
        paginator = CustomPagination()
        paginated_cr_note = paginator.paginate_queryset(cr_note_parents, request)
        serialized_cr_note = []
        for cr_note in paginated_cr_note:
        # for invoice in invoice_parents:
            serializer1 = CrNoteParentSerializer(cr_note)
            cr_note_number = cr_note.Cr_Note_No
            cr_note_amount_sum = Cr_Note_Parts.objects.filter(Cr_Note_No=cr_note_number).aggregate(total_amount=Sum('Total_Amount'))['total_amount'] or 0
            cr_note_data = serializer1.data
            cr_note_data["Total_Cr_Note_Amount"] = cr_note_amount_sum
            serialized_cr_note.append(cr_note_data)
        return paginator.get_paginated_response(serialized_cr_note)



@api_view(['GET'])
def Parent_Cr_Note_View(request):
    if request.method == 'GET':
        cr_note_no = request.query_params.get('Cr_Note_No')
        if cr_note_no:
            try:
                objs1=Cr_Note_Parent.objects.get(Cr_Note_No=cr_note_no)
                serializer1=CrNoteParentSerializer(objs1)
                serializer1_data=serializer1.data.copy()
                branch_name = serializer1_data.get('Branch')
                try:
                    branch_obj = Master_Branch.objects.get(Branch_Name=branch_name)
                    serializer1_data['company_address_line1']=branch_obj.Branch_Address
                    serializer1_data['company_city']=branch_obj.Branch_City
                    serializer1_data['company_gstin']=branch_obj.Branch_GSTIN
                    serializer1_data['company_email']=branch_obj.Branch_Contact_Email
                    serializer1_data['documentType']="Credit Note"
                    serializer1_data['company_pan']=branch_obj.Branch_PAN_No
                    serializer1_data['bank_name']=branch_obj.Branch_Bank_Name
                    serializer1_data['bank_account_number']=branch_obj.Branch_Bank_Account_No
                    serializer1_data['bank_branch']=branch_obj.Branch_Bank_Branch
                    serializer1_data['bank_ifsc']=branch_obj.Branch_Bank_IFSC_Code
                except Master_Branch.DoesNotExist:
                    serializer1_data['company_address_line1']=None
                    serializer1_data['company_city']=None
                    serializer1_data['company_gstin']=None
                    serializer1_data['company_email']=None
                    serializer1_data['documentType']=None
                    serializer1_data['company_pan']=None
                    serializer1_data['bank_name']=None
                    serializer1_data['bank_account_number']=None
                    serializer1_data['bank_branch']=None
                    serializer1_data['bank_ifsc']=None
                terms_condition_text = serializer1_data.get("Terms_Condition", "").strip()
                split_terms = re.split(r'(?=\d+\.\s)', terms_condition_text)
                terms_list = []

                for term in split_terms:
                    term = term.strip()
                    if term:
                        match = re.match(r'^\d+\.\s*(.*)', term)
                        if match:
                            content = match.group(1)
                            terms_list.append(content)

                serializer1_data["Terms_Condition"] = terms_list
                customer_gst = serializer1_data.get('Customer_Gst','')
                consignee_gst = serializer1_data.get('Consignee_Gst','')
                serializer1_data['Customer_State_Code'] = customer_gst[:2] if customer_gst else None
                serializer1_data['Consignee_State_Code'] = consignee_gst[:2] if consignee_gst else None
                serializer1_data['Company_code'] = branch_obj.Branch_GSTIN[:2] if branch_obj.Branch_GSTIN else None 
                sales_executive = serializer1_data.get('Sales_Executive')
                if sales_executive:
                    sales_executive_ph_no = office_details_emp.objects.filter(Emp_Name=sales_executive).values_list('Work_Mobile_Number',flat=True).first()
                serializer1_data['Sales_Executive_Work_Mob']=sales_executive_ph_no
                objs2=Cr_Note_Parts.objects.filter(Cr_Note_No=cr_note_no)
                serializer2=CrNotePartsSerializer(objs2,many=True)
                records=Cr_Note_Parts.objects.filter(Cr_Note_No=cr_note_no)
                summed_data = records.aggregate(Selling_Price=Sum('Selling_Price'),Rate=Sum('Rate'),Gross=Sum('Gross'),
                                                Discount_Amount=Sum('Discount_Amount'),Taxable_Value=Sum('Taxable_Value'),Tax_Amount=Sum('Tax_Amount'),
                                                CGST_Amount=Sum('CGST_Amount'),SGST_Amount=Sum('SGST_Amount'),IGST_Amount=Sum('IGST_Amount'),
                                                Total_Amount=Sum('Total_Amount'))
                grouped_cgst_data=(records.values('CGST').annotate(CGST_Amount_Sum=Sum('CGST_Amount')).order_by('CGST'))
                grouped_sgst_data=(records.values('SGST').annotate(SGST_Amount_Sum=Sum('SGST_Amount')).order_by('SGST'))
                grouped_igst_data=(records.values('IGST').annotate(IGST_Amount_Sum=Sum('IGST_Amount')).order_by('IGST'))
                grouped_cgst_list = list(grouped_cgst_data)
                grouped_sgst_list = list(grouped_sgst_data)
                grouped_igst_list = list(grouped_igst_data)
                parts_data = serializer2.data
                # updated_parts_data = [
                #     {
                #         **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                #         **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                #     }
                #     for item in parts_data
                # ]
                updated_parts_data = []
                for item in parts_data:
                    cgst_amount = item.get('CGST_Amount', 0) or 0
                    sgst_amount = item.get('SGST_Amount', 0) or 0
                    igst_amount = item.get('IGST_Amount', 0) or 0
                    cgst = item.get('CGST', 0) or 0
                    sgst = item.get('SGST', 0) or 0
                    igst = item.get('IGST', 0) or 0

                    if cgst_amount != 0 or sgst_amount != 0:
                        gst = cgst + sgst
                    elif igst_amount != 0:
                        gst = igst
                    else:
                        gst = 0

                    updated_item = {
                        **{k.lower(): v for k, v in item.items() if k in ['IGST', 'CGST', 'SGST']},
                        **{k: v for k, v in item.items() if k not in ['IGST', 'CGST', 'SGST']},
                        "GST": gst
                    }
                    updated_parts_data.append(updated_item)
                Totals={
                    "SUM":summed_data,
                    "Grouped_CGST":grouped_cgst_list,
                    "Grouped_SGST":grouped_sgst_list,
                    "Grouped_IGST":grouped_igst_list
                }
                Quotation_Data={
                    "Parent_Quotation":serializer1_data,
                    "Parts":updated_parts_data,
                    "Total":Totals
                }
                return Response(Quotation_Data)
            except Cr_Note_Parent.DoesNotExist:
                return Response({"error":'Cr_Note_Parent Info for the specified Cr_Note_No does not exist.'},status=404)

@api_view(['POST'])
def Excel_openingbalance_sales_import(request):
    if request.method == 'POST':
        if 'File' in request.FILES:
            uploaded_file = request.FILES['File']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_openingbalance_sales_excel(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)



@api_view(['POST','GET','PATCH'])
def Stock_Aduit_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        if 'Created_Date' not in data:
            data['Created_Date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Stock_Audit_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'GET':
        emp_no = request.GET.get('Emp_No')

        if not emp_no:
            return Response({"error": "Emp_No query parameter is required."}, status=status.HTTP_400_BAD_REQUEST)

        final_data = []

        assignments = Stock_Audit_Assign.objects.all()

        for assignment in assignments:
            unique_id = assignment.Unique_Id
            employees = assignment.Assigned_To
            date = assignment.Assigned_Date
            warehouse = assignment.Warehouse

            matched_emps = [emp for emp in employees if str(emp.get('Emp_No')) == emp_no]
            if not matched_emps:
                continue

            all_parts = list(Stock_Closing_As_Per_Software.objects.filter(
                Unique_Id=unique_id
            ).values('Part_No', 'Part_Desc'))

            for emp in matched_emps:
                emp_no_str = str(emp.get('Emp_No'))

                # Get completed audits
                completed_audits = list(Stock_Audit.objects.filter(
                    Unique_Id=unique_id,
                    Emp_No=emp_no_str
                ).values())

                completed_part_nos = {audit['Part_No'] for audit in completed_audits}

                # Filter pending parts
                pending_parts = [
                    {"Part_No": part['Part_No'], "Part_Desc": part['Part_Desc']}
                    for part in all_parts if part['Part_No'] not in completed_part_nos
                ]

                final_data.append({
                    'Name': emp.get('Name'),
                    'Emp_No': emp.get('Emp_No'),
                    'Date': date,
                    'Warehouse': warehouse,
                    'Unique_Id': unique_id,
                    'Part_Nos': pending_parts,
                    'Completed_Part_Nos': completed_audits  # Full data from Stock_Audit
                })

        return Response(final_data)
    
    elif request.method =='PATCH':
        try:
            unique_id = request.query_params.get('Unique_Id')
            emp_no = request.query_params.get('Emp_No')
            part_no = request.query_params.get('Part_No')
            Stock_Audit_Data = Stock_Audit.objects.get(Unique_Id=unique_id,Part_No=part_no,Emp_No=emp_no)
            data=request.data
            serializer = Stock_Audit_Serializer(Stock_Audit_Data,data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({"errors":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        

@api_view(['POST','GET','PATCH'])
def Stock_Audit_Assign_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        if 'Created_DateTime' not in data:
            data['Created_DateTime'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        serializer = Stock_Audit_Assign_Serializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
    elif request.method == 'GET':
        data=Stock_Audit_Assign.objects.all()
        serializer = Stock_Audit_Assign_Serializer(data,many=True)
        return Response(serializer.data,status=status.HTTP_200_OK)


@api_view(['GET'])
def OutStanding_Sales(request):
    if request.method == 'GET':
        type=request.query_params.get('Type')
        if type=='Customer':
            data=Opening_Balance_Sales.objects.all()
            serializer = Opening_Balance_Sales_Serializer(data,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        elif type =='Stock':
            data=Opening_Balance_Purcharse.objects.all()
            serializer = Opening_Balance_Purcharse_Serializer(data,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)


# @api_view(['GET'])
# def OutStanding_Sales(request):
#     if request.method == 'GET':
#         data=Opening_Balance_Sales.objects.all()
#         serializer = Opening_Balance_Sales_Serializer(data,many=True)
#         return Response(serializer.data,status=status.HTTP_200_OK)
    

@api_view(['GET'])
def Stock_Report_View(request):
    part_no_filter = request.GET.get("Part_No")
    unique_id_filter = request.GET.get("Unique_Id")

    if not unique_id_filter:
        # Default behavior: return list of unique Unique_Id and Date
        queryset = Stock_Audit.objects.all()

        if part_no_filter:
            queryset = queryset.filter(Part_No=part_no_filter)

        unique_list = queryset.values("Unique_Id", "Date", "Warehouse").distinct()

        return Response(unique_list, status=status.HTTP_200_OK)

    # Full report based on Unique_Id
    queryset = Stock_Audit.objects.filter(Unique_Id=unique_id_filter)


    if part_no_filter:
        queryset = queryset.filter(Part_No=part_no_filter)

    serializer = Stock_Audit_Serializer(queryset, many=True)

    grouped_data = {}

    for item in serializer.data:
        part_no = item["Part_No"]
        emp_no = item.get("Emp_No")
        emp_name = item.get("Emp_Name")
        item_qty = float(item.get("Qty", 0))

        if part_no not in grouped_data:
            grouped_data[part_no] = {
                "Part_No": part_no,
                "Part_Desc": item.get("Part_Desc"),
                "Date": item.get("Date"),
                "Warehouse": item.get("Warehouse"),
                "Total_Qty": item_qty,
                "Part_Qty_Guess": item.get("Part_Qty_Guess"),
                "Employees": {}
            }
        else:
            grouped_data[part_no]["Total_Qty"] += item_qty

        # Track per-employee quantity
        if emp_no in grouped_data[part_no]["Employees"]:
            grouped_data[part_no]["Employees"][emp_no]["Qty"] += item_qty
        else:
            grouped_data[part_no]["Employees"][emp_no] = {
                "Emp_No": emp_no,
                "Emp_Name": emp_name,
                "Qty": item_qty
            }

    result = []
    for data in grouped_data.values():
        employees_list = []
        for emp in data["Employees"].values():
            employees_list.append({
                "Emp_No": emp["Emp_No"],
                "Emp_Name": emp["Emp_Name"],
                "Qty": f"{emp['Qty']:.2f}"
            })

        result.append({
            "Part_No": data["Part_No"],
            "Part_Desc": data["Part_Desc"],
            "Date": data["Date"],
            "Warehouse": data["Warehouse"],
            "Qty": f"{data['Total_Qty']:.2f}",
            "Part_Qty_Guess": data["Part_Qty_Guess"],
            "Employees": employees_list
        })

    return Response(result, status=status.HTTP_200_OK)



from datetime import datetime
@api_view(['GET'])
def Profit_Amount(request):

    year = request.query_params.get('year')  
    financial_year = request.query_params.get('financial_year')  

    part_numbers = Direct_GRN.objects.values_list('Part_No', 'Describtion').distinct()

    result = []

    # Summary variables
    overall_purchase_amount = Decimal('0.00')
    overall_sale_amount = Decimal('0.00')
    overall_profit = Decimal('0.00')
    profit_part_count = 0
    loss_part_count = 0
    EPSILON = Decimal('0.005')  # threshold for zero rounding

    for part_no, desc in part_numbers:
        purchases_qs = Direct_GRN.objects.filter(Part_No=part_no)
        sales_qs = Invoice_Parts.objects.filter(item=part_no)

        # Filter by calendar year
        if year:
            purchases_qs = purchases_qs.filter(Date__year=year)
            sales_qs = sales_qs.filter(Document_Date__year=year)

        # Filter by financial year
        if financial_year:
            try:
                start_year, end_year = financial_year.split('-')
                start_date = datetime(int(start_year), 4, 1)
                end_date = datetime(int(end_year), 3, 31)
                purchases_qs = purchases_qs.filter(Date__range=(start_date, end_date))
                sales_qs = sales_qs.filter(Document_Date__range=(start_date, end_date))
            except Exception as e:
                continue  # invalid format

        purchases = list(
            purchases_qs.values('Taxable_Value', 'Quantity', 'Date', 'Document_No')
        )

        sales = list(
            sales_qs.values('Taxable_Value', 'Quantity', 'Document_Date', 'Invoice_Number')
        )

        if not sales:
            continue

        # FIFO queues
        purchase_queue = [
            {
                'unit_rate': Decimal(p['Taxable_Value']) / Decimal(p['Quantity']),
                'total_value': Decimal(p['Taxable_Value']),
                'qty': Decimal(p['Quantity']),
                'date': p['Date'],
                'doc_no': p.get('Document_No')  # <-- Added
            } for p in purchases if p['Quantity']
        ]

        sale_queue = [
            {
                'unit_rate': Decimal(s['Taxable_Value']) / Decimal(s['Quantity']),
                'total_value': Decimal(s['Taxable_Value']),
                'qty': Decimal(s['Quantity']),
                'date': s['Document_Date'],
                'invoice_no': s.get('Invoice_Number')  # <-- Added
            } for s in sales if s['Quantity']
        ]

        total_profit = Decimal('0.00')
        total_sale_qty = Decimal('0.00')
        total_sale_value = Decimal('0.00')
        total_purchase_value = Decimal('0.00')
        matched_qty = Decimal('0.00')

        transactions = []

        for sale in sale_queue:
            sale_qty = sale['qty']
            sale_rate = sale['unit_rate']
            sale_date = sale['date']
            total_sale_qty += sale_qty
            total_sale_value += sale['total_value']

            while sale_qty > 0 and purchase_queue:
                purchase = purchase_queue[0]
                purchase_qty = purchase['qty']
                purchase_rate = purchase['unit_rate']
                purchase_date = purchase['date']

                qty_matched = min(sale_qty, purchase_qty)
                purchase_amt = purchase_rate * qty_matched
                sale_amt = sale_rate * qty_matched
                profit = sale_amt - purchase_amt
                profit_percent = (profit / purchase_amt * 100) if purchase_amt != 0 else Decimal('0.00')

                # Margin formatting
                if profit > EPSILON:
                    profit_str = f"+{round(float(profit), 2)}"
                    profit_percent_str = f"+{round(float(profit_percent), 2)}%"
                elif profit < -EPSILON:
                    profit_str = f"-{abs(round(float(profit), 2))}"
                    profit_percent_str = f"-{abs(round(float(profit_percent), 2))}%"
                else:
                    profit_str = "0.0"
                    profit_percent_str = "0.0%"

                total_profit += profit
                total_purchase_value += purchase_amt
                matched_qty += qty_matched

                transactions.append({
                    'Date': str(purchase_date),
                    'Type': 'IN',
                    'Purchase_Amt': round(float(purchase_amt), 2),
                    'Sale_Amt': None,
                    'qty': float(qty_matched),
                    'Margin_Amount': None,
                    'Margin_Percentage': None,
                    'Document_No': purchase.get('doc_no'),  # <-- Added
                    'Invoice_No': None
                })

                transactions.append({
                    'Date': str(sale_date),
                    'Type': 'OUT',
                    'Purchase_Amt': None,
                    'Sale_Amt': round(float(sale_amt), 2),
                    'qty': float(qty_matched),
                    'Margin_Amount': profit_str,
                    'Margin_Percentage': profit_percent_str,
                    'Document_No': None,
                    'Invoice_No': sale.get('invoice_no')  # <-- Added
                })

                purchase['qty'] -= qty_matched
                sale_qty -= qty_matched
                if purchase['qty'] == 0:
                    purchase_queue.pop(0)

        avg_sale_rate = total_sale_value / total_sale_qty if total_sale_qty else Decimal('0.00')
        avg_purchase_rate = total_purchase_value / matched_qty if matched_qty else Decimal('0.00')

        # Count summary
        if total_profit > EPSILON:
            profit_part_count += 1
        elif total_profit < -EPSILON:
            loss_part_count += 1

        overall_purchase_amount += total_purchase_value
        overall_sale_amount += total_sale_value
        overall_profit += total_profit

        # Remaining purchase qty is the closing qty
        closing_qty = sum([p['qty'] for p in purchase_queue])

        result.append({
            'Part_No': part_no,
            'Part_Des': desc,
            'Total_Sold_Qty': float(total_sale_qty),
            'Avg_Purchase_Rate': float(avg_purchase_rate),
            'Avg_Sale_Rate': float(avg_sale_rate),
            'Purchase_Amount': round(float(total_purchase_value), 2),
            'Sale_Amount': round(float(total_sale_value), 2),
            'Profit': round(float(total_profit), 2),
            'Closing_Qty': float(closing_qty),
            'Single_Tran': transactions,
            'Purchase_Rates': [
                {
                    'Taxable_Value': float(p['Taxable_Value']),
                    'qty': float(p['Quantity']),
                    'Rate': round(float(Decimal(p['Taxable_Value']) / Decimal(p['Quantity'])), 2) if Decimal(p['Quantity']) != 0 else 0.0,
                    'date': p['Date']
                } for p in purchases
            ],
            'Sale_Rates': [
                {
                    'Taxable_Value': float(s['Taxable_Value']),
                    'qty': float(s['Quantity']),
                    'Rate': round(float(Decimal(s['Taxable_Value']) / Decimal(s['Quantity'])), 2) if Decimal(s['Quantity']) != 0 else 0.0,
                    'date': s['Document_Date']
                } for s in sales
            ],
        })

    overall_profit_percentage = (
        (overall_profit / overall_purchase_amount) * 100
        if overall_purchase_amount else Decimal('0.00')
    )

    # Pagination
    paginator = CustomPagination()
    paginated_result = paginator.paginate_queryset(result, request)
    paginated_response = paginator.get_paginated_response(paginated_result)

    paginated_response.data['summary'] = {
        "overall_Purchase_Amount": round(float(overall_purchase_amount), 2),
        "overall_Sale_Amount": round(float(overall_sale_amount), 2),
        "overall_Profit": round(float(overall_profit), 2),
        "overall_Profit_Percentage": round(float(overall_profit_percentage), 2),
        "Profit_Part_Count": profit_part_count,
        "Loss_Part_Count": loss_part_count,
        "Total_Parts": len(result)
    }

    return paginated_response



@api_view(['GET'])
def Lso_Invoice_Approval_Data_Get(request):
    lso_number = request.query_params.get('Lso_Number')
    if request.method == "GET":
        lso_data = Lso_Parent.objects.filter(Lso_Number=lso_number).values('Customer_Name', 'Customer_Code', 'Document_No', 'Document_Date', 'Lso_Number', 'Lso_Date', 'Division').first()
        if not lso_data:
            return Response({"error": "LSO not found"}, status=status.HTTP_404_NOT_FOUND)
        customer_name = lso_data['Customer_Name']
        division = lso_data['Division']
        total_amount = Lso_Parts.objects.filter(Lso_Number=lso_number).aggregate(total=Sum('Total_Amount'))['total'] or 0
        invoice_total_amount = Invoice_Parts.objects.filter(Lso_Number=lso_number).aggregate(total=Sum('Total_Amount'))['total'] or 0
        invoice_parents = Invoice_Parent.objects.filter(Customer_Name=customer_name, Division=division)
        invoice_numbers = invoice_parents.values_list('Invoice_Number', flat=True)
        total_invoice_amount_by_customer_division = Invoice_Parts.objects.filter(Invoice_Number__in=invoice_numbers).aggregate(total=Sum('Total_Amount'))['total'] or 0
        receipt_nos = Receipt_Parent_Bank.objects.filter(Division=division).values_list('Receipt_No', flat=True)
        receipt_amount_total = Receipt_Parts_Bank.objects.filter(Receipt_No__in=receipt_nos,Customer_Name=customer_name).aggregate(total=Sum('Amount'))['total'] or 0
        lso_data['Total_Outstanding_Amount'] = Decimal(str(total_invoice_amount_by_customer_division)) - receipt_amount_total
        lso_data['Total_Invoice_Amount'] = invoice_total_amount
        lso_data['Total_Amount'] = total_amount
        today = datetime.today().date()
        overdue_dates = invoice_parents.filter(Payment_Status__in=['Partial', 'Pending'],Invoice_Date__lt=today - timedelta(days=30)).values_list('Invoice_Date', flat=True)
        if overdue_dates:
            oldest_date = min(overdue_dates)
            due_days = (today - oldest_date).days
        else:
            due_days = 0
        lso_data['Due_Days'] = due_days
        return Response(lso_data, status=status.HTTP_200_OK)


@api_view(['POST','GET','PATCH'])
def Lso_Invoice_Approval_Post(request):
    if request.method == 'POST':
        serializer = LsoInvoiceApprovalSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data,status=status.HTTP_201_CREATED)
        else:
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        
    elif request.method == "GET":
        approval_id = request.query_params.get('Approval_Id')
        if approval_id and approval_id.strip() != 'null':
            LsoInvoiceApprovalData = Lso_Invoice_Approval.objects.get(Lso_Invoice_Approval_Id=approval_id)
            serializer = LsoInvoiceApprovalSerializer(LsoInvoiceApprovalData)
            response_data = serializer.data
            if LsoInvoiceApprovalData.Level_Status is True:
                response_data['approvers'] = [1,2]
            else:
                response_data['approvers'] = [1]
            if LsoInvoiceApprovalData.Level1_Status == "Approved" and LsoInvoiceApprovalData.Level_Status is True:
                response_data['currentApprovalLevel']=2
                return Response(response_data,status=status.HTTP_200_OK)
            elif LsoInvoiceApprovalData.Level1_Status is None:
                response_data['currentApprovalLevel']=1
                return Response(response_data,status=status.HTTP_200_OK)
            return Response(response_data,status=status.HTTP_200_OK)
        else:
            level =  request.query_params.get('Level')
            emp_no = request.query_params.get('Emp_No')
            if level == "1":
                LsoInvoiceApprovalData = Lso_Invoice_Approval.objects.filter(Level1_EmpNo=emp_no)
                serializer = LsoInvoiceApprovalSerializer(LsoInvoiceApprovalData,many=True)
                return Response(serializer.data,status=status.HTTP_200_OK)
            elif level == "2":
                LsoInvoiceApprovalData = Lso_Invoice_Approval.objects.filter(Level2_EmpNo=emp_no,Level_Status=True,Level1_Status="Approved")
                serializer = LsoInvoiceApprovalSerializer(LsoInvoiceApprovalData,many=True)
                return Response(serializer.data,status=status.HTTP_200_OK)
    elif request.method == "PATCH":
        approval_id = request.query_params.get('Approval_Id')
        if approval_id and approval_id.strip() != 'null':
            LsoInvoiceApprovalData = Lso_Invoice_Approval.objects.get(Lso_Invoice_Approval_Id=approval_id)
            serializer = LsoInvoiceApprovalSerializer(LsoInvoiceApprovalData, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET'])
def Lso_Invoice_Approved_Get(request):
    emp_no = request.query_params.get('Emp_No')
    lso_no = request.query_params.get('Lso_No')
    if emp_no and emp_no.strip() != 'null' and lso_no and lso_no.strip() != 'null':
        try:
            LsoInvoiceApprovalData = Lso_Invoice_Approval.objects.filter(Created_By_Employee=emp_no,Lso_Number=lso_no)
            serializer = LsoInvoiceApprovalSerializer(LsoInvoiceApprovalData,many=True)
            return Response(serializer.data,status=status.HTTP_200_OK)
        except Exception as e:
            return Response({"error":str(e)},status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','PATCH','POST'])
def Master_Lso_Limit_Levels_Views(request):
    if request.method == "GET":
        try:
            MasterLsoLimitLevelsData = Master_Lso_Limit_Levels.objects.all()
            serializer1 = MasterLsoLimitLevelsSerializer(MasterLsoLimitLevelsData, many=True)
            Emp_data = office_details_emp.objects.values('Emp_No', 'Emp_Name').exclude(Employee_Status="In Active")
            emp_name_dict = dict(office_details_emp.objects.exclude(Employee_Status="In Active").values_list('Emp_No', 'Emp_Name'))
            for item in serializer1.data:
                levels = item.get('Levels', {})
                level1_emp_no = levels.get('Level1')
                level2_emp_no = levels.get('Level2')
                levels['Level1_Name'] = emp_name_dict.get(str(level1_emp_no), "") if level1_emp_no else ""
                levels['Level2_Name'] = emp_name_dict.get(str(level2_emp_no), "") if level2_emp_no else ""
                item['Levels'] = levels
            return Response({'Master_Lso_Data': serializer1.data, 'Emp_Drop': Emp_data}, status=status.HTTP_200_OK)
        except Exception as e:
            return Response({'Error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
    elif request.method == "PATCH":
        branch = request.query_params.get('Branch')
        division = request.query_params.get('Division')
        try:
            MasterLsoLimitLevelsData = Master_Lso_Limit_Levels.objects.get(Branch=branch,Division=division)
            serializer = MasterLsoLimitLevelsSerializer(MasterLsoLimitLevelsData,data=request.data,partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_200_OK)
            else:
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'POST':
        try:
            serializer = MasterLsoLimitLevelsSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data,status=status.HTTP_201_CREATED)
            else:
                return Response(serializer.errors,status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            return Response({'Error':str(e)},status=status.HTTP_400_BAD_REQUEST)


@api_view(['POST'])
def Excel_openingbalance_purchase_import(request):
    if request.method == 'POST':
        if 'File' in request.FILES:
            uploaded_file = request.FILES['File']
            if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
                success, message = import_opening_purchase(uploaded_file)
                if success:
                    return Response({'message': message})
                else:
                    return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
            else:
                return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)



# @api_view(['GET','POST'])
# def Get_Group_Code(request):
#     pan = request.query_params.get('Pan')
#     if request.method == "GET":
#         try:
#             MasterGroupCodeDate=Master_Group_Code.objects.filter(Pan_Number=pan).values('Group_Code','Group_Customer_Name')
#             return Response(MasterGroupCodeDate,status=status.HTTP_200_OK)
#         except Exception as e:
#                 return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST)
#     elif request.method == "POST":
#         serializer = MasterGroupCodeSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

@api_view(['GET','POST'])
def Get_Group_Code(request):
    pan = request.query_params.get('Pan')
    if request.method == "GET":
        if pan and pan.strip() != 'null':
            try:
                MasterGroupCodeDate=Master_Group_Code.objects.filter(Pan_Number=pan).values('Group_Code','Group_Customer_Name')
                return Response(MasterGroupCodeDate,status=status.HTTP_200_OK)
            except Exception as e:
                    return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST)
        else:
            try:
                MasterGroupCodeData = Master_Group_Code.objects.all()
                paginator = CustomPagination()
                paginated_queryset = paginator.paginate_queryset(MasterGroupCodeData, request)
                serializer1 = MasterGroupCodeSerializer(paginated_queryset, many=True)
                MasterCustomerBillingData = Master_Customer_Billing.objects.filter(Q(Group_Code__isnull=True) | Q(Group_Code=''),Q(Group_Name__isnull=True) | Q(Group_Name='')).values('pan_number','Customer_Name','Address1','City','District','State','Pin_Code')
                paginated_response = paginator.get_paginated_response(serializer1.data)
                paginated_response.data['missing_data'] = MasterCustomerBillingData
                return paginated_response
            except Exception as e:
                    return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST) 
    elif request.method == "POST":
        serializer = MasterGroupCodeSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['POST'])
def master_group_code_excel_file(request):
    if request.method == 'POST' and 'mas_group_code_file' in request.FILES:
        uploaded_file = request.FILES['mas_group_code_file']
        if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
            success, message = import_master_group_data_excel(uploaded_file)
        else:
            return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        
        if success:
            return Response({'message': message})
        else:
            return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
    else:
        return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)


from calendar import month_abbr
from django.db.models.functions import ExtractMonth
@api_view(['GET'])
def Quotation_Lso_Report(request):
    document_no = request.query_params.get('Document_No')
    division = request.query_params.get('Division')
    start_date = request.query_params.get('Start_Date')
    end_date = request.query_params.get('End_Date')
    year = request.query_params.get('Year')
    emp_no = request.query_params.get("Emp_No")
    statuses = request.query_params.get("Statuses")
    documents = []
    year_summary = []
    division_data = []

    if emp_no:
        try:
            permission = permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Quotes Report"
            ).first()

            if permission and permission.All_View:
                division_data = list(
                    Master_Company_Division.objects.values_list('Company_Division', flat=True)
                )
            else:
                divisions_str = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Division', flat=True).first()
                if divisions_str:
                    division_data = [d.strip() for d in divisions_str.split(',') if d.strip()]
                else:
                    division_data = []
        except Exception as e:
            return Response({"error": f"Permission check error: {e}"}, status=status.HTTP_400_BAD_REQUEST)
    if document_no and document_no.lower() != 'null':
        try:
            quotation_data = Parent_Quotation.objects.filter(Document_No=document_no).values(
                'Document_No', 'Customer_Name', 'Created_By_Emp_No', 'Sales_Executive', 'Document_Date', 'Lso_Status',
                'Customer_Name', 'Customer_Code', 'Customer_Email', 'Customer_Mobile_Number', 'Customer_Address',
                'Customer_City', 'Customer_Pin_Code', 'Customer_State', 'Customer_Gst', 'Consignee_Customer_Name',
                'Consignee_Customer_Code', 'Consignee_Email', 'Consignee_Mobile_Number', 'Consignee_Address',
                'Consignee_City', 'Consignee_Pin_Code', 'Consignee_State', 'Consignee_Gst'
            ).first()
            if quotation_data:
                emp_no = quotation_data.get('Created_By_Emp_No')
                emp_name = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Emp_Name', flat=True).first()
                quotation_data['Created_By_Emp_Name'] = emp_name or ''
                total_amount = Parts_Parent.objects.filter(Document_No=document_no).aggregate(total=Sum('Total_Amount'))['total'] or 0
                parts_data = Parts_Parent.objects.filter(Document_No=document_no).values(
                    'item', 'Part_Desc', 'Quantity', 'Rate', 'Taxable_Value', 'Tax_Amount', 'Total_Amount', 'Serial_No'
                )
                quotation_data['Amount'] = total_amount
                quotation_data['View_Data'] = {
                    "Customer_Name": quotation_data.pop('Customer_Name', ''),
                    "Customer_Email": quotation_data.pop('Customer_Email', ''),
                    "Customer_Contact_Number": quotation_data.pop('Customer_Mobile_Number', ''),
                    "Customer_ID": quotation_data.pop('Customer_Code', ''),
                    "Customer_Address": quotation_data.pop('Customer_Address', ''),
                    "Customer_City": quotation_data.pop('Customer_City', ''),
                    "Customer_Pin_Code": quotation_data.pop('Customer_Pin_Code', ''),
                    "Customer_State": quotation_data.pop('Customer_State', ''),
                    "Customer_Gst": quotation_data.pop('Customer_Gst', ''),
                    "Consignee_Customer_Name": quotation_data.pop('Consignee_Customer_Name', ''),
                    "Consignee_Customer_Code": quotation_data.pop('Consignee_Customer_Code', ''),
                    "Consignee_Email": quotation_data.pop('Consignee_Email', ''),
                    "Consignee_Contact_Number": quotation_data.pop('Consignee_Mobile_Number', ''),
                    "Consignee_ID": quotation_data.pop('Consignee_Customer_Code', ''),
                    "Consignee_Address": quotation_data.pop('Consignee_Address', ''),
                    "Consignee_City": quotation_data.pop('Consignee_City', ''),
                    "Consignee_Pin_Code": quotation_data.pop('Consignee_Pin_Code', ''),
                    "Consignee_State": quotation_data.pop('Consignee_State', ''),
                    "Consignee_Gst": quotation_data.pop('Consignee_Gst', '')
                }
                quotation_data['Parts_Data'] = []
                for part in parts_data:
                    serial_no = part.get('Serial_No')
                    part_quantity = part.get('Quantity') or 0
                    lso_quantity = Lso_Parts.objects.filter(Serial_No=serial_no).aggregate(total=Sum('Quantity'))['total'] or 0
                    diff = part_quantity - lso_quantity
                    if diff == part_quantity:
                        status_val = "Pending"
                    elif diff == 0:
                        status_val = "Complete"
                    else:
                        status_val = "Partial"
                    quotation_data['Parts_Data'].append({
                        "Part": part.get('item', ''),
                        "Part_Description": part.get('Part_Desc', ''),
                        "Quantity": part.get('Quantity', ''),
                        "Rate": part.get('Rate', ''),
                        "Taxable_Value": part.get('Taxable_Value', ''),
                        "Tax_Amount": part.get('Tax_Amount', ''),
                        "Total_Amount": part.get('Total_Amount', ''),
                        "Serial_No": part.get('Serial_No', ''),
                        "Status": status_val
                    })
                documents = [quotation_data]
            else:
                documents = []
        except Exception as e:
            return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST)
    elif division and division.lower() != 'null':
        try:
            division_list = [d.strip() for d in division.split(',') if d.strip()]
            statuses_list = [s.strip() for s in statuses.split(',') if s.strip()]
            quotations = Parent_Quotation.objects.filter(Division__in=division_list)
            if start_date and end_date and statuses and start_date.lower() != 'null' and end_date.lower() != 'null' and statuses.lower() != 'null':
                quotations = quotations.filter(Document_Date__range=[start_date, end_date],Lso_Status__in=statuses_list)
            elif start_date and end_date and start_date.lower() != 'null' and end_date.lower() != 'null':
                quotations = quotations.filter(Document_Date__range=[start_date, end_date])
            elif statuses and statuses.lower() != 'null':
                quotations = quotations.filter(Lso_Status__in=statuses_list)
            quotations = quotations.values(
                'Document_No', 'Customer_Name', 'Created_By_Emp_No', 'Sales_Executive', 'Document_Date', 'Lso_Status',
                'Customer_Name', 'Customer_Code', 'Customer_Email', 'Customer_Mobile_Number', 'Customer_Address',
                'Customer_City', 'Customer_Pin_Code', 'Customer_State', 'Customer_Gst', 'Consignee_Customer_Name',
                'Consignee_Customer_Code', 'Consignee_Email', 'Consignee_Mobile_Number', 'Consignee_Address',
                'Consignee_City', 'Consignee_Pin_Code', 'Consignee_State', 'Consignee_Gst'
            )
            result = []
            lso_status_count = {'Complete': 0, 'Partial': 0, 'Pending': 0}
            for quotation in quotations:
                statuse = quotation.get('Lso_Status')
                if statuse in lso_status_count:
                    lso_status_count[statuse] += 1
                emp_no = quotation.get('Created_By_Emp_No')
                emp_name = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Emp_Name', flat=True).first()
                quotation['Created_By_Emp_Name'] = emp_name or ''
                document_no = quotation['Document_No']
                total_amount = Parts_Parent.objects.filter(Document_No=document_no).aggregate(total=Sum('Total_Amount'))['total'] or 0
                parts_data = Parts_Parent.objects.filter(Document_No=document_no).values(
                    'item', 'Part_Desc', 'Quantity', 'Rate', 'Taxable_Value', 'Tax_Amount', 'Total_Amount', 'Serial_No'
                )
                quotation['Amount'] = total_amount
                quotation['View_Data'] = {
                    "Customer_Name": quotation.pop('Customer_Name', ''),
                    "Customer_Email": quotation.pop('Customer_Email', ''),
                    "Customer_Contact_Number": quotation.pop('Customer_Mobile_Number', ''),
                    "Customer_ID": quotation.pop('Customer_Code', ''),
                    "Customer_Address": quotation.pop('Customer_Address', ''),
                    "Customer_City": quotation.pop('Customer_City', ''),
                    "Customer_Pin_Code": quotation.pop('Customer_Pin_Code', ''),
                    "Customer_State": quotation.pop('Customer_State', ''),
                    "Customer_Gst": quotation.pop('Customer_Gst', ''),
                    "Consignee_Customer_Name": quotation.pop('Consignee_Customer_Name', ''),
                    "Consignee_Customer_Code": quotation.pop('Consignee_Customer_Code', ''),
                    "Consignee_Email": quotation.pop('Consignee_Email', ''),
                    "Consignee_Contact_Number": quotation.pop('Consignee_Mobile_Number', ''),
                    "Consignee_ID": quotation.pop('Consignee_Customer_Code', ''),
                    "Consignee_Address": quotation.pop('Consignee_Address', ''),
                    "Consignee_City": quotation.pop('Consignee_City', ''),
                    "Consignee_Pin_Code": quotation.pop('Consignee_Pin_Code', ''),
                    "Consignee_State": quotation.pop('Consignee_State', ''),
                    "Consignee_Gst": quotation.pop('Consignee_Gst', '')
                }
                quotation['Parts_Data'] = []
                for part in parts_data:
                    serial_no = part.get('Serial_No')
                    part_quantity = part.get('Quantity') or 0
                    lso_quantity = Lso_Parts.objects.filter(Serial_No=serial_no).aggregate(total=Sum('Quantity'))['total'] or 0
                    diff = part_quantity - lso_quantity
                    if diff == part_quantity:
                        status_val = "Pending"
                    elif diff == 0:
                        status_val = "Complete"
                    else:
                        status_val = "Partial"
                    quotation['Parts_Data'].append({
                        "Part": part.get('item', ''),
                        "Part_Description": part.get('Part_Desc', ''),
                        "Quantity": part.get('Quantity', ''),
                        "Rate": part.get('Rate', ''),
                        "Taxable_Value": part.get('Taxable_Value', ''),
                        "Tax_Amount": part.get('Tax_Amount', ''),
                        "Total_Amount": part.get('Total_Amount', ''),
                        "Serial_No": part.get('Serial_No', ''),
                        "Status": status_val
                    })
                result.append(quotation)
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(result, request)
            documents = paginated_queryset
            # documents = result
        except Exception as e:
            return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST)
    else:
        documents = []
    if year and year.lower() != 'null':
        try:
            year_int = int(year)
            division_list = [d.strip() for d in division.split(',')] if division else []
            parent_quotations = Parent_Quotation.objects.filter(Division__in=division_list, Document_Date__year=year_int)
            document_nos = parent_quotations.values_list('Document_No', flat=True)
            year_data = Parts_Parent.objects.filter(Document_No__in=document_nos).annotate(
                month=ExtractMonth('Document_Date')
            ).values('month').annotate(
                total_quantity=Sum('Quantity'),
                total_value=Sum('Total_Amount')
            ).order_by('month')
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            monthly_summary_dict = {entry['month']: {'quantity': entry['total_quantity'], 'value': entry['total_value']} for entry in year_data}
            monthly_summary = []
            for month_index in range(1, 13):
                quantity = monthly_summary_dict.get(month_index, {}).get('quantity', 0) or 0
                value = monthly_summary_dict.get(month_index, {}).get('value', 0) or 0
                monthly_summary.append({'name': month_names[month_index - 1], 'quantity': quantity, 'value': value})
            year_summary = monthly_summary
        except Exception:
            year_summary = []
    response_data = {
        "Documents": documents,
        "Year_Summary": year_summary,
        "Status_Count": lso_status_count,
        "divisions":division_data
    }
    return Response(response_data)





from calendar import month_abbr
from django.db.models.functions import ExtractMonth
@api_view(['GET'])
def Lso_Invoice_Report(request):
    lso_number = request.query_params.get('Lso_Number')
    division = request.query_params.get('Division')
    start_date = request.query_params.get('Start_Date')
    end_date = request.query_params.get('End_Date')
    year = request.query_params.get('Year')
    emp_no = request.query_params.get("Emp_No")
    statuses = request.query_params.get("Statuses")
    documents = []
    year_summary = []
    division_data = []

    if emp_no:
        try:
            permission = permissions_on_the_methods.objects.filter(Emp_No=emp_no, Screen_Name="Quotes Report").first()
            if permission and permission.All_View:
                division_data = list(Master_Company_Division.objects.values_list('Company_Division', flat=True))
            else:
                divisions_str = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Division', flat=True).first()
                if divisions_str:
                    division_data = [d.strip() for d in divisions_str.split(',') if d.strip()]
                else:
                    division_data = []
        except Exception as e:
            return Response({"error": f"Permission check error: {e}"}, status=status.HTTP_400_BAD_REQUEST)
    if lso_number and lso_number.lower() != 'null':
        try:
            lso_data = Lso_Parent.objects.filter(Lso_Number=lso_number).values(
                'Lso_Number', 'Customer_Name', 'Created_By_Emp_No', 'Sales_Executive', 'Lso_Date', 'Invoice_Status',
                'Customer_Name', 'Customer_Code', 'Customer_Email', 'Customer_Mobile_Number', 'Customer_Address',
                'Customer_City', 'Customer_Pin_Code', 'Customer_State', 'Customer_Gst', 'Consignee_Customer_Name',
                'Consignee_Customer_Code', 'Consignee_Email', 'Consignee_Mobile_Number', 'Consignee_Address',
                'Consignee_City', 'Consignee_Pin_Code', 'Consignee_State', 'Consignee_Gst'
            ).first()
            if lso_data:
                emp_no = lso_data.get('Created_By_Emp_No')
                emp_name = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Emp_Name', flat=True).first()
                lso_data['Created_By_Emp_Name'] = emp_name or ''
                total_amount = Lso_Parts.objects.filter(Lso_Number=lso_number).aggregate(total=Sum('Total_Amount'))['total'] or 0
                parts_data = Lso_Parts.objects.filter(Lso_Number=lso_number).values(
                    'item', 'Part_Desc', 'Quantity', 'Rate', 'Taxable_Value', 'Tax_Amount', 'Total_Amount', 'Lso_Serial_No'
                )
                lso_data['Amount'] = total_amount
                lso_data['View_Data'] = {
                    "Customer_Name": lso_data.pop('Customer_Name', ''),
                    "Customer_Email": lso_data.pop('Customer_Email', ''),
                    "Customer_Contact_Number": lso_data.pop('Customer_Mobile_Number', ''),
                    "Customer_ID": lso_data.pop('Customer_Code', ''),
                    "Customer_Address": lso_data.pop('Customer_Address', ''),
                    "Customer_City": lso_data.pop('Customer_City', ''),
                    "Customer_Pin_Code": lso_data.pop('Customer_Pin_Code', ''),
                    "Customer_State": lso_data.pop('Customer_State', ''),
                    "Customer_Gst": lso_data.pop('Customer_Gst', ''),
                    "Consignee_Customer_Name": lso_data.pop('Consignee_Customer_Name', ''),
                    "Consignee_Customer_Code": lso_data.pop('Consignee_Customer_Code', ''),
                    "Consignee_Email": lso_data.pop('Consignee_Email', ''),
                    "Consignee_Contact_Number": lso_data.pop('Consignee_Mobile_Number', ''),
                    "Consignee_ID": lso_data.pop('Consignee_Customer_Code', ''),
                    "Consignee_Address": lso_data.pop('Consignee_Address', ''),
                    "Consignee_City": lso_data.pop('Consignee_City', ''),
                    "Consignee_Pin_Code": lso_data.pop('Consignee_Pin_Code', ''),
                    "Consignee_State": lso_data.pop('Consignee_State', ''),
                    "Consignee_Gst": lso_data.pop('Consignee_Gst', '')
                }
                lso_data['Parts_Data'] = []
                for part in parts_data:
                    lso_serial_no = part.get('Lso_Serial_No')
                    part_quantity = part.get('Quantity') or 0
                    invoice_quantity = Invoice_Parts.objects.filter(Lso_Serial_No=lso_serial_no).aggregate(total=Sum('Quantity'))['total'] or 0
                    diff = part_quantity - invoice_quantity
                    if diff == part_quantity:
                        status_val = "Pending"
                    elif diff == 0:
                        status_val = "Complete"
                    else:
                        status_val = "Partial"
                    lso_data['Parts_Data'].append({
                        "Part": part.get('item', ''),
                        "Part_Description": part.get('Part_Desc', ''),
                        "Quantity": part.get('Quantity', ''),
                        "Rate": part.get('Rate', ''),
                        "Taxable_Value": part.get('Taxable_Value', ''),
                        "Tax_Amount": part.get('Tax_Amount', ''),
                        "Total_Amount": part.get('Total_Amount', ''),
                        "Lso_Serial_No": part.get('Lso_Serial_No', ''),
                        "Status": status_val
                    })
                documents = [lso_data]
            else:
                documents = []
        except Exception as e:
            return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST)
    elif division and division.lower() != 'null':
        try:
            division_list = [d.strip() for d in division.split(',') if d.strip()]
            statuses_list = [s.strip() for s in statuses.split(',') if s.strip()]
            lsos = Lso_Parent.objects.filter(Division__in=division_list)
            if start_date and end_date and statuses and start_date.lower() != 'null' and end_date.lower() != 'null' and statuses.lower() != 'null':
                lsos = lsos.filter(Lso_Date__range=[start_date, end_date],Invoice_Status__in=statuses_list)
            elif start_date and end_date and start_date.lower() != 'null' and end_date.lower() != 'null':
                lsos = lsos.filter(Lso_Date__range=[start_date, end_date])
            elif statuses and statuses.lower() != 'null':
                lsos = lsos.filter(Invoice_Status__in=statuses_list)
            lsos = lsos.values(
                'Lso_Number', 'Customer_Name', 'Created_By_Emp_No', 'Sales_Executive', 'Lso_Date', 'Invoice_Status',
                'Customer_Name', 'Customer_Code', 'Customer_Email', 'Customer_Mobile_Number', 'Customer_Address',
                'Customer_City', 'Customer_Pin_Code', 'Customer_State', 'Customer_Gst', 'Consignee_Customer_Name',
                'Consignee_Customer_Code', 'Consignee_Email', 'Consignee_Mobile_Number', 'Consignee_Address',
                'Consignee_City', 'Consignee_Pin_Code', 'Consignee_State', 'Consignee_Gst'
            )
            result = []
            invoice_status_count = {'Complete': 0, 'Partial': 0, 'Pending': 0}
            for lso in lsos:
                statuse = lso.get('Invoice_Status')
                if statuse in invoice_status_count:
                    invoice_status_count[statuse] += 1
                emp_no = lso.get('Created_By_Emp_No')
                emp_name = office_details_emp.objects.filter(Emp_No=emp_no).values_list('Emp_Name', flat=True).first()
                lso['Created_By_Emp_Name'] = emp_name or ''
                lso_number = lso['Lso_Number']
                total_amount = Lso_Parts.objects.filter(Lso_Number=lso_number).aggregate(total=Sum('Total_Amount'))['total'] or 0
                parts_data = Lso_Parts.objects.filter(Lso_Number=lso_number).values(
                    'item', 'Part_Desc', 'Quantity', 'Rate', 'Taxable_Value', 'Tax_Amount', 'Total_Amount', 'Lso_Serial_No'
                )
                lso['Amount'] = total_amount
                lso['View_Data'] = {
                    "Customer_Name": lso.pop('Customer_Name', ''),
                    "Customer_Email": lso.pop('Customer_Email', ''),
                    "Customer_Contact_Number": lso.pop('Customer_Mobile_Number', ''),
                    "Customer_ID": lso.pop('Customer_Code', ''),
                    "Customer_Address": lso.pop('Customer_Address', ''),
                    "Customer_City": lso.pop('Customer_City', ''),
                    "Customer_Pin_Code": lso.pop('Customer_Pin_Code', ''),
                    "Customer_State": lso.pop('Customer_State', ''),
                    "Customer_Gst": lso.pop('Customer_Gst', ''),
                    "Consignee_Customer_Name": lso.pop('Consignee_Customer_Name', ''),
                    "Consignee_Customer_Code": lso.pop('Consignee_Customer_Code', ''),
                    "Consignee_Email": lso.pop('Consignee_Email', ''),
                    "Consignee_Contact_Number": lso.pop('Consignee_Mobile_Number', ''),
                    "Consignee_ID": lso.pop('Consignee_Customer_Code', ''),
                    "Consignee_Address": lso.pop('Consignee_Address', ''),
                    "Consignee_City": lso.pop('Consignee_City', ''),
                    "Consignee_Pin_Code": lso.pop('Consignee_Pin_Code', ''),
                    "Consignee_State": lso.pop('Consignee_State', ''),
                    "Consignee_Gst": lso.pop('Consignee_Gst', '')
                }
                lso['Parts_Data'] = []
                for part in parts_data:
                    lso_serial_no = part.get('Lso_Serial_No')
                    part_quantity = part.get('Quantity') or 0
                    invoice_quantity = Invoice_Parts.objects.filter(Lso_Serial_No=lso_serial_no).aggregate(total=Sum('Quantity'))['total'] or 0
                    diff = part_quantity - invoice_quantity
                    if diff == part_quantity:
                        status_val = "Pending"
                    elif diff == 0:
                        status_val = "Complete"
                    else:
                        status_val = "Partial"
                    lso['Parts_Data'].append({
                        "Part": part.get('item', ''),
                        "Part_Description": part.get('Part_Desc', ''),
                        "Quantity": part.get('Quantity', ''),
                        "Rate": part.get('Rate', ''),
                        "Taxable_Value": part.get('Taxable_Value', ''),
                        "Tax_Amount": part.get('Tax_Amount', ''),
                        "Total_Amount": part.get('Total_Amount', ''),
                        "Serial_No": part.get('Lso_Serial_No', ''),
                        "Status": status_val
                    })
                result.append(lso)
            paginator = CustomPagination()
            paginated_queryset = paginator.paginate_queryset(result, request)
            documents = paginated_queryset
            # documents = result
        except Exception as e:
            return Response({"error": f"Error {e}"}, status=status.HTTP_400_BAD_REQUEST)
    else:
        documents = []
    if year and year.lower() != 'null':
        try:
            year_int = int(year)
            division_list = [d.strip() for d in division.split(',')] if division else []
            lso_parents = Lso_Parent.objects.filter(Division__in=division_list, Lso_Date__year=year_int)
            month_data = lso_parents.annotate(month=ExtractMonth('Lso_Date')).values('month', 'Lso_Number')
            month_summary = {}
            month_lso_map = {}
            for entry in month_data:
                month = entry['month']
                lso_no = entry['Lso_Number']
                month_lso_map.setdefault(month, set()).add(lso_no)
            for month, lso_nos in month_lso_map.items():
                parts = Lso_Parts.objects.filter(Lso_Number__in=lso_nos).aggregate(total_quantity=Sum('Quantity'), total_value=Sum('Total_Amount'))
                month_summary[month] = {'quantity': parts['total_quantity'] or 0, 'value': parts['total_value'] or 0}
            month_names = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
            monthly_summary = []
            for month_index in range(1, 13):
                quantity = month_summary.get(month_index, {}).get('quantity', 0)
                value = month_summary.get(month_index, {}).get('value', 0)
                monthly_summary.append({'name': month_names[month_index - 1], 'quantity': quantity, 'value': value})
            year_summary = monthly_summary
        except Exception:
            year_summary = []
    response_data = {
        "Documents": documents,
        "Year_Summary": year_summary,
        "Status_Count": invoice_status_count,
        "divisions":division_data
    }
    return Response(response_data)


@api_view(['POST'])
def quotation_excel_file(request):
    if request.method == 'POST' and 'Quotation_Data' in request.FILES:
        uploaded_file = request.FILES['Quotation_Data']
        if uploaded_file.name.endswith('.xls') or uploaded_file.name.endswith('.xlsx'):
            success, message = import_quotation_excel(uploaded_file)
        else:
            return Response({'error': 'Unsupported file format'}, status=status.HTTP_400_BAD_REQUEST)
        
        if success:
            return Response({'message': message})
        else:
            return Response({'error': message}, status=status.HTTP_400_BAD_REQUEST)
    else:
        return Response({'error': 'No file provided'}, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET','POST','PATCH'])
def Purchase_Return_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        line_items = data.pop("Line_Items", [])

        if not line_items:
            return Response({"error": "Line_Items is required."}, status=status.HTTP_400_BAD_REQUEST)

        today = now().strftime('%Y%m%d')
        prefix = f"PR-{today}-"
        count_today = Purchase_Return.objects.filter(Document_No__startswith=prefix).count() + 1
        document_no = f"{prefix}{str(count_today).zfill(3)}"

        created_items = []

        for item in line_items:
            grn_data = {
                **data,
                **item,
                "Document_No": document_no,
                "Created_AT":timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            serializer = Purchase_Return_Serializer(data=grn_data)
            if serializer.is_valid():
                serializer.save()
                created_items.append(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "Document_No": document_no,
            "created_records": created_items
        }, status=status.HTTP_201_CREATED)

    elif request.method == 'GET':
        document_no = request.query_params.get("Document_No") 
        division=request.query_params.get('Division')  
        branch=request.query_params.get('Branch')  
        voucher_type=request.query_params.get('Voucher_Type')  
        document_no = request.query_params.get("Document_No")  
        
        if document_no:
            grns = Purchase_Return.objects.filter(Document_No=document_no)
            grouped_data = defaultdict(list)

            for grn in grns:
                grouped_data[grn.Document_No].append(grn)

            result = []

            for doc_no, grn_list in grouped_data.items():
                first = grn_list[0]  
                header = {
                    "Document_No": doc_no,
                    "Date": first.Date,
                    "Vendor": first.Vendor,
                    "Branch": first.Branch,
                    "Cost_Center": first.Cost_Center,
                    "Warehouse": first.Warehouse,
                    "Narration": first.Narration,
                    "Payment_Terms": first.Payment_Terms,
                    "Mode_Of_Transport": first.Mode_Of_Transport,
                    "CDOC_Po_Rel": first.CDOC_Po_Rel,
                    "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
                    "Division": first.Division,
                    "Suppiler_Details": first.Suppiler_Details,
                    "Attachment": first.Attachment.url if first.Attachment else None,
                    "IS_IGST": first.IS_IGST,
                    "Place_Of_Supply": first.Place_Of_Supply,
                    "Preferred_Transport": first.Preferred_Transport,
                    "Delivery_Terms": first.Delivery_Terms,
                    "Terms_Conditions": first.Terms_Conditions,
                    "LR_Date": first.LR_Date,
                    "LR_No": first.LR_No,
                    "Invoice_No": first.Invoice_No,
                    "Invoice_Date": first.Invoice_Date,
                    "Vocher_Type": first.Vocher_Type,
                    "Created_By": first.Created_By,
                    "Created_AT": first.Created_AT,
                    "Grn_Document_No": first.Grn_Document_No,
                }

                line_items = []
                for r in grn_list:
                    line_items.append({
                        "id": r.id,
                        "Bin": r.Bin,
                        "Part_No": r.Part_No,
                        "Describtion": r.Describtion,
                        "CSI_Code": r.CSI_Code,
                        "MOQ": r.MOQ,
                        "Quantity": r.Quantity,
                        "Link": r.Link,
                        "Rate": r.Rate,
                        "Gross": r.Gross,
                        "Discount": r.Discount,
                        "Discount_Type": r.Discount_Type,
                        "Freight": r.Freight,
                        "CGST": r.CGST,
                        "SGST": r.SGST,
                        "IGST": r.IGST,
                        "Taxable_Value": r.Taxable_Value,
                        "Total_Amount": r.Total_Amount,
                        "Remarks": r.Remarks,
                        "Type_Of_Purchase": r.Type_Of_Purchase,
                        "Line_Item_Id": r.Line_Item_Id
                    })

                header["Line_Items"] = line_items
                result.append(header)

            return Response(result)
        elif division and branch:
            grns = (
                Purchase_Return.objects.filter(
                    Division=division,
                    Branch=branch
                )
                .values('Document_No', 'Date', 'Vendor', 'Branch', 'Invoice_No')
                .annotate(Total_Amount=Sum('Total_Amount'))
                .order_by('-Document_No')  
            )

            return Response(list(grns)) 

    elif request.method == 'PATCH':
        document_no = request.query_params.get('Document_No')
        line_item_id = request.query_params.get('Line_Item_Id')
        if document_no:
            grns = Purchase_Return.objects.filter(Document_No=document_no)
            if not grns.exists():
                return Response({'error': 'No Purchase_Return entries found'}, status=status.HTTP_404_NOT_FOUND)

            errors = []

            for grn in grns:
                old_data = {field: getattr(grn, field) for field in request.data.keys() if hasattr(grn, field)}
                serializer = Purchase_Return_Serializer(grn, data=request.data, partial=True)

                if serializer.is_valid():
                    serializer.save()

                    changes = []
                    for field in request.data.keys():
                        old = old_data.get(field)
                        new = request.data.get(field)
                        if old != new:
                            changes.append(f"{field}: '{old}' → '{new}'")

                    if changes:
                        timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                        changes_text = "; ".join(changes)
                        timeline_entry = f"{{Updated on {timestamp}, changes: {changes_text}}}"

                        if grn.Timeline:
                            grn.Timeline = grn.Timeline.rstrip(', ') + ', ' + timeline_entry
                        else:
                            grn.Timeline = timeline_entry

                        grn.save(update_fields=["Timeline"])
                else:
                    errors.append(serializer.errors)

            if errors:
                return Response({'message': 'Partial update completed with some errors', 'errors': errors},
                                status=status.HTTP_207_MULTI_STATUS)

            return Response({'message': 'Updated successfully'}, status=status.HTTP_200_OK)

        elif line_item_id:
            try:
                grn = Purchase_Return.objects.get(Line_Item_Id=line_item_id)
            except Purchase_Return.DoesNotExist:
                return Response({'error': 'Purchase_Return not found'}, status=status.HTTP_404_NOT_FOUND)

            old_data = {field: getattr(grn, field, None) for field in request.data.keys()}

            serializer = Purchase_Return_Serializer(grn, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()

                # Compare and log changes
                changes = []
                for field in request.data.keys():
                    old = old_data.get(field)
                    new = request.data.get(field)
                    if old != new:
                        changes.append(f"{field}: '{old}' → '{new}'")

                if changes:
                    timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                    changes_text = "; ".join(changes)
                    timeline_entry = f"{{Updated on {timestamp}, changes: {changes_text}}}"

                    if grn.Timeline:
                        grn.Timeline = grn.Timeline.rstrip(', ') + ', ' + timeline_entry
                    else:
                        grn.Timeline = timeline_entry

                    grn.save(update_fields=["Timeline"])

                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



@api_view(['GET'])
def grn_extract_view(request):
    if request.method == 'GET':
        queryset = Direct_GRN.objects.all()

        # Get query parameters
        branch = request.GET.get('Branch')
        division = request.GET.get('Division')
        warehouse = request.GET.get('Warehouse')
        voucher_type = request.GET.get('Voucher_Type')

        # Helper to split comma-separated values
        def get_list(param):
            return [item.strip() for item in param.split(',') if item.strip()]

        # Apply filters
        if branch:
            queryset = queryset.filter(Branch__in=get_list(branch))
        if division:
            queryset = queryset.filter(Division__in=get_list(division))
        if warehouse:
            queryset = queryset.filter(Warehouse__in=get_list(warehouse))
        if voucher_type:
            queryset = queryset.filter(Vocher_Type__in=get_list(voucher_type))

        serializer = Direct_GRN_Serializer(queryset, many=True)
        return Response(serializer.data)


from rest_framework.parsers import MultiPartParser, FormParser
import json
from django.db import transaction
from datetime import datetime
from django.forms.models import model_to_dict

def parse_dates(data, date_fields):
    for field in date_fields:
        value = data.get(field)
        if isinstance(value, str) and value.strip().lower() not in ['null', 'none', '']:
            try:
                data[field] = datetime.strptime(value.strip(), "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Invalid date format for field '{field}'. Expected 'YYYY-MM-DD'.")
        elif value in [None, '', 'null', 'None']:
            data[field] = None
    return data


@api_view(['PATCH'])
@parser_classes([MultiPartParser, FormParser])
def update_parent_lso(request):
    lso_number = request.query_params.get('Lso_Number')
    if not lso_number:
        return Response({"error": "Lso_Number is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        with transaction.atomic():
            new_parent_data = {
                key: value for key, value in request.data.items() 
                if key not in ['Lso_parts_parent', 'Po_Attachment']
            }
            if 'Po_Attachment' in request.FILES:
                new_parent_data['Po_Attachment'] = request.FILES['Po_Attachment']
            elif 'Po_Attachment' in request.data:
                pass
            parts_data_json = request.data.get('Lso_parts_parent')
            new_parts_data = []
            if parts_data_json:
                try:
                    new_parts_data = json.loads(parts_data_json)
                    if not isinstance(new_parts_data, list):
                        return Response({
                            "error": "Lso_parts_parent should be a JSON array"
                        }, status=status.HTTP_400_BAD_REQUEST)
                except json.JSONDecodeError as e:
                    return Response({
                        "error": f"Invalid JSON in parts data: {str(e)}"
                    }, status=status.HTTP_400_BAD_REQUEST)
            parent_date_fields = [
                "Document_Date", "Customer_Enq_Date", "Sales_Enq_Date", 
                "Validity_Period_Date", "Dms_Ticket_Date", "Po_Date", "Lso_Date"
            ]
            new_parent_data = parse_dates(new_parent_data, parent_date_fields)
            part_date_fields = ["Document_Date", "Part_Date"]
            for part in new_parts_data:
                part = parse_dates(part, part_date_fields)
            try:
                existing_parent = Lso_Parent.objects.get(Lso_Number=lso_number)
                previous_parent_data = {
                    field.name: getattr(existing_parent, field.name)
                    for field in Lso_Parent._meta.fields
                    if field.name != "id" and field.editable
                }
                Lso_Parent_History.objects.create(**previous_parent_data)
                for key, value in new_parent_data.items():
                    if hasattr(existing_parent, key):
                        setattr(existing_parent, key, value)
                existing_parent.save()
            except Lso_Parent.DoesNotExist:
                return Response({
                    "error": "Lso_Parent does not exist"
                }, status=status.HTTP_404_NOT_FOUND)
            if new_parts_data:
                existing_parts = Lso_Parts.objects.filter(Lso_Number=lso_number)
                for part in existing_parts:
                    previous_part_data = {
                        field.name: getattr(part, field.name)
                        for field in Lso_Parts._meta.fields
                        if field.name != "id" and field.editable
                    }
                    Lso_Parts_History.objects.create(**previous_part_data)
                existing_parts.delete()
                created_parts = []
                for part_data in new_parts_data:
                    part_data["Lso_Number"] = lso_number
                    part_data["Document_No"] = existing_parent.Document_No
                    part_data["Lso_Serial_No"] = generate_lsos_serial_no(lso_number)
                    new_part = Lso_Parts.objects.create(**part_data)
                    created_parts.append(new_part)
            update_version_lso(Lso_Parent, lso_number)
            if new_parts_data:
                update_version_lso(Lso_Parts, lso_number)
            updated_parent = Lso_Parent.objects.get(Lso_Number=lso_number)
            updated_parts = Lso_Parts.objects.filter(Lso_Number=lso_number)
            response_data = {
                "message": "LSO updated successfully",
                "Lso_Number": lso_number,
                "Parent_Lso": {
                    field.name: (
                        str(getattr(updated_parent, field.name)) 
                        if field.name != 'Po_Attachment' 
                        else None
                    )
                    for field in updated_parent._meta.fields
                    if field.name != "id"
                },
                "Parts": [
                    {
                        field.name: str(getattr(part, field.name))
                        for field in part._meta.fields
                        if field.name != "id"
                    }
                    for part in updated_parts
                ]
            }
            if updated_parent.Po_Attachment:
                response_data["Parent_Lso"]["Po_Attachment"] = request.build_absolute_uri(
                    updated_parent.Po_Attachment.url
                )
            return Response(response_data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            "error": f"Update failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
def generate_lsos_serial_no(lso_number):
    count = Lso_Parts.objects.filter(Lso_Number=lso_number).count() + 1
    return f"{count}-{lso_number}"

def update_version_lso(model, lso_number):
    history_model = None
    if model == Lso_Parent:
        history_model = Lso_Parent_History
    elif model == Lso_Parts:
        history_model = Lso_Parts_History
        
    latest_history_version = history_model.objects.filter(
        Lso_Number=lso_number
    ).order_by('-Lso_Version').first()
    
    if latest_history_version:
        current_version_number = int(latest_history_version.Lso_Version[1:])
        new_version = f"v{current_version_number + 1}"
    else:
        new_version = "v1"
        
    instances = model.objects.filter(Lso_Number=lso_number)
    instances.update(Lso_Version=new_version)


def parse_dates(data, date_fields):
    for field in date_fields:
        value = data.get(field)
        if isinstance(value, str) and value.strip().lower() not in ['null', 'none', '']:
            try:
                data[field] = datetime.strptime(value.strip(), "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Invalid date format for field '{field}'. Expected 'YYYY-MM-DD'.")
        elif value in [None, '', 'null', 'None']:
            data[field] = None
    return data


@api_view(['PATCH'])
@parser_classes([MultiPartParser, FormParser])
def update_parent_dc(request):
    delivery_challan_no = request.query_params.get('Delivery_Challan_No')
    if not delivery_challan_no:
        return Response({"error": "Delivery_Challan_No is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        with transaction.atomic():
            new_parent_data = {
                key: value for key, value in request.data.items() 
                if key not in ['Delivery_challan_parts_parent', 'Po_Attachment']
            }
            if 'Po_Attachment' in request.FILES:
                new_parent_data['Po_Attachment'] = request.FILES['Po_Attachment']
            elif 'Po_Attachment' in request.data:
                pass
            parts_data_json = request.data.get('Delivery_challan_parts_parent')
            new_parts_data = []
            if parts_data_json:
                try:
                    new_parts_data = json.loads(parts_data_json)
                    if not isinstance(new_parts_data, list):
                        return Response({
                            "error": "Delivery_challan_parts_parent should be a JSON array"
                        }, status=status.HTTP_400_BAD_REQUEST)
                except json.JSONDecodeError as e:
                    return Response({
                        "error": f"Invalid JSON in parts data: {str(e)}"
                    }, status=status.HTTP_400_BAD_REQUEST)
            parent_date_fields = [
                "Document_Date", "Customer_Enq_Date", "Sales_Enq_Date", 
                "Validity_Period_Date", "Dms_Ticket_Date", "Po_Date", "Lso_Date",
                "Invoice_Date","Cerdit_Date","Lr_Date"
            ]
            new_parent_data = parse_dates(new_parent_data, parent_date_fields)
            part_date_fields = ["Document_Date", "Part_Date"]
            for part in new_parts_data:
                part = parse_dates(part, part_date_fields)
            try:
                existing_parent = Delivery_Challan_Parent.objects.get(Delivery_Challan_No=delivery_challan_no)
                previous_parent_data = {
                    field.name: getattr(existing_parent, field.name)
                    for field in Delivery_Challan_Parent._meta.fields
                    if field.name != "id" and field.editable
                }
                Delivery_Challan_Parent_History.objects.create(**previous_parent_data)
                for key, value in new_parent_data.items():
                    if hasattr(existing_parent, key):
                        setattr(existing_parent, key, value)
                existing_parent.save()
            except Delivery_Challan_Parent.DoesNotExist:
                return Response({
                    "error": "Delivery_Challan_Parent does not exist"
                }, status=status.HTTP_404_NOT_FOUND)
            if new_parts_data:
                existing_parts = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no)
                for part in existing_parts:
                    previous_part_data = {
                        field.name: getattr(part, field.name)
                        for field in Delivery_Challan_Parts._meta.fields
                        if field.name != "id" and field.editable
                    }
                    Delivery_Challan_Parts_History.objects.create(**previous_part_data)
                
                existing_parts.delete()
                
                created_parts = []
                for part_data in new_parts_data:
                    valid_fields = [f.name for f in Delivery_Challan_Parts._meta.get_fields() 
                                if not f.is_relation or f.many_to_one]
                    filtered_data = {k: v for k, v in part_data.items() if k in valid_fields}
                    
                    # Add required fields
                    filtered_data.update({
                        "Delivery_Challan_No": delivery_challan_no,
                        "Lso_Number": existing_parent.Lso_Number,
                        "Document_No": existing_parent.Document_No,
                        "Delivery_Challan_Serial_No": generate_delivery_challan_serial_no(delivery_challan_no)
                    })
                    
                    new_part = Delivery_Challan_Parts.objects.create(**filtered_data)
                    created_parts.append(new_part)
            update_version_dc(Delivery_Challan_Parent, delivery_challan_no)
            if new_parts_data:
                update_version_dc(Delivery_Challan_Parts, delivery_challan_no)
            updated_parent = Delivery_Challan_Parent.objects.get(Delivery_Challan_No=delivery_challan_no)
            updated_parts = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no)
            response_data = {
                "message": "Delivery Challan updated successfully",
                "Delivery_Challan_No": delivery_challan_no,
                "Parent_Dc": {
                    field.name: (
                        str(getattr(updated_parent, field.name)) 
                        if field.name != 'Po_Attachment' 
                        else None
                    )
                    for field in updated_parent._meta.fields
                    if field.name != "id"
                },
                "Parts": [
                    {
                        field.name: str(getattr(part, field.name))
                        for field in part._meta.fields
                        if field.name != "id"
                    }
                    for part in updated_parts
                ]
            }
            if updated_parent.Po_Attachment:
                response_data["Parent_Dc"]["Po_Attachment"] = request.build_absolute_uri(
                    updated_parent.Po_Attachment.url
                )
            return Response(response_data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            "error": f"Update failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
def generate_delivery_challan_serial_no(delivery_challan_no):
    count = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no).count() + 1
    return f"{count}-{delivery_challan_no}"

def update_version_dc(model, delivery_challan_no):
    history_model = None
    if model == Delivery_Challan_Parent:
        history_model = Delivery_Challan_Parent_History
    elif model == Delivery_Challan_Parts:
        history_model = Delivery_Challan_Parts_History
        
    latest_history_version = history_model.objects.filter(
        Delivery_Challan_No=delivery_challan_no
    ).order_by('-Dc_Version').first()
    
    if latest_history_version:
        current_version_number = int(latest_history_version.Dc_Version[1:])
        new_version = f"v{current_version_number + 1}"
    else:
        new_version = "v1"
        
    instances = model.objects.filter(Delivery_Challan_No=delivery_challan_no)
    instances.update(Dc_Version=new_version)

def parse_dates(data, date_fields):
    for field in date_fields:
        value = data.get(field)
        if isinstance(value, str) and value.strip().lower() not in ['null', 'none', '']:
            try:
                data[field] = datetime.strptime(value.strip(), "%Y-%m-%d").date()
            except ValueError:
                raise ValueError(f"Invalid date format for field '{field}'. Expected 'YYYY-MM-DD'.")
        elif value in [None, '', 'null', 'None']:
            data[field] = None
    return data


@api_view(['PATCH'])
@parser_classes([MultiPartParser, FormParser])
def update_parent_Invoice(request):
    invoice_number = request.query_params.get('Invoice_Number')
    if not invoice_number:
        return Response({"error": "Invoice_Number is required"}, status=status.HTTP_400_BAD_REQUEST)
    try:
        with transaction.atomic():
            new_parent_data = {
                key: value for key, value in request.data.items() 
                if key not in ['Invoice_parts_parent', 'Po_Attachment']
            }
            if 'Po_Attachment' in request.FILES:
                new_parent_data['Po_Attachment'] = request.FILES['Po_Attachment']
            elif 'Po_Attachment' in request.data:
                pass
            parts_data_json = request.data.get('Invoice_parts_parent')
            new_parts_data = []
            if parts_data_json:
                try:
                    new_parts_data = json.loads(parts_data_json)
                    if not isinstance(new_parts_data, list):
                        return Response({
                            "error": "Invoice_parts_parent should be a JSON array"
                        }, status=status.HTTP_400_BAD_REQUEST)
                except json.JSONDecodeError as e:
                    return Response({
                        "error": f"Invalid JSON in parts data: {str(e)}"
                    }, status=status.HTTP_400_BAD_REQUEST)
            parent_date_fields = [
                "Document_Date", "Customer_Enq_Date", "Sales_Enq_Date", 
                "Validity_Period_Date", "Dms_Ticket_Date", "Po_Date", "Lso_Date",
                "Invoice_Date","Cerdit_Date","Lr_Date"
            ]
            new_parent_data = parse_dates(new_parent_data, parent_date_fields)
            part_date_fields = ["Document_Date", "Part_Date"]
            for part in new_parts_data:
                part = parse_dates(part, part_date_fields)
            try:
                existing_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
                previous_parent_data = {
                    field.name: getattr(existing_parent, field.name)
                    for field in Invoice_Parent._meta.fields
                    if field.name != "id" and field.editable
                }
                Invoice_Parent_History.objects.create(**previous_parent_data)
                for key, value in new_parent_data.items():
                    if hasattr(existing_parent, key):
                        setattr(existing_parent, key, value)
                existing_parent.save()
            except Invoice_Parent.DoesNotExist:
                return Response({
                    "error": "Invoice_Parent does not exist"
                }, status=status.HTTP_404_NOT_FOUND)
            if new_parts_data:
                existing_parts = Invoice_Parts.objects.filter(Invoice_Number=invoice_number)
                for part in existing_parts:
                    previous_part_data = {
                        field.name: getattr(part, field.name)
                        for field in Invoice_Parts._meta.fields
                        if field.name != "id" and field.editable
                    }
                    Invoice_Parts_History.objects.create(**previous_part_data)
                
                existing_parts.delete()
                
                created_parts = []
                for part_data in new_parts_data:
                    valid_fields = [f.name for f in Invoice_Parts._meta.get_fields() 
                                if not f.is_relation or f.many_to_one]
                    filtered_data = {k: v for k, v in part_data.items() if k in valid_fields}
                    
                    # Add required fields
                    filtered_data.update({
                        "Invoice_Number": invoice_number,
                        "Delivery_Challan_No": existing_parent.Delivery_Challan_No,
                        "Lso_Number": existing_parent.Lso_Number,
                        "Document_No": existing_parent.Document_No,
                        "Invoice_Serial_No": generate_invoice_serial_no(invoice_number)
                    })
                    
                    new_part = Invoice_Parts.objects.create(**filtered_data)
                    created_parts.append(new_part)
            update_version_invoice(Invoice_Parent, invoice_number)
            if new_parts_data:
                update_version_invoice(Invoice_Parts, invoice_number)
            updated_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
            updated_parts = Invoice_Parts.objects.filter(Invoice_Number=invoice_number)
            response_data = {
                "message": "Invoice updated successfully",
                "Invoice_Number": invoice_number,
                "Parent_Invoice": {
                    field.name: (
                        str(getattr(updated_parent, field.name)) 
                        if field.name != 'Po_Attachment' 
                        else None
                    )
                    for field in updated_parent._meta.fields
                    if field.name != "id"
                },
                "Parts": [
                    {
                        field.name: str(getattr(part, field.name))
                        for field in part._meta.fields
                        if field.name != "id"
                    }
                    for part in updated_parts
                ]
            }
            if updated_parent.Po_Attachment:
                response_data["Parent_Invoice"]["Po_Attachment"] = request.build_absolute_uri(
                    updated_parent.Po_Attachment.url
                )
            return Response(response_data, status=status.HTTP_200_OK)
    except Exception as e:
        return Response({
            "error": f"Update failed: {str(e)}"
        }, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
def generate_invoice_serial_no(invoice_number):
    count = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).count() + 1
    return f"{count}-{invoice_number}"

def update_version_invoice(model, invoice_number):
    history_model = None
    if model == Invoice_Parent:
        history_model = Invoice_Parent_History
    elif model == Invoice_Parts:
        history_model = Invoice_Parts_History
        
    latest_history_version = history_model.objects.filter(
        Invoice_Number=invoice_number
    ).order_by('-Invoice_Version').first()
    
    if latest_history_version:
        current_version_number = int(latest_history_version.Invoice_Version[1:])
        new_version = f"v{current_version_number + 1}"
    else:
        new_version = "v1"
        
    instances = model.objects.filter(Invoice_Number=invoice_number)
    instances.update(Invoice_Version=new_version)


@api_view(['GET'])
def Pan_Verification(request):
    pan_no = request.query_params.get('Pan_No')
    if pan_no:
        try:
            pan_data = Master_Group_Code.objects.get(Pan_Number=pan_no)
            serializer = MasterGroupCodeSerializer(pan_data)
            return Response(serializer.data, status=status.HTTP_200_OK)
        except Master_Group_Code.DoesNotExist:
            # return Response({"message": "No master data found for given pan number"}, status=status.HTTP_200_OK)
            return Response({"message": "No master data found for given pan number"}, status=status.HTTP_404_NOT_FOUND)


@api_view(['GET','POST','PATCH','DELETE'])
def Branch_Master_View(request):
    branch=request.query_params.get('Branch')
    if request.method == 'GET':
        if branch:
            try:
                branch_data = Master_Branch.objects.get(Branch_Name=branch)
                serializer = BranchMasterSerializer(branch_data)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Exception as e:
                return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        else:
            try:
                branch_data = Master_Branch.objects.all()
                serializer = BranchMasterSerializer(branch_data, many=True)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Exception as e:
                return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'POST':
        try:
            serializer = BranchMasterSerializer(data=request.data)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_201_CREATED)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
                return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'PATCH':
        try:
            branch_data = Master_Branch.objects.get(Branch_Name=branch)
            serializer = BranchMasterSerializer(branch_data, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
                return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    elif request.method == 'DELETE':
        try:
            branch_data = Master_Branch.objects.get(Branch_Name=branch)
            branch_data.delete()
            return Response({"message": "Branch deleted successfully"}, status=status.HTTP_200_OK)
        except Exception as e:
                return Response({"error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def Get_Terms_Condition(request):
    division = request.query_params.get('Division')
    try:
        if division:
            company_name = Master_Company_Division.objects.filter(Company_Division=division).values_list('Company_Name', flat=True).first()
            terms_data = Master_Terms_Conditions.objects.filter(Division=division, Company=company_name, Template_Name="Terms", Voucher_Type="Quotation").values('Terms_Conditions').first()
            if not terms_data or not terms_data.get('Terms_Conditions'):
                return Response({"message": "No terms found."}, status=status.HTTP_404_NOT_FOUND)
            terms_string = terms_data['Terms_Conditions']
            matches = re.findall(r'(\d+)\.\s*(.*?)(?=\d+\.|$)', terms_string, re.DOTALL)
            result = [{number: text.strip()} for number, text in matches]
            return Response(result, status=status.HTTP_200_OK)
        return Response({"error": "Division parameter is required."}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


@api_view(['GET'])
def get_customer_list(request):
    if request.method == 'GET':
        master_address=Master_Customer_Billing.objects.all().values('Customer_Name','Customer_Code')
        return Response({'master_address':list(master_address)})



@api_view(['GET'])
def get_dates_purchase(request):
    part_no = request.query_params.get('Part_No')
    warehouse = request.query_params.get('Warehouse')

    if not part_no and not warehouse:
        return Response({"error": "Part_No and warehouse is required"}, status=400)

    grn_data = Direct_GRN.objects.filter(Part_No=part_no,Warehouse=warehouse).values('Invoice_Date', 'Line_Item_Id', 'Quantity')

    invoice_parts = Invoice_Parts.objects.filter(item=part_no)

    results = []

    for grn in grn_data:
        invoice_date = grn['Invoice_Date']
        line_item_id = grn['Line_Item_Id']
        grn_quantity = grn['Quantity']

        matched_quantity = Decimal(0)

        for invoice_part in invoice_parts:
            purchase_invoice = invoice_part.Pucharse_Invoice

            if not purchase_invoice:
                continue

            if isinstance(purchase_invoice, str):
                try:
                    purchase_invoice = json.loads(purchase_invoice)
                except json.JSONDecodeError:
                    continue

            if not isinstance(purchase_invoice, list):
                continue

            for item in purchase_invoice:
                if (
                    item.get('Invoice_Date') == str(invoice_date)
                    and item.get('Line_Item_Id') == line_item_id
                ):
                    try:
                        matched_quantity = Decimal(item.get('Quantity', '0') or '0')
                    except Exception as e:
                        matched_quantity = Decimal(0)
                    break

            if matched_quantity:
                break

        remaining_quantity = grn_quantity - matched_quantity

        results.append({
            "Invoice_Date": invoice_date,
            "Line_Item_Id": line_item_id,
            "Original_Quantity": grn_quantity,
            "Matched_Quantity": matched_quantity,
            "Remaining_Quantity": remaining_quantity
        })

    return Response(results)



@api_view(['GET','POST','PATCH'])
def Direct_Voucher_View(request):
    if request.method == 'POST':
        data = request.data.copy()
        line_items = data.pop("Line_Items", [])

        if not line_items:
            return Response({"error": "Line_Items is required."}, status=status.HTTP_400_BAD_REQUEST)

        today = now().strftime('%Y%m%d')
        prefix = f"DV-{today}-"
        count_today = Direct_Voucher.objects.filter(Document_No__startswith=prefix).count() + 1
        document_no = f"{prefix}{str(count_today).zfill(3)}"

        created_items = []

        for item in line_items:
            grn_data = {
                **data,
                **item,
                "Document_No": document_no,
                "Created_AT":timezone.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            serializer = Direct_Voucher_Serializer(data=grn_data)
            if serializer.is_valid():
                serializer.save()
                created_items.append(serializer.data)
            else:
                return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "Document_No": document_no,
            "created_records": created_items
        }, status=status.HTTP_201_CREATED)

    elif request.method == 'GET':
        document_no = request.query_params.get("Document_No") 
        division=request.query_params.get('Division')  
        branch=request.query_params.get('Branch')  
        voucher_type=request.query_params.get('Voucher_Type','Direct')  
        document_no = request.query_params.get("Document_No")  

        if document_no:
            grns = Direct_Voucher.objects.filter(Document_No=document_no)
            grouped_data = defaultdict(list)

            for grn in grns:
                grouped_data[grn.Document_No].append(grn)

            result = []

            for doc_no, grn_list in grouped_data.items():
                first = grn_list[0]
                header = {
                    "Document_No": doc_no,
                    "Date": first.Voucher_Date,
                    "Vendor": first.Vendor,
                    "Branch": first.Branch,
                    "Cost_Center": first.Cost_Center,
                    "Warehouse": first.Warehouse,
                    "Narration": first.Narration,
                    "Payment_Terms": first.Payment_Terms,
                    "Mode_Of_Transport": first.Mode_Of_Transport,
                    "CDOC_Po_Rel": first.CDOC_Po_Rel,
                    "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
                    "Division": first.Division,
                    "Suppiler_Details": first.Suppiler_Details,
                    "Attachment": first.Attachment.url if first.Attachment else None,
                    "IS_IGST": first.IS_IGST,
                    "Place_Of_Supply": first.Place_Of_Supply,
                    "Preferred_Transport": first.Preferred_Transport,
                    "Delivery_Terms": first.Delivery_Terms,
                    "Terms_Conditions": first.Terms_Conditions,
                    "LR_Date": first.LR_Date,
                    "LR_No": first.LR_No,
                    "Invoice_No": first.Invoice_No,
                    "Invoice_Date": first.Invoice_Date,
                    "Vocher_Type": first.Vocher_Type,
                    "Created_By": first.Created_By,
                    "Created_AT": first.Created_AT,
                }

        
        if document_no:
            grns = Direct_Voucher.objects.filter(Document_No=document_no)
            grouped_data = defaultdict(list)

            for grn in grns:
                grouped_data[grn.Document_No].append(grn)

            result = []

            for doc_no, grn_list in grouped_data.items():
                first = grn_list[0]  
                header = {
                    "Document_No": doc_no,
                    "Date": first.Voucher_Date,
                    "Vendor": first.Vendor,
                    "Branch": first.Branch,
                    "Cost_Center": first.Cost_Center,
                    "Warehouse": first.Warehouse,
                    "Narration": first.Narration,
                    "Payment_Terms": first.Payment_Terms,
                    "Mode_Of_Transport": first.Mode_Of_Transport,
                    "CDOC_Po_Rel": first.CDOC_Po_Rel,
                    "CDOC_Po_Rel_Date": first.CDOC_Po_Rel_Date,
                    "Division": first.Division,
                    "Suppiler_Details": first.Suppiler_Details,
                    "Attachment": first.Attachment.url if first.Attachment else None,
                    "IS_IGST": first.IS_IGST,
                    "Place_Of_Supply": first.Place_Of_Supply,
                    "Preferred_Transport": first.Preferred_Transport,
                    "Delivery_Terms": first.Delivery_Terms,
                    "Terms_Conditions": first.Terms_Conditions,
                    "LR_Date": first.LR_Date,
                    "LR_No": first.LR_No,
                    "Invoice_No": first.Invoice_No,
                    "Invoice_Date": first.Invoice_Date,
                    "Vocher_Type": first.Vocher_Type,
                    "Created_By": first.Created_By,
                    "Created_AT": first.Created_AT,
                    "Grn_Document_No": first.Grn_Document_No,
                }

                line_items = []
                for r in grn_list:
                    line_items.append({
                        "id": r.id,
                        "Bin": r.Bin,
                        "Part_No": r.Part_No,
                        "Describtion": r.Describtion,
                        "CSI_Code": r.CSI_Code,
                        "MOQ": r.MOQ,
                        "Quantity": r.Quantity,
                        "Link": r.Link,
                        "Rate": r.Rate,
                        "Gross": r.Gross,
                        "Discount": r.Discount,
                        "Discount_Type": r.Discount_Type,
                        "Freight": r.Freight,
                        "CGST": r.CGST,
                        "SGST": r.SGST,
                        "IGST": r.IGST,
                        "Taxable_Value": r.Taxable_Value,
                        "Total_Amount": r.Total_Amount,
                        "Remarks": r.Remarks,
                        "Type_Of_Purchase": r.Type_Of_Purchase,
                        "Line_Item_Id": r.Line_Item_Id
                    })

                header["Line_Items"] = line_items
                result.append(header)

            return Response(result)
        elif division and branch:
            grns = (
                Direct_Voucher.objects.filter(
                    Division=division,
                    Branch=branch,
                    Vocher_Type=voucher_type
                )
                .values('Document_No', 'Voucher_Date', 'Vendor', 'Branch', 'Invoice_No')
                .annotate(Total_Amount=Sum('Total_Amount'))
                .order_by('-Document_No')  
            )

            return Response(list(grns))  

    elif request.method == 'PATCH':
        document_no = request.query_params.get('Document_No')
        line_item_id = request.query_params.get('Line_Item_Id')
        if document_no:
            grns = Direct_Voucher.objects.filter(Document_No=document_no)
            if not grns.exists():
                return Response({'error': 'No Direct_Voucher entries found'}, status=status.HTTP_404_NOT_FOUND)

            errors = []

            for grn in grns:
                old_data = {field: getattr(grn, field) for field in request.data.keys() if hasattr(grn, field)}
                serializer = Direct_Voucher_Serializer(grn, data=request.data, partial=True)

                if serializer.is_valid():
                    serializer.save()

                    changes = []
                    for field in request.data.keys():
                        old = old_data.get(field)
                        new = request.data.get(field)
                        if old != new:
                            changes.append(f"{field}: '{old}' → '{new}'")

                    if changes:
                        timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                        changes_text = "; ".join(changes)
                        timeline_entry = f"{{Updated on {timestamp}, changes: {changes_text}}}"

                        if grn.Timeline:
                            grn.Timeline = grn.Timeline.rstrip(', ') + ', ' + timeline_entry
                        else:
                            grn.Timeline = timeline_entry

                        grn.save(update_fields=["Timeline"])
                else:
                    errors.append(serializer.errors)

            if errors:
                return Response({'message': 'Partial update completed with some errors', 'errors': errors},
                                status=status.HTTP_207_MULTI_STATUS)

            return Response({'message': 'Updated successfully'}, status=status.HTTP_200_OK)

        elif line_item_id:
            try:
                grn = Direct_Voucher.objects.get(Line_Item_Id=line_item_id)
            except Direct_Voucher.DoesNotExist:
                return Response({'error': 'Direct_Voucher not found'}, status=status.HTTP_404_NOT_FOUND)

            old_data = {field: getattr(grn, field, None) for field in request.data.keys()}

            serializer = Direct_Voucher_Serializer(grn, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()

                # Compare and log changes
                changes = []
                for field in request.data.keys():
                    old = old_data.get(field)
                    new = request.data.get(field)
                    if old != new:
                        changes.append(f"{field}: '{old}' → '{new}'")

                if changes:
                    timestamp = timezone.now().strftime('%Y-%m-%d %H:%M:%S')
                    changes_text = "; ".join(changes)
                    timeline_entry = f"{{Updated on {timestamp}, changes: {changes_text}}}"

                    if grn.Timeline:
                        grn.Timeline = grn.Timeline.rstrip(', ') + ', ' + timeline_entry
                    else:
                        grn.Timeline = timeline_entry

                    grn.save(update_fields=["Timeline"])

                return Response(serializer.data)

            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET','PATCH'])
def Amc_View_List(request):
    if request.method == 'GET':
        machine_serial_no = request.GET.get("Machine_Serial_No")  # Or however you receive it

        # Fetch relevant AMC records
        amcs = AMC.objects.all()
        if machine_serial_no:
            amcs = amcs.filter(Machine_Serial_No=machine_serial_no)

        amcs = amcs.values(
            'Customer_Name', 'Machine_Model', 'Machine_Serial_No',
            'Visit_Dates', 'Contract_Start_Date', 'Completed_Visit_Dates','Creted_At','Creted_By',
            'Payment_Status','Place','Contract_End_Date',"Contract_Days","No_Of_Visits"
        )

        # Grouped response dictionary: machine_serial_no -> AMC data
        grouped_data = {}

        for qs in amcs:
            serial = qs["Machine_Serial_No"]
            completed = qs.get("Completed_Visit_Dates") or []
            completed_dict = {}

            if isinstance(completed, list):
                for item in completed:
                    if isinstance(item, dict):
                        completed_dict.update(item)

            # Enrich Visit_Dates
            visit_dates_info = {}
            for visit_date in qs.get("Visit_Dates", []):
                status_data = completed_dict.get(visit_date, {})
                visit_dates_info[visit_date] = {
                    "Status": status_data.get("Status", "Pending"),
                    "On": status_data.get("On"),
                    "Created_By": status_data.get("Created_By"),
                    "Created_At": status_data.get("Created_At")
                }

            # Build record
            amc_data = {
                "Customer_Name": qs["Customer_Name"],
                "Machine_Model": qs["Machine_Model"],
                "Machine_Serial_No": serial,
                "Contract_Start_Date": qs["Contract_Start_Date"],
                "Visit_Dates": visit_dates_info,
                "Creted_At": qs["Creted_At"],
                "Creted_By": qs["Creted_By"],
                "Payment_Status": qs["Payment_Status"],
                "Contract_End_Date": qs["Contract_End_Date"],
                "Contract_Days": qs["Contract_Days"],
                "No_Of_Visits": qs["No_Of_Visits"],
                "Place": qs["Place"],
            }

            # Group by serial
            if serial not in grouped_data:
                grouped_data[serial] = []

            grouped_data[serial].append(amc_data)

        # If specific machine requested, return flat list
        if machine_serial_no:
            return Response(grouped_data.get(machine_serial_no, []))
        else:
            return Response({"error":"Machine_Serial_No is Required"},status=status.HTTP_400_BAD_REQUEST)
    elif request.method == 'PATCH':
        machine_serial_no = request.data.get('Machine_Serial_No')
        visit_date = request.data.get('Visit_Date')
        status_value = request.data.get('Status')
        on_value = request.data.get('On')
        created_by = request.data.get('Created_By')
        created_at = request.data.get('Created_At')

        if not all([machine_serial_no, visit_date, status_value, on_value,created_by,created_at]):
            return Response({"error": "All fields are required."}, status=status.HTTP_400_BAD_REQUEST)

        # Filter AMC records that match both Machine_Serial_No and include Visit_Date
        matching_amcs = AMC.objects.filter(
            Machine_Serial_No=machine_serial_no,
            Visit_Dates__contains=[visit_date]
        )

        if not matching_amcs.exists():
            return Response({"error": "No matching AMC found with given serial and visit date."}, status=status.HTTP_404_NOT_FOUND)

        updated_count = 0

        for amc in matching_amcs:
            current_data = amc.Completed_Visit_Dates or []

            if not isinstance(current_data, list):
                current_data = []

            updated = False
            for entry in current_data:
                if visit_date in entry:
                    entry[visit_date] = {"Status": status_value, "On": on_value, "Created_By":created_by ,"Created_At":created_at}
                    updated = True
                    break

            if not updated:
                current_data.append({visit_date: {"Status": status_value, "On": on_value, "Created_By":created_by ,"Created_At":created_at}})

            amc.Completed_Visit_Dates = current_data
            amc.save()
            updated_count += 1

        return Response({
            "message": f"Visit updated successfully in {updated_count} AMC(s)."
        }, status=status.HTTP_200_OK)



from rest_framework.parsers import JSONParser
@api_view(['POST'])
@parser_classes([MultiPartParser, FormParser, JSONParser])
def Bank_Cash_Payment_View(request):
    if request.method == 'POST':
        # Extract parent data (excluding parts)
        payments_parent_data = {
            key: value for key, value in request.data.items() if not key.startswith('payments_part')
        }
        if 'Payment_Date' in payments_parent_data:
            payments_parent_data['Payments_Date'] = payments_parent_data.pop('Payment_Date')

        # Handle your JSON: allow single dict or list
        payments_part_raw = request.data.get('payments_part[]') or request.data.get('payments_part') or []

        parsed_parts = []
        if isinstance(payments_part_raw, list):
            parsed_parts = payments_part_raw
        elif isinstance(payments_part_raw, dict):
            parsed_parts = [payments_part_raw]
        elif isinstance(payments_part_raw, str):
            try:
                maybe_list = json.loads(payments_part_raw)
                if isinstance(maybe_list, list):
                    parsed_parts = maybe_list
                elif isinstance(maybe_list, dict):
                    parsed_parts = [maybe_list]
            except Exception as e:
                print(f"Error parsing payments_part[]: {e}")
        else:
            print(f"Unknown payments_part[] type: {type(payments_part_raw)}")

        parent_serializer = PaymentsParentSerializer(data=payments_parent_data)
        if parent_serializer.is_valid():
            try:
                with transaction.atomic():
                    parent_instance = parent_serializer.save()

                    # Generate Payments_No properly
                    if parent_instance.Type == "Cash":
                        parent_instance.Payments_No = generate_payments_no_cash_helper(
                            branch=parent_instance.Branch,
                            division=parent_instance.Division,
                            academic_year=parent_instance.Academic_Year
                        )
                    else:
                        parent_instance.Payments_No = generate_payments_no_helper(
                            branch=parent_instance.Branch,
                            division=parent_instance.Division,
                            academic_year=parent_instance.Academic_Year
                        )
                    parent_instance.save()

                    parts_errors = []
                    saved_parts = []

                    for part in parsed_parts:
                        try:
                            part['Payments_No'] = parent_instance.Payments_No
                            part['Payments_Date'] = part.get('Payments_Date') or parent_instance.Payment_Date
                            part['Utr_Ref'] = parent_instance.Utr_Ref

                            parts_serializer = PaymentsPartsSerializer(data=part)
                            if parts_serializer.is_valid():
                                payments_part = parts_serializer.save()
                                saved_parts.append(payments_part)
                                update_opening_balance_references_payments(payments_part)
                            else:
                                parts_errors.append(parts_serializer.errors)
                        except Exception as e:
                            parts_errors.append({"error": f"Error processing part: {str(e)}"})

                    if parts_errors:
                        raise ValueError("Parts validation failed", parts_errors)

                    return Response({
                        "payments_parent": PaymentsParentSerializer(parent_instance).data,
                        "payments_parts": [PaymentsPartsSerializer(part).data for part in saved_parts]
                    }, status=status.HTTP_201_CREATED)

            except Exception as e:
                return Response({
                    "error": "Transaction failed. Rolling back.",
                    "details": str(e)
                }, status=status.HTTP_400_BAD_REQUEST)

        return Response({
            "payments_parent_errors": parent_serializer.errors
        }, status=status.HTTP_400_BAD_REQUEST)


def generate_payments_no_helper(branch, division, academic_year):
    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_payments_no = (
        Payment_Parent_Bank.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division,
            Payments_No__startswith="BP"
        ).aggregate(max_count=Max('Payments_No'))
    )

    if latest_payments_no['max_count']:
        numeric_part = latest_payments_no['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    payments_no = f'BP{division_code}{branch_code}{academic_year}{formatted_count}'

    return payments_no


@api_view(['GET'])
def generate_payments_no(request):
    branch = request.query_params.get('branch')
    division = request.query_params.get('division')
    academic_year = request.query_params.get('academic_year')

    payments_no = generate_payments_no_helper(branch, division, academic_year)
    return Response({'payments_no': payments_no})


def generate_payments_no_cash_helper(branch, division, academic_year):
    branch_code = ""
    if branch:
        try:
            branch_code_obj = Master_Branch.objects.get(Branch_Name=branch)
            branch_code = branch_code_obj.Branch
        except ObjectDoesNotExist:
            branch_code = ""

    division_code = ""
    if division:
        try:
            division_code_obj = Master_Company_Division.objects.get(Company_Division=division)
            division_code = division_code_obj.Division_Code
        except ObjectDoesNotExist:
            division_code = ""

    latest_payments_no = (
        Payment_Parent_Bank.objects.filter(
            Academic_Year=academic_year,
            Branch=branch,
            Division=division,
            Payments_No__startswith="CP"
        ).aggregate(max_count=Max('Payments_No'))
    )

    if latest_payments_no['max_count']:
        numeric_part = latest_payments_no['max_count'][-4:]
        count = int(numeric_part) + 1
    else:
        count = 1

    formatted_count = f'{count:04}'
    payments_no = f'CP{division_code}{branch_code}{academic_year}{formatted_count}'

    return payments_no

@api_view(['GET'])
def generate_payments_no_cash(request):
    branch = request.query_params.get('branch')
    division = request.query_params.get('division')
    academic_year = request.query_params.get('academic_year')

    payments_no = generate_payments_no_cash_helper(branch, division, academic_year)
    return Response({'payments_no': payments_no})


@api_view(['GET'])
def Search_Master_Vendor(request):
    search = request.query_params.get('Search', '').strip()
    division = request.query_params.get("Division")

    from clientapp.views import TYPE_CONDITION_MAP
    unadjust_types = [k for k, v in TYPE_CONDITION_MAP.items() if v == "unadjust"]

    try:
        response_data = []

        vouchers_qs = Direct_Voucher.objects.all()
        if search:
            vouchers_qs = vouchers_qs.filter(Vendor__icontains=search)
        if division:
            vouchers_qs = vouchers_qs.filter(Division=division)
        vendors = vouchers_qs.values('Vendor', 'Division').distinct()

        customers_qs = Master_Customer_Billing.objects.all()
        if search:
            customers_qs = customers_qs.filter(
                Q(Customer_Name__icontains=search) |
                Q(Customer_Code__icontains=search)
            )
        if division:
            customers_qs = customers_qs.filter(Division=division)

        parties_map = {}

        for vendor in vendors:
            name = vendor['Vendor'].strip()
            key = name.lower()
            parties_map[key] = {
                "Name": name,
                "Division": vendor['Division'],
                "Customer_Code": None,
                "Is_Customer": False
            }

        for customer in customers_qs:
            name = customer.Customer_Name.strip()
            key = name.lower()
            parties_map[key] = {
                "Name": name,
                "Division": customer.Division,
                "Customer_Code": customer.Customer_Code,
                "Is_Customer": True
            }

        if not parties_map:
            return Response({"error": "No vendors/customers found."}, status=status.HTTP_404_NOT_FOUND)

        for party in parties_map.values():
            party_name = party['Name']
            party_division = party['Division']
            party_code = party['Customer_Code']
            is_customer = party['Is_Customer']

            party_data = {
                "Vendor": party_name,
                "Division": party_division,
                "Vendor_Code": party_code,
                "Invoices_With_Due": []
            }

            voucher_totals = defaultdict(lambda: Decimal('0.0'))

            vendor_vouchers = Direct_Voucher.objects.filter(Vendor=party_name)
            if division:
                vendor_vouchers = vendor_vouchers.filter(Division=division)

            for voucher in vendor_vouchers:
                invoice_no = voucher.Invoice_No or voucher.Document_No
                amount = voucher.Total_Amount or 0
                if not isinstance(amount, Decimal):
                    amount = Decimal(str(amount))
                voucher_totals[invoice_no] += amount

            for invoice_no, total_voucher_amount in voucher_totals.items():
                payments = Payment_Parts_Bank.objects.filter(Reference__icontains=invoice_no)
                total_paid = Decimal('0.0')

                for pay in payments:
                    try:
                        for ref in pay.Reference:
                            if ref.get("Invoice_Number") == invoice_no:
                                total_paid += Decimal(str(ref.get("amount", 0)))
                    except Exception:
                        continue

                due_amount = total_voucher_amount - total_paid

                if due_amount > 0:
                    party_data["Invoices_With_Due"].append({
                        "Invoice_Number": invoice_no,
                        "Due_Amount": float(due_amount),
                        "Type": "Direct_Voucher"
                    })

            ob_sales = Opening_Balance_Sales.objects.filter(
                Customer_Name=party_name,
                Opb_Amount__gt=0
            )
            if party_name in [v['Vendor'] for v in vendors]:
                ob_sales = ob_sales.filter(Type__in=unadjust_types)

            for ob in ob_sales:
                invoice_display = f"{ob.Invoice_No} ({ob.Document_No})"
                original_amount = ob.Opb_Amount or ob.Amount or 0
                total_adjusted = 0

                payments = Payment_Parts_Bank.objects.filter(Vendor=party_name)
                for pay in payments:
                    try:
                        for ref in pay.Reference:
                            if ref.get("Invoice_Number") == invoice_display:
                                total_adjusted += ref.get("amount", 0)
                    except Exception:
                        continue

                due_amount = Decimal(original_amount) - Decimal(total_adjusted)

                if due_amount > 0:
                    party_data["Invoices_With_Due"].append({
                        "Invoice_Number": invoice_display,
                        "Due_Amount": float(due_amount),
                        "Type": "Opening_Balance",
                        "Opening_Balance_ID": ob.id
                    })

            if is_customer or party_data["Invoices_With_Due"]:
                response_data.append(party_data)

        return Response(response_data, status=status.HTTP_200_OK)

    except Exception as e:
        return Response(
            {"error": "An unexpected error occurred.", "details": str(e)},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )

def remove_payments_from_opening_balance(payments_no, customer_name):
    parts = Payment_Parts_Bank.objects.filter(Payments_No=payments_no, Vendor=customer_name)

    for part in parts:
        for ref in part.Reference or []:
            invoice_full = ref.get("Invoice_Number")
            if not invoice_full:
                continue

            invoice_no = invoice_full.split(" ")[0]

            try:
                ob = Opening_Balance_Sales.objects.get(Invoice_No=invoice_no)
                try:
                    references = json.loads(ob.Reference or "[]")
                except:
                    references = []

                updated_refs = []
                for r in references:
                    if r.get("Payments_No") == payments_no:
                        due_amount_before_delete = Decimal(str(r.get("Due_Amount", 0)))
                        add_to_ob_history_payments(
                            ob, action="DELETE", payments_no=payments_no,
                            old=Decimal(str(r.get("Amount", 0))),
                            due_amount=due_amount_before_delete
                        )
                        continue
                    updated_refs.append(r)

                ob.Reference = json.dumps(updated_refs, cls=DecimalEncoder)
                used_total = sum(Decimal(str(r.get("Amount", 0))) for r in updated_refs)
                ob.Amount = max(Decimal("0.00"), (ob.Opb_Amount or Decimal("0.00")) - used_total)
                ob.save()

            except Opening_Balance_Sales.DoesNotExist:
                continue


@api_view(['GET'])
def get_payments_details(request):
    payments_no = request.query_params.get('Payments_No', '').strip()
    division = request.query_params.get('Division', '').strip()
    branch = request.query_params.get('Branch', '').strip()
    receipt_type = request.query_params.get('Type', '').strip()

    filters = {}
    if payments_no:
        filters['Payments_No'] = payments_no
    if division:
        filters['Division'] = division
    if branch:
        filters['Branch'] = branch
    if receipt_type:
        filters['Type'] = receipt_type

    payments_parents = Payment_Parent_Bank.objects.filter(**filters)
    result = []

    for parent in payments_parents:
        payments_parts = Payment_Parts_Bank.objects.filter(Payments_No=parent.Payments_No)
        payments_amount = payments_parts.aggregate(total_amount=Sum('Amount'))['total_amount'] or 0
        payments_parts_data = []

        for part in payments_parts:
            modified_reference = []
            existing_invoice_numbers = set()

            # --- Handle previously saved references (OB or Invoice) ---
            if isinstance(part.Reference, list):
                for ref in part.Reference:
                    invoice_number = ref.get("Invoice_Number")
                    if not invoice_number:
                        continue
                    amount_in_ref = ref.get("amount", 0)

                    # Try to identify as Opening Balance by parsing invoice number
                    invoice_base_no = invoice_number.split(" ")[0].strip()  # e.g. GISHPAB24250262
                    document_no = ""
                    if "(" in invoice_number:
                        document_no = invoice_number.split("(")[-1].replace(")", "").strip()

                    ob_qs = Opening_Balance_Sales.objects.filter(Invoice_No=invoice_base_no)
                    if document_no:
                        ob_qs = ob_qs.filter(Document_No=document_no)

                    if ob_qs.exists():
                        ob = ob_qs.first()
                        invoice_display_number = f"{ob.Invoice_No} ({ob.Document_No})"
                        original_amount = ob.Opb_Amount or ob.Amount or 0
                        total_adjusted = 0
                        all_payments = Payment_Parts_Bank.objects.filter(Vendor=part.Vendor)

                        for payments in all_payments:
                            if payments.Payments_No == part.Payments_No:
                                continue
                            for r in payments.Reference or []:
                                if r.get("Invoice_Number") == invoice_display_number:
                                    total_adjusted += r.get("amount", 0)

                        due_amount = original_amount - total_adjusted
                        ref["Due_Amount"] = due_amount
                        ref["Opb_Amount"] = original_amount
                        ref["Type"] = "Opening_Balance"
                        ref["Opening_Balance_ID"] = ob.id
                        ref["Editable"] = True
                    else:
                        # Handle normal invoice reference
                        invoice = Direct_Voucher.objects.filter(Invoice_No=invoice_number).first()
                        if invoice:
                            invoice_parts = Direct_Voucher.objects.filter(Invoice_No=invoice_number).aggregate(
                                total_amount=Sum("Total_Amount")
                            )
                            invoice_amount = invoice_parts["total_amount"] or 0
                            total_received = 0
                            all_payments = Payment_Parts_Bank.objects.filter(Vendor=part.Vendor)
                            for payments in all_payments:
                                if payments.Payments_No == part.Payments_No:
                                    continue
                                for r in payments.Reference or []:
                                    if r.get("Invoice_Number") == invoice_number:
                                        total_received += r.get("amount", 0)

                            due_amount = invoice_amount - total_received
                            ref["Due_Amount"] = due_amount
                            ref["Editable"] = True

                    modified_reference.append(ref)
                    existing_invoice_numbers.add(invoice_number)

            # --- Handle OBs not already present in this receipt ---
            ob_sales = Opening_Balance_Sales.objects.filter(Customer_Name=part.Vendor, Opb_Amount__gt=0)

            for ob in ob_sales:
                invoice_display_number = f"{ob.Invoice_No} ({ob.Document_No})"
                if invoice_display_number in existing_invoice_numbers:
                    continue  # skip duplicates

                original_amount = ob.Opb_Amount or ob.Amount or 0
                total_adjusted = 0
                all_payments = Payment_Parts_Bank.objects.filter(Vendor=part.Vendor)

                for payments in all_payments:
                    for r in payments.Reference or []:
                        if r.get("Invoice_Number") == invoice_display_number:
                            total_adjusted += r.get("amount", 0)

                due_amount = original_amount - total_adjusted

                if due_amount > 0:
                    modified_reference.append({
                        "Invoice_Number": invoice_display_number,
                        "Due_Amount": due_amount,
                        "Opb_Amount": original_amount,
                        "Type": "Opening_Balance",
                        "Opening_Balance_ID": ob.id,
                        "Editable": True
                    })

            # --- Final result per part ---
            payments_parts_data.append({
                "id": part.id,
                "Payments_Date": part.Payments_Date,
                "Payments_No": part.Payments_No,
                "Cost_Center": part.Cost_Center,
                "Utr_Ref": part.Utr_Ref,
                "Vendor": part.Vendor,
                "Amount": part.Amount,
                "Reference": modified_reference,
                "New_Reference": part.New_Reference,
                "On_Account": part.On_Account,
                "Remarks": part.Remarks,
                "Part_Serial_No": part.Part_Serial_No
            })

        attachment_url = (
            request._request.build_absolute_uri(parent.Attachment.url)
            if parent.Attachment else None
        )

        result.append({
            "payments_parent": {
                "id": parent.id,
                "Payments_Date": parent.Payments_Date,
                "Payments_No": parent.Payments_No,
                "Bank_Cash": parent.Bank_Cash,
                "Branch": parent.Branch,
                "Check_Date": parent.Check_Date,
                "Check_No": parent.Check_No,
                "Division": parent.Division,
                "Narration": parent.Narration,
                "Utr_Ref": parent.Utr_Ref,
                "Academic_Year": parent.Academic_Year,
                "Attachment": attachment_url,
                "Payments_Amount": payments_amount
            },
            "payments_parts": payments_parts_data
        })

    return Response(result)


@api_view(['POST'])
def Update_Payment_View(request):
    payments_no = request.query_params.get('Payments_No')

    if request.method == "POST":
        try:
            payments_parts = request.data.getlist('payments_part[]')
            if not payments_parts:
                return Response({"error": "No payments data provided."}, status=status.HTTP_400_BAD_REQUEST)

            # Step 1: Remove existing Receipt_Parts & their OB links
            existing_payments = Payment_Parts_Bank.objects.filter(Payments_No=payments_no)
            for old_part in existing_payments:
                remove_payments_from_opening_balance(old_part.Payments_No, old_part.Vendor)

            existing_payments.delete()

            # Step 2: Save new Receipt_Parts & update OB
            for payments_data_str in payments_parts:
                try:
                    payments_data = json.loads(payments_data_str)
                except json.JSONDecodeError:
                    return Response({"error": "Invalid JSON format in payments part."}, status=status.HTTP_400_BAD_REQUEST)

                payments_data['Payments_No'] = payments_no
                serializer = PaymentsPartsSerializer(data=payments_data)
                if serializer.is_valid():
                    payments_part = serializer.save()
                    update_opening_balance_references_payments(payments_part)
                else:
                    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            # Step 3: Replace existing Receipt_Parent
            parent_data = request.data.dict()
            parent_data.pop('Payments_part[]', None)
            parent_data['Payments_No'] = payments_no
            Payment_Parent_Bank.objects.filter(Payments_No=payments_no).delete()

            parent_serializer = PaymentsParentSerializer(data=parent_data)
            if parent_serializer.is_valid():
                parent_serializer.save()
            else:
                return Response(parent_serializer.errors, status=status.HTTP_400_BAD_REQUEST)

            return Response({"message": "Payments updated successfully in both tables and OB references."}, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)


def update_opening_balance_references_payments(payments_part):
    references = payments_part.Reference or []
    payments_no = payments_part.Payments_No
    payments_date = payments_part.Payments_Date

    for ref in references:
        invoice_full = ref.get("Invoice_Number")
        adjust_amount = Decimal(str(ref.get("amount", 0)))

        if not invoice_full or adjust_amount <= 0:
            continue

        invoice_no = invoice_full.split(" ")[0]  

        try:
            ob = Opening_Balance_Sales.objects.get(Invoice_No=invoice_no)

            # Load existing reference JSON
            try:
                existing_refs = json.loads(ob.Reference or "[]")
            except:
                existing_refs = []

            used_total = sum(Decimal(str(r.get("Amount", 0))) for r in existing_refs if r.get("Payments_No") != payments_no)
            due_amount = (ob.Opb_Amount or Decimal("0.00")) - used_total

            # Check if already added
            updated = False
            for item in existing_refs:
                if item.get("Payments_No") == payments_no:
                    old_amount = Decimal(str(item["Amount"]))
                    if old_amount != adjust_amount:
                        add_to_ob_history_payments(
                            ob, action="EDIT", payments_no=payments_no,
                            old=old_amount, new=adjust_amount,
                            due_amount=due_amount
                        )
                    item["Amount"] = float(adjust_amount)
                    item["Payments_Date"] = str(payments_date)
                    item["Due_Amount"] = float(due_amount)
                    item["Timestamp"] = timezone.now().strftime("%Y-%m-%d %H:%M:%S")
                    updated = True
                    break

            if not updated:
                new_entry = {
                    "Payments_No": payments_no,
                    "Payments_Date": str(payments_date),
                    "Amount": float(adjust_amount),
                    "Due_Amount": float(due_amount),
                    "Timestamp": timezone.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                existing_refs.append(new_entry)
                add_to_ob_history_payments(
                    ob, action="ADD", payments_no=payments_no,
                    new=adjust_amount, due_amount=due_amount
                )

            ob.Reference = json.dumps(existing_refs, cls=DecimalEncoder)
            used_total = sum(Decimal(str(r.get("Amount", 0))) for r in existing_refs if r.get("Amount") is not None)
            ob.Amount = max(Decimal("0.00"), (ob.Opb_Amount or Decimal("0.00")) - used_total)
            ob.save()

        except Opening_Balance_Sales.DoesNotExist:
            continue



def add_to_ob_history_payments(ob, action, payments_no, old=None, new=None, due_amount=None):
    try:
        history = json.loads(ob.history_reference or "[]")
    except:
        history = []

    history.append({
        "action": action,
        "payments_no": payments_no,
        "timestamp": timezone.now().strftime("%Y-%m-%d %H:%M:%S"),
        "old_amount": float(old) if old is not None else None,
        "new_amount": float(new) if new is not None else None,
        "due_amount": float(due_amount) if due_amount is not None else None
    })

    ob.history_reference = json.dumps(history, cls=DecimalEncoder)
    ob.save()



@api_view(['GET'])
def JV_Adjustments(request):
    search = request.query_params.get('Search', '').strip()
    division = request.query_params.get("Division")
    if request.method == 'GET':
        try:
            customers = Master_Customer_Billing.objects.filter(
                Q(Customer_Name__icontains=search) | Q(Customer_Code__icontains=search)
            ) if search else Master_Customer_Billing.objects.all()

            if not customers.exists():
                return Response({"error": "No customers found."}, status=status.HTTP_404_NOT_FOUND)

            customer_names = customers.values_list('Customer_Name', flat=True)
            invoices = Invoice_Parent.objects.filter(Customer_Name__in=customer_names)
            response_data = []

            for customer in customers:
                customer_data = {
                    "Customer_Name": customer.Customer_Name,
                    "Customer_Code": customer.Customer_Code,
                    "Division": customer.Division,
                    "Invoices_With_Due": []
                }

                # ➜ STEP 1: Invoices with due
                customer_invoices = invoices.filter(Customer_Name=customer.Customer_Name)

                for invoice in customer_invoices:
                    # Total invoice amount - always force Decimal
                    invoice_data = Invoice_Parts.objects.filter(
                        Invoice_Number=invoice.Invoice_Number
                    ).aggregate(total_amount=Sum('Total_Amount'))
                    invoice_amount = Decimal(invoice_data['total_amount'] or 0)

                    # Total receipts
                    receipt_entries = Receipt_Parts_Bank.objects.filter(
                        Reference__icontains=invoice.Invoice_Number
                    )
                    total_received = Decimal('0')

                    for entry in receipt_entries:
                        try:
                            for reference in entry.Reference:
                                if reference.get('Invoice_Number') == invoice.Invoice_Number:
                                    total_received += Decimal(reference.get('amount', 0) or 0)
                        except Exception:
                            continue

                    # ➜ Total JV credits
                    jv_entries = JournalVoucher.objects.filter(
                        Reference__icontains=invoice.Invoice_Number
                    )
                    total_jv_credit = Decimal('0')

                    for jv in jv_entries:
                        try:
                            for ref in jv.Reference:
                                if ref.get('Invoice_Number') == invoice.Invoice_Number:
                                    total_jv_credit += Decimal(ref.get('credit_amount', 0) or 0)
                        except Exception:
                            continue

                    # ➜ Reduce due by receipts + JV credits
                    due_amount = invoice_amount - total_received - total_jv_credit
                    due_amount = round(due_amount, 2)

                    if due_amount > 0:
                        customer_data["Invoices_With_Due"].append({
                            "Invoice_Number": invoice.Invoice_Number,
                            "Due_Amount": float(due_amount),
                            "Type": "Invoice"
                        })

                # ➜ STEP 2: OB due
                ob_sales = Opening_Balance_Sales.objects.filter(
                    Customer_Name=customer.Customer_Name,
                    Opb_Amount__gt=0
                )

                for ob in ob_sales:
                    invoice_display_number = f"{ob.Invoice_No} ({ob.Document_No})"
                    original_amount = Decimal(ob.Opb_Amount or ob.Amount or 0)
                    total_adjusted = Decimal('0')

                    all_receipts = Receipt_Parts_Bank.objects.filter(
                        Customer_Name=customer.Customer_Name
                    )
                    for receipt in all_receipts:
                        try:
                            for ref in receipt.Reference:
                                if ref.get("Invoice_Number") == invoice_display_number:
                                    total_adjusted += Decimal(ref.get("amount", 0) or 0)
                        except Exception:
                            continue

                    # ➜ JV for OB
                    jv_entries = JournalVoucher.objects.filter(
                        Reference__icontains=invoice_display_number
                    )
                    total_jv_credit = Decimal('0')

                    for jv in jv_entries:
                        try:
                            for ref in jv.Reference:
                                if ref.get("Invoice_Number") == invoice_display_number:
                                    total_jv_credit += Decimal(ref.get('credit_amount', 0) or 0)
                        except Exception:
                            continue

                    due_amount = original_amount - total_adjusted - total_jv_credit
                    due_amount = round(due_amount, 2)

                    if due_amount > 0:
                        customer_data["Invoices_With_Due"].append({
                            "Invoice_Number": invoice_display_number,
                            "Due_Amount": float(due_amount),
                            "Type": "Opening_Balance",
                            "Opening_Balance_ID": ob.id
                        })

                response_data.append(customer_data)

            return Response(response_data, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": "An unexpected error occurred.", "details": str(e)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



# @api_view(['GET', 'POST', 'PATCH'])
# def loan_lead_view(request):
#     if request.method == 'GET':
#         lead_id = request.query_params.get('Lead_Id')
#         if lead_id:
#             try:
#                 lead = LoanLead.objects.get(Lead_Id=lead_id)
#                 serializer = LoanLeadSerializer(lead)
#                 return Response(serializer.data, status=status.HTTP_200_OK)
#             except LoanLead.DoesNotExist:
#                 return Response({"error": "Lead not found"}, status=status.HTTP_404_NOT_FOUND)
#         else:
#             leads = LoanLead.objects.all()
#             serializer = LoanLeadSerializer(leads, many=True)
#             return Response(serializer.data, status=status.HTTP_200_OK)
    
#     elif request.method == 'POST':
#         serializer = LoanLeadSerializer(data=request.data)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_201_CREATED)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    
#     elif request.method == 'PATCH':
#         lead_id = request.data.get('Lead_Id')
#         if not lead_id:
#             return Response({"error": "Lead_Id is required for patch"}, status=status.HTTP_400_BAD_REQUEST)
#         try:
#             lead = LoanLead.objects.get(Lead_Id=lead_id)
#         except LoanLead.DoesNotExist:
#             return Response({"error": "Lead not found"}, status=status.HTTP_404_NOT_FOUND)

#         serializer = LoanLeadSerializer(lead, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import LoanLead
from .serializers import LoanLeadSerializer

@api_view(['GET', 'POST', 'PATCH'])
def loan_lead_view(request):
    if request.method == 'POST':
        serializer = LoanLeadSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'GET':
        lead_id = request.query_params.get('Lead_Id')
        bank_name = request.query_params.get('bank_name')
        
        if lead_id:
            try:
                lead = LoanLead.objects.get(Lead_Id=lead_id)
                serializer = LoanLeadSerializer(lead)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except LoanLead.DoesNotExist:
                return Response({'error': 'Lead not found'}, status=status.HTTP_404_NOT_FOUND)
        
        elif bank_name:
            leads = LoanLead.objects.filter(bank_name__icontains=bank_name)
            serializer = LoanLeadSerializer(leads, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        
        else:
            leads = LoanLead.objects.all()
            serializer = LoanLeadSerializer(leads, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PATCH':
        lead_id = request.query_params.get('Lead_Id')  
        if not lead_id:
            return Response({'error': 'Lead_Id is required as query parameter'}, status=status.HTTP_400_BAD_REQUEST)
        try:
            lead = LoanLead.objects.get(Lead_Id=lead_id)
        except LoanLead.DoesNotExist:
            return Response({'error': 'Lead not found'}, status=status.HTTP_404_NOT_FOUND)
        
        serializer = LoanLeadSerializer(lead, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


# elif request.method == 'PATCH':
#         lead_id = request.query_params.get('Lead_Id')  
#         if not lead_id:
#             return Response({'error': 'Lead_Id is required as query parameter for patch'}, status=status.HTTP_400_BAD_REQUEST)
#         try:
#             lead = LoanLead.objects.get(Lead_Id=lead_id)
#         except LoanLead.DoesNotExist:
#             return Response({'error': 'Lead not found'}, status=status.HTTP_404_NOT_FOUND)
        
#         serializer = LoanLeadSerializer(lead, data=request.data, partial=True)
#         if serializer.is_valid():
#             serializer.save()
#             return Response(serializer.data, status=status.HTTP_200_OK)
#         return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


    


@api_view(['GET', 'POST'])
def loan_lead_update_view(request):
    # if request.method == 'GET':
    # lead_id = request.query_params.get('Lead_Id')

    # updates = LoanLeadUpdate.objects.all()
    # if lead_id:
    #     updates = updates.filter(Lead_Id=lead_id)

    # customer_updates = updates.filter(update_type='Customer').order_by('-update_date')[:2]
    # bank_updates = updates.filter(update_type='Bank').order_by('-update_date')[:2]

    # customer_serializer = LoanLeadUpdateSerializer(customer_updates, many=True)
    # bank_serializer = LoanLeadUpdateSerializer(bank_updates, many=True)

    # return Response({
    #     'latest_customer_updates': customer_serializer.data,
    #     'latest_bank_updates': bank_serializer.data
    # }, status=200)

    if request.method == 'GET':
        lead_id = request.query_params.get('Lead_Id')

        if lead_id:
            updates = LoanLeadUpdate.objects.filter(Lead_Id=lead_id).order_by('-update_date')[:2]
            if not updates.exists():
                return Response(
                    {'error': 'No updates found for this Lead_Id'},
                    status=status.HTTP_404_NOT_FOUND
                )
            serializer = LoanLeadUpdateSerializer(updates, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        updates = LoanLeadUpdate.objects.all()
        serializer = LoanLeadUpdateSerializer(updates, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)
    
    elif request.method == 'POST':
        data = request.data.copy()
        if 'update_date' not in data:
            data['update_date'] = date.today() 

        serializer = LoanLeadUpdateSerializer(data=data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    
# lead_id = request.query_params.get('Lead_Id')

#     updates = LoanLeadUpdate.objects.all()
#     if lead_id:
#         updates = updates.filter(Lead_Id=lead_id)

#     # Latest 1 Customer update
#     customer_update = updates.filter(update_type='Customer').order_by('-update_date').first()
#     # Latest 1 Bank update
#     bank_update = updates.filter(update_type='Bank').order_by('-update_date').first()

#     customer_serializer = LoanLeadUpdateSerializer(customer_update)
#     bank_serializer = LoanLeadUpdateSerializer(bank_update)

#     return Response({
#         "latest_customer_update": customer_serializer.data if customer_update else None,
#         "latest_bank_update": bank_serializer.data if bank_update else None
#     }, status=status.HTTP_200_OK))

# elif request.method == 'PATCH':
#     lead_id = request.query_params.get('Lead_Id')

#     if not lead_id:
#         return Response({'error': 'Lead_Id is required'}, status=status.HTTP_400_BAD_REQUEST)


#     data = request.data.copy()
#     data['Lead_Id'] = lead_id  

#     serializer = LoanLeadUpdateSerializer(data=data)

#     if serializer.is_valid():
#         serializer.save()  
#         return Response(serializer.data, status=status.HTTP_201_CREATED)

#     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



from .models import Lead, Lead_Banks, history, Updated_Next_Visit_Date
from .serializers import LeadSerializer, LeadBanksSerializer, HistorySerializer

@api_view(['GET', 'POST', 'PATCH'])
def lead_view(request, lead_id=None):
    if request.method == 'POST':
        serializer = LeadSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'GET':
        lead_id = request.query_params.get('Lead_Id')
        search = request.query_params.get('Search')
        master_banks = Master_Bank.objects.all()
        master_bank_serializer = MasterBankSerializer(master_banks, many=True)

        if lead_id:
            try:
                lead = Lead.objects.get(Lead_Id=lead_id)
                lead_serializer = LeadSerializer(lead)

                lead_histories = history.objects.filter(Ref_Id=lead.Lead_Id)
                lead_history_serializer = HistorySerializer(lead_histories, many=True)

                banks = Lead_Banks.objects.filter(Lead_Id=lead_id)
                bank_history_data = []
                for bank in banks:
                    bank_histories = history.objects.filter(Ref_Id=bank.unquid_Id)
                    bank_history_serializer = HistorySerializer(bank_histories, many=True)
                    bank_history_data.append({
                        "bank": LeadBanksSerializer(bank).data,
                        "history": bank_history_serializer.data
                    })

                data = {
                    "lead": lead_serializer.data,
                    "lead_history": lead_history_serializer.data,
                    "banks": bank_history_data,
                    "all_banks": master_bank_serializer.data  
                }
                return Response(data, status=status.HTTP_200_OK)
            except Lead.DoesNotExist:
                return Response({"error": "Lead not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            if search and search.lower() != 'null':
                leads = Lead.objects.filter(
                    Q(Lead_Id__icontains=search) | Q(Lead_Name__icontains=search)
                )
            else:
                leads = Lead.objects.all()

            lead_ids = [lead.Lead_Id for lead in leads]

            latest_visits = (
                Updated_Next_Visit_Date.objects.filter(Lead_ID__in=lead_ids)
                .order_by('Lead_ID', '-id')
                .values('Lead_ID', 'Next_Visit_Date')
            )

            visit_map = {}
            for v in latest_visits:
                if v['Lead_ID'] not in visit_map:
                    visit_map[v['Lead_ID']] = v['Next_Visit_Date']

            serializer = LeadSerializer(leads, many=True)
            lead_data = serializer.data

            for lead in lead_data:
                lead['Next_Visit_Date'] = visit_map.get(lead.get('Lead_Id'), None)
                lead['Lead_OPP_Id'] = lead.get('Lead_Id')
                lead['Customer_Name'] = lead.get('Lead_Name')
                lead['Contact_Phone'] = lead.get('Lead_contact')

            response_data = {
                "leads": lead_data,
                "all_banks": master_bank_serializer.data
            }

            paginator = CustomPagination()
            paginated_data = paginator.paginate_queryset(lead_data, request)
            if paginated_data is not None:
                return paginator.get_paginated_response({
                    "leads": paginated_data,
                    "all_banks": master_bank_serializer.data
                })

            return Response(response_data, status=status.HTTP_200_OK)


    # elif request.method == 'GET':
    # lead_id = request.query_params.get('Lead_Id')
    #     search = request.query_params.get('Search')
        
    #     if lead_id:
    #         try:
    #             lead = Lead.objects.get(Lead_Id=lead_id)
    #             lead_serializer = LeadSerializer(lead)
    #             lead_histories = history.objects.filter(Ref_Id=lead.Lead_Id)
    #             lead_history_serializer = HistorySerializer(lead_histories, many=True)
    #             banks = Lead_Banks.objects.filter(Lead_Id=lead_id)
    #             bank_history_data = []
    #             for bank in banks:
    #                 bank_histories = history.objects.filter(Ref_Id=bank.unquid_Id)
    #                 bank_history_serializer = HistorySerializer(bank_histories, many=True)
    #                 bank_history_data.append({
    #                     "bank": LeadBanksSerializer(bank).data,
    #                     "history": bank_history_serializer.data
    #                 })
    #             data = {
    #                 "lead": lead_serializer.data,
    #                 "lead_history": lead_history_serializer.data,
    #                 "banks": bank_history_data
    #             }
    #             return Response(data, status=status.HTTP_200_OK)
    #         except Lead.DoesNotExist:
    #             return Response({"error": "Lead not found"}, status=status.HTTP_404_NOT_FOUND)
    #     else:
    #         if search and search.lower() != 'null':
    #             leads = Lead.objects.filter(
    #                 Q(Lead_Id__icontains=search) | Q(Lead_Name__icontains=search)
    #             )
    #         else:
    #             leads = Lead.objects.all()
            
    #         lead_ids = [lead.Lead_Id for lead in leads]
            
    #         latest_visits = (
    #             Updated_Next_Visit_Date.objects.filter(Lead_ID__in=lead_ids)
    #             .order_by('Lead_ID', '-id')
    #             .values('Lead_ID', 'Next_Visit_Date')
    #         )
            
    #         visit_map = {}
    #         for v in latest_visits:
    #             if v['Lead_ID'] not in visit_map:
    #                 visit_map[v['Lead_ID']] = v['Next_Visit_Date']
            
    #         serializer = LeadSerializer(leads, many=True)
    #         lead_data = serializer.data
            
    #         for lead in lead_data:
    #             lead['Next_Visit_Date'] = visit_map.get(lead.get('Lead_Id'), None)
    #             lead['Lead_OPP_Id'] = lead.get('Lead_Id')
    #             lead['Customer_Name'] = lead.get('Lead_Name')
    #             lead['Contact_Phone'] = lead.get('Lead_contact')
            
    #         paginator = CustomPagination()
    #         paginated_data = paginator.paginate_queryset(lead_data, request)
    #         if paginated_data is not None:
    #             return paginator.get_paginated_response(paginated_data)
            
    #         return Response(lead_data, status=status.HTTP_200_OK)
    
    elif request.method == 'PATCH':
        lead_id = request.query_params.get('Lead_Id')
        if not lead_id:
            return Response({"error": "Lead_Id parameter is required"}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            lead_obj = Lead.objects.get(Lead_Id=lead_id)
            serializer = LeadSerializer(lead_obj, data=request.data, partial=True)
            if serializer.is_valid():
                serializer.save()
                return Response(serializer.data, status=status.HTTP_200_OK)
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        except Lead.DoesNotExist:
            return Response({"error": "Lead not found"}, status=status.HTTP_404_NOT_FOUND)
        except Exception as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
            
    # elif request.method == 'PATCH':
    #     lead_id = request.query_params.get("Lead_Id")
    #     if not lead_id:
    #         return Response({"error": "Lead_Id required for update"}, status=status.HTTP_400_BAD_REQUEST)
    #     try:
    #         lead = Lead.objects.get(Lead_Id=lead_id)
    #     except Lead.DoesNotExist:
    #         return Response({"error": "Lead not found"}, status=status.HTTP_404_NOT_FOUND)
        
    #     serializer = LeadSerializer(lead, data=request.data, partial=True)
    #     if serializer.is_valid():
    #         serializer.save()
    #         return Response(serializer.data)
    #     return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'POST', 'PATCH'])
def lead_banks_view(request, bank_id=None):
    if request.method == 'POST':
        serializer = LeadBanksSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'GET':
        lead_id = request.query_params.get('Lead_Id')
        if lead_id:
            banks = Lead_Banks.objects.filter(Lead_Id=lead_id).order_by('-created_at')
            serializer = LeadBanksSerializer(banks, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)
        elif bank_id:
            try:
                bank = Lead_Banks.objects.get(id=bank_id)
                serializer = LeadBanksSerializer(bank)
                return Response(serializer.data, status=status.HTTP_200_OK)
            except Lead_Banks.DoesNotExist:
                return Response({"error": "Bank record not found"}, status=status.HTTP_404_NOT_FOUND)
        else:
            banks = Lead_Banks.objects.all().order_by('-created_at')
            serializer = LeadBanksSerializer(banks, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PATCH':
        uniqueid = request.query_params.get('uniqueid')

        if not uniqueid:
            return Response(
                {"error": "uniqueid query parameter is required"},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            bank_record = Lead_Banks.objects.get(unquid_Id=uniqueid)
        except Lead_Banks.DoesNotExist:
            return Response(
                {"error": "Bank record not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = LeadBanksSerializer(bank_record, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)




@api_view(['POST'])
def history_view(request, history_id=None):
    if request.method == 'POST':
        serializer = HistorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)



# @api_view(['GET'])
# def lead_summary_view(request):
#     date_str = request.query_params.get('date')

#     if date_str:
#         try:
#             filter_date = datetime.strptime(date_str, "%Y-%m-%d").date()
#         except ValueError:
#             return Response({"error": "Invalid date format. Use YYYY-MM-DD"}, status=400)
#     else:
#         filter_date = None

#     if filter_date:
#         new_leads = Lead.objects.filter(created_at__date=filter_date)
#     else:
#         new_leads = Lead.objects.all()

#     total_new_leads = new_leads.count()

#     new_leads_details = list(new_leads.values(
#         "Lead_Id", "Lead_Name", "Lead_contact", "loan_type", "created_at"
#     ))

#     followups = history.objects.all()

#     if filter_date:
#         followups = followups.filter(visit_date=filter_date)

#     total_followups = followups.count()

#     followup_details = []
#     for f in followups:
#         lead = Lead.objects.filter(Lead_Id=f.Ref_Id).first()
#         followup_details.append({
#             "Lead_Id": f.Ref_Id,
#             "Lead_Name": lead.Lead_Name if lead else None,
#             "visit_date": f.visit_date,
#             "Remarks": f.Remarks,
#         })

#     bank_visits = Lead_Banks.objects.all()

#     if filter_date:
#         bank_visits = bank_visits.filter(given_date=filter_date)

#     total_bank_visits = bank_visits.count()

#     bank_visit_details = []
#     for b in bank_visits:
#         bank_visit_details.append({
#             "Bank_Name": b.Bank_Name,
#             "Remarks": b.Remarks
#         })
  
#     total_incentive = Lead.objects.aggregate(
#         total=Sum('Broker_incentive')
#     )['total'] or 0


#     status_summary = []
#     for lead in Lead.objects.all():
#         if lead.Status.lower() == "completed":
#             status_summary.append({
#                 "Lead_Id": lead.Lead_Id,
#                 "Status": "completed",
#                 "Approved_amount": lead.Approved_amount
#             })
#         else:
#             status_summary.append({
#                 "Lead_Id": lead.Lead_Id,
#                 "Status": lead.Status
#             })


#     data = {
#         "total_new_leads": total_new_leads,
#         #"new_leads_details": new_leads_details,

#         "total_followups": total_followups,
#         #"followup_details": followup_details,

#         "total_bank_visits": total_bank_visits,
#         "bank_visit_details": bank_visit_details,
#         "lead_visit_details": bank_visit_details,
#         "total_incentive": total_incentive,

#         "lead_status_summary": status_summary
#     }

#     return Response(data)

# @api_view(['GET'])
# def dashboard_overview(request):
#     """
#     Get dashboard overview metrics (no authentication/authorization)
#     Returns: New Leads, Follow-ups, Opportunities, Pending Documents, Commission, Today's Tasks
#     """
#     from datetime import date
    
#     today = date.today()
#     current_month_start = date(today.year, today.month, 1)
    
   
#     base_queryset = Lead_Opportunity.objects.all()
    
    
#     new_leads_count_opp = base_queryset.filter(
#         Status='new',
#         Lead_Date=today
#     ).count()
    
#     from .models import Lead
#     new_leads_count_lead = Lead.objects.filter(
#         Status='new',
#         Date__date=today
#     ).count()
    
#     # Total new leads count
#     new_leads_count = new_leads_count_opp + new_leads_count_lead
    
#     # 2. Follow-ups (Next_Visit_Date is today)
#     # Get lead IDs from both Lead_Opportunity and Lead models
#     lead_opp_ids = base_queryset.values_list('Lead_OPP_Id', flat=True)
    
#     # Get lead IDs from Lead model (for new form leads)
#     # Including all leads (no filtering by employee or division)
#     lead_model_ids = list(Lead.objects.all().values_list('Lead_Id', flat=True))
    
#     # Combine all lead IDs
#     all_lead_ids = list(lead_opp_ids) + lead_model_ids
    
#     # Next_Visit_Date is a DateTimeField, so match on the date part
#     followups_count = Updated_Next_Visit_Date.objects.filter(
#         Lead_ID__in=all_lead_ids,
#         Next_Visit_Date__date=today
#     ).count()
    
#     # 3. Opportunities (Status='Opportunity')
#     opportunities_count = base_queryset.filter(Status='Opportunity').count()
    
#     # 4. Pending Documents (Status='Prospect' or documents pending - using Status='Prospect' as proxy)
#     pending_docs_count = base_queryset.filter(Status='Prospect').count()
    
#     # 5. Commission (This Month's Broker_incentive from Lead model)
#     # Note: This is from Lead model, not Lead_Opportunity
#     monthly_commission = Lead.objects.filter(
#         created_at__date__gte=current_month_start,
#         created_at__date__lte=today
#     ).aggregate(
#         total=Sum('Broker_incentive')
#     )['total'] or 0
    
#     # Format commission
#     if monthly_commission >= 100000:
#         commission_display = f'₹{monthly_commission/100000:.1f}L'
#     elif monthly_commission >= 1000:
#         commission_display = f'₹{monthly_commission/1000:.1f}K'
#     else:
#         commission_display = f'₹{int(monthly_commission)}'
    
#     # 6. Today's Tasks (Follow-ups scheduled for today with details)
#     # Get all follow-ups for today from both Lead_Opportunity and Lead models
#     today_visits = Updated_Next_Visit_Date.objects.filter(
#         Next_Visit_Date__date=today
#     ).order_by('TimeStamp', 'id')[:20]  # Get more to filter properly
    
#     todays_tasks = []
#     processed_lead_ids = set()  # Track processed leads to avoid duplicates
    
#     for visit in today_visits:
#         # Skip if we've already processed this lead+date combination
#         visit_key = f"{visit.Lead_ID}_{visit.Next_Visit_Date}"
#         if visit_key in processed_lead_ids:
#             continue
#         processed_lead_ids.add(visit_key)
        
#         # Try to find lead in Lead_Opportunity model first
#         lead = base_queryset.filter(Lead_OPP_Id=visit.Lead_ID).first()
#         customer_name = None
        
#         if lead:
#             customer_name = lead.Customer_Name or lead.Lead_Name
#         else:
#             # Try to find in Lead model
#             lead_model = Lead.objects.filter(Lead_Id=visit.Lead_ID).first()
#             if lead_model:
#                 customer_name = lead_model.Lead_Name
        
#         # Only add if we found a matching lead
#         if customer_name:
#             # Format time from timestamp
#             visit_time = '10:00 AM'  # Default
#             if visit.TimeStamp:
#                 visit_time = visit.TimeStamp.strftime('%I:%M %p')
            
#             # Use "Follow-up Visit" as the title for all follow-ups
#             todays_tasks.append({
#                 'id': str(visit.id),
#                 'title': 'Follow-up Visit',
#                 'time': visit_time,
#                 'icon': 'calendar-clock',
#                 'lead_id': visit.Lead_ID,
#                 'customer_name': customer_name,
#                 'remarks': visit.Remarks or ''
#             })
    
#     # If no tasks from visits, check for bank visits from Lead_Banks model
#     if len(todays_tasks) == 0:
#         from .models import Lead_Banks
#         bank_visits = Lead_Banks.objects.filter(
#             given_date=today
#         )[:3]
#         for bank_visit in bank_visits:
#             todays_tasks.append({
#                 'id': f'bank_{bank_visit.id}',
#                 'title': 'Bank Visit',
#                 'time': '1:30 PM',  # Default time
#                 'icon': 'bank',
#                 'bank_name': bank_visit.Bank_Name,
#                 'remarks': bank_visit.Remarks or ''
#             })
    
#     response_data = {
#         'new_leads': new_leads_count,
#         'follow_ups': followups_count,
#         'opportunities': opportunities_count,
#         'pending_documents': pending_docs_count,
#         'commission': {
#             'amount': float(monthly_commission),
#             'display': commission_display
#         },
#         'todays_tasks': todays_tasks[:5],  # Limit to 5 tasks
#         'last_updated': datetime.now().isoformat()
#     }
    
#     return Response(response_data, status=status.HTTP_200_OK)


@api_view(['GET'])
def dashboard_overview(request):
    """
    Get dashboard overview metrics (no authentication/authorization)
    Returns: New Leads, Follow-ups, Today's Tasks
    """
    from datetime import date
    
    today = date.today()

    base_queryset = Lead_Opportunity.objects.all()

    new_leads_count_opp = base_queryset.filter(
        Status='new',
        Lead_Date=today
    ).count()

    from .models import Lead
    new_leads_count_lead = Lead.objects.filter(
        Status='new',
        Date__date=today
    ).count()

    new_leads_count = new_leads_count_opp + new_leads_count_lead

    lead_opp_ids = base_queryset.values_list('Lead_OPP_Id', flat=True)
    lead_model_ids = list(Lead.objects.all().values_list('Lead_Id', flat=True))

    all_lead_ids = list(lead_opp_ids) + lead_model_ids

    followups_count = Updated_Next_Visit_Date.objects.filter(
        Lead_ID__in=all_lead_ids,
        Next_Visit_Date__date=today
    ).count()

    today_visits = Updated_Next_Visit_Date.objects.filter(
        Next_Visit_Date__date=today
    ).order_by('TimeStamp', 'id')[:20]

    todays_tasks = []
    processed_lead_ids = set()

    for visit in today_visits:
        visit_key = f"{visit.Lead_ID}_{visit.Next_Visit_Date}"
        if visit_key in processed_lead_ids:
            continue
        processed_lead_ids.add(visit_key)

        lead = base_queryset.filter(Lead_OPP_Id=visit.Lead_ID).first()
        customer_name = None

        if lead:
            customer_name = lead.Customer_Name or lead.Lead_Name
        else:
            lead_model = Lead.objects.filter(Lead_Id=visit.Lead_ID).first()
            if lead_model:
                customer_name = lead_model.Lead_Name

        if customer_name:
            visit_time = '10:00 AM'
            if visit.TimeStamp:
                visit_time = visit.TimeStamp.strftime('%I:%M %p')

            todays_tasks.append({
                'id': str(visit.id),
                'title': 'Follow-up Visit',
                'time': visit_time,
                'icon': 'calendar-clock',
                'lead_id': visit.Lead_ID,
                'customer_name': customer_name,
                'remarks': visit.Remarks or ''
            })

    if len(todays_tasks) == 0:
        from .models import Lead_Banks
        bank_visits = Lead_Banks.objects.filter(
            given_date=today
        )[:3]

        for bank_visit in bank_visits:
            todays_tasks.append({
                'id': f'bank_{bank_visit.id}',
                'title': 'Bank Visit',
                'time': '1:30 PM',
                'icon': 'bank',
                'bank_name': bank_visit.Bank_Name,
                'remarks': bank_visit.Remarks or ''
            })

    response_data = {
        'new_leads': new_leads_count,
        'follow_ups': followups_count,
        'todays_tasks': todays_tasks[:5],
        'last_updated': datetime.now().isoformat()
    }

    return Response(response_data, status=status.HTTP_200_OK)
