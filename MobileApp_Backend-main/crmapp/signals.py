from django.db.models.signals import post_save,pre_save,post_delete
from django.dispatch import receiver
from .models import (Lead_Opportunity, Assign_Opportunity,Quotation_Balance_Quantity,Parent_Quotation,Parts_Parent,
                     Invoice_Balance_Quantity,Lso_Parent,Master_Customer_Billing,Matching_Customer_Address,Temp_Customer_Billing,
                     Invoice_Parent, Invoice_Parts, Accounts_Debit_Credit,Receipt_Parent_Bank,Receipt_Parts_Bank,
                     JournalVoucherHistory,JournalVoucher,Discussion_End_Data,Delivery_Challan_Balance_Quantity,Delivery_Challan_Parent,
                     Delivery_Challan_Parts,Invoice_DC_Balance_Quantity,Delivery_Challan_Cancel,Cr_Note_Balance_Quantity,Lso_Invoice_Approval,
                     Master_Lso_Limit_Levels_History,Master_Lso_Limit_Levels,Stock_Audit_Assign,handle_stock_assignment,Master_Group_Code,
                     Lso_Parts)
from clientapp.models import (Sales,office_details_emp,Master_Designation,Master_Branch,Master_Company_Division,Master_Parts_Data,
                              Organization_Structure)
from django.db import transaction
from django.db.models import Sum
import datetime
from django.db.models import Q, Max,Avg
from rest_framework.response import Response
from rest_framework import status
from django.core.exceptions import ObjectDoesNotExist
from datetime import date
from datetime import timedelta

@receiver(post_save, sender=Lead_Opportunity)
def update_assign_opportunity_with_lead_opp_id(sender, instance, created, **kwargs):

    if instance.Sales_Visit:
        assign_opps = Assign_Opportunity.objects.filter(Sales_Visit=instance.Sales_Visit,Lead_OPP_Id__isnull=True)

        for assign_opp in assign_opps:
            assign_opp.Lead_OPP_Id = instance.Lead_OPP_Id
            assign_opp.save()
            

@receiver(post_save, sender=Quotation_Balance_Quantity)
def update_lso_status(sender, instance, **kwargs):
    from django.db.models.signals import post_save  
    try:
        post_save.disconnect(update_lso_status, sender=Quotation_Balance_Quantity) 

        Balance_Parts = Quotation_Balance_Quantity.objects.filter(Quotation_No=instance.Quotation_No, Part_No=instance.Part_No,Serial_No=instance.Serial_No)
        for Balance_Part in Balance_Parts:
            if instance.Lso == 0:
                Balance_Part.Status = "Pending"
            elif instance.Lso != instance.Quotation_Balance_Quantity:
                Balance_Part.Status = "Partial"
            elif instance.Lso == instance.Quotation_Balance_Quantity:
                Balance_Part.Status = "Complete"
            else:
                Balance_Part.Status = None
            Balance_Part.save(update_fields=["Status"]) 
    finally:
        post_save.connect(update_lso_status, sender=Quotation_Balance_Quantity) 


@receiver(post_save,sender=Quotation_Balance_Quantity)
def update_parts_parent_lso_status(sender,instance,**kwargs):
    quotation_no=instance.Quotation_No
    related_rows = Quotation_Balance_Quantity.objects.filter(Quotation_No=quotation_no)
    statuses = set(related_row.Status for related_row in related_rows)
    if statuses == {"Pending"}:
        lso_status = "Pending"
    elif statuses == {"Complete"}:
        lso_status = "Complete"
    else:
        lso_status = "Partial"
    try:
        parent_quotation = Parent_Quotation.objects.get(Document_No=quotation_no)
        parent_quotation.Lso_Status = lso_status
        parent_quotation.save()
    except Parts_Parent.DoesNotExist:
        print(f"No Parts_Parent found for Document_No: {quotation_no}")


@receiver(post_save,sender=Invoice_Balance_Quantity)
def update_invoice_status(sender,instance,**kwargs):
    from django.db.models.signals import post_save 
    try:
        post_save.disconnect(update_invoice_status, sender=Invoice_Balance_Quantity) 
        Balance_Parts=Invoice_Balance_Quantity.objects.filter(Lso_No=instance.Lso_No,Part_No=instance.Part_No,Lso_Serial_No=instance.Lso_Serial_No)
        for Balance_Part in Balance_Parts:
            if instance.Invoice == 0:
                Balance_Part.Status = "Pending"
            elif instance.Invoice != instance.Invoice_Balance_Quantity:
                Balance_Part.Status = "Partial"
            elif instance.Invoice == instance.Invoice_Balance_Quantity:
                Balance_Part.Status = "Complete"
            else:
                Balance_Part.Status = None
            Balance_Part.save(update_fields=["Status"])
    finally:
        post_save.connect(update_invoice_status, sender=Invoice_Balance_Quantity) 
@receiver(post_save,sender=Invoice_Balance_Quantity)
def update_parts_parent_Invoice_status(sender,instance,**kwargs):
    lso_number=instance.Lso_No
    related_rows = Invoice_Balance_Quantity.objects.filter(Lso_No=lso_number)
    statuses = set(related_row.Status for related_row in related_rows)
    if statuses == {"Pending"}:
        Invoice_Status = "Pending"
    elif statuses == {"Complete"}:
        Invoice_Status = "Complete"
    else:
        Invoice_Status = "Partial"
    try:
        lso_quotation = Lso_Parent.objects.get(Lso_Number=lso_number)
        lso_quotation.Invoice_Status = Invoice_Status
        lso_quotation.save()
    except Lso_Parent.DoesNotExist:
        print(f"No Lso_Parent found for Lso_No: {lso_number}")

@receiver(post_save,sender=Master_Customer_Billing)
def update_parent_quotation(sender,instance,created,**kwargs):
    if created :

        parent_quotations=Parent_Quotation.objects.filter(Billing_Serial_No=instance.Serial_No)

        for parent_quotation in parent_quotations:
            parent_quotation.Customer_Name = instance.Customer_Name
            parent_quotation.Customer_Code = instance.Customer_Code
            parent_quotation.Customer_Sub_Code = instance.Sub_Code
            parent_quotation.Customer_Address = instance.Address1
            parent_quotation.Customer_City = instance.City
            parent_quotation.Customer_Pin_Code = instance.Pin_Code
            parent_quotation.Customer_State = instance.State
            parent_quotation.Customer_Gst = instance.gst
            parent_quotation.Customer_Email = instance.email
            parent_quotation.Customer_Contact_Person = instance.Contact_Person
            parent_quotation.Customer_Mobile_Number = instance.Contact_Number
            parent_quotation.Customer_Code = instance.Customer_Code
            parent_quotation.Customer_Group_Code = instance.Group_Code
            parent_quotation.save()


        parent_quotations_consignees=Parent_Quotation.objects.filter(Consignee_Serial_No=instance.Serial_No)

        for parent_quotation_consignee in parent_quotations_consignees:
            parent_quotation_consignee.Consignee_Sub_Code = instance.Sub_Code
            parent_quotation_consignee.Consignee_Address = instance.Address1
            parent_quotation_consignee.Consignee_City = instance.City
            parent_quotation_consignee.Consignee_Pin_Code = instance.Pin_Code
            parent_quotation_consignee.Consignee_State = instance.State
            parent_quotation_consignee.Consignee_Gst = instance.gst
            parent_quotation_consignee.Consignee_Email = instance.email
            parent_quotation_consignee.Customer_Contact_Person = instance.Contact_Person
            parent_quotation_consignee.Consignee_Mobile_Number = instance.Contact_Number
            parent_quotation_consignee.Consignee_Customer_Code = instance.Customer_Code
            parent_quotation_consignee.save()

@receiver(post_save, sender=Matching_Customer_Address)
def update_temp_customer_billing(sender, instance, created, **kwargs):
    if created:
        try:
            temp_customer = Temp_Customer_Billing.objects.get(Temp_Customer_Code=instance.Temp_Customer_Code)
            temp_customer.Customer_Code = instance.Customer_Code
            temp_customer.Status = "approved"
            temp_customer.save()
        except Temp_Customer_Billing.DoesNotExist:
            pass                                   


@receiver(post_save, sender=Invoice_Parent)
def create_accounts_entries(sender, instance, created, **kwargs):
    if not created:
        return
    def create_entries():
        invoice_number = instance.Invoice_Number
        Invoice_date = instance.Invoice_Date
        total_amount = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(Sum('Total_Amount'))['Total_Amount__sum'] or 0
        taxable_value = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(Sum('Taxable_Value'))['Taxable_Value__sum'] or 0
        cgst_amount = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(Sum('CGST_Amount'))['CGST_Amount__sum'] or 0
        sgst_amount = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(Sum('SGST_Amount'))['SGST_Amount__sum'] or 0
        igst_amount = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(Sum('IGST_Amount'))['IGST_Amount__sum'] or 0
        entries = [
            Accounts_Debit_Credit(
                Voucher_Type="Invoice",
                Document_No=invoice_number,
                Account=instance.Sales_Account,
                Debit=None,
                Credit=total_amount,
                Document_Date = Invoice_date
            ),
            Accounts_Debit_Credit(
                Voucher_Type="Invoice",
                Document_No=invoice_number,
                Account=instance.Customer_Name,
                Debit=taxable_value,
                Credit=None,
                Document_Date = Invoice_date
            ),
        ]

        if cgst_amount > 0 and sgst_amount > 0:
            entries.append(
                Accounts_Debit_Credit(
                    Voucher_Type="Invoice",
                    Document_No=invoice_number,
                    Account="CGST",
                    Debit=cgst_amount,
                    Credit=None,
                    Document_Date = Invoice_date
                )
            )
            entries.append(
                Accounts_Debit_Credit(
                    Voucher_Type="Invoice",
                    Document_No=invoice_number,
                    Account="SGST",
                    Debit=sgst_amount,
                    Credit=None,
                    Document_Date = Invoice_date
                )
            )
        else:
            entries.append(
                Accounts_Debit_Credit(
                    Voucher_Type="Invoice",
                    Document_No=invoice_number,
                    Account="IGST",
                    Debit=igst_amount,
                    Credit=None,
                    Document_Date = Invoice_date
                )
            )
        Accounts_Debit_Credit.objects.bulk_create(entries)
    transaction.on_commit(create_entries)

@receiver(post_save, sender=Receipt_Parent_Bank)
def create_or_update_receipt_entries(sender, instance, created, **kwargs):
    def create_entries():
        receipt_number = instance.Receipt_No
        receipt_date = instance.Receipt_Date
        Accounts_Debit_Credit.objects.filter(Document_No=receipt_number, Voucher_Type="Receipt").delete()
        receipt_amount = (
            Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_number)
            .aggregate(Sum('Amount'))
            .get('Amount__sum') or 0
        )
        entries = [
            Accounts_Debit_Credit(
                Voucher_Type="Receipt",
                Document_No=receipt_number,
                Account=instance.Bank_Cash,
                Debit=receipt_amount,
                Credit=None,
                Document_Date=receipt_date
            )
        ]
        receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_number)
        for part in receipt_parts:
            entries.append(
                Accounts_Debit_Credit(
                    Voucher_Type="Receipt",
                    Document_No=receipt_number,
                    Account=part.Customer_Name,
                    Debit=None,
                    Credit=part.Amount,
                    Document_Date=receipt_date
                )
            )
        Accounts_Debit_Credit.objects.bulk_create(entries)
    transaction.on_commit(create_entries)
   
# @receiver(post_save, sender=Receipt_Parent_Bank)
# def create_receipt_entries(sender, instance, created, **kwargs):
#     if not created:
#         return
#     def create_entries():
#         receipt_number = instance.Receipt_No
#         receipt_date = instance.Receipt_Date
#         receipt_amount = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_number).aggregate(Sum('Amount')).get('Amount__sum', 0) or 0
#         entries = [
#             Accounts_Debit_Credit(
#                 Voucher_Type="Receipt",
#                 Document_No=receipt_number,
#                 Account=instance.Bank_Cash,
#                 Debit=receipt_amount,
#                 Credit=None,
#                 Document_Date = receipt_date
#             )
#         ]
#         receipt_parts = Receipt_Parts_Bank.objects.filter(Receipt_No=receipt_number)
#         for part in receipt_parts:
#             entries.append(
#                 Accounts_Debit_Credit(
#                     Voucher_Type="Receipt",
#                     Document_No=receipt_number,
#                     Account=part.Customer_Name,
#                     Debit=None,
#                     Credit=part.Amount,
#                     Document_Date = receipt_date
                
#                 )
#             )
#         Accounts_Debit_Credit.objects.bulk_create(entries)
#     transaction.on_commit(create_entries)

@receiver(post_save, sender=JournalVoucher)
def create_journal_voucher_history(sender, instance, **kwargs):
    JournalVoucherHistory.objects.create(
                Voucher_Type=instance.Voucher_Type,
                Document_No=instance.Document_No,
                Document_Date=instance.Document_Date,
                Account=instance.Account,
                Debit=instance.Debit,
                Credit=instance.Credit,
                Narration=instance.Narration,
                Reference=instance.Reference,
                Updated_At =  datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                Created_Emp_No = instance.Created_Emp_No,
                Branch=instance.Branch,
                Division=instance.Division,
                Academic_Year=instance.Academic_Year
    )

@receiver(post_save,sender=Sales)
def Update_Assign_Status(sender,instance,created,**kwargs):
    Assigns=Assign_Opportunity.objects.filter(Lead_OPP_Id=instance.Lead_ID,Assign_Emp_No=instance.Emp_No,Assign_Status__isnull=True)
    for Assign in Assigns:
        Assign.Assign_Status="Completed"
        Assign.save()

@receiver(post_save,sender=Sales)
def Update_Quotation_Lead(sender,instance,created,**kwargs):
    Leads=Lead_Opportunity.objects.filter(Q(Lead_OPP_Id=instance.Lead_ID) & Q(Lead_Quotation=[]))
    for Lead in Leads:
        Lead.Lead_Quotation=instance.Quotation
        Lead.save()


@receiver(post_save,sender=Sales)
def Update_Lso_Lead(sender,instance,created,**kwargs):
    Leads=Lead_Opportunity.objects.filter(Q(Lead_OPP_Id=instance.Lead_ID) & Q(Lead_Lso=[]))
    for Lead in Leads:
        Lead.Lead_Lso=instance.Lso
        Lead.save()


@receiver(post_save,sender=Sales)
def Update_Invoice_Lead(sender,instance,created,**kwargs):
    Leads=Lead_Opportunity.objects.filter(Q(Lead_OPP_Id=instance.Lead_ID) & Q(Lead_Invoice=[]))
    for Lead in Leads:
        Lead.Lead_Invoice=instance.Invoice
        Lead.save()


@receiver(post_save, sender=Sales)
def Update_Lead_Status(sender, instance, created, **kwargs):
    lead_id = instance.Lead_ID
    office_details=office_details_emp.objects.get(Emp_No=instance.Emp_No)
    Lead_Count = Sales.objects.filter(Lead_ID=lead_id).count()
    if Lead_Count > 2:
        lead_opportunities = Lead_Opportunity.objects.filter(Lead_OPP_Id=lead_id, Status="Lead")
        for lead_opp in lead_opportunities:
            lead_opp.Status = "Opportunity"
            lead_opp.Updated_Emp_Name = office_details.Emp_Name
            lead_opp.Updated_Emp_No = instance.Emp_No
            lead_opp.save()

from geopy.geocoders import Nominatim
from django.core.cache import cache 
geolocator = Nominatim(user_agent="geoapi", timeout=5)

def get_cached_address(lat, lon):
    cache_key = f"addr_{lat}_{lon}"
    address = cache.get(cache_key)

    if not address:
        location = geolocator.reverse((lat, lon), exactly_one=True)
        if location:
            address = location.address
            cache.set(cache_key, address, timeout=86400)
    return address

@receiver(post_save, sender=Sales)
def update_start_address_on_save(sender, instance, created, **kwargs):

    if created and instance.Start_Latitude and instance.Start_Longitude:
        try:
            address = get_cached_address(instance.Start_Latitude, instance.Start_Longitude)
            if address:
                instance.Discussion_Start = address
                instance.save(update_fields=['Discussion_Start'])
        except Exception as e:
            print(f"Error fetching start address: {e}")

@receiver(post_save, sender=Discussion_End_Data)
def update_end_address_on_save(sender, instance, created, **kwargs):
    if created and instance.End_Latitude and instance.End_Longitude:
        try:
            address = get_cached_address(instance.End_Latitude, instance.End_Longitude)
            if address:
                instance.Discussion_End = address
                instance.save(update_fields=['Discussion_End'])
                update_sales_data(instance)
        except Exception:
            pass


def update_sales_data(instance):
    if instance.Visit_Id:
        try:
            sales_record = Sales.objects.filter(visit=instance.Visit_Id).first()
            if sales_record:
                sales_record.End_Latitude = instance.End_Latitude
                sales_record.End_Longitude = instance.End_Longitude
                sales_record.Discussion_End = instance.Discussion_End
                # sales_record.save(update_fields=['End_Latitude', 'End_Longitude', 'Discussion_End'])
                sales_record.End_TimeStamp = instance.End_TimeStamp
                # sales_record.End_TimeStamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                sales_record.save(update_fields=['End_Latitude', 'End_Longitude', 'Discussion_End','End_TimeStamp'])
        except Exception:
            pass


@receiver(post_save, sender=Master_Designation)
def update_employee_levels(sender, instance, **kwargs):
    matching_emps = office_details_emp.objects.filter(Designation=instance.Designation)
    new_level = f"Level{instance.Range}"
    matching_emps.update(Level=new_level)


@receiver(post_save,sender=Receipt_Parts_Bank)
def update_Parent_receipt_Parts(sender,instance,created,**kwargs):
    if created and instance.Receipt_No and instance.Receipt_Count:
        try:
            parent = Receipt_Parent_Bank.objects.get(Receipt_No=instance.Receipt_No)
            parts_list = parent.Receipt_Parts or []

            if instance.Receipt_Count not in parts_list:
                parts_list.append(instance.Receipt_Count)
                parent.Receipt_Parts = parts_list
                parent.save()
        except Exception as e:
            return Response({"Error":str(e)},status=status.HTTP_500_INTERNAL_SERVER_ERROR)
        
@receiver(post_save,sender=Delivery_Challan_Balance_Quantity)
def update_delivery_challan_status(sender,instance,**kwargs):
    from django.db.models.signals import post_save
    try:
        post_save.disconnect(update_delivery_challan_status,sender=Delivery_Challan_Balance_Quantity)
        Balance_Parts=Delivery_Challan_Balance_Quantity.objects.filter(Lso_No=instance.Lso_No,Part_No=instance.Part_No,Lso_Serial_No=instance.Lso_Serial_No)
        for Balance_Part in Balance_Parts:
            if instance.Delivery_Challan==0:
                Balance_Part.Status="Pending"
            elif instance.Delivery_Challan != instance.Delivery_Challan_Balance_Quantity:
                Balance_Part.Status="Partial"
            elif instance.Delivery_Challan == instance.Delivery_Challan_Balance_Quantity:
                Balance_Part.Status="Complete"
            else:
                Balance_Part.Status=None
            Balance_Part.save(update_fields=["Status"])
    finally:
        post_save.connect(update_delivery_challan_status,sender=Delivery_Challan_Balance_Quantity)

@receiver(post_save,sender=Delivery_Challan_Balance_Quantity)
def update_parts_parent_Delivery_Challan_Status(sender,instance,**kwargs):
    lso_number=instance.Lso_No
    related_rows = Delivery_Challan_Balance_Quantity.objects.filter(Lso_No=lso_number)
    statuses = set(related_rows.Status for related_rows in related_rows)
    if statuses == {"Pending"}:
        Dc_Status = "Pending"
    elif statuses == {"Complete"}:
        Dc_Status = "Complete"
    else:
        Dc_Status = "Partial"
    try:
        lso_quotation = Lso_Parent.objects.get(Lso_Number=lso_number)
        lso_quotation.Dc_Status = Dc_Status
        lso_quotation.save()
    except Lso_Parent.DoesNotExist:
        print(f"No Lso_Parent found for Lso_Number: {lso_number}")

@receiver(post_save,sender=Invoice_Parent)
def create_delivery_challan_parent(sender,instance,created,**kwargs):
    if created and instance.Invoice_Lso_Status == "Yes":
        if Delivery_Challan_Parent.objects.filter(Invoice_Number=instance.Invoice_Number).exists():
            return
        delivery_challan_no = generate_delivery_challan_number(
            branch = instance.Branch,
            division = instance.Division,
            date = instance.Invoice_Date
        )
        Delivery_Challan_Parent.objects.create(
            Employee_Division=instance.Employee_Division,
            Employee_Company=instance.Employee_Company,
            Document_No=instance.Document_No,
            Document_Date=instance.Document_Date,
            Customer_Name=instance.Customer_Name,
            Customer_Code=instance.Customer_Code,
            Billing_Serial_No=instance.Billing_Serial_No,
            Customer_Sub_Code=instance.Customer_Sub_Code,
            Customer_Address=instance.Customer_Address,
            Customer_City=instance.Customer_City,
            Customer_Pin_Code=instance.Customer_Pin_Code,
            Customer_State=instance.Customer_State,
            Customer_Gst=instance.Customer_Gst,
            Customer_Group_Code=instance.Customer_Group_Code,
            Consignee_Serial_No=instance.Consignee_Serial_No,
            Consignee_Customer_Code=instance.Consignee_Customer_Code,
            Consignee_Sub_Code=instance.Consignee_Sub_Code,
            Consignee_Address=instance.Consignee_Address,
            Consignee_City=instance.Consignee_City,
            Consignee_Pin_Code=instance.Consignee_Pin_Code,
            Consignee_State=instance.Consignee_State,
            Consignee_Gst=instance.Consignee_Gst,
            Branch=instance.Branch,
            Branch_GST=instance.Branch_GST,
            Branch_Email=instance.Branch_Email,
            Branch_Address=instance.Branch_Address,
            Branch_Region=instance.Branch_Region,
            Company_Name=instance.Company_Name,
            Cost_Center=instance.Cost_Center,
            Branch_Code=instance.Branch_Code,
            Division=instance.Division,
            Sales_Executive=instance.Sales_Executive,
            Narration=instance.Narration,
            Customer_Enq_Ref=instance.Customer_Enq_Ref,
            Customer_Enq_Date=instance.Customer_Enq_Date,
            Contact_Person=instance.Contact_Person,
            Sales_Enq_No=instance.Sales_Enq_No,
            Sales_Enq_Date=instance.Sales_Enq_Date,
            Validity_Period=instance.Validity_Period,
            Validity_Period_Date=instance.Validity_Period_Date,
            Academic_Year=instance.Academic_Year,
            Payment_Terms=instance.Payment_Terms,
            Cp_Mobile_No=instance.Cp_Mobile_No,
            Dms_Ticket_No=instance.Dms_Ticket_No,
            Dms_Ticket_Date=instance.Dms_Ticket_Date,
            Is_Igst=instance.Is_Igst,
            Place_Of_Supply=instance.Place_Of_Supply,
            Version=instance.Version,
            Es_En_No=instance.Es_En_No,
            Temp_quote_Number=instance.Temp_quote_Number,
            Template_Name=instance.Template_Name,
            Terms_Condition=instance.Terms_Condition,
            Created_By_Emp_No=instance.Created_By_Emp_No,
            modified_by_Emp_No=instance.modified_by_Emp_No,
            Created_Times_Stamp=instance.Created_Times_Stamp,
            modified_Times_Stamp=instance.modified_Times_Stamp,
            Po_Date=instance.Po_Date,
            Po_Amount=instance.Po_Amount,
            Po_Number=instance.Po_Number,
            Po_Attachment=instance.Po_Attachment,
            Lso_Number=instance.Lso_Number,
            Lso_Date=instance.Lso_Date,
            Timestamp=instance.Timestamp,
            Customer_Email=instance.Customer_Email,
            Customer_Contact_Person=instance.Customer_Contact_Person,
            Customer_Mobile_Number=instance.Customer_Mobile_Number,
            Consignee_Email=instance.Consignee_Email,
            Consignee_Contact_Person=instance.Consignee_Contact_Person,
            Consignee_Mobile_Number=instance.Consignee_Mobile_Number,
            Branch_State=instance.Branch_State,
            Shipping_Instructions=instance.Shipping_Instructions,
            Consignee_Customer_Name=instance.Consignee_Customer_Name,
            Dispatch_Through=instance.Dispatch_Through,
            Destination=instance.Destination,
            Transport_Mode = instance.Transport_Mode,
            Transport_Id = instance.Transport_Id,
            Transport_Name = instance.Transport_Name,
            Vehicle_No = instance.Vehicle_No,
            Delivery_Challan_No = delivery_challan_no,
            Delivery_Challan_Date = instance.Invoice_Date,
            Cerdit_Days = instance.Cerdit_Days,
            Cerdit_Date = instance.Cerdit_Date,
            Lr_Number = instance.Lr_Number,
            Lr_Date = instance.Lr_Date,
            Ware_House = instance.Ware_House,
            Sales_Account = instance.Sales_Account,
            Invoice_Number = instance.Invoice_Number,
            Invoice_Date = instance.Invoice_Date,
            Type = "Invoice"
        )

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
            Employee_Division=division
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

def generate_delivery_challan_serial_no(delivery_challan_no):
    count = Delivery_Challan_Parts.objects.filter(Delivery_Challan_No=delivery_challan_no).count() + 1
    return f"{count}-{delivery_challan_no}"
@receiver(post_save,sender=Invoice_Parts)
def create_delivery_challan_Part(sender,instance,created,**kwargs):
    if created and instance.Invoice_Lso_Status == "Yes":
        try:
            delivery_challan_parent = Delivery_Challan_Parent.objects.get(Invoice_Number=instance.Invoice_Number)
            delivery_challan_no = delivery_challan_parent.Delivery_Challan_No
        except Delivery_Challan_Parent.DoesNotExist:
            delivery_challan_no = None
        delivery_challan_serial_no = generate_delivery_challan_serial_no(delivery_challan_no)
        Delivery_Challan_Parts.objects.create(
            Document_No=instance.Document_No,
            Document_Date=instance.Document_Date,
            item=instance.item,
            item_no=instance.item_no,
            Part_Desc=instance.Part_Desc,
            HSN_Code=instance.HSN_Code,
            Units=instance.Units,
            Quantity=instance.Quantity,
            Selling_Price=instance.Selling_Price,
            Rate_Difference=instance.Rate_Difference,
            Rate=instance.Rate,
            Gross=instance.Gross,
            Discount=instance.Discount,
            Discount_Amount=instance.Discount_Amount,
            Taxable_Value=instance.Taxable_Value,
            Tax_Percentage=instance.Tax_Percentage,
            Tax_Amount=instance.Tax_Amount,
            Stock_Availability=instance.Stock_Availability,
            CGST=instance.CGST,
            CGST_Amount=instance.CGST_Amount,
            SGST=instance.SGST,
            SGST_Amount=instance.SGST_Amount,
            IGST=instance.IGST,
            IGST_Amount=instance.IGST_Amount,
            Total_Amount=instance.Total_Amount,
            Cess=instance.Cess,
            Remarks=instance.Remarks,
            Serial_No=instance.Serial_No,
            Lso_Serial_No=instance.Lso_Serial_No,
            Version=instance.Version,
            Temp_quote_Number=instance.Temp_quote_Number,
            Ltrs=instance.Ltrs,
            Part_Date=instance.Part_Date,
            Created_By_Emp_No=instance.Created_By_Emp_No,
            modified_by_Emp_No=instance.modified_by_Emp_No,
            Created_Times_Stamp=instance.Created_Times_Stamp,
            modified_Times_Stamp=instance.modified_Times_Stamp,
            Lso_Number=instance.Lso_Number,
            Delivery_Challan_No=delivery_challan_no,
            Timestamp=instance.Timestamp,
            Delivery_Challan_Serial_No=delivery_challan_serial_no,
            Update=instance.Update,
            Part_Serial_No=instance.Part_Serial_No,
            Invoice_Number=instance.Invoice_Number,
            Invoice_Serial_No=instance.Invoice_Serial_No
        )

@receiver(post_save,sender=Invoice_DC_Balance_Quantity)
def update_invoice_delivery_challan_status(sender,instance,**kwargs):
    from django.db.models.signals import post_save
    try:
        post_save.disconnect(update_invoice_delivery_challan_status,sender=Invoice_DC_Balance_Quantity)
        Balance_Parts=Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=instance.Delivery_Challan_No,Part_No=instance.Part_No,Delivery_Challan_Serial_No=instance.Delivery_Challan_Serial_No)
        for Balance_Part in Balance_Parts:
            if instance.Invoice==0:
                Balance_Part.Status="Pending"
            elif instance.Invoice != instance.Invoice_DC_Balance_Quantity:
                Balance_Part.Status="Partial"
            elif instance.Invoice == instance.Invoice_DC_Balance_Quantity:
                Balance_Part.Status="Complete"
            else:
                Balance_Part.Status=None
            Balance_Part.save(update_fields=["Status"])
    finally:
        post_save.connect(update_invoice_delivery_challan_status,sender=Invoice_DC_Balance_Quantity)

# @receiver(post_save,sender=Invoice_DC_Balance_Quantity)
# def update_parts_parent_Invoice_Delivery_Challan_Status(sender,instance,**kwargs):
#     Delivery_Challan_Number=instance.Delivery_Challan_No
#     related_rows = Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=Delivery_Challan_Number)
#     statuses = set(related_rows.Status for related_rows in related_rows)
#     if statuses == {"Pending"}:
#         Invoice_Status = "Pending"
#     elif statuses == {"Complete"}:
#         Invoice_Status = "Complete"
#     else:
#         Invoice_Status = "Partial"
#     try:
#         Delivery_Challan_quotation = Delivery_Challan_Parent.objects.get(Delivery_Challan_No=Delivery_Challan_Number)
#         Delivery_Challan_quotation.Invoice_Status = Invoice_Status
#         Delivery_Challan_quotation.save()
#     except Delivery_Challan_Parent.DoesNotExist:
#         print(f"No Delivery_Challan_Parent found for Delivery_Challan_No: {Delivery_Challan_Number}")

@receiver(post_save,sender=Invoice_DC_Balance_Quantity)
def update_parts_parent_Invoice_Delivery_Challan_Status(sender,instance,**kwargs):
    Delivery_Challan_Number=instance.Delivery_Challan_No
    related_rows = Invoice_DC_Balance_Quantity.objects.filter(Delivery_Challan_No=Delivery_Challan_Number)
    statuses = set(related_rows.Status for related_rows in related_rows)
    try:
        Delivery_Challan_quotation = Delivery_Challan_Parent.objects.get(Delivery_Challan_No=Delivery_Challan_Number)
        if Delivery_Challan_quotation.Type == "Invoice":
            Invoice_Status = "Complete"
        else:
            if statuses == {"Pending"}:
                Invoice_Status = "Pending"
            elif statuses == {"Complete"}:
                Invoice_Status = "Complete"
            else:
                Invoice_Status = "Partial"
        Delivery_Challan_quotation.Invoice_Status = Invoice_Status
        Delivery_Challan_quotation.save()
    except Delivery_Challan_Parent.DoesNotExist:
        print(f"No Delivery_Challan_Parent found for Delivery_Challan_No: {Delivery_Challan_Number}")


@receiver(post_save,sender=Delivery_Challan_Parent)
def update_invoice_with_challan(sender,instance,created,**kwargs):
    if created:
        try:
            invoice=Invoice_Parent.objects.get(Invoice_Number=instance.Invoice_Number)
            if instance.Delivery_Challan_No not in invoice.Delivery_Challan_Invoice:
                invoice.Delivery_Challan_Invoice.append(instance.Delivery_Challan_No)
                invoice.save()
        except Invoice_Parent.DoesNotExist:
            pass

@receiver(post_save,sender=Invoice_Parent)
def update_challan_with_invoice(sender,instance,created,**kwargs):
    if created:
        try:
            challan=Delivery_Challan_Parent.objects.get(Delivery_Challan_No=instance.Delivery_Challan_No)
            if instance.Invoice_Number not in challan.Invoice_Delivery_Challan:
                challan.Invoice_Delivery_Challan.append(instance.Invoice_Number)
                challan.save()
        except Delivery_Challan_Parent.DoesNotExist:
            pass

@receiver(post_save,sender=Delivery_Challan_Cancel)
def update_cancel_quantity_in_balance(sender,instance,created,**kwargs):
    if created:
        try:
            balance_record = Invoice_DC_Balance_Quantity.objects.get(Delivery_Challan_Serial_No=instance.Delivery_Challan_Serial_No)
            balance_record.Cancel_Quantity += instance.Cancel_Quantity
            balance_record.save()
        except Invoice_DC_Balance_Quantity.DoesNotExist:
            pass  

@receiver(post_save, sender=Delivery_Challan_Balance_Quantity)
def update_invoice_dc(sender, instance, **kwargs):
    try:
        invoice_balance = Invoice_Balance_Quantity.objects.filter(Lso_Serial_No=instance.Lso_Serial_No).first()
        if invoice_balance:
            invoice_rows = Invoice_DC_Balance_Quantity.objects.filter(Lso_Serial_No=instance.Lso_Serial_No)
            total_invoice = sum(row.Invoice for row in invoice_rows)
            invoice_balance.Dc = invoice_balance.Delivery_Challan - total_invoice
            invoice_balance.save()
    except Exception as e:
        print(f"Error updating Invoice_Balance_Quantity Dc: {e}")

@receiver(post_save,sender=Cr_Note_Balance_Quantity)
def update_cr_note_status(sender,instance,**kwargs):
    from django.db.models.signals import post_save 
    try:
        post_save.disconnect(update_cr_note_status, sender=Cr_Note_Balance_Quantity) 
        Balance_Parts=Cr_Note_Balance_Quantity.objects.filter(Invoice_Number=instance.Invoice_Number,Part_No=instance.Part_No,Invoice_Serial_No=instance.Invoice_Serial_No)
        for Balance_Part in Balance_Parts:
            if instance.Cr_Note == 0:
                Balance_Part.Status = "Pending"
            elif instance.Cr_Note != instance.Cr_Note_Balance_Quantity:
                Balance_Part.Status = "Partial"
            elif instance.Cr_Note == instance.Cr_Note_Balance_Quantity:
                Balance_Part.Status = "Complete"
            else:
                Balance_Part.Status = None
            Balance_Part.save(update_fields=["Status"])
    finally:
        post_save.connect(update_cr_note_status, sender=Cr_Note_Balance_Quantity) 


@receiver(post_save,sender=Cr_Note_Balance_Quantity)
def update_parts_parent_Cr_Note_status(sender,instance,**kwargs):
    invoice_number=instance.Invoice_Number
    related_rows = Cr_Note_Balance_Quantity.objects.filter(Invoice_Number=invoice_number)
    statuses = set(related_row.Status for related_row in related_rows)
    if statuses == {"Pending"}:
        Cr_Note_Status = "Pending"
    elif statuses == {"Complete"}:
        Cr_Note_Status = "Complete"
    else:
        Cr_Note_Status = "Partial"
    try:
        invoice_quotation = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
        invoice_quotation.Cr_Note_Status = Cr_Note_Status
        invoice_quotation.save()
    except Invoice_Parent.DoesNotExist:
        print(f"No Invoice_Parent found for Invoice_Numer: {invoice_number}")



@receiver([post_save, post_delete], sender=Receipt_Parts_Bank)
def update_payment_status(sender, instance, **kwargs):
    from .models import Invoice_Parent, Invoice_Parts
    references = instance.Reference or []
    invoice_numbers = [ref.get('Invoice_Number') for ref in references if ref.get('Invoice_Number')]
    for invoice_number in invoice_numbers:
        if not invoice_number:
            continue
        with transaction.atomic():
            try:
                invoice_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
                invoice_amount = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(total=Sum('Total_Amount'))['total'] or 0
                paid_amount = 0
                all_receipts = Receipt_Parts_Bank.objects.filter(Reference__contains=[{"Invoice_Number": invoice_number}])
                for receipt in all_receipts:
                    for ref in receipt.Reference:
                        if ref.get('Invoice_Number') == invoice_number:
                            paid_amount += ref.get('amount', 0)
                if paid_amount >= invoice_amount:
                    invoice_parent.Payment_Status = 'Paid'
                elif paid_amount == 0:
                    invoice_parent.Payment_Status = 'Pending'
                else:
                    invoice_parent.Payment_Status = 'Partial'
                invoice_parent.save()
            except Invoice_Parent.DoesNotExist:
                continue
            except Exception as e:
                continue

@receiver([post_save, post_delete], sender=Invoice_Parts)
def update_payment_status_from_invoice_parts(sender, instance, **kwargs):
    from .models import Invoice_Parent, Receipt_Parts_Bank
    invoice_number = instance.Invoice_Number
    if not invoice_number:
        return
    with transaction.atomic():
        try:
            invoice_parent = Invoice_Parent.objects.get(Invoice_Number=invoice_number)
            invoice_amount = Invoice_Parts.objects.filter(Invoice_Number=invoice_number).aggregate(total=Sum('Total_Amount'))['total'] or 0
            paid_amount = 0
            all_receipts = Receipt_Parts_Bank.objects.filter(Reference__contains=[{"Invoice_Number": invoice_number}])
            for receipt in all_receipts:
                for ref in receipt.Reference:
                    if ref.get('Invoice_Number') == invoice_number:
                        paid_amount += ref.get('amount', 0)
            if paid_amount >= invoice_amount:
                invoice_parent.Payment_Status = 'Paid'
            elif paid_amount == 0:
                invoice_parent.Payment_Status = 'Pending'
            else:
                invoice_parent.Payment_Status = 'Partial'
            invoice_parent.save()
        except Invoice_Parent.DoesNotExist:
            return
        except Exception as e:
            return



@receiver(post_save, sender=Invoice_Parent)
def update_invoice_numbers(sender, instance, created, **kwargs):
    if created:
        approval_id = instance.Lso_Approved_Id
        try:
            approval = Lso_Invoice_Approval.objects.get(Lso_Invoice_Approval_Id=approval_id)
            invoice_list = approval.Invoice_Numbers or []
            if instance.Invoice_Number not in invoice_list:
                invoice_list.append(instance.Invoice_Number)
                approval.Invoice_Numbers = invoice_list
                approval.save()
        except Lso_Invoice_Approval.DoesNotExist:
            pass


@receiver(post_save, sender=Delivery_Challan_Parent)
def update_dc_numbers(sender, instance, created, **kwargs):
    if created:
        approval_id = instance.Lso_Approved_Id
        try:
            approval = Lso_Invoice_Approval.objects.get(Lso_Invoice_Approval_Id=approval_id)
            dc_list = approval.DC_Numbers or []
            if instance.Delivery_Challan_No not in dc_list:
                dc_list.append(instance.Delivery_Challan_No)
                approval.DC_Numbers = dc_list
                approval.save()
        except Lso_Invoice_Approval.DoesNotExist:
            pass


@receiver(pre_save, sender=Master_Lso_Limit_Levels)
def save_history_on_update(sender, instance, **kwargs):
    if instance.pk:
        try:
            old_instance = Master_Lso_Limit_Levels.objects.get(pk=instance.pk)
            Master_Lso_Limit_Levels_History.objects.create(
                Branch=old_instance.Branch,
                Division=old_instance.Division,
                Levels=old_instance.Levels,
                Created_By_Employee = old_instance.Created_By_Employee,
                Created_TimeStamp = old_instance.Created_TimeStamp,
                Modified_By_Emp_No = old_instance.Modified_By_Emp_No
            )
        except Master_Lso_Limit_Levels.DoesNotExist:
            pass

@receiver(post_save, sender=Stock_Audit_Assign)
def run_stock_closing(sender, instance, created, **kwargs):
    if created:
        handle_stock_assignment(instance)


@receiver(post_save, sender=Master_Parts_Data)
def update_selling_dates(sender, instance, created, **kwargs):
    if created and instance.Part_No and instance.Selling_With_Effect_From:
        previous_entry = Master_Parts_Data.objects.filter(Part_No=instance.Part_No).exclude(id=instance.id).order_by('-Selling_With_Effect_From').first()
        if previous_entry:
            if previous_entry.Selling_With_Effect_From == date.today():
                previous_entry.Selling_To_Date = instance.Selling_With_Effect_From
                previous_entry.save()
            else:
                previous_entry.Selling_To_Date = instance.Selling_With_Effect_From - timedelta(days=1)
                previous_entry.save()
        Master_Parts_Data.objects.filter(id=instance.id).update(Selling_From_Date=instance.Selling_With_Effect_From)

@receiver(post_save, sender=Master_Parts_Data)
def update_purchase_dates(sender, instance, created, **kwargs):
    if created and instance.Part_No and instance.Purchase_With_Effect_From:
        previous_entry = Master_Parts_Data.objects.filter(Part_No=instance.Part_No).exclude(id=instance.id).order_by('-Purchase_With_Effect_From').first()
        if previous_entry:
            if previous_entry.Purchase_With_Effect_From == date.today():
                previous_entry.Purchase_To_Date = instance.Purchase_With_Effect_From
                previous_entry.save()
            else:
                previous_entry.Purchase_To_Date = instance.Purchase_With_Effect_From - timedelta(days=1)
                previous_entry.save()
        Master_Parts_Data.objects.filter(id=instance.id).update(Purchase_From_Date=instance.Purchase_With_Effect_From)




@receiver(post_save, sender=Master_Parts_Data)
def set_latest_update_flag(sender, instance, created, **kwargs):
    if instance.Part_No:
        all_records = Master_Parts_Data.objects.filter(Part_No=instance.Part_No)
        if all_records.count() == 1:
            Master_Parts_Data.objects.filter(id=instance.id).update(Update="True")
        else:
            all_records.update(Update="False")
            latest_instance_id = all_records.order_by('-id').values_list('id', flat=True).first()
            if latest_instance_id:
                Master_Parts_Data.objects.filter(id=latest_instance_id).update(Update="True")

@receiver(post_save, sender=Master_Group_Code)
def update_billing_group_code(sender, instance, created, **kwargs):
    if created:
        billing_entries = Master_Customer_Billing.objects.filter(pan_number=instance.Pan_Number)
        for entry in billing_entries:
            entry.Group_Code = instance.Group_Code
            entry.Group_Name = instance.Group_Customer_Name
            entry.save()

@receiver(post_save, sender=Lso_Parts)
def update_balance_quantity(sender, instance, **kwargs):
    try:
        total_quantity = Lso_Parts.objects.filter(
            Document_No=instance.Document_No,
            item=instance.item,
            Serial_No=instance.Serial_No
        ).aggregate(total=Sum('Quantity'))['total'] or 0

        balance_data = Quotation_Balance_Quantity.objects.filter(
            Quotation_No=instance.Document_No,
            Part_No=instance.item,
            Serial_No=instance.Serial_No
        ).first()

        if balance_data:
            balance_data.Lso = total_quantity
            balance_data.save()
            print(f"Updated Quotation_Balance_Quantity to total: {total_quantity}")
        else:
            print("No existing Quotation_Balance_Quantity found.")
    except Exception as e:
        print(f"Error in signal updating Quotation_Balance_Quantity: {e}")


@receiver(post_save, sender=Delivery_Challan_Parts)
def update_balance_quantity_dc(sender, instance, **kwargs):
    try:
        total_quantity = Delivery_Challan_Parts.objects.filter(
            Lso_Number=instance.Lso_Number,
            item=instance.item,
            Lso_Serial_No=instance.Lso_Serial_No
        ).aggregate(total=Sum('Quantity'))['total'] or 0

        balance_data = Delivery_Challan_Balance_Quantity.objects.filter(
            Lso_No=instance.Lso_Number,
            Part_No=instance.item,
            Lso_Serial_No=instance.Lso_Serial_No
        ).first()

        if balance_data:
            balance_data.Delivery_Challan = total_quantity
            balance_data.save()
            print(f"Updated Delivery_Challan_Balance_Quantity to total: {total_quantity}")
        else:
            print("No existing Delivery_Challan_Balance_Quantity found.")
    except Exception as e:
        print(f"Error in signal updating Delivery_Challan_Balance_Quantity: {e}")


@receiver(post_save, sender=Invoice_Parts)
def update_balance_quantity_invoice(sender, instance, **kwargs):
    try:
        total_quantity = Invoice_Parts.objects.filter(
            Lso_Number=instance.Lso_Number,
            item=instance.item,
            Lso_Serial_No=instance.Lso_Serial_No
        ).aggregate(total=Sum('Quantity'))['total'] or 0

        balance_data = Invoice_Balance_Quantity.objects.filter(
            Lso_No=instance.Lso_Number,
            Part_No=instance.item,
            Lso_Serial_No=instance.Lso_Serial_No
        ).first()

        if balance_data:
            balance_data.Invoice = total_quantity
            balance_data.save()
            print(f"Updated Invoice_Balance_Quantity to total: {total_quantity}")
        else:
            print("No existing Invoice_Balance_Quantity found.")
    except Exception as e:
        print(f"Error in signal updating Invoice_Balance_Quantity: {e}")


@receiver(post_save, sender=Invoice_Parts)
def update_balance_quantity_invoice_dc(sender, instance, **kwargs):
    try:
        total_quantity = Invoice_Parts.objects.filter(
            Delivery_Challan_No=instance.Delivery_Challan_No,
            item=instance.item,
            Dc_Serial_No=instance.Dc_Serial_No
        ).aggregate(total=Sum('Quantity'))['total'] or 0

        balance_data = Invoice_DC_Balance_Quantity.objects.filter(
            Delivery_Challan_No=instance.Delivery_Challan_No,
            Part_No=instance.item,
            Delivery_Challan_Serial_No=instance.Dc_Serial_No
        ).first()

        if balance_data:
            balance_data.Invoice = total_quantity
            balance_data.save()
            print(f"Updated Invoice_DC_Balance_Quantity to total: {total_quantity}")
        else:
            print("No existing Invoice_DC_Balance_Quantity found.")
    except Exception as e:
        print(f"Error in signal updating Invoice_DC_Balance_Quantity: {e}")
        

@receiver(post_save,sender = office_details_emp)
def update_org_status(sender,instance,**kwargs):
    if instance.Employee_Status == "In Active":
        Organization_Structure.objects.filter(Emp_No=instance.Emp_No).update(Employee_Status="In Active")