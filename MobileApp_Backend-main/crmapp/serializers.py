from rest_framework import serializers
from crmapp.models import (Lead_Opportunity, Assign_Opportunity,Lead_Opp_Remarks,Lead_Opp_Priority,Attendance,Parts_Parent,PartsParentHistory,Parent_Quotation_History,Master_Terms_Conditions,Lso_Parent,Lso_Parts,
Invoice_Parent,Invoice_Parts,Matching_Customer_Address,Temp_Parts,Receipt_Parent_Bank,Receipt_Parts_Bank,Master_Customer_Billing,
Temp_Customer_Billing,Parent_Quotation,Accounts_Debit_Credit,Discussion_End_Data,Updated_Next_Visit_Date,Delivery_Challan_Parts,
Delivery_Challan_Parent,Delivery_Challan_Cancel,Master_Type_Of_Purchase,Direct_GRN,Cr_Note_Parent,Cr_Note_Parts,Stock_Audit_Assign,Stock_Audit,
Opening_Balance_Sales,Lso_Invoice_Approval,Master_Lso_Limit_Levels,Master_Group_Code,Purchase_Return,Lso_Parent_History,Lso_Parts_History,
Delivery_Challan_Parts_History,Delivery_Challan_Parent_History,Direct_Voucher,Opening_Balance_Purcharse,Payment_Parts_Bank,
Payment_Parent_Bank,LoanLead,LoanLeadUpdate,Lead,Lead_Banks,history,Master_Bank)

class LeadOpportunitySerializer(serializers.ModelSerializer):
    class Meta:
        model=Lead_Opportunity
        fields="__all__"
class AssignOpportunitySerializer(serializers.ModelSerializer):
    class Meta:
        model = Assign_Opportunity
        fields="__all__"
class LeadOppRemarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead_Opp_Remarks
        fields = "__all__"
class PriorityRemarkSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead_Opp_Priority
        fields = "__all__"


class AttendanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attendance
        fields = "__all__"
        
class MasterBillingSerializer(serializers.ModelSerializer):
    class Meta:
        model=Master_Customer_Billing
        fields="__all__"

class TempCustomerBillingSerializer(serializers.ModelSerializer):
    class Meta:
        model = Temp_Customer_Billing
        fields="__all__"

class ParentQuotationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parent_Quotation
        fields = "__all__"
class PartsParentUpdateListSerializer(serializers.ListSerializer):
    def update(self, instance, validated_data):
        parts_mapping = {(part.Serial_No, part.Document_No): part for part in instance}
        ret = []
        for item_data in validated_data:
            serial_no = item_data.get('Serial_No')
            document_no = item_data.get('Document_No')
            if serial_no and document_no:
                part = parts_mapping.get((serial_no, document_no))
                if part:
                    for attr, value in item_data.items():
                        setattr(part, attr, value)
                    part.save()
                    ret.append(part)
                else:
                    raise serializers.ValidationError(
                        f"No existing record found for Serial_No: {serial_no} and Document_No: {document_no}"
                    )
            else:
                raise serializers.ValidationError("Both Serial_No and Document_No are required for updating parts.")
        return ret
        
class PartsParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parts_Parent
        fields = '__all__'
        list_serializer_class = PartsParentUpdateListSerializer

class PartsHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = PartsParentHistory
        fields = "__all__"

class ParentQuotationHistorySerializers(serializers.ModelSerializer):
    class Meta:
        model = Parent_Quotation_History
        fields = "__all__"
class MasterTermsConditionsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Terms_Conditions
        fields = "__all__"

class LSOParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lso_Parent
        fields = "__all__"

class LSOPartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lso_Parts
        fields = "__all__"

class InvoiceParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice_Parent
        fields = "__all__"

class InvoicePartSerializer(serializers.ModelSerializer):
    class Meta:
        model = Invoice_Parts
        fields = "__all__"

class MatchingCustomerAddressSerializer(serializers.ModelSerializer):
    class Meta:
        model=Matching_Customer_Address
        fields = "__all__"


class TempPartsSerializers(serializers.ModelSerializer):
    class Meta:
        model = Temp_Parts
        fields = "__all__"


class ReceiptParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Receipt_Parent_Bank
        fields = "__all__"

class ReceiptPartsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Receipt_Parts_Bank
        fields = "__all__"          

class AccountsDebitCreditSerializer(serializers.ModelSerializer):
    class Meta:
        model = Accounts_Debit_Credit
        fields = "__all__"
class DiscussionEndDataSerializer(serializers.ModelSerializer):
    class Meta:
        model = Discussion_End_Data
        fields = "__all__"

class UpdatedNextVisitDateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Updated_Next_Visit_Date
        fields = "__all__"


class DeliveryChallanPartsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery_Challan_Parts
        fields = "__all__"

class DeliveryChallanParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery_Challan_Parent
        fields = "__all__"


class DeliveryChallanCancelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery_Challan_Cancel
        fields = "__all__"

class Direct_GRN_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Direct_GRN
        fields = '__all__'


class Type_Of_Purchase_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Type_Of_Purchase
        fields = '__all__'


class CrNoteParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cr_Note_Parent
        fields = '__all__'

class CrNotePartsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cr_Note_Parts
        fields = '__all__'

class Stock_Audit_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Stock_Audit
        fields = '__all__'
class Stock_Audit_Assign_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Stock_Audit_Assign
        fields = '__all__'
class Opening_Balance_Sales_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Opening_Balance_Sales
        fields = '__all__'

class LsoInvoiceApprovalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lso_Invoice_Approval
        fields = '__all__'
class MasterLsoLimitLevelsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Lso_Limit_Levels
        fields = "__all__"

class MasterGroupCodeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Group_Code
        fields = "__all__"


class Purchase_Return_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Purchase_Return
        fields = "__all__"

class LsoParentHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Lso_Parent_History
        fields = "__all__"

class LsoPartsHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Lso_Parts_History
        fields = "__all__"


class DeliveryChallanParentHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery_Challan_Parent_History
        fields = "__all__"

class DeliveryChallanPartsHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Delivery_Challan_Parts_History
        fields = "__all__"

class Direct_Voucher_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Direct_Voucher
        fields = "__all__"

class Opening_Balance_Purcharse_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Opening_Balance_Purcharse
        fields = "__all__"
        
        
class PaymentsParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment_Parent_Bank
        fields = "__all__"

class PaymentsPartsSerializer(serializers.ModelSerializer):
    class Meta:
        model = Payment_Parts_Bank
        fields = "__all__"  

class LoanLeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanLead
        fields = "__all__"

class LoanLeadUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = LoanLeadUpdate
        fields = "__all__"
from rest_framework import serializers
from .models import Lead, Lead_Banks, history

class LeadSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead
        fields = '__all__'
      

class LeadBanksSerializer(serializers.ModelSerializer):
    class Meta:
        model = Lead_Banks
        fields = '__all__'
        

class HistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = history
        fields = '__all__'

class MasterBankSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Bank
        fields = ['Bank_Name', 'unquid_Id']


