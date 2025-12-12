import pandas as pd
from datetime import datetime, date
from .models import MJ_Customer_Purple,Pending_Payments,Sales_Report,Daily_Stock_Upload,Best_Deal_Upload
from clientapp.models import EmployeeAuth
import logging
from openpyxl import load_workbook
from django.utils.timezone import now
from datetime import datetime, timedelta
import json



def import_customer_excel(file_path, batch_size=1000):
    try:
        df = pd.read_excel(file_path)
        
        # Column mapping
        columns = {
            'Storecode': 'Store_Code', 'Encircle Id': 'Encircle_Id', 'Customer Name': 'Customer_Name',
            'MOBILE NO': 'Mobile_No', 'RSO NAME': 'RSO_Name', 'Deep Purple': 'Deep_Purple',
            'LTV': 'LTV', 'Birthday': 'Birthday', 'Anniversary': 'Anniversary',
            'Spouse Birthday': 'Spouse_Birthday', 'Base': 'Base', 'status': 'Status', 'transactedvalue': 'Transacted_Value'
        }
        
        df = df.rename(columns=columns).fillna('')
        success_count = error_count = 0
        errors = []
        
        for start in range(0, len(df), batch_size):
            batch = df.iloc[start:start + batch_size]
            objects = []
            
            for idx, row in batch.iterrows():
                try:
                    # rso_name = str(row.get('RSO_Name', '')).strip()
                    # rso_no = get_rso_no(rso_name)
                    
                    objects.append(MJ_Customer_Purple(
                        Store_Code=clean_str(row.get('Store_Code')),
                        Encircle_Id=clean_str(row.get('Encircle_Id')),
                        Customer_Name=clean_str(row.get('Customer_Name')),
                        Mobile_No=clean_str(row.get('Mobile_No')),
                        RSO_No=row.get('RSO_No') if not pd.isna(row.get('RSO_No')) else None,
                        RSO_Name=clean_str(row.get('RSO_NAME')),
                        Deep_Purple=clean_str(row.get('Deep_Purple')),
                        LTV=parse_decimal(row.get('LTV')),
                        Birthday=parse_date(row.get('Birthday')),
                        Anniversary=parse_date(row.get('Anniversary')),
                        Spouse_Birthday=parse_date(row.get('Spouse_Birthday')),
                        Base=clean_str(row.get('Base')),
                        Status=clean_str(row.get('Status')),
                        Transacted_Value=parse_decimal(row.get('Transacted_Value')),
                        Uploaded_Date=datetime.now()
                    ))
                except Exception as e:
                    error_count += 1
                    errors.append(f"Row {idx + 2}: {str(e)}")
            
            if objects:
                try:
                    MJ_Customer_Purple.objects.bulk_create(objects)
                    success_count += len(objects)
                except Exception as e:
                    error_count += len(objects)
                    errors.append(f"Batch {start} failed: {str(e)}")
        
        return {
            'success': True, 'total_rows': len(df), 'success_count': success_count,
            'error_count': error_count, 'errors': errors
        }
        
    except Exception as e:
        return {'success': False, 'error': str(e), 'total_rows': 0, 'success_count': 0, 'error_count': 0, 'errors': []}

# def get_rso_no(name):
#     if not name:
#         return ''
#     try:
#         emp = EmployeeAuth.objects.filter(name__iexact=name).first()
#         if not emp:
#             emp = EmployeeAuth.objects.filter(name__icontains=name).first()
#         return emp.emp_id if emp else name
#     except:
#         return name

def clean_str(value):
    return str(value).strip() if value else ''

def parse_date(value):
    if pd.isna(value) or not value:
        return None
    try:
        if isinstance(value, datetime):
            return value.date()
        if isinstance(value, str):
            for fmt in ['%Y-%m-%d', '%d/%m/%Y', '%m/%d/%Y', '%d-%m-%Y']:
                try:
                    return datetime.strptime(value.strip(), fmt).date()
                except:
                    continue
        return pd.to_datetime(value).date()
    except:
        return None

def parse_decimal(value):
    if pd.isna(value) or not value:
        return None
    try:
        if isinstance(value, str):
            value = value.replace(',', '').replace('₹', '').replace('$', '').strip()
        return float(value)
    except:
        return None



def clean_value(val):
    """
    Converts float with .0 to integer string and strips any string.
    Returns None for NaN values.
    """
    if pd.isna(val):
        return None
    if isinstance(val, float) and val.is_integer():
        return str(int(val))
    return str(val).strip()

def import_payment_pending_excel(file):
    try:
        wb = load_workbook(filename=file, data_only=True, read_only=True)
        ws = wb.active
        data = list(ws.values)
        if not data:
            return False, "Empty sheet"

        columns = data[0]
        df = pd.DataFrame(data[1:], columns=columns)
        df.columns = [str(col).strip() for col in df.columns]

        uploaded = 0
        skipped = 0

        for index, row in df.iterrows():
            ghs_account_no = clean_value(row.get('GHSAccount No'))

            # Skip if GHS Account already exists
            if Pending_Payments.objects.filter(GHS_Account_No=ghs_account_no).exists():
                skipped += 1
                continue

            date_of_enrolment = pd.to_datetime(row.get('Dateof Enrolment')) if not pd.isna(row.get('Dateof Enrolment')) else None
            no_of_installments = 10
            created_by = int(row.get('Created By')) if not pd.isna(row.get('Created By')) else 0
            completed_count = int(row.get('Total_Installments_paid')) if not pd.isna(row.get('Total_Installments_paid')) else 0

            installment_dates_update = {}

            if date_of_enrolment and no_of_installments > 0:
                interval_days = 30
                installment_dates = [
                    (date_of_enrolment + timedelta(days=i * interval_days)).strftime("%Y-%m-%d")
                    for i in range(no_of_installments)
                ]

                for due_date in installment_dates[:completed_count]:
                    installment_dates_update[due_date] = {
                        "On": due_date,
                        "Status": "Complete",
                        "Created_At": now().strftime("%Y-%m-%d %H:%M:%S"),
                        "Created_By": created_by
                    }

            # Create new record
            Pending_Payments.objects.create(
                RSO_Name=row.get('RSO') if not pd.isna(row.get('RSO')) else None,
                RSO_No=row.get('RSO No') if not pd.isna(row.get('RSO No')) else None,
                Customer_Name=row.get('Customer Name') if not pd.isna(row.get('Customer Name')) else None,
                Type_OF_Scheme=row.get('Typeof Scheme') if not pd.isna(row.get('Typeof Scheme')) else None,
                Scheme_Description=row.get('Scheme Description') if not pd.isna(row.get('Scheme Description')) else None,
                GHS_Account_No=ghs_account_no,
                Date_Of_Enrolment=row.get('Dateof Enrolment') if not pd.isna(row.get('Dateof Enrolment')) else None,
                Installment_Amount=clean_value(row.get('Installment Amount')),
                Region=row.get('Region') if not pd.isna(row.get('Region')) else None,
                BTQ_Code=row.get('BTQCode') if not pd.isna(row.get('BTQCode')) else None,
                Level=row.get('LEVEL') if not pd.isna(row.get('LEVEL')) else None,
                Location_Short_Name=row.get('Location Short Name') if not pd.isna(row.get('Location Short Name')) else None,
                Contact_No=row.get('Contact Number') if not pd.isna(row.get('Contact Number')) else None,
                Mail_Id=row.get('Mail Id') if not pd.isna(row.get('Mail Id')) else None,
                Fin_Year=clean_value(row.get('Fiscal Year')),
                No_Of_Installments=no_of_installments,
                Installment_Dates_Update=[installment_dates_update],
                Created_At=now()
            )

            uploaded += 1

        return True, f"Excel file imported successfully. Uploaded: {uploaded}, Skipped (existing): {skipped}"

    except Exception as e:
        import traceback
        traceback.print_exc()
        return False, str(e)


import traceback
import copy
def clean_string(value):
    if pd.isna(value):
        return None
    if isinstance(value, float):
        if value.is_integer():
            return str(int(value))
    return str(value).strip()

def import_update_tran_purple(file):
    try:
        df = pd.read_excel(file)
        df.columns = df.columns.str.strip()
        # df = df[df['Transaction Type'].str.strip() == 'CM']
        full_df = df.copy()
        filtered_df = df[df['Transaction Type'].str.strip() == 'CM']

        today = datetime.today().strftime('%Y-%m-%d')

        update_df = filtered_df[['Loyalty No', 'Total Amount Paid', 'Occasion Name', 'Doc Date']]
        update_df['Doc Date'] = pd.to_datetime(update_df['Doc Date'])

        grouped = update_df.groupby(['Loyalty No', 'Occasion Name', 'Doc Date']).agg({
            'Total Amount Paid': 'sum'
        }).reset_index()

        uploaded = 0
        skipped = 0

        for _, row in grouped.iterrows():
            loyalty_no_raw = row['Loyalty No']
            try:
                loyalty_no = str(int(float(loyalty_no_raw)))
            except (ValueError, TypeError):
                loyalty_no = str(loyalty_no_raw).strip()
            amount = row['Total Amount Paid']
            occasion = row['Occasion Name'].replace('/', ', ')
            doc_date = pd.Timestamp(row['Doc Date'])
            year = doc_date.year

            customer = MJ_Customer_Purple.objects.filter(Encircle_Id=int(loyalty_no)).first()

            if not customer:
                skipped += 1
                continue
            within_window = False
            for attr_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
                base_date = getattr(customer, attr_name, None)
                if base_date:
                    base_dt = base_date if isinstance(base_date, datetime) else datetime.combine(base_date, datetime.min.time())
                    base_ts = pd.Timestamp(base_dt).replace(year=doc_date.year)
                    start_date = base_ts - pd.Timedelta(days=21)
                    end_date = base_ts + pd.Timedelta(days=21)

                    if start_date <= doc_date <= end_date:
                        within_window = True
                        break

            if not within_window:
                skipped += 1
                continue

            update_field = copy.deepcopy(customer.Update) if customer.Update else {}
            year_str = str(year)

            update_entry = {
                "Date": today,
                "Amount": amount,
                "events": occasion,
                "Tran_Date": doc_date.strftime('%Y-%m-%d')
            }

            is_duplicate = False
            if year_str in update_field:
                for existing in update_field[year_str]:
                    if (
                        existing.get("Tran_Date") == update_entry["Tran_Date"]
                        and existing.get("events") == update_entry["events"]
                    ):
                        is_duplicate = True
                        break

            if is_duplicate:
                skipped += 1
                continue

            if year_str in update_field:
                update_field[year_str].append(update_entry)
            else:
                update_field[year_str] = [update_entry]

            customer.Update = update_field
            customer.save()
            uploaded += 1
        today_sales = Sales_Report.objects.values_list(
            "Item_Code", "Lot_Number", "Doc_No", "Doc_Date"
        )

        sales_dict = {
            (item_code, lot_number): (doc_no, date)
            for item_code, lot_number, doc_no, date in today_sales
        }

        for _, row in full_df.iterrows():
            doc_no = clean_value(row.get('Doc No'))
            doc_date = row.get('Doc Date') if not pd.isna(row.get('Doc Date')) else None
            item_code=row.get('Item Code') if not pd.isna(row.get('Item Code')) else None
            lot_number=row.get('Lot Number') if not pd.isna(row.get('Lot Number')) else None

            # Skip if already exists
            if Sales_Report.objects.filter(Doc_No=doc_no, Doc_Date=doc_date, Item_Code=item_code, Lot_Number=lot_number).exists():
                continue
            Sales_Report.objects.create(
                # Doc_Date=row.get('Doc Date') if not pd.isna(row.get('Doc Date')) else None,
                Doc_No=doc_no,
                Doc_Date=doc_date,
                Location_Code=row.get('Location Code') if not pd.isna(row.get('Location Code')) else None,
                Btq_Level=row.get('Btq Level') if not pd.isna(row.get('Btq Level')) else None,
                Brand=row.get('Brand') if not pd.isna(row.get('Brand')) else None,
                Region=row.get('Region') if not pd.isna(row.get('Region')) else None,
                State=row.get('State') if not pd.isna(row.get('State')) else None,
                City=row.get('City') if not pd.isna(row.get('City')) else None,
                # Doc_No=row.get('Doc No') if not pd.isna(row.get('Doc No')) else None,
                Fiscal_Year=row.get('Fiscal Year') if not pd.isna(row.get('Fiscal Year')) else None,
                CFA_Product_Code=row.get('CFA Product Code') if not pd.isna(row.get('CFA Product Code')) else None,
                CFA_Product_Code_Description=row.get('CFA Product Code Description') if not pd.isna(row.get('CFA Product Code Description')) else None,
                Actual_Wt=row.get('Actual Wt') if not pd.isna(row.get('Actual Wt')) else None,
                Measured_Wt=row.get('Measured Wt') if not pd.isna(row.get('Measured Wt')) else None,
                WT_DFRNS=row.get('WT DFRNS') if not pd.isna(row.get('WT DFRNS')) else None,
                Gross_Wt=row.get('Gross Wt') if not pd.isna(row.get('Gross Wt')) else None,
                Quantity=row.get('Quantity') if not pd.isna(row.get('Quantity')) else None,
                Karatage=row.get('Karatage') if not pd.isna(row.get('Karatage')) else None,
                Complexity_Code=row.get('Complexity Code') if not pd.isna(row.get('Complexity Code')) else None,
                Item_Code=item_code,
                Lot_Number=lot_number,
                Item_Description=row.get('Item Description') if not pd.isna(row.get('Item Description')) else None,
                Product_Category_Description=row.get('Product Category Description') if not pd.isna(row.get('Product Category Description')) else None,
                Total_Discount_Total_Value=row.get('Total Pre Discount Total Value') if not pd.isna(row.get('Total Pre Discount Total Value')) else None,
                Total_UCP=row.get('Total UCP') if not pd.isna(row.get('Total UCP')) else None,
                Total_Metal_Value=row.get('Total Metal Value') if not pd.isna(row.get('Total Metal Value')) else None,
                Total_Stone_Value=row.get('Total Stone Value') if not pd.isna(row.get('Total Stone Value')) else None,
                Total_Making_Charges=row.get('Total Making Charges') if not pd.isna(row.get('Total Making Charges')) else None,
                Unit_Value=row.get('Unit Value') if not pd.isna(row.get('Unit Value')) else None,
                Item_Level_Discount1=row.get('Item Level Discount 1') if not pd.isna(row.get('Item Level Discount 1')) else None,
                Item_Level_Discount2=row.get('Item Level Discount 2') if not pd.isna(row.get('Item Level Discount 2')) else None,
                Item_Level_Discount3=row.get('Item Level Discount 3') if not pd.isna(row.get('Item Level Discount 3')) else None,
                Bill_Level_Discount1=row.get('Bill Level Discount 1') if not pd.isna(row.get('Bill Level Discount 1')) else None,
                Bill_Level_Discount2=row.get('Bill Level Discount 2') if not pd.isna(row.get('Bill Level Discount 2')) else None,
                Overall_Total_Discount=row.get('Overall Total Discount( Item Level + Bill Level)') if not pd.isna(row.get('Overall Total Discount( Item Level + Bill Level)')) else None, #Item level + Bill level   
                Total_Tax=row.get('Total Tax(SGST, CGST, UTGST, IGST)') if not pd.isna(row.get('Total Tax(SGST, CGST, UTGST, IGST)')) else None, #CGST SGST UTGST IGST   
                Total_Invoice_Value=row.get('Total Invoice Value') if not pd.isna(row.get('Total Invoice Value')) else None ,
                Is_Foc=row.get('Is FOC') if not pd.isna(row.get('Is FOC')) else None ,
                Foc_Status=row.get('FOC Status') if not pd.isna(row.get('FOC Status')) else None ,
                Gold_Rate=row.get('Gold Rate') if not pd.isna(row.get('Gold Rate')) else None ,
                Platinum_Rate=row.get('Platinum Rate') if not pd.isna(row.get('Platinum Rate')) else None ,
                Sliver_Rate=row.get('Sliver Rate') if not pd.isna(row.get('Sliver Rate')) else None ,
                Remarks=row.get('Remarks') if not pd.isna(row.get('Remarks')) else None ,
                Customer_No=row.get('Customer No') if not pd.isna(row.get('Customer No')) else None ,
                Customer_Title=row.get('Customer Title') if not pd.isna(row.get('Customer Title')) else None ,
                Customer_Name=row.get('Customer Name') if not pd.isna(row.get('Customer Name')) else None ,
                Mobile_No=clean_string(row.get('Mobile No')),
                Loyalty_No=clean_string(row.get('Loyalty No')),
                Pan_Card=row.get('PAN Card') if not pd.isna(row.get('PAN Card')) else None ,
                GST_No=row.get('GST No') if not pd.isna(row.get('GST No')) else None ,
                Time_Of_Sale=row.get('Time Of Sale') if not pd.isna(row.get('Time Of Sale')) else None ,
                Hold_Time=row.get('Hold Time') if not pd.isna(row.get('Hold Time')) else None ,
                Invoke_Time=row.get('Invoke Time') if not pd.isna(row.get('Invoke Time')) else None ,
                Hold_Duration=row.get('Hold Duration') if not pd.isna(row.get('Hold Duration')) else None ,
                Billing_Duration=row.get('Billing Duration') if not pd.isna(row.get('Billing Duration')) else None ,
                Rso_Name=row.get('RSO Name') if not pd.isna(row.get('RSO Name')) else None ,
                Rso_No=row.get('RSO Employee ID') if not pd.isna(row.get('RSO Employee ID')) else None ,
                Bin_Code=row.get('Bin Code') if not pd.isna(row.get('Bin Code')) else None ,
                Bin_Group=row.get('Bin Group') if not pd.isna(row.get('Bin Group')) else None ,
                Tcs_Collected=row.get('TCS Collected') if not pd.isna(row.get('TCS Collected')) else None ,
                Tcs_Percentage=row.get('TCS Percentage') if not pd.isna(row.get('Tcs Percentage')) else None ,
                EInvoice=row.get('eInvoice') if not pd.isna(row.get('eInvoice')) else None ,
                Occasion_Name=row.get('Occasion Name') if not pd.isna(row.get('Occasion Name')) else None ,
                Ref_CM_Doc_No=row.get('Ref CM DocNo') if not pd.isna(row.get('Ref CM DocNo')) else None ,
                Ref_CM_Doc_Date=row.get('Ref CM DocDate') if not pd.isna(row.get('Ref CM DocDate')) else None ,
                Is_Multiple_Times_Invoked=row.get('Is Multiple Times Invoked') if not pd.isna(row.get('Is Multiple Times Invoked')) else None ,
                Line_Item_No=row.get('Line Item No') if not pd.isna(row.get('Line Item No')) else None ,
                Total_Amount_Paid=row.get('Total Amount Paid') if not pd.isna(row.get('Total Amount Paid')) else None ,
                Transaction_Type=row.get('Transaction Type') if not pd.isna(row.get('Transaction Type')) else None ,
                Ref_Doc_Type=row.get('Ref Doc Type') if not pd.isna(row.get('Ref Doc Type')) else None ,
                Ref_Doc_No=row.get('Ref Doc No') if not pd.isna(row.get('Ref Doc No')) else None ,
                Ref_Doc_FY=row.get('Ref Doc FY') if not pd.isna(row.get('Ref Doc FY')) else None, 
                Pricing_Type=row.get('Pricing Type') if not pd.isna(row.get('Pricing Type')) else None ,
                TOT_Category=row.get('TOT Category') if not pd.isna(row.get('TOT Category')) else None ,
                GH_Discount=row.get('GH Discount') if not pd.isna(row.get('GH Discount')) else None ,
                Customer_Birthday=row.get('Customer Birthday') if not pd.isna(row.get('Customer Birthday')) else None ,
                Other_Chargers=row.get('Other Chargers') if not pd.isna(row.get('Other Chargers')) else None ,
                Other_Chargers_Tax=row.get('Other Chargers Tax') if not pd.isna(row.get('Other Chargers Tax')) else None ,
                Order_Gold_Rate=row.get('Order Gold Rate') if not pd.isna(row.get('Order Gold Rate')) else None ,
                Hsn_Sac_Code=row.get('hsn_sac_code') if not pd.isna(row.get('hsn_sac_code')) else None ,
                Location_Name=row.get('LocationName') if not pd.isna(row.get('LocationName')) else None,
                IGST=row.get('IGST') if not pd.isna(row.get('IGST')) else None, 
                CGST=row.get('CGST') if not pd.isna(row.get('CGST')) else None ,
                SGST=row.get('SGST') if not pd.isna(row.get('SGST')) else None ,
                UTGST=row.get('UTGST') if not pd.isna(row.get('UTGST')) else None ,
                Login_ID=row.get('loginID') if not pd.isna(row.get('loginID')) else None ,
                Inwd_To_Sale_Age=row.get('Inwd to Sale Age') if not pd.isna(row.get('Inwd to Sale Age')) else None ,
                Theme_Design=row.get('Theme Design') if not pd.isna(row.get('Theme Design')) else None ,
                Catchment_Name=row.get('Catchment Name') if not pd.isna(row.get('Catchment Name')) else None ,
                Is_Best_Gold_Rate=row.get('Is BestGoldRate') if not pd.isna(row.get('Is BestGoldRate')) else None ,
                Is_Frozen_Rate=row.get('Is Frozen Rate') if not pd.isna(row.get('Is Frozen Rate')) else None ,
                Form60=row.get('Form60') if not pd.isna(row.get('Form60')) else None ,
                Billing_Start_Time=row.get('Billing Start Time') if not pd.isna(row.get('Billing Start Time')) else None ,
                Billing_End_Time=row.get('Billing End Time') if not pd.isna(row.get('Billing End Time')) else None,
                RGAGHaccno=row.get('RGAGHaccno') if not pd.isna(row.get('RGAGHaccno')) else None,
                goldweight=row.get('goldweight') if not pd.isna(row.get('goldweight')) else None,
                        
            )
            if item_code and lot_number:
                if (item_code, lot_number) in sales_dict:
                    doc_no, date = sales_dict[(item_code, lot_number)]
                    Daily_Stock_Upload.objects.filter(
                        Item_Code=item_code,
                        LOT_Number=lot_number
                    ).update(
                        Status="Sold",
                        Document_No=doc_no,
                        Date=date
                    )
                else:
                    Daily_Stock_Upload.objects.filter(
                        Item_Code=item_code,
                        LOT_Number=lot_number
                    ).update(Status=None)

        return True, f"Excel file imported successfully"

    except Exception as e:
        traceback.print_exc()
        return False, str(e)


# def import_daily_stock_upload(Mas_group_code_data):
#     try:
#         if not Sales_Report.objects.filter(Doc_Date=date.today()).exists():
#             return False, f"Sales details not uploaded for {date.today()}"
#         if Daily_Stock_Upload.objects.filter(Uploaded_Date=date.today()).exists():
#             return False, f"Data already uploaded for {date.today()}"
#         ms_group_code_df = pd.read_excel(Mas_group_code_data)
#         today_sales = Sales_Report.objects.filter(Doc_Date=date.today()).values_list("Item_Code", "LOT_Number")
#         sales_set = set(today_sales)
#         for index, row in ms_group_code_df.iterrows():
#             item_code = row.get('Item Code') if not pd.isna(row.get('Item Code')) else None
#             lot_number = row.get('LOT Number') if not pd.isna(row.get('LOT Number')) else None 
#             status = "Sold" if (item_code, lot_number) in sales_set else None
#             Daily_Stock_Upload.objects.create(
#                 Location_Code=row.get('Location Code')if not pd.isna(row.get('Location Code'))else None,
#                 Item_Code=item_code,
#                 LOT_Number=lot_number,
#                 Bin_Code=row.get('Bin Code')if not pd.isna(row.get('Bin Code'))else None,
#                 Unit_Weight=row.get('Unit Weight')if not pd.isna(row.get('Unit Weight'))else None,
#                 Quantity=row.get('Quantity')if not pd.isna(row.get('Quantity'))else None,
#                 Actual_Quantity=row.get('Actual Quantity')if not pd.isna(row.get('Actual Quantity'))else None,
#                 Final_Price_Pre_Tax_Value=row.get('Final Price - Pre Tax Value')if not pd.isna(row.get('Final Price - Pre Tax Value'))else None,
#                 Product_Category=row.get('Product Category')if not pd.isna(row.get('Product Category'))else None,
#                 Product_Group=row.get('Product Group')if not pd.isna(row.get('Product Group'))else None,
#                 Complexity_Code=row.get('Complexity Code')if not pd.isna(row.get('Complexity Code'))else None,
#                 Item_Pricing_Type=row.get('Item Pricing Type')if not pd.isna(row.get('Item Pricing Type'))else None,
#                 Product_Pricing_Type=row.get('Product Pricing Type')if not pd.isna(row.get('Product Pricing Type'))else None,
#                 Item_Type_Code=row.get('Item Type Code')if not pd.isna(row.get('Item Type Code'))else None,
#                 Product_Category_Description=row.get('Product Category Description')if not pd.isna(row.get('Product Category Description'))else None,
#                 Product_Group_Description=row.get('Product Group Description')if not pd.isna(row.get('Product Group Description'))else None,
#                 Uploaded_Date=date.today(),
#                 Status=status
#             )
#         return True, 'Excel file imported successfully'
#     except Exception as e:
#         return False, str(e)


def import_daily_stock_upload(Mas_group_code_data):
    try:
        today_str = date.today().isoformat()

        if Daily_Stock_Upload.objects.filter(Uploaded_Date__contains=[today_str]).exists():
            return False, f"Data already uploaded for {date.today()}"

        ms_group_code_df = pd.read_excel(Mas_group_code_data)

        today_sales = Sales_Report.objects.values_list(
            "Item_Code", "Lot_Number", "Doc_No", "Doc_Date"
        )

        sales_dict = {
            (item_code, lot_number): (doc_no, doc_date)
            for item_code, lot_number, doc_no, doc_date in today_sales
        }

        for _, row in ms_group_code_df.iterrows():
            item_code = row.get('Item Code') if not pd.isna(row.get('Item Code')) else None
            lot_number = row.get('LOT Number') if not pd.isna(row.get('LOT Number')) else None
            bin_code = row.get('Bin Code') if not pd.isna(row.get('Bin Code')) else None
            if (item_code, lot_number) in sales_dict:
                status = "Sold"
                doc_no, doc_date = sales_dict[(item_code, lot_number)]
            else:
                status = None
                doc_no, doc_date = None, None

            existing_record = Daily_Stock_Upload.objects.filter(
                Item_Code=item_code,
                LOT_Number=lot_number,
                Bin_Code=bin_code
            ).first()

            if existing_record:
                uploaded_dates = existing_record.Uploaded_Date or []
                if date.today().isoformat() not in uploaded_dates:
                    uploaded_dates.append(date.today().isoformat())
                    existing_record.Uploaded_Date = uploaded_dates
                    existing_record.save(update_fields=["Uploaded_Date"])
            else:
                Daily_Stock_Upload.objects.create(
                    Location_Code=row.get('Location Code') if not pd.isna(row.get('Location Code')) else None,
                    Item_Code=item_code,
                    LOT_Number=lot_number,
                    Bin_Code=bin_code,
                    Unit_Weight=row.get('Unit Weight') if not pd.isna(row.get('Unit Weight')) else None,
                    Quantity=row.get('Quantity') if not pd.isna(row.get('Quantity')) else None,
                    Actual_Quantity=row.get('Actual Quantity') if not pd.isna(row.get('Actual Quantity')) else None,
                    Final_Price_Pre_Tax_Value=row.get('Final Price - Pre Tax Value') if not pd.isna(row.get('Final Price - Pre Tax Value')) else None,
                    Product_Category=row.get('Product Category') if not pd.isna(row.get('Product Category')) else None,
                    Product_Group=row.get('Product Group') if not pd.isna(row.get('Product Group')) else None,
                    Complexity_Code=row.get('Complexity Code') if not pd.isna(row.get('Complexity Code')) else None,
                    Item_Pricing_Type=row.get('Item Pricing Type') if not pd.isna(row.get('Item Pricing Type')) else None,
                    Product_Pricing_Type=row.get('Product Pricing Type') if not pd.isna(row.get('Product Pricing Type')) else None,
                    Item_Type_Code=row.get('Item Type Code') if not pd.isna(row.get('Item Type Code')) else None,
                    Product_Category_Description=row.get('Product Category Description') if not pd.isna(row.get('Product Category Description')) else None,
                    Product_Group_Description=row.get('Product Group Description') if not pd.isna(row.get('Product Group Description')) else None,
                    Uploaded_Date=[date.today().isoformat()],  
                    Status=status,
                    Document_No=doc_no,
                    Date=doc_date
                )

        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)



def update_daily_stock_upload(Mas_group_code_data):
    try:
        Mas_group_code_data.seek(0)

        ms_group_code_df = pd.read_excel(Mas_group_code_data, header=1)
        ms_group_code_df.columns = ms_group_code_df.columns.str.strip()

        for _, row in ms_group_code_df.iterrows():
            item_code = row.get('Variant Code')
            lot_number = row.get('Lot Number')
            status = row.get('Type of document')
            doc_no = row.get('Docket Number')
            date = row.get('STN Request Date')

            if pd.isna(item_code) or pd.isna(lot_number):
                continue

            item_code = str(item_code).strip()
            lot_number = str(lot_number).strip()
            status = str(status).strip() if not pd.isna(status) else None
            doc_no = str(doc_no).strip() if not pd.isna(doc_no) else None
            date = None
            if not pd.isna(row.get('STN Request Date')):
                excel_date = row.get('STN Request Date')
                if isinstance(excel_date, pd.Timestamp):
                    date = excel_date.date()  
                else:
                    try:
                        date = pd.to_datetime(str(excel_date), dayfirst=True).date()
                    except Exception:
                        date = None

            obj = Daily_Stock_Upload.objects.filter(
                Item_Code=item_code,
                LOT_Number=lot_number
            ).order_by('-id').first()

            if obj:
                obj.Status = status
                obj.Document_No = doc_no
                obj.Date = date
                obj.save()
            else:
                obj = Daily_Stock_Upload.objects.create(
                    Item_Code=item_code,
                    LOT_Number=lot_number,
                    Status=status,
                    Document_No=doc_no,
                    Date=date
                )

        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)



from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
from django.db.models import Max

def import_best_deal_upload(file, best_deal_id, created_at):
    try:
        df = pd.read_excel(file)
        df.columns = df.columns.str.strip()

        today_str = datetime.today().strftime('%Y%m%d')
        last_id = Best_Deal_Upload.objects.filter(
            Unique_ID__startswith=today_str
        ).aggregate(Max('Unique_ID'))['Unique_ID__max']

        next_number = int(last_id.split('-')[-1]) + 1 if last_id else 1
        unique_id = f"{today_str}-{next_number:03d}"

        file_name = f"Best_Deal_{unique_id}.xlsx"
        saved_path = default_storage.save(f'Best_Deal/{file_name}', ContentFile(file.read()))

        records = []
        for _, row in df.iterrows():
            record = Best_Deal_Upload(
                Unique_ID=unique_id,
                Attachement=saved_path,
                Best_Deal_ID=best_deal_id,
                Created_AT=created_at,
                org=row.get('org') if pd.notna(row.get('org')) else None,
                variantlot_no=row.get('variantlot_no') if pd.notna(row.get('variantlot_no')) else None,
                variant=row.get('variant') if pd.notna(row.get('variant')) else None,
                lot_no=row.get('lot_no') if pd.notna(row.get('lot_no')) else None,
                catpb=row.get('catpb') if pd.notna(row.get('catpb')) else None,
                Product=row.get('Product') if pd.notna(row.get('Product')) else None,
                Need_State=row.get('Need State') if pd.notna(row.get('Need State')) else None,
                loc=row.get('loc') if pd.notna(row.get('loc')) else None,
                BTQ=row.get('BTQ') if pd.notna(row.get('BTQ')) else None,
                Wt_UCP=row.get('Wt(in Kg) or UCP (in Cr)') if pd.notna(row.get('Wt(in Kg) or UCP (in Cr)')) else None,
                Cluster=row.get('cluster') if pd.notna(row.get('cluster')) else None,
                Brand=row.get('brand') if pd.notna(row.get('brand')) else None,
            )
            records.append(record)

        Best_Deal_Upload.objects.bulk_create(records)

        return True, f"{len(records)} records uploaded successfully with Best_Deal_ID {best_deal_id}"

    except Exception as e:
        import traceback
        traceback.print_exc()
        return False, str(e)
