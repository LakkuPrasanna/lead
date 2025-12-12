# import csv
# from clientapp.models import Data,payment_details

# def import_csv(file):
#     decoded_file=file.read().decode('utf-8')
#     csv_data=csv.reader(decoded_file.splitlines())
#     next(csv_data,None)
         
#     for row in csv_data:
#         data_instance=Data.objects.create(
#             Company_Name=row[0],
#             State=row[1],
#             Branch=row[2],
#             Region=row[3],
#             Location_Area=row[4],
#             Customer_Name=row[5],
#             Invoice_Number=row[6],
#             Invoice_Date=row[7],
#             Taxable_Amount=float(row[8]) ,
#             Tax_Amount=float(row[9]),
#             Invoice_Amount=float(row[10]),
#             Po_Number=row[11],
#             Po_Date=row[12],
#             Po_Amount=float(row[13]),
#             Lr_Number=row[14],
#             Lr_Date=row[15],
#             Credit_Days=row[16],
#             Narration_Remarks=row[17]
#         )
#         payment_instance = payment_details.objects.create(
#             Customer_Name=row[5],
#             Invoice_Number=row[6],
#             Invoice_Date=row[7],
#             Invoice_Amount=float(row[10])
#             )
import pandas as pd
import csv

from clientapp.models import (Data,payment_details,SalesRegister,Insurance,Sspl_Visit,Pay_Details_Actual,
                              Joining_Report,EmployeeAuth,Holidays,Master_Machine_Population,TR_Data,Master_Company_Division,
                              Master_Branch,OtherClaims,Service_Ticket,AMC,PaySheet,Master_Parts_Data,office_details_emp,Form16Saving)
from crmapp.models import(Invoice_Parent,Invoice_Parts,Master_Customer_Billing,Receipt_Parent_Bank,Receipt_Parts_Bank,Direct_GRN,
                          Opening_Balance_Sales,Opening_Balance_Purcharse,Master_Group_Code,Parts_Parent,Parent_Quotation)
from django.contrib.auth.hashers import make_password
from django.core.exceptions import ObjectDoesNotExist
from django.db.models import Max
from openpyxl import load_workbook
from django.utils.timezone import now
from datetime import datetime, timedelta

def import_excel(file):
    try:
        df = pd.read_excel(file)
        for index, row in df.iterrows():
            data_instance = Data.objects.create(
                Company_Name=row['Company_Name'],
                State=row['State'],
                Branch=row['Branch'],
                Region=row['Region'],
                Location_Area=row['Location_Area'],
                Customer_Name=row['Customer_Name'],
                Invoice_Number=row['Invoice_Number'],
                Invoice_Date=row['Invoice_Date'],
                Taxable_Amount=float(row['Taxable_Amount']),
                Tax_Amount=float(row['Tax_Amount']),
                Invoice_Amount=float(row['Invoice_Amount']),
                Po_Number=row['Po_Number'],
                Po_Date=row['Po_Date'],
                Po_Amount=float(row['Po_Amount']),
                Lr_Number=row['Lr_Number'],
                Lr_Date=row['Lr_Date'],
                Credit_Days=row['Credit_Days'],
                Narration_Remarks=row['Narration_Remarks'],
                GST=row['GST'],
                Group_Code=row['Group_Code']
            )
            payment_instance = payment_details.objects.create(
                Customer_Name=row['Customer_Name'],
                Invoice_Number=row['Invoice_Number'],
                Invoice_Date=row['Invoice_Date'],
                Invoice_Amount=float(row['Invoice_Amount']),
                GST=row['GST'],
                Group_Code=row['Group_Code']
            )
        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)
def import_sales_excel(file):
    try:
        df = pd.read_excel(file)
        for index, row in df.iterrows():
            data_instance = SalesRegister.objects.create(
                Division=row['Division'],
                StateName=row['StateName'],
                Document_No=row['Document_No'],
                Date=row['Date'],
                Customer_Name=row['Customer_Name'],
                GSTIN=row['GSTIN'],
                Branch=row['Branch'],
                Cost_Center=row['Cost_Center'],
                Warehouse=row['Warehouse'],
                Part_No=row['Part_No'],
                Description=row['Description'],
                Quantity=row['Quantity'],
                Rate=row['Rate'],
                HIS_Percent=row['HIS_Percent'],
                FRD_Percent=row['FRD_Percent'],
                Rate_Diff=row['Rate_Diff'],
                Discount=row['Discount'],
                Final_Rate=row['Final_Rate'],
                Taxable_Value=row['Taxable_Value'],
                Gross=row['Gross'],
                CGST_Percentage=row['CGST_Percentage'],
                CGST=row['CGST'],
                SGST_Percentage=row['SGST_Percentage'],
                SGST=row['SGST'],
                IGST_Percentage=row['IGST_Percentage'],
                IGST=row['IGST'],
                TCS=row['TCS'],
                Net=row['Net'],
                Narration=row['Narration'],
                Payment_Mode=row['Payment_Mode'],
                POS=row['POS'],
                Invoice_No=row['Invoice_No'],
                Invoice_Date=row['Invoice_Date'],
                Code=row['Code'],
                Ltrs1=row['Ltrs1'],
                Customer_Order_No=row['Customer_Order_No'],
                Customer_Order_Date=row['Customer_Order_Date'],
                TCS_New=row['TCS_New'],
                IRN_Number=row['IRN_Number'],
                Ack_No=row['Ack_No'],
                Ack_Dt=row['Ack_Dt'],
                Links=row['Links'],
                Sales_Quote_Date=row['Sales_Quote_Date'],
                Sale_order_No=row['Sale_order_No'],
                Sale_order_Date=row['Sale_order_Date'],
                Group_Companies=row['Group_Companies'],
                Catagory=row['Catagory'],
                P_Catagory2=row['P_Catagory2'],
                P_Class=row['P_Class'],
                Brand=row['Brand'],
                Sale_Person_Name=row['Sale_Person_Name'],
                P_Rate_Avg=row['P_Rate_Avg'],
                avg_rate=row['avg_rate'],
                CSI_Code=row['CSI_Code'],
                Region=row['Region']
            )
        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)

def import_insurance_excel(file):
    try:
        df = pd.read_excel(file, parse_dates=['DOB'])
        
        for index, row in df.iterrows():
            if pd.notna(row['Employee No']) and row['Employee No'] != '':
                formatted_dob = row['DOB'].strftime('%d-%m-%y') if pd.notna(row['DOB']) else None

                # Check if any insurance record for Emp_No exists

                any_exists = Insurance.objects.filter(Emp_No=row['Employee No']).exists()

                if any_exists:
                    # Check if an insurance record with the same Policy_No exists
                    existing_record = Insurance.objects.filter(
                        Emp_No=row['Employee No'],
                        Policy_No=row['Policy No']
                    ).first()
                
                    if existing_record:
                        # Update the existing record's status to 'Inactive'
                        # pass
                        return False, 'Data already exists'
                    else:
                        existing_record = Insurance.objects.filter(Emp_No=row['Employee No']).latest('id')
                        
                        existing_record.Status = 'In Active'
                        existing_record.save()
                        Insurance.objects.create(
                            Member_No=row['Member No'],
                            Emp_No=row['Employee No'],
                            Emp_Name=row['Name'],
                            DOB=row['DOB'],
                            Relation=row['Relation'],
                            Gender=row['Gender'],
                            Policy_No=row['Policy No'],
                            Policy_Period=row['Policy Period'],
                            Scheme_SI=row['Scheme / SI'],
                            Status=row['STATUS'],
                            Emp_Contribution=row['EMP CONTRIBUTION']
                        )
                else:
                    # Create a new Insurance instance
                    Insurance.objects.create(
                        Member_No=row['Member No'],
                        Emp_No=row['Employee No'],
                        Emp_Name=row['Name'],
                        DOB=row['DOB'],
                        Relation=row['Relation'],
                        Gender=row['Gender'],
                        Policy_No=row['Policy No'],
                        Policy_Period=row['Policy Period'],
                        Scheme_SI=row['Scheme / SI'],
                        Status=row['STATUS'],
                        Emp_Contribution=row['EMP CONTRIBUTION']
                    )
            else:
                break
        
        return True, 'Excel file imported successfully'
    
    except Exception as e:
        return False, str(e)
    

# def import_service_excel(Service):
#     try:
#         ser=pd.read_excel(Service)
#         for index, row in ser.iterrows():
#             service_instance=Sspl_Visit.objects.create(
#                 Visit_Date=row['Visit_Date'],
#                 # Visit_No=row['Visit_No'],
#                 Emp_No=row['Emp_No'],
#                 Cummins_ID=row['Cummins_ID'],
#                 Se_Name=row['Se_Name'],
#                 ESN_Alternator=row['ESN_Alternator'],
#                 Customer_Name=row['Customer_Name'],
#                 SON=row['SON'],
#                 Appointment_Number=row['Appointment_Number'],
#                 SON_Date_Open=row['SON_Date_Open'],
#                 SON_Date_Close=row['SON_Date_Close'],
#                 SR_Type=row['SR_Type'],
#                 Longitude=row['Longitude'],
#                 Latitude=row['Latitude'],
#                 Lead_Type=row['Lead_Type'],
#                 Lead_If_Yes=row['Lead_If_Yes'],
#                 Claim_Number=row['Claim_Number'],
#                 Invoice_Number=row['Invoice_Number'],
#                 Credit_Note=row['Credit_Note'],
#                 Type_Of_Complaints=row['Type_Of_Complaints']
#             )
#         return True,'Excel file imported successfully'
#     except Exception as e:
#         return False, str(e)



# def import_service_excel(Service):
#     try:
#         ser=pd.read_excel(Service)
#         ser = ser.where(pd.notnull(ser), None)
#         for index, row in ser.iterrows():
#             service_instance = Sspl_Visit.objects.create(
#                 Visit_Date=row.get('Visit_Date') if pd.notna(row.get('Visit_Date')) else None,
#                 Emp_No=row.get('Emp_No') if pd.notna(row.get('Emp_No')) else None,
#                 Cummins_ID=row.get('Cummins_ID') if pd.notna(row.get('Cummins_ID')) else None,
#                 Se_Name=row.get('Se_Name') if pd.notna(row.get('Se_Name')) else None,
#                 ESN_Alternator=row.get('ESN_Alternator') if pd.notna(row.get('ESN_Alternator')) else None,
#                 Customer_Name=row.get('Customer_Name') if pd.notna(row.get('Customer_Name')) else None,
#                 SON=row.get('SON') if pd.notna(row.get('SON')) else None,
#                 Appointment_Number=row.get('Appointment_Number') if pd.notna(row.get('Appointment_Number')) else None,
#                 SON_Date_Open=row.get('SON_Date_Open') if pd.notna(row.get('SON_Date_Open')) else None,
#                 SON_Date_Close=row.get('SON_Date_Close') if pd.notna(row.get('SON_Date_Close')) else None,
#                 SR_Type=row.get('SR_Type') if pd.notna(row.get('SR_Type')) else None,
#                 Longitude=row.get('Longitude') if pd.notna(row.get('Longitude')) else None,
#                 Latitude=row.get('Latitude') if pd.notna(row.get('Latitude')) else None,
#                 Lead_Type=row.get('Lead_Type') if pd.notna(row.get('Lead_Type')) else None,
#                 Lead_If_Yes=row.get('Lead_If_Yes') if pd.notna(row.get('Lead_If_Yes')) else None,
#                 Claim_Number=row.get('Claim_Number') if pd.notna(row.get('Claim_Number')) else None,
#                 Invoice_Number=row.get('Invoice_Number') if pd.notna(row.get('Invoice_Number')) else None,
#                 Credit_Note=row.get('Credit_Note') if pd.notna(row.get('Credit_Note')) else None,
#                 Type_Of_Complaints=row.get('Type_Of_Complaints') if pd.notna(row.get('Type_Of_Complaints')) else None
#             )
#         return True,'Excel file imported successfully'
#     except Exception as e:
#         return False, str(e)
    

import json

def import_service_excel(Service):
    try:
        # Read the Excel file into a pandas DataFrame
        ser = pd.read_excel(Service)

        # Convert 'Visit_Date' to datetime and sort
        ser['Visit_Date'] = pd.to_datetime(ser['Visit_Date'], errors='coerce')
        ser = ser.sort_values(by='Visit_Date')

        # Replace NaN values with None to handle missing data
        ser = ser.where(pd.notnull(ser), None)

        # Iterate through the rows of the DataFrame
        for index, row in ser.iterrows():
            try:
                # Attempt to parse Lead_If_Yes field as JSON if it's a string
                lead_if_yes = json.loads(row['Lead_If_Yes']) if isinstance(row['Lead_If_Yes'], str) else row['Lead_If_Yes']
            except json.JSONDecodeError:
                lead_if_yes = []  # Set to empty list if JSON decoding fails

            # Create the service instance with parsed data
            service_instance = Sspl_Visit.objects.create(
                Visit_Date=row.get('Visit_Date') if pd.notna(row.get('Visit_Date')) else None,
                Emp_No=row.get('Emp_No') if pd.notna(row.get('Emp_No')) else None,
                Cummins_ID=row.get('Cummins_ID') if pd.notna(row.get('Cummins_ID')) else None,
                Se_Name=row.get('Se_Name') if pd.notna(row.get('Se_Name')) else None,
                ESN_Alternator=row.get('ESN_Alternator') if pd.notna(row.get('ESN_Alternator')) else None,
                Customer_Name=row.get('Customer_Name') if pd.notna(row.get('Customer_Name')) else None,
                SON=row.get('SON') if pd.notna(row.get('SON')) else None,
                Appointment_Number=row.get('Appointment_Number') if pd.notna(row.get('Appointment_Number')) else None,
                SON_Date_Open=row.get('SON_Date_Open') if pd.notna(row.get('SON_Date_Open')) else None,
                SON_Date_Close=row.get('SON_Date_Close') if pd.notna(row.get('SON_Date_Close')) else None,
                SR_Type=row.get('SR_Type') if pd.notna(row.get('SR_Type')) else None,
                Longitude=row.get('Longitude') if pd.notna(row.get('Longitude')) else None,
                Latitude=row.get('Latitude') if pd.notna(row.get('Latitude')) else None,
                Lead_Type=row.get('Lead_Type') if pd.notna(row.get('Lead_Type')) else None,
                Lead_If_Yes=lead_if_yes,  # Use the parsed lead_if_yes value
                Claim_Number=row.get('Claim_Number') if pd.notna(row.get('Claim_Number')) else None,
                Invoice_Number=row.get('Invoice_Number') if pd.notna(row.get('Invoice_Number')) else None,
                Credit_Note=row.get('Credit_Note') if pd.notna(row.get('Credit_Note')) else None,
                Type_Of_Complaints=row.get('Type_Of_Complaints') if pd.notna(row.get('Type_Of_Complaints')) else None,
                Manual_Distance=row.get('Manual_Distance') if pd.notna(row.get('Type_Of_Complaints')) else None
            )

        return True, 'Excel file imported successfully'
    
    except Exception as e:
        return False, str(e)


import pandas as pd
from django.db import transaction

def import_ssspl_excel(ssspl_file):
    try:
        ssspl_df = pd.read_excel(ssspl_file)
        # with transaction.atomic():  # Start a transaction
        for index, row in ssspl_df.iterrows():
            emp_no = row.get('Emp_No') if not pd.isna(row.get('Emp_No')) else None

            if emp_no and not Joining_Report.objects.filter(Emp_No=emp_no).exists():
                ssspl_instance = Joining_Report.objects.create(
                    Candidate_ID=row.get('Candidate_ID')if not pd.isna(row.get('Candidate_ID'))else None,
                    First_Name=row.get('First_Name')if not pd.isna(row.get('First_Name'))else None,
                    Last_Name=row.get('Last_Name')if not pd.isna(row.get('Last_Name'))else None,
                    Mother_Name=row.get('Mother_Name')if not pd.isna(row.get('Mother_Name'))else None,
                    Religion=row.get('Religion')if not pd.isna(row.get('Religion'))else None,
                    DOJ=row.get('DOJ')if not pd.isna(row.get('DOJ'))else None,
                    Designation=row.get('Designation')if not pd.isna(row.get('Designation'))else None,
                    Department=row.get('Department')if not pd.isna(row.get('Department'))else None,
                    Personal_Number=row.get('Personal_Number')if not pd.isna(row.get('Personal_Number'))else None,
                    Alternate_Contact_Number=row.get('Alternate_Contact_Number')if not pd.isna(row.get('Alternate_Contact_Number'))else None,
                    Pan_No=row.get('Pan_No')if not pd.isna(row.get('Pan_No'))else None,
                    Personal_Mail_ID=row.get('Personal_Mail_ID')if not pd.isna(row.get('Personal_Mail_ID'))else None,
                    Emp_No=row.get('Emp_No')if not pd.isna(row.get('Emp_No'))else None,
                    Company=row.get('Company')if not pd.isna(row.get('Company'))else None,
                    Division=row.get('Division')if not pd.isna(row.get('Division'))else None,
                    Branch=row.get('Branch')if not pd.isna(row.get('Branch'))else None,
                    Offical_Mail_ID=row.get('Offical_Mail_ID')if not pd.isna(row.get('Offical_Mail_ID'))else None,
                    Hr_Coordinator_Name='Hr1001',
                    Reporting_manager=row.get('Reporting_manager')if not pd.isna(row.get('Reporting_manager'))else None,
                    Rolls=row.get('Rolls')if not pd.isna(row.get('Rolls'))else None,
                    Present_Address=row.get('Present_Address')if not pd.isna(row.get('Present_Address'))else None,
                    Telephone=row.get('Telephone')if not pd.isna(row.get('Telephone'))else None,
                    Email_IDS=row.get('Email_IDS')if not pd.isna(row.get('Email_IDS'))else None,
                    Permanent_Address=row.get('Permanent_Address')if not pd.isna(row.get('Permanent_Address'))else None,
                    Telephone1=row.get('Telephone1')if not pd.isna(row.get('Telephone1'))else None,
                    Email_IDS1=row.get('Email_IDS1')if not pd.isna(row.get('Email_IDS1'))else None,
                    DOB=row.get('DOB')if not pd.isna(row.get('DOB'))else None,
                    Sex=row.get('Sex')if not pd.isna(row.get('Sex'))else None,
                    Driving_License_No=row.get('Driving_License_No')if not pd.isna(row.get('Driving_License_No'))else None,
                    Aadhar_No=row.get('Aadhar_No')if not pd.isna(row.get('Aadhar_No'))else None,
                    Father_Name=row.get('Father_Name')if not pd.isna(row.get('Father_Name'))else None,
                    Place_Of_Birth=row.get('Place_Of_Birth')if not pd.isna(row.get('Place_Of_Birth'))else None,
                    Marital_Status=row.get('Marital_Status')if not pd.isna(row.get('Marital_Status'))else None,
                    If_Married_Date_Of_Marriage=row.get('If_Married_Date_Of_Marriage')if not pd.isna(row.get('If_Married_Date_Of_Marriage'))else None,
                    Nationality=row.get('Nationality')if not pd.isna(row.get('Nationality'))else None,
                    Any_Physical_Disabilities=row.get('Any_Physical_Disabilities')if not pd.isna(row.get('Any_Physical_Disabilities'))else None,
                    If_Yes_Tick_The_Category=row.get('If_Yes_Tick_The_Category')if not pd.isna(row.get('If_Yes_Tick_The_Category'))else None,
                    Class_Degree1=row.get('Class_Degree1')if not pd.isna(row.get('Class_Degree1'))else None,
                    Board_University_Institution_Address1=row.get('Board_University_Institution_Address1')if not pd.isna(row.get('Board_University_Institution_Address1'))else None,
                    subjects1=row.get('subjects1')if not pd.isna(row.get('subjects1'))else None,
                    Area_Of_Specialization1=row.get('Area_Of_Specialization1')if not pd.isna(row.get('Area_Of_Specialization1'))else None,
                    Year_of_passing1=row.get('Year_of_passing1')if not pd.isna(row.get('Year_of_passing1'))else None,
                    Marks_percentage1=row.get('Marks_percentage1')if not pd.isna(row.get('Marks_percentage1'))else None,
                    Class_Degree2=row.get('Class_Degree2')if not pd.isna(row.get('Class_Degree2'))else None,
                    Board_University_Institution_Address2=row.get('Board_University_Institution_Address2')if not pd.isna(row.get('Board_University_Institution_Address2'))else None,
                    subjects2=row.get('subjects2')if not pd.isna(row.get('subjects2'))else None,
                    Area_Of_Specialization2=row.get('Area_Of_Specialization2')if not pd.isna(row.get('Area_Of_Specialization2'))else None,
                    Year_of_passing2=row.get('Year_of_passing2')if not pd.isna(row.get('Year_of_passing2'))else None,
                    Marks_percentage2=row.get('Marks_percentage2')if not pd.isna(row.get('Marks_percentage2'))else None,
                    Class_Degree3=row.get('Class_Degree3')if not pd.isna(row.get('Class_Degree3'))else None,
                    Board_University_Institution_Address3=row.get('Board_University_Institution_Address3')if not pd.isna(row.get('Board_University_Institution_Address3'))else None,
                    subjects3=row.get('subjects3')if not pd.isna(row.get('subjects3'))else None,
                    Area_Of_Specialization3=row.get('Area_Of_Specialization3')if not pd.isna(row.get('Area_Of_Specialization3'))else None,
                    Year_of_passing3=row.get('Year_of_passing3')if not pd.isna(row.get('Year_of_passing3'))else None,
                    Marks_percentage3=row.get('Marks_percentage3')if not pd.isna(row.get('Marks_percentage3'))else None,
                    Class_Degree4=row.get('Class_Degree4')if not pd.isna(row.get('Class_Degree4'))else None,
                    Board_University_Institution_Address4=row.get('Board_University_Institution_Address4')if not pd.isna(row.get('Board_University_Institution_Address4'))else None,
                    subjects4=row.get('subjects4')if not pd.isna(row.get('subjects4'))else None,
                    Area_Of_Specialization4=row.get('Area_Of_Specialization4')if not pd.isna(row.get('Area_Of_Specialization4'))else None,
                    Year_of_passing4=row.get('Year_of_passing4')if not pd.isna(row.get('Year_of_passing4'))else None,
                    Marks_percentage4=row.get('Marks_percentage4')if not pd.isna(row.get('Marks_percentage4'))else None,
                    Class_Degree5=row.get('Class_Degree5')if not pd.isna(row.get('Class_Degree5'))else None,
                    Board_University_Institution_Address5=row.get('Board_University_Institution_Address5')if not pd.isna(row.get('Board_University_Institution_Address5'))else None,
                    subjects5=row.get('subjects5')if not pd.isna(row.get('subjects5'))else None,
                    Area_Of_Specialization5=row.get('Area_Of_Specialization5')if not pd.isna(row.get('Area_Of_Specialization5'))else None,
                    Year_of_passing5=row.get('Year_of_passing5')if not pd.isna(row.get('Year_of_passing5'))else None,
                    Marks_percentage5=row.get('Marks_percentage5')if not pd.isna(row.get('Marks_percentage5'))else None,
                    Name_Address_Of_The_Employer1=row.get('Name_Address_Of_The_Employer1')if not pd.isna(row.get('TeleName_Address_Of_The_Employer1phone'))else None,
                    Desig_Dept1=row.get('Desig_Dept1')if not pd.isna(row.get('Desig_Dept1'))else None,
                    Period_From1=row.get('Period_From1')if not pd.isna(row.get('Period_From1'))else None,
                    Period_To1=row.get('Period_To1')if not pd.isna(row.get('Period_To1'))else None,
                    Period_Total1=row.get('Period_Total1')if not pd.isna(row.get('Period_Total1'))else None,
                    Major_Responsibilities1=row.get('Major_Responsibilities1')if not pd.isna(row.get('Major_Responsibilities1'))else None,
                    Salary1=row.get('Salary1')if not pd.isna(row.get('Salary1'))else None,
                    Refernce_Name1=row.get('Refernce_Name1')if not pd.isna(row.get('Refernce_Name1'))else None,
                    Refernce_Email1=row.get('Refernce_Email1')if not pd.isna(row.get('Refernce_Email1'))else None,
                    Refernce_Mobile1=row.get('Refernce_Mobile1')if not pd.isna(row.get('Refernce_Mobile1'))else None,
                    Name_Address_Of_The_Employer2=row.get('Name_Address_Of_The_Employer2')if not pd.isna(row.get('Name_Address_Of_The_Employer2'))else None,
                    Desig_Dept2=row.get('Desig_Dept2')if not pd.isna(row.get('Desig_Dept2'))else None,
                    Period_From2=row.get('Period_From2')if not pd.isna(row.get('Period_From2'))else None,
                    Period_To2=row.get('Period_To2')if not pd.isna(row.get('Period_To2'))else None,
                    Period_Total2=row.get('Period_Total2')if not pd.isna(row.get('Period_Total2'))else None,
                    Major_Responsibilities2=row.get('Major_Responsibilities2')if not pd.isna(row.get('Major_Responsibilities2'))else None,
                    Salary2=row.get('Salary2')if not pd.isna(row.get('Salary2'))else None,
                    Refernce_Name2=row.get('Refernce_Name2')if not pd.isna(row.get('Refernce_Name2'))else None,
                    Refernce_Email2=row.get('Refernce_Email2')if not pd.isna(row.get('Refernce_Email2'))else None,
                    Refernce_Mobile2=row.get('Refernce_Mobile2')if not pd.isna(row.get('Refernce_Mobile2'))else None,
                    Name_Address_Of_The_Employer3=row.get('Name_Address_Of_The_Employer3')if not pd.isna(row.get('Name_Address_Of_The_Employer3'))else None,
                    Desig_Dept3=row.get('Desig_Dept3')if not pd.isna(row.get('Desig_Dept3'))else None,
                    Period_From3=row.get('Period_From3')if not pd.isna(row.get('Period_From3'))else None,
                    Period_To3=row.get('Period_To3')if not pd.isna(row.get('Period_To3'))else None,
                    Period_Total3=row.get('Period_Total3')if not pd.isna(row.get('Period_Total3'))else None,
                    Major_Responsibilities3=row.get('Major_Responsibilities3')if not pd.isna(row.get('Major_Responsibilities3'))else None,
                    Salary3=row.get('Salary3')if not pd.isna(row.get('Salary3'))else None,
                    Refernce_Name3=row.get('Refernce_Name3')if not pd.isna(row.get('Refernce_Name3'))else None,
                    Refernce_Email3=row.get('Refernce_Email3')if not pd.isna(row.get('Refernce_Email3'))else None,
                    Refernce_Mobile3=row.get('Refernce_Mobile3')if not pd.isna(row.get('Refernce_Mobile3'))else None,
                    Name_Address_Of_The_Employer4=row.get('Name_Address_Of_The_Employer4')if not pd.isna(row.get('Name_Address_Of_The_Employer4'))else None,
                    Desig_Dept4=row.get('Desig_Dept4')if not pd.isna(row.get('Desig_Dept4'))else None,
                    Period_From4=row.get('Period_From4')if not pd.isna(row.get('Period_From4'))else None,
                    Period_To4=row.get('Period_To4')if not pd.isna(row.get('Period_To4'))else None,
                    Period_Total4=row.get('Period_Total4')if not pd.isna(row.get('Period_Total4'))else None,
                    Major_Responsibilities4=row.get('Major_Responsibilities4')if not pd.isna(row.get('Major_Responsibilities4'))else None,
                    Salary4=row.get('Salary4')if not pd.isna(row.get('Salary4'))else None,
                    Refernce_Name4=row.get('Refernce_Name4')if not pd.isna(row.get('Refernce_Name4'))else None,
                    Refernce_Email4=row.get('Refernce_Email4')if not pd.isna(row.get('Refernce_Email4'))else None,
                    Refernce_Mobile4=row.get('Refernce_Mobile4')if not pd.isna(row.get('Refernce_Mobile4'))else None,
                    Name_of_Dependant_Family_Member1=row.get('Name_of_Dependant_Family_Member1')if not pd.isna(row.get('Name_of_Dependant_Family_Member1'))else None,
                    Relationship1=row.get('Relationship1')if not pd.isna(row.get('Relationship1'))else None,
                    Date_Of_Birth1=row.get('Date_Of_Birth1')if not pd.isna(row.get('Date_Of_Birth1'))else None,
                    Occupation1=row.get('Occupation1')if not pd.isna(row.get('Occupation1'))else None,
                    Name_of_Dependant_Family_Member2=row.get('Name_of_Dependant_Family_Member2')if not pd.isna(row.get('Name_of_Dependant_Family_Member2'))else None,
                    Relationship2=row.get('Relationship2')if not pd.isna(row.get('Relationship2'))else None,
                    Date_Of_Birth2=row.get('Date_Of_Birth2')if not pd.isna(row.get('Date_Of_Birth2'))else None,
                    Occupation2=row.get('Occupation2')if not pd.isna(row.get('Occupation2'))else None,
                    Name_of_Dependant_Family_Member3=row.get('Name_of_Dependant_Family_Member3')if not pd.isna(row.get('Name_of_Dependant_Family_Member3'))else None,
                    Relationship3=row.get('Relationship3')if not pd.isna(row.get('Relationship3'))else None,
                    Date_Of_Birth3=row.get('Date_Of_Birth3')if not pd.isna(row.get('Date_Of_Birth3'))else None,
                    Occupation3=row.get('Occupation3')if not pd.isna(row.get('Occupation3'))else None,
                    Name_of_Dependant_Family_Member4=row.get('Name_of_Dependant_Family_Member4')if not pd.isna(row.get('Name_of_Dependant_Family_Member4'))else None,
                    Relationship4=row.get('Relationship4')if not pd.isna(row.get('Relationship4'))else None,
                    Date_Of_Birth4=row.get('Date_Of_Birth4')if not pd.isna(row.get('Date_Of_Birth4'))else None,
                    Occupation4=row.get('Occupation4')if not pd.isna(row.get('Occupation4'))else None,
                    Name_of_Dependant_Family_Member5=row.get('Name_of_Dependant_Family_Member5')if not pd.isna(row.get('Name_of_Dependant_Family_Member5'))else None,
                    Relationship5=row.get('Relationship5')if not pd.isna(row.get('Relationship5'))else None,
                    Date_Of_Birth5=row.get('Date_Of_Birth5')if not pd.isna(row.get('Date_Of_Birth5'))else None,
                    Occupation5=row.get('Occupation5')if not pd.isna(row.get('Occupation5'))else None,
                    Contact_Person=row.get('Contact_Person')if not pd.isna(row.get('Contact_Person'))else None,
                    Contact_Person_Relation=row.get('Contact_Person_Relation')if not pd.isna(row.get('Contact_Person_Relation'))else None,
                    Emergency_Address=row.get('Emergency_Address')if not pd.isna(row.get('Emergency_Address'))else None,
                    Emergency_Mobile_Number=row.get('Emergency_Mobile_Number')if not pd.isna(row.get('Emergency_Mobile_Number'))else None,
                    Employee_Blood_Group=row.get('Employee_Blood_Group')if not pd.isna(row.get('Employee_Blood_Group'))else None,
                    Allergic_To=row.get('Allergic_To')if not pd.isna(row.get('Allergic_To'))else None,
                    Blood_Pressure=row.get('Blood_Pressure')if not pd.isna(row.get('Blood_Pressure'))else None,
                    Sugar=row.get('Sugar')if not pd.isna(row.get('Sugar'))else None,
                    Eye_Sight=row.get('Eye_Sight')if not pd.isna(row.get('Eye_Sight'))else None,
                    Any_Major_illness=row.get('Any_Major_illness')if not pd.isna(row.get('Any_Major_illness'))else None,
                    Language1=row.get('Language1')if not pd.isna(row.get('Language1'))else None,
                    Read1=row.get('Read1')if not pd.isna(row.get('Read1'))else None,
                    Write1=row.get('Write1')if not pd.isna(row.get('Write1'))else None,
                    Speak1=row.get('Speak1')if not pd.isna(row.get('Speak1'))else None,
                    Language2=row.get('Language2')if not pd.isna(row.get('Language2'))else None,
                    Read2=row.get('Read2')if not pd.isna(row.get('Read2'))else None,
                    Write2=row.get('Write2')if not pd.isna(row.get('Write2'))else None,
                    Speak2=row.get('Speak2')if not pd.isna(row.get('Speak2'))else None,
                    Language3=row.get('Language3')if not pd.isna(row.get('Language3'))else None,
                    Read3=row.get('Read3')if not pd.isna(row.get('Read3'))else None,
                    Write3=row.get('Write3')if not pd.isna(row.get('Write3'))else None,
                    Speak3=row.get('Speak3')if not pd.isna(row.get('Speak3'))else None,
                    Bank_Name=row.get('Bank_Name')if not pd.isna(row.get('Bank_Name'))else None,
                    Bank_Account_No=row.get('Bank_Account_No')if not pd.isna(row.get('Bank_Account_No'))else None,
                    Bank_Branch=row.get('Bank_Branch')if not pd.isna(row.get('Bank_Branch'))else None,
                    IFSC_Code=row.get('IFSC_Code')if not pd.isna(row.get('IFSC_Code'))else None
                )
            
            if emp_no and not Pay_Details_Actual.objects.filter(Emp_No=emp_no).exists():
                Pay_Details = Pay_Details_Actual.objects.create(
                    Emp_No=row.get('Emp_No')if not pd.isna(row.get('Emp_No'))else None,
                    Date=row.get('Pay_Date')if not pd.isna(row.get('Pay_Date'))else None,
                    Month=row.get('Pay_Month')if not pd.isna(row.get('Pay_Month'))else None,
                    year=row.get('Pay_Year')if not pd.isna(row.get('Pay_Year'))else None,
                    Earning_Gross_Actual=row.get('Earning_Gross_Actual')if not pd.isna(row.get('Earning_Gross_Actual'))else None,
                    Basic_Actual=row.get('Basic_Actual')if not pd.isna(row.get('Basic_Actual'))else None,
                    HRA_Actual=row.get('HRA_Actual')if not pd.isna(row.get('HRA_Actual'))else None,
                    Special_Allowance_Actual=row.get('Special_Allowance_Actual')if not pd.isna(row.get('Special_Allowance_Actual'))else None,
                    Food_Allowance_Site_Allowance_Actual=row.get('Food_Allowance_Site_Allowance_Actual')if not pd.isna(row.get('Food_Allowance_Site_Allowance_Actual'))else None,
                    # Gross_Actual=row.get('Gross_Actual')if not pd.isna(row.get('Gross_Actual'))else None,
                    # Total_Gross_Actual=row.get('Total_Gross_Actual')if not pd.isna(row.get('Total_Gross_Actual'))else None,
                    Division=row.get('Division')if not pd.isna(row.get('Division'))else None
                )
            
        return True, 'Excel file imported successfully'
    
    except Exception as e:
        return False, str(e)
    

def import_employeeauth_excel(Auth_File):
    try:
        auth_df = pd.read_excel(Auth_File)
        for index, row in auth_df.iterrows():
            Auth_Instance=EmployeeAuth.objects.create(
                emp_id=row.get('Emp_No')if not pd.isna(row.get('Emp_No'))else None,
                password=make_password(row.get('password')) if not pd.isna(row.get('password')) else None,
                confirm_password=row.get('confirm_password')if not pd.isna(row.get('confirm_password'))else None,
                name=row.get('name')if not pd.isna(row.get('name'))else None,
                company_name=row.get('company_name')if not pd.isna(row.get('company_name'))else None,
                designation=row.get('designation')if not pd.isna(row.get('designation'))else None,
                division=row.get('division')if not pd.isna(row.get('division'))else None,
                Can_id=row.get('Can_id')if not pd.isna(row.get('Can_id'))else None,
                Emp_Status=row.get('Emp_Status')if not pd.isna(row.get('Emp_Status'))else None,
                Department=row.get('Department')if not pd.isna(row.get('Department'))else None
            )
        return True,'Excel file imported successfully'
    except Exception as e:
        return False, str(e)

from datetime import datetime


# def import_holidays_excel(file):
#     try:
#         # Skip the first row(s) and set the correct header
#         df = pd.read_excel(file, header=1)  # Adjust the number accordingly if needed

#         # Print column names for debugging
#         print("Column Names in Excel file after skipping rows:", df.columns.tolist())  # Debugging step
        
#         # Rename columns if needed
#         df.columns = ['S.NO', 'NAME OF THE FESTIVAL', 'DAY OF WEEK', 'DATE']

#         for index, row in df.iterrows():
#             # Clean the date string by removing unwanted characters like quotes
#             date_str = row['DATE'].replace('”', '').replace('“', '').replace('"', '').strip()  # Removes all types of quotes
            
#             # Convert the cleaned date string to a datetime object
#             date_obj = datetime.strptime(date_str, '%d %B %Y')  # Adjusted format without quotes
            
#             # Format the date as 'YYYY-MM-DD'
#             formatted_date = date_obj.strftime('%Y-%m-%d')
            
#             # Extract month and year
#             month = date_obj.strftime('%B')
#             year = date_obj.strftime('%Y')
            
#             # Create the holiday instance
#             data_instance = Holidays.objects.create(
#                 Name_Of_The_Festival=row['NAME OF THE FESTIVAL'].strip(),
#                 Day_Of_Week=row['DAY OF WEEK'].strip(),
#                 Date=formatted_date,
#                 Month=month,
#                 Year=year,
#                 Optional_Holiday=row['OPTIONAL HOLIDAY'].strip() if not pd.isna(row['OPTIONAL HOLIDAY']) else 'No'
#             )
        
#         return True, "Holidays imported successfully"
    
#     except Exception as e:
#         return False, str(e)

def import_holidays_excel(file):
    try:
        # Skip the first row(s) and set the correct header
        df = pd.read_excel(file, header=1)  # Adjust the number accordingly if needed

        expected_columns = ['S.NO', 'NAME OF THE FESTIVAL', 'DAY OF WEEK', 'DATE', 'OPTIONAL HOLIDAY']

        if len(df.columns) != len(expected_columns):
            raise ValueError(f"Expected {len(expected_columns)} columns but found {len(df.columns)}.")
        
        # Rename columns
        df.columns = expected_columns

        for index, row in df.iterrows():
            date_str = row['DATE'].date()  # Removes all types of quotes
            
            formatted_date = date_str.strftime('%Y-%m-%d')
            
            # Extract month and year
            month = date_str.strftime('%B')
            year = date_str.strftime('%Y')
            
            # Create the holiday instance
            data_instance = Holidays.objects.create(
                Name_Of_The_Festival=row['NAME OF THE FESTIVAL'].strip(),
                Day_Of_Week=row['DAY OF WEEK'].strip(),
                Date=formatted_date,
                Month=month,
                Year=year,
                Optional_Holiday=row['OPTIONAL HOLIDAY'].strip()
            )
        
        return True, "Holidays imported successfully"
    
    except Exception as e:
        return False, str(e)
    

# def import_master_population(Population_file):
#     try:
#         df = pd.read_excel(Population_file)
#         for index, row in df.iterrows():
#             data_instance = Master_Machine_Population.objects.create(
#                 Machine_Sl_No=row.get('Machine_Sl_No')if not pd.isna(row.get('Machine_Sl_No'))else None,
#                 Model=row.get('Model')if not pd.isna(row.get('Model'))else None,
#                 Model_Group=row.get('Model_Group')if not pd.isna(row.get('Model_Group'))else None,
#                 Model_Sub_Group=row.get('Model_Sub_Group')if not pd.isna(row.get('Model_Sub_Group'))else None,
#                 Customer_Code=row.get('Customer_Code')if not pd.isna(row.get('Customer_Code'))else None,
#                 Customer_Name=row.get('Customer_Name')if not pd.isna(row.get('Customer_Name'))else None,
#                 Address_Line1=row.get('Address_Line1')if not pd.isna(row.get('Address_Line1'))else None,
#                 City=row.get('City')if not pd.isna(row.get('City'))else None,
#                 State=row.get('State')if not pd.isna(row.get('State'))else None,
#                 Installation_Date=row.get('Installation_Date')if not pd.isna(row.get('Installation_Date'))else None,
#                 Warranty_End_Date=row.get('Warranty_End_Date')if not pd.isna(row.get('Warranty_End_Date'))else None,
#                 Machine_Location=row.get('Machine_Location')if not pd.isna(row.get('Machine_Location'))else None,
#                 Machine_Status=row.get('Machine_Status')if not pd.isna(row.get('Machine_Status'))else None,
#                 Contact=row.get('Contact')if not pd.isna(row.get('Contact'))else None,
#                 Contact_No=row.get('Contact_No')if not pd.isna(row.get('Contact_No'))else None,
#                 Company=row.get('Company')if not pd.isna(row.get('Company'))else None,
#                 Division=row.get('Division')if not pd.isna(row.get('Division'))else None
#             )
#         return True,'Excel file imported successfully'
#     except Exception as e:
#         return False, str(e)


def import_master_population(Population_file):
    try:
        df = pd.read_excel(Population_file)
        for index, row in df.iterrows():
            contact_no_raw = row.get('Contact No')
            if not pd.isna(contact_no_raw):
                # Convert float contact numbers to int, then to str
                if isinstance(contact_no_raw, float):
                    contact_no = str(int(contact_no_raw))
                else:
                    contact_no = str(contact_no_raw)
            else:
                contact_no = None
            data_instance = Master_Machine_Population.objects.create(
                Machine_Sl_No=row.get('Machine Sl No')if not pd.isna(row.get('Machine Sl No'))else None,
                Model=row.get('Model')if not pd.isna(row.get('Model'))else None,
                Model_Group=row.get('Model Group')if not pd.isna(row.get('Model Group'))else None,
                Model_Sub_Group=row.get('Model Sub Group')if not pd.isna(row.get('Model Sub Group'))else None,
                Customer_Id=row.get('Customer ID')if not pd.isna(row.get('Customer ID'))else None,
                Customer_Code=row.get('Customer Code')if not pd.isna(row.get('Customer Code'))else None,
                Customer_Name=row.get('Customer Name')if not pd.isna(row.get('Customer Name'))else None,
                Address_Line1=row.get('Address Line 1')if not pd.isna(row.get('Address Line 1'))else None,
                City=row.get('City')if not pd.isna(row.get('City'))else None,
                State=row.get('State')if not pd.isna(row.get('State'))else None,
                Installation_Date=row.get('Installation Date')if not pd.isna(row.get('Installation Date'))else None,
                Warranty_End_Date=row.get('Warranty End Date')if not pd.isna(row.get('Warranty End Date'))else None,
                Machine_Location=row.get('Machine Location')if not pd.isna(row.get('Machine Location'))else None,
                Machine_Status=row.get('Machine Status')if not pd.isna(row.get('Machine Status'))else None,
                Contact=row.get('Contact')if not pd.isna(row.get('Contact'))else None,
                Contact_No=contact_no,
                Company=row.get('Company')if not pd.isna(row.get('Company'))else None,
                Division=row.get('Division')if not pd.isna(row.get('Division'))else None
            )
        return True,'Excel file imported successfully'
    except Exception as e:
        return False, str(e)

from django.db.models import Q
# def safe_strip(value):
#     """Helper function to safely strip strings and return other types as-is."""
#     if isinstance(value, str):
#         return value.strip()
#     return value

# def import_tr_excel(file):
#     try:
#         df = pd.read_excel(file)

#         for _, row in df.iterrows():
#             visit = row.get('Visit')  
#             emp_no = row.get('Emp_No')  
            
#             record = TR_Data.objects.filter(Q(Visit=visit) & Q(Emp_No=emp_no)).first()

#             if record:
#                 record.TR_Voucher_No = safe_strip(row.get('TR_Voucher_No', ''))
#                 record.TR_Voucher_Date = safe_strip(row.get('TR_Voucher_Date', ''))
#                 record.Payment_Amount = row.get('Payment_Amount', 0) 
#                 record.UTR_No = safe_strip(row.get('UTR_No', ''))
#                 record.save()

#         return {"success": True, "message": "Records updated successfully."}

#     except Exception as e:
#         return {"success": False, "message": f"An error occurred: {str(e)}"}

def safe_strip(value):
    """Helper function to safely strip strings and return other types as-is."""
    if isinstance(value, str):
        return value.strip()
    return None if pd.isna(value) else value  # Convert NaN to None

def import_tr_excel(file):
    try:
        df = pd.read_excel(file)

        for _, row in df.iterrows():
            visit = safe_strip(row.get('Visit'))
            emp_no = safe_strip(row.get('Emp_No'))

            if not visit or not emp_no:
                continue  # Skip rows missing essential identifiers

            record = TR_Data.objects.filter(Q(Visit=visit) & Q(Emp_No=emp_no)).first()

            tr_voucher_no = safe_strip(row.get('TR_Voucher_No'))
            tr_voucher_date = safe_strip(row.get('TR_Voucher_Date'))
            payment_amount = row.get('Payment_Amount') if not pd.isna(row.get('Payment_Amount')) else None
            utr_no = safe_strip(row.get('UTR_No'))

            # If all four fields are None, we skip the row
            if tr_voucher_no is None and tr_voucher_date is None and payment_amount is None and utr_no is None:
                continue  # Skip if all four values are None

            if record:
                # Update fields only if they are None or empty, do not overwrite existing values
                if record.TR_Voucher_No is None and tr_voucher_no is not None:
                    record.TR_Voucher_No = tr_voucher_no
                if record.TR_Voucher_Date is None and tr_voucher_date is not None:
                    record.TR_Voucher_Date = tr_voucher_date
                if record.Payment_Amount is None and payment_amount is not None:
                    record.Payment_Amount = payment_amount
                if record.UTR_No is None and utr_no is not None:
                    record.UTR_No = utr_no
                
                record.save()
            else:
                # Create a new record only with available values
                TR_Data.objects.create(
                    Visit=visit,
                    Emp_No=emp_no,
                    TR_Voucher_No=tr_voucher_no or None,
                    TR_Voucher_Date=tr_voucher_date or None,
                    Payment_Amount=payment_amount,
                    UTR_No=utr_no or None,
                )

        return {"success": True, "message": "Records processed successfully."}

    except Exception as e:
        return {"success": False, "message": f"An error occurred: {str(e)}"}

def import_Invoice_excel(Invoice_file):
    try:
        df =pd.read_excel(Invoice_file)
        for index, row in df.iterrows():
            if not Invoice_Parent.objects.filter(Invoice_Number=row['Invoice_Number']).exists():
                parent_data_instance = Invoice_Parent.objects.create(
                    Employee_Company=row.get('Company')if not pd.isna(row.get('Company'))else None,
                    Employee_Division=row.get('Division')if not pd.isna(row.get('Division'))else None,
                    Division=row.get('Division')if not pd.isna(row.get('Division'))else None,
                    Document_No=row.get('Document_No')if not pd.isna(row.get('Document_No'))else None,
                    Document_Date=row.get('Document_Date')if not pd.isna(row.get('Document_Date'))else None,
                    Customer_Name=row.get('Customer_Name')if not pd.isna(row.get('Customer_Name'))else None,
                    Customer_Code=row.get('Customer_Code')if not pd.isna(row.get('Customer_Code'))else None,
                    Customer_Sub_Code=row.get('Customer_Sub_Code')if not pd.isna(row.get('Customer_Sub_Code'))else None,
                    Customer_Address=row.get('Customer_Address')if not pd.isna(row.get('Customer_Address'))else None,
                    Customer_City=row.get('Customer_City')if not pd.isna(row.get('Customer_City'))else None,
                    Customer_Pin_Code=row.get('Customer_Pin_Code')if not pd.isna(row.get('Customer_Pin_Code'))else None,
                    Customer_State=row.get('Customer_State')if not pd.isna(row.get('Customer_State'))else None,
                    Customer_Group_Code=row.get('Customer_Group_Code')if not pd.isna(row.get('Customer_Group_Code'))else None,
                    Consignee_Customer_Code=row.get('Consignee_Customer_Code')if not pd.isna(row.get('Consignee_Customer_Code'))else None,
                    Consignee_Sub_Code=row.get('Consignee_Sub_Code')if not pd.isna(row.get('Consignee_Sub_Code'))else None,
                    Consignee_Address=row.get('Consignee_Address')if not pd.isna(row.get('Consignee_Address'))else None,
                    Consignee_City=row.get('Consignee_City')if not pd.isna(row.get('Consignee_City'))else None,
                    Consignee_Pin_Code=row.get('Consignee_Pin_Code')if not pd.isna(row.get('Consignee_Pin_Code'))else None,
                    Consignee_State=row.get('Consignee_State')if not pd.isna(row.get('Consignee_State'))else None,
                    Consignee_Gst=row.get('Consignee_Gst')if not pd.isna(row.get('Consignee_Gst'))else None,
                    Customer_Gst=row.get('Customer_Gst')if not pd.isna(row.get('Customer_Gst'))else None,
                    Branch=row.get('Branch')if not pd.isna(row.get('Branch'))else None,
                    Cost_Center=row.get('Cost_Center')if not pd.isna(row.get('Cost_Center'))else None,
                    Invoice_Number=row.get('Invoice_Number')if not pd.isna(row.get('Invoice_Number'))else None,
                    Sales_Executive=row.get('Sales_Executive')if not pd.isna(row.get('Sales_Executive'))else None,
                    Narration=row.get('Narration')if not pd.isna(row.get('Narration'))else None,
                    # Template_Name=row.get('Template_Name')if not pd.isna(row.get('Template_Name'))else None,
                    Template_Name='Notepad',
                    Invoice_Date=row.get('Invoice_Date')if not pd.isna(row.get('Invoice_Date'))else None,
                    Po_Number=row.get('Po_Number')if not pd.isna(row.get('Po_Number'))else None,
                    Customer_Enq_Ref=row.get('Customer_Enq_Ref')if not pd.isna(row.get('Customer_Enq_Ref'))else None,
                    Customer_Enq_Date=row.get('Customer_Enq_Date')if not pd.isna(row.get('Customer_Enq_Date'))else None,
                    Contact_Person=row.get('Contact_Person')if not pd.isna(row.get('Contact_Person'))else None,
                    Sales_Enq_No=row.get('Sales_Enq_No')if not pd.isna(row.get('Sales_Enq_No'))else None,
                    Sales_Enq_Date=row.get('Sales_Enq_Date')if not pd.isna(row.get('Sales_Enq_Date'))else None,
                    Payment_Terms=row.get('Payment_Terms')if not pd.isna(row.get('Payment_Terms'))else None,
                    Cp_Mobile_No=row.get('Cp_Mobile_No')if not pd.isna(row.get('Cp_Mobile_No'))else None,
                    Dms_Ticket_No=row.get('Dms_Ticket_No')if not pd.isna(row.get('Dms_Ticket_No'))else None,
                    Dms_Ticket_Date=row.get('Dms_Ticket_Date')if not pd.isna(row.get('Dms_Ticket_Date'))else None,
                    Is_Igst=row.get('Is_Igst')if not pd.isna(row.get('Is_Igst'))else None,
                    Place_Of_Supply=row.get('Place_Of_Supply')if not pd.isna(row.get('Place_Of_Supply'))else None,
                    Es_En_No=row.get('Es_En_No')if not pd.isna(row.get('Es_En_No'))else None,
                    Po_Date=row.get('Po_Date')if not pd.isna(row.get('Po_Date'))else None,
                    Po_Amount=row.get('Po_Amount')if not pd.isna(row.get('Po_Amount'))else None,
                    Transport_Mode=row.get('Transport_Mode')if not pd.isna(row.get('Transport_Mode'))else None,
                    Transport_Id=row.get('Transport_Id')if not pd.isna(row.get('Transport_Id'))else None,
                    Transport_Name=row.get('Transport_Name')if not pd.isna(row.get('Transport_Name'))else None,
                    Vehicle_No=row.get('Vehicle_No')if not pd.isna(row.get('Vehicle_No'))else None,
                    Cerdit_Days=row.get('Cerdit_Days')if not pd.isna(row.get('Cerdit_Days'))else None,
                    Lr_Number=row.get('Lr_Number')if not pd.isna(row.get('Lr_Number'))else None,
                    Lr_Date=row.get('Lr_Date')if not pd.isna(row.get('Lr_Date'))else None,
                    Ware_House=row.get('Ware_House')if not pd.isna(row.get('Ware_House'))else None,
                    Sales_Account=row.get('Sales_Account')if not pd.isna(row.get('Sales_Account'))else None
                )
                print(f"Invoice Parent created for Invoice Number: {row['Invoice_Number']}")
            else:
                print(f"Invoice Parent with Invoice Number {row['Invoice_Number']} already exists, skipping creation.")
            Part_Serial_No_Value=row.get('Serial_No')if not pd.isna(row.get('Serial_No'))else None
            Invoice_Number_Value=row.get('Invoice_Number')if not pd.isna(row.get('Invoice_Number'))else None
            if Part_Serial_No_Value and Invoice_Number_Value and Invoice_Parts.objects.filter(Part_Serial_No=Part_Serial_No_Value,Invoice_Number=Invoice_Number_Value).exists():
                continue
            part_data_instance = Invoice_Parts.objects.create(
                Part_Serial_No=Part_Serial_No_Value,
                item=row.get('Part_No')if not pd.isna(row.get('Part_No'))else None,
                Part_Desc=row.get('Description')if not pd.isna(row.get('Description'))else None,
                Quantity=row.get('Quantity')if not pd.isna(row.get('Quantity'))else 0,
                Rate=row.get('Rate')if not pd.isna(row.get('Rate'))else 0,
                Rate_Difference=row.get('Rate_Diff')if not pd.isna(row.get('Rate_Diff'))else 0,
                Discount=row.get('Discount')if not pd.isna(row.get('Discount'))else 0,
                Taxable_Value=row.get('Taxable_Value')if not pd.isna(row.get('Taxable_Value'))else 0,
                Gross=row.get('Gross')if not pd.isna(row.get('Gross'))else 0,
                CGST=row.get('CGST_Percentage')if not pd.isna(row.get('CGST_Percentage'))else 0,
                CGST_Amount=row.get('CGST')if not pd.isna(row.get('CGST'))else 0,
                SGST=row.get('SGST_Percentage')if not pd.isna(row.get('SGST_Percentage'))else 0,
                SGST_Amount=row.get('SGST')if not pd.isna(row.get('SGST'))else 0,
                IGST=row.get('IGST_Percentage')if not pd.isna(row.get('IGST_Percentage'))else 0,
                IGST_Amount=row.get('IGST')if not pd.isna(row.get('IGST'))else 0,
                Invoice_Number=Invoice_Number_Value,
                Ltrs=row.get('Ltrs1')if not pd.isna(row.get('Ltrs1'))else 0,
                Document_No=row.get('Document_No')if not pd.isna(row.get('Document_No'))else None,
                Document_Date=row.get('Document_Date')if not pd.isna(row.get('Document_Date'))else None,
                HSN_Code=row.get('HSN_Code')if not pd.isna(row.get('HSN_Code'))else None,
                Units=row.get('Units')if not pd.isna(row.get('Units'))else None,
                Selling_Price=row.get('Selling_Price')if not pd.isna(row.get('Selling_Price'))else 0,
                Discount_Amount=row.get('Discount_Amount')if not pd.isna(row.get('Discount_Amount'))else 0,
                Tax_Percentage=row.get('Tax_Percentage')if not pd.isna(row.get('Tax_Percentage'))else 0,
                Tax_Amount=row.get('Tax_Amount')if not pd.isna(row.get('Tax_Amount'))else 0,
                Stock_Availability=row.get('Stock_Availability')if not pd.isna(row.get('Stock_Availability'))else 0,
                Cess=row.get('Cess')if not pd.isna(row.get('Cess'))else None,
                Remarks=row.get('Remarks')if not pd.isna(row.get('Remarks'))else None,
                Part_Date=row.get('Part_Date')if not pd.isna(row.get('Part_Date'))else None,
                Total_Amount=row.get('Invoice_Amount')if not pd.isna(row.get('Invoice_Amount'))else 0,
            )
        return True,'Excel file imported successfully'
    except Exception as e:
        return False, str(e)
    
    #         part_data_instance = Invoice_Parts.objects.create(
    #             item=row.get('Part_No')if not pd.isna(row.get('Part_No'))else None,
    #             Part_Desc=row.get('Description')if not pd.isna(row.get('Description'))else None,
    #             Quantity=row.get('Quantity')if not pd.isna(row.get('Quantity'))else 0,
    #             Rate=row.get('Rate')if not pd.isna(row.get('Rate'))else 0,
    #             Rate_Difference=row.get('Rate_Diff')if not pd.isna(row.get('Rate_Diff'))else 0,
    #             Discount=row.get('Discount')if not pd.isna(row.get('Discount'))else 0,
    #             Taxable_Value=row.get('Taxable_Value')if not pd.isna(row.get('Taxable_Value'))else 0,
    #             Gross=row.get('Gross')if not pd.isna(row.get('Gross'))else 0,
    #             CGST=row.get('CGST_Percentage')if not pd.isna(row.get('CGST_Percentage'))else 0,
    #             CGST_Amount=row.get('CGST')if not pd.isna(row.get('CGST'))else 0,
    #             SGST=row.get('SGST_Percentage')if not pd.isna(row.get('SGST_Percentage'))else 0,
    #             SGST_Amount=row.get('SGST')if not pd.isna(row.get('SGST'))else 0,
    #             IGST=row.get('IGST_Percentage')if not pd.isna(row.get('IGST_Percentage'))else 0,
    #             IGST_Amount=row.get('IGST')if not pd.isna(row.get('IGST'))else 0,
    #             Invoice_Number=row.get('Invoice_Number')if not pd.isna(row.get('Invoice_Number'))else None,
    #             Ltrs=row.get('Ltrs1')if not pd.isna(row.get('Ltrs1'))else 0,
    #             Document_No=row.get('Document_No')if not pd.isna(row.get('Document_No'))else None,
    #             Document_Date=row.get('Document_Date')if not pd.isna(row.get('Document_Date'))else None,
    #             HSN_Code=row.get('HSN_Code')if not pd.isna(row.get('HSN_Code'))else None,
    #             Units=row.get('Units')if not pd.isna(row.get('Units'))else None,
    #             Selling_Price=row.get('Selling_Price')if not pd.isna(row.get('Selling_Price'))else 0,
    #             Discount_Amount=row.get('Discount_Amount')if not pd.isna(row.get('Discount_Amount'))else 0,
    #             Tax_Percentage=row.get('Tax_Percentage')if not pd.isna(row.get('Tax_Percentage'))else 0,
    #             Tax_Amount=row.get('Tax_Amount')if not pd.isna(row.get('Tax_Amount'))else 0,
    #             Stock_Availability=row.get('Stock_Availability')if not pd.isna(row.get('Stock_Availability'))else 0,
    #             Cess=row.get('Cess')if not pd.isna(row.get('Cess'))else None,
    #             Remarks=row.get('Remarks')if not pd.isna(row.get('Remarks'))else None,
    #             Part_Date=row.get('Part_Date')if not pd.isna(row.get('Part_Date'))else None,
    #             Total_Amount=row.get('Invoice_Amount')if not pd.isna(row.get('Invoice_Amount'))else 0,
    #         )
    #     return True,'Excel file imported successfully'
    # except Exception as e:
    #     return False, str(e)
    
# def import_customer_excel(file):
    # try:
    #     df = pd.read_excel(file)
    #     for index , row in df.iterrows():
    #         data_instance = Master_Customer_Billing.objects.create(
    #             Customer_Name=row.get('Customer_Name')if not pd.isna(row.get('Customer_Name'))else None,
    #             Customer_Code=row.get('Customer_Code')if not pd.isna(row.get('Customer_Code'))else None,
    #             Sub_Code=row.get('Sub_Code')if not pd.isna(row.get('Sub_Code'))else None,
    #             Address1=row.get('Address1')if not pd.isna(row.get('Address1'))else None,
    #             City=row.get('City')if not pd.isna(row.get('City'))else None,
    #             Pin_Code=row.get('Pin_Code')if not pd.isna(row.get('Pin_Code'))else None,
    #             State=row.get('State')if not pd.isna(row.get('State'))else None,
    #             Business_Type=row.get('Business_Type')if not pd.isna(row.get('Business_Type'))else None,
    #             pan_number=row.get('pan_number')if not pd.isna(row.get('pan_number'))else None,
    #             gst=row.get('gst')if not pd.isna(row.get('gst'))else None,
    #             email=row.get('email')if not pd.isna(row.get('email'))else None,
    #             Contact_Number=row.get('Contact_Number')if not pd.isna(row.get('Contact_Number'))else None,
    #             Contact_Person=row.get('Contact_Person')if not pd.isna(row.get('Contact_Person'))else None,
    #             Country=row.get('Country')if not pd.isna(row.get('Country'))else None,
    #             Serial_No=row.get('Serial_No')if not pd.isna(row.get('Serial_No'))else None,
    #             Division=row.get('Division')if not pd.isna(row.get('Division'))else None,
    #             Group_Code=row.get('Group_Code')if not pd.isna(row.get('Group_Code'))else None
    #         )
    #     return True,'Excel file imported successfully'
    # except Exception as e:
    #     return False, str(e)
    
def import_customer_excel(file):
    try:
        df = pd.read_excel(file)
        for index , row in df.iterrows():
            Customer_Code_value = row.get('Customer_Code') if not pd.isna(row.get('Customer_Code')) else None
            if Customer_Code_value and Master_Customer_Billing.objects.filter(Customer_Code=Customer_Code_value).exists():
                continue
            data_instance = Master_Customer_Billing.objects.create(
                Customer_Name=row.get('Customer_Name')if not pd.isna(row.get('Customer_Name'))else None,
                Customer_Code=Customer_Code_value,
                Sub_Code=row.get('Sub_Code')if not pd.isna(row.get('Sub_Code'))else None,
                Address1=row.get('Address1')if not pd.isna(row.get('Address1'))else None,
                City=row.get('City')if not pd.isna(row.get('City'))else None,
                Pin_Code=row.get('Pin_Code')if not pd.isna(row.get('Pin_Code'))else None,
                State=row.get('State')if not pd.isna(row.get('State'))else None,
                Business_Type=row.get('Business_Type')if not pd.isna(row.get('Business_Type'))else None,
                pan_number=row.get('pan_number')if not pd.isna(row.get('pan_number'))else None,
                gst=row.get('gst')if not pd.isna(row.get('gst'))else None,
                email=row.get('email')if not pd.isna(row.get('email'))else None,
                Contact_Number=row.get('Contact_Number')if not pd.isna(row.get('Contact_Number'))else None,
                Contact_Person=row.get('Contact_Person')if not pd.isna(row.get('Contact_Person'))else None,
                Country=row.get('Country')if not pd.isna(row.get('Country'))else None,
                Serial_No=row.get('Serial_No')if not pd.isna(row.get('Serial_No'))else None,
                Division=row.get('Division')if not pd.isna(row.get('Division'))else None,
                Group_Code=row.get('Group_Code')if not pd.isna(row.get('Group_Code'))else None,
                Created_Emp_No=row.get('Created_Emp_No')if not pd.isna(row.get('Created_Emp_No'))else None,
                Account=row.get('Type')if not pd.isna(row.get('Type'))else None,
                Branch=row.get('Branch')if not pd.isna(row.get('Branch'))else None,
                Sub_Account=row.get('Sub_Account')if not pd.isna(row.get('Sub_Account'))else None,
                Type_Of_Tax_Payer=row.get('Type_Of_Tax_Payer')if not pd.isna(row.get('Type_Of_Tax_Payer'))else None,
                Customer_Alias=row.get('Customer_Alias')if not pd.isna(row.get('Customer_Alias'))else None,
                Segment=row.get('Segment')if not pd.isna(row.get('Segment'))else None,
                Tcs_Applicable=row.get('Tcs_Applicable')if not pd.isna(row.get('Tcs_Applicable'))else None,
                Balance_Limit=row.get('Balance_Limit')if not pd.isna(row.get('Balance_Limit'))else 0,
                Credit_Days=row.get('Credit_Days')if not pd.isna(row.get('Credit_Days'))else 0,
                Group_Name=row.get('Group_Name')if not pd.isna(row.get('Group_Name'))else None,
                Designation=row.get('Designation')if not pd.isna(row.get('Designation'))else None,
                District=row.get('District')if not pd.isna(row.get('District'))else None,
                FAX=row.get('FAX')if not pd.isna(row.get('FAX'))else None,
                Contact_Designation1=row.get('Contact_Designation1')if not pd.isna(row.get('Contact_Designation1'))else None,
                Contact_Number2=row.get('Contact_Number2')if not pd.isna(row.get('Contact_Number2'))else None,
                Contact_Person2=row.get('Contact_Person2')if not pd.isna(row.get('Contact_Person2'))else None,
                Contact_Designation2=row.get('Contact_Designation2')if not pd.isna(row.get('Contact_Designation2'))else None,
                Alpha_2_Code=row.get('Alpha_2_Code')if not pd.isna(row.get('Alpha_2_Code'))else None,
                Tin=row.get('Tin')if not pd.isna(row.get('Tin'))else None,
                CST_No=row.get('CST_No')if not pd.isna(row.get('CST_No'))else None,
                Excise=row.get('Excise')if not pd.isna(row.get('Excise'))else None,
                ECC_Code=row.get('ECC_Code')if not pd.isna(row.get('ECC_Code'))else None,
                Service_Tax_Number=row.get('Service_Tax_Number')if not pd.isna(row.get('Service_Tax_Number'))else None,
                Customer_Status=row.get('Customer_Status')if not pd.isna(row.get('Customer_Status'))else None,
                MICR_Code=row.get('MICR_Code')if not pd.isna(row.get('MICR_Code'))else None,
                TAN=row.get('TAN')if not pd.isna(row.get('TAN'))else None,
                Bank_Name=row.get('Bank_Name')if not pd.isna(row.get('Bank_Name'))else None,
                Bank_Branch_Name=row.get('Bank_Branch_Name')if not pd.isna(row.get('Bank_Branch_Name'))else None,
                Bank_Account_Type1=row.get('Bank_Account_Type1')if not pd.isna(row.get('Bank_Account_Type1'))else None,
                Account_No=row.get('Bank_Account_No')if not pd.isna(row.get('Bank_Account_No1'))else None,
                IFSC_Code=row.get('IFSC_Code')if not pd.isna(row.get('IFSC_Code'))else None,
                Credit_Lock=row.get('Credit_Lock')if not pd.isna(row.get('Credit_Lock'))else None,
                Type=row.get('Type')if not pd.isna(row.get('Type'))else None

            )
        return True,'Excel file imported successfully'
    except Exception as e:
        return False, str(e)

# def import_Receipt_Bank(file):
#     try:
#         df = pd.read_excel(file)
#         for index, row in df.iterrows():
#             Parent_Instance = Receipt_Parent_Bank.objects.create(
#                 Receipt_Date=row.get('Receipt_Date') if not pd.isna(row.get('Receipt_Date')) else None,
#                 Receipt_No=generate_receipt_no(row.get('Branch'), row.get('Division'), row.get('Academic_Year')),
#                 Bank_Cash=row.get('Bank_Cash') if not pd.isna(row.get('Bank_Cash')) else None,
#                 Branch=row.get('Branch') if not pd.isna(row.get('Branch')) else None,
#                 Narration=row.get('Narration') if not pd.isna(row.get('Narration')) else None,
#                 Utr_Ref=row.get('Utr_Ref') if not pd.isna(row.get('Utr_Ref')) else None,
#                 Check_No=row.get('Check_No') if not pd.isna(row.get('Check_No')) else None,
#                 Check_Date=row.get('Check_Date') if not pd.isna(row.get('Check_Date')) else None,
#                 Division=row.get('Division') if not pd.isna(row.get('Division')) else None,
#                 Academic_Year=row.get('Academic_Year') if not pd.isna(row.get('Academic_Year')) else None
#             )
#             references = []
#             for i in range(1, 5):
#                 invoice = row.get(f'Reference_Invoice{i}')
#                 amount = row.get(f'Reference_Amount{i}')
#                 if pd.notna(invoice) and pd.notna(amount):
#                     references.append({"amount": float(amount), "Invoice_Number": invoice})
#             Part_Instance = Receipt_Parts_Bank.objects.create(
#                 Receipt_Date=row.get('Receipt_Date') if not pd.isna(row.get('Receipt_Date')) else None,
#                 Receipt_No=Parent_Instance.Receipt_No,
#                 Cost_Center=row.get('Cost_Center') if not pd.isna(row.get('Cost_Center')) else None,
#                 Utr_Ref=row.get('Utr_Ref') if not pd.isna(row.get('Utr_Ref')) else None,
#                 Customer_Name=row.get('Customer_Name') if not pd.isna(row.get('Customer_Name')) else None,
#                 Amount=row.get('Amount') if not pd.isna(row.get('Amount')) else None,
#                 Reference=references,
#                 New_Reference=row.get('New_Reference') if not pd.isna(row.get('New_Reference')) else None,
#                 On_Account=row.get('On_Account') if not pd.isna(row.get('On_Account')) else None,
#                 Remarks=row.get('Remarks') if not pd.isna(row.get('Remarks')) else None,
#                 Created_Emp_No=row.get('Created_Emp_No') if not pd.isna(row.get('Created_Emp_No')) else None
#             )
#         return True, 'Excel file imported successfully'
#     except Exception as e:
#         return False, str(e)

def import_Receipt_Bank(file):
    try:
        df = pd.read_excel(file)
        with transaction.atomic():
            for index, row in df.iterrows():
                Utr_Reference = row.get('Utr_Ref') if not pd.isna(row.get('Utr_Ref')) else None
                receipt_date = row.get('Receipt_Date') if not pd.isna(row.get('Receipt_Date')) else None
                academic_year = extract_academic_year(receipt_date)
                if Receipt_Parent_Bank.objects.filter(Utr_Ref=Utr_Reference).exists():
                    Parent_Instance = Receipt_Parent_Bank.objects.get(Utr_Ref=Utr_Reference)
                    receipt_no = Parent_Instance.Receipt_No
                else:
                    receipt_no = generate_receipt_no(row.get('Branch'), row.get('Division'), academic_year)
                    # receipt_no = generate_receipt_no(row.get('Branch'), row.get('Division'), row.get('Academic_Year'))
                    Parent_Instance = Receipt_Parent_Bank.objects.create(
                        Receipt_Date=receipt_date,
                        # Receipt_Date=row.get('Receipt_Date') if not pd.isna(row.get('Receipt_Date')) else None,
                        Receipt_No=receipt_no,
                        Bank_Cash=row.get('Bank_Cash') if not pd.isna(row.get('Bank_Cash')) else None,
                        Branch=row.get('Branch') if not pd.isna(row.get('Branch')) else None,
                        Narration=row.get('Narration') if not pd.isna(row.get('Narration')) else None,
                        Utr_Ref=Utr_Reference,
                        Check_No=row.get('Check_No') if not pd.isna(row.get('Check_No')) else None,
                        Check_Date=row.get('Check_Date') if not pd.isna(row.get('Check_Date')) else None,
                        Division=row.get('Division') if not pd.isna(row.get('Division')) else None,
                        Academic_Year=academic_year,
                        # Academic_Year=row.get('Academic_Year') if not pd.isna(row.get('Academic_Year')) else None,
                        Focus_Document_No=row.get('Focus_Document_No') if not pd.isna(row.get('Academic_Year')) else None,
                        Type=row.get('Type') if not pd.isna(row.get('Type')) else None,
                        Created_Emp_No=row.get('Created_Emp_No') if not pd.isna(row.get('Created_Emp_No')) else None
                    )
                references = []
                for i in range(1, 5):
                    invoice = row.get(f'Reference_Invoice{i}')
                    amount = row.get(f'Reference_Amount{i}')
                    if pd.notna(invoice) and pd.notna(amount):
                        references.append({"amount": float(amount), "Invoice_Number": invoice})
                Part_Serial_No_Value=row.get('Serial_No')if not pd.isna(row.get('Serial_No')) else None
                if Part_Serial_No_Value and Receipt_Parts_Bank.objects.filter(Part_Serial_No=Part_Serial_No_Value,Receipt_No=receipt_no).exists():
                    continue
                if pd.isna(row.get('Customer_Name') or row.get('Amount')):
                    return False, f"Missing mandatory field 'Customer_Name' or 'Amount' at row {index + 2}"
                Part_Instance = Receipt_Parts_Bank.objects.create(
                    Part_Serial_No=Part_Serial_No_Value,
                    Receipt_Date=row.get('Receipt_Date') if not pd.isna(row.get('Receipt_Date')) else None,
                    Receipt_No=receipt_no,
                    Cost_Center=row.get('Cost_Center') if not pd.isna(row.get('Cost_Center')) else None,
                    Utr_Ref=row.get('Utr_Ref') if not pd.isna(row.get('Utr_Ref')) else None,
                    Customer_Name=row['Customer_Name'],
                    Amount=row['Amount'],

                    # Customer_Name=row.get('Customer_Name') if not pd.isna(row.get('Customer_Name')) else None,
                    # Amount=row.get('Amount') if not pd.isna(row.get('Amount')) else None,
                    Reference=references,
                    New_Reference=row.get('New_Reference') if not pd.isna(row.get('New_Reference')) else None,
                    On_Account=row.get('On_Account') if not pd.isna(row.get('On_Account')) else None,
                    Remarks=row.get('Remarks') if not pd.isna(row.get('Remarks')) else None,
                    Created_Emp_No=row.get('Created_Emp_No') if not pd.isna(row.get('Created_Emp_No')) else None,
                    Focus_Document_No=row.get('Focus_Document_No') if not pd.isna(row.get('Academic_Year')) else None
                )
        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)

def extract_academic_year(receipt_date):
    if not receipt_date:
        return None
    if isinstance(receipt_date, str):
        receipt_date = pd.to_datetime(receipt_date).date()
    year = receipt_date.year
    if receipt_date.month >= 4:
        start_year = year
        end_year = year + 1
    else:
        start_year = year - 1
        end_year = year
    return f'{str(start_year)[-2:]}{str(end_year)[-2:]}'

def generate_receipt_no(branch,division,academic_year):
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
            Division=division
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

def safe_strip(value):
    """Helper function to safely strip strings and return other types as-is."""
    if isinstance(value, str):
        return value.strip()
    return None if pd.isna(value) else value  # Convert NaN to None



def import_otherclaims_excel(file):
    try:
        df = pd.read_excel(file)

        for _, row in df.iterrows():
            voucher_no = safe_strip(row.get('Voucher_No'))
            emp_no = safe_strip(row.get('Emp_No'))

            if not voucher_no or not emp_no:
                continue  # Skip rows missing essential identifiers

            record = OtherClaims.objects.filter(Q(Voucher_No=voucher_no) & Q(Emp_No=emp_no)).first()

            otherclaims_voucher_no = safe_strip(row.get('OtherClaims_Voucher_No'))
            otherclaims_voucher_date = safe_strip(row.get('OtherClaims_Voucher_Date'))
            payment_amount = row.get('Payment_Amount') if not pd.isna(row.get('Payment_Amount')) else None
            utr_no = safe_strip(row.get('UTR_No'))

            # If all four fields are None, we skip the row
            if otherclaims_voucher_no is None and otherclaims_voucher_date is None and payment_amount is None and utr_no is None:
                continue  # Skip if all four values are None

            if record:
                # Update fields only if they are None or empty, do not overwrite existing values
                if record.OtherClaims_Voucher_No is None and otherclaims_voucher_no is not None:
                    record.OtherClaims_Voucher_No = otherclaims_voucher_no
                if record.OtherClaims_Voucher_Date is None and otherclaims_voucher_date is not None:
                    record.OtherClaims_Voucher_Date = otherclaims_voucher_date
                if record.Payment_Amount is None and payment_amount is not None:
                    record.Payment_Amount = payment_amount
                if record.UTR_No is None and utr_no is not None:
                    record.UTR_No = utr_no
                
                record.save()
            else:
                # Create a new record only with available values
                OtherClaims.objects.create(
                    Voucher_No=voucher_no,
                    Emp_No=emp_no,
                    OtherClaims_Voucher_No=otherclaims_voucher_no or None,
                    OtherClaims_Voucher_Date=otherclaims_voucher_date or None,
                    Payment_Amount=payment_amount,
                    UTR_No=utr_no or None,
                )

        return {"success": True, "message": "Records processed successfully."}

    except Exception as e:
        return {"success": False, "message": f"An error occurred: {str(e)}"}


def import_service_ticket(file):
    try:
        df = pd.read_excel(file)

        # Trim column names to remove extra spaces
        df.columns = df.columns.str.strip()

        # Rename 'Call #' to 'Call' for consistency
        df.rename(columns={'Call #': 'Call'}, inplace=True)

        for index, row in df.iterrows():
            data_instance = Service_Ticket.objects.create(
                Call=row['Call'],  # Now using the corrected column name
                Call_Category=row.get('CAll Category', ''),
                Call_Type=row.get('Call Type', ''),
                Call_Status=row.get('Call Status', ''),
                Recommendation=row.get('Call Priority', ''),
                Dealer=row.get('Dealer', ''),
                Machine_S_No=row.get('Asset ID', ''),
                Machine_Model=row.get('Equipment ID', ''),
                Promblem_Summary=row.get('Customer Requirement', ''),
                Create_By=row.get('Created Name', ''),
                Emp_No=row.get('Assigned To Employee ID', ''),
                Emp_Name=row.get('Assigned To Employee Name', ''),
                Customer_Name=row.get('Customer Name', ''),
                Contact_Person_Name=row.get('Contact Name', ''),
                Contact_Person_Number=row.get('Contact Number', ''),
                Customer_Email=row.get('Contact Email', ''),
                State=row.get('State', ''),
                District_Location=row.get('District Location', '')
            )
        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)


from openpyxl import load_workbook

# def import_amc_excel(file):
#     try:
#         # Load the Excel file safely without filters, formatting, or formulas
#         wb = load_workbook(filename=file, data_only=True, read_only=True)
#         ws = wb.active

#         # Extract sheet values
#         data = list(ws.values)
#         if not data:
#             return False, "Empty sheet"

#         # First row is the header
#         columns = data[0]
#         df = pd.DataFrame(data[1:], columns=columns)

#         # Clean column names (strip whitespace)
#         df.columns = [str(col).strip() for col in df.columns]

#         for index, row in df.iterrows():
#             visit_dates_raw = row.get('VISIT DATES')

#             if pd.isna(visit_dates_raw) or not str(visit_dates_raw).strip():
#                 visit_dates = [""]
#             else:
#                 visit_dates_str = str(visit_dates_raw).replace("(", "").replace(")", "").strip()
#                 visit_dates = [date.strip() for date in visit_dates_str.split(',') if date.strip()]
#             AMC.objects.create(
#                 Customer_Name=row.get('CUSTOMER NAME') if not pd.isna(row.get('CUSTOMER NAME')) else None,
#                 Machine_Model=row.get('TRUCK MODEL') if not pd.isna(row.get('TRUCK MODEL')) else None,
#                 Machine_Serial_No=row.get('SR.NO') if not pd.isna(row.get('SR.NO')) else None,
#                 Contract_Start_Date=pd.to_datetime(row.get('RECEIVED DATE')) if not pd.isna(row.get('RECEIVED DATE')) else None,
#                 Contract_End_Date=pd.to_datetime(row.get('END TIME DATE')) if not pd.isna(row.get('END TIME DATE')) else None,
#                 No_Of_Visits=str(row.get('TOTAL VISITS')) if not pd.isna(row.get('TOTAL VISITS')) else None,
#                 Place=row.get('PLACE') if not pd.isna(row.get('PLACE')) else None,
#                 Payment_Status=row.get('PAYMENT STATUS') if not pd.isna(row.get('PAYMENT STATUS')) else None,
#                 Visit_Dates=visit_dates
#             )

#         return True, "Excel file imported successfully"

#     except Exception as e:
#         import traceback
#         traceback.print_exc()
#         return False, str(e)


def import_amc_excel(file):
    try:
        # Load workbook
        wb = load_workbook(filename=file, data_only=True, read_only=True)
        ws = wb.active

        # Read sheet values
        data = list(ws.values)
        if not data:
            return False, "Empty sheet"

        # Build DataFrame
        columns = data[0]
        df = pd.DataFrame(data[1:], columns=columns)
        df.columns = [str(col).strip() for col in df.columns]

        # Process each row
        for index, row in df.iterrows():
            # Parse start/end dates and number of visits
            start_date = pd.to_datetime(row.get('RECEIVED DATE')) if not pd.isna(row.get('RECEIVED DATE')) else None
            end_date = pd.to_datetime(row.get('END TIME DATE')) if not pd.isna(row.get('END TIME DATE')) else None
            no_of_visits = int(row.get('TOTAL VISITS')) if not pd.isna(row.get('TOTAL VISITS')) else 0
            created_by = int(row.get('Created By')) if not pd.isna(row.get('Created By')) else 0
            

            # Parse completed visit dates from Excel
            raw_completed_visits = row.get('VISIT DATES') if not pd.isna(row.get('VISIT DATES')) else ''
            completed_dates = []
            for d in str(raw_completed_visits).split(','):
                d = d.strip().replace('(', '').replace(')', '')
                if not d:
                    continue
                try:
                    parsed_date = datetime.strptime(d, "%d-%m-%Y").strftime("%Y-%m-%d")
                    completed_dates.append(parsed_date)
                except ValueError:
                    continue

            # Generate scheduled visit dates
            visit_dates = []
            completed_visit_data = []
            if start_date and end_date and no_of_visits > 0:
                delta_days = (end_date - start_date).days
                interval = delta_days // no_of_visits
                visit_dates = [
                    (start_date + timedelta(days=i * interval)).strftime("%Y-%m-%d")
                    for i in range(no_of_visits)
                ]

                # Map each scheduled visit to a completed date
                for i, v_date in enumerate(visit_dates):
                    if i < len(completed_dates):
                        completed_visit_data.append({
                            v_date: {
                                "On": completed_dates[i],
                                "Status": "Complete",
                                "Created_At": now().strftime("%Y-%m-%d %H:%M:%S"),
                                "Created_By": created_by
                            }
                        })

            # Save record
            AMC.objects.create(
                Customer_Name=row.get('CUSTOMER NAME') if not pd.isna(row.get('CUSTOMER NAME')) else None,
                Machine_Model=row.get('TRUCK MODEL') if not pd.isna(row.get('TRUCK MODEL')) else None,
                Machine_Serial_No=row.get('SERIAL NO') if not pd.isna(row.get('SERIAL NO')) else None,
                Contract_Start_Date=start_date,
                Contract_End_Date=end_date,
                No_Of_Visits=str(no_of_visits),
                Place=row.get('PLACE') if not pd.isna(row.get('PLACE')) else None,
                Payment_Status=row.get('PAYMENT STATUS') if not pd.isna(row.get('PAYMENT STATUS')) else None,
                Visit_Dates=visit_dates if visit_dates else None,
                Completed_Visit_Dates=completed_visit_data if completed_visit_data else None,
                Creted_At=now(),
                Creted_By=created_by
            )

        return True, "Excel file imported successfully"

    except Exception as e:
        import traceback
        traceback.print_exc()
        return False, str(e)


from datetime import date
def import_paysheet_excel(file):
    try:
        df = pd.read_excel(file)

        for _, row in df.iterrows():
            month = safe_strip(row.get('Month'))
            year = safe_strip(row.get('Year'))
            emp_no = safe_strip(row.get('Emp_No'))

            if not year or not emp_no or not month:
                continue  # Skip rows missing essential identifiers

            record = PaySheet.objects.filter(Q(Month=month) & Q(Year=year) & Q(Emp_No=emp_no)).first()

            payment_amount = row.get('Payment_Amount') if not pd.isna(row.get('Payment_Amount')) else None
            utr_no = safe_strip(row.get('UTR_No'))

            if record:
                if record.Payment_Amount is None and payment_amount is not None:
                    record.Payment_Amount = payment_amount
                if record.UTR_No is None and utr_no is not None:
                    record.UTR_No = utr_no
                if record.uploaded_Date is None:
                    record.uploaded_Date = date.today()
                if record.Released_Status is None:
                    record.Released_Status = "Done"
                record.save()
            else:
                # Create a new record with today's date and Released_Status as "Done"
                PaySheet.objects.create(
                    Month=month,
                    Year=year,
                    Emp_No=emp_no,
                    Payment_Amount=payment_amount,
                    UTR_No=utr_no,
                    uploaded_Date=date.today(),
                    Released_Status="Done"
                )

        return {"success": True, "message": "Records processed successfully."}

    except Exception as e:
        return {"success": False, "message": f"An error occurred: {str(e)}"}
    

def import_directgrn_excel(file):
    try:
        df = pd.read_excel(file)
        df.columns = df.columns.str.strip()

        from django.utils.timezone import now
        today = now().strftime('%Y%m%d')
        prefix = f"GRN-{today}-"
        current_count = Direct_GRN.objects.filter(Document_No__startswith=prefix).count()

        invoice_to_docno = {}  # Cache to track Invoice_No -> Document_No

        for index, row in df.iterrows():
            invoice_no = row.get('Invoice_No')
            if pd.isna(invoice_no):
                invoice_no = None

            # Generate or reuse Document_No based on Invoice_No
            if invoice_no and invoice_no in invoice_to_docno:
                document_no = invoice_to_docno[invoice_no]
            else:
                current_count += 1
                document_no = f"{prefix}{str(current_count).zfill(3)}"
                if invoice_no:
                    invoice_to_docno[invoice_no] = document_no
            Direct_GRN.objects.create(
                Document_No=row.get('Document_No') if not pd.isna(row.get('Document_No')) else document_no,
                Date=row.get('Date') if not pd.isna(row.get('Date')) else None,
                Vendor=row.get('Vendor') if not pd.isna(row.get('Vendor')) else None,
                Branch=row.get('Branch') if not pd.isna(row.get('Branch')) else None,
                Cost_Center=(row.get('Cost_Center')) if not pd.isna(row.get('Cost_Center')) else None,
                Warehouse=(row.get('Warehouse')) if not pd.isna(row.get('Warehouse')) else None,
                Narration=(row.get('Narration')) if not pd.isna(row.get('Narration')) else None,
                Payment_Terms=row.get('Payment_Terms') if not pd.isna(row.get('Payment_Terms')) else None,
                Mode_Of_Transport=row.get('Mode_Of_Transport') if not pd.isna(row.get('Mode_Of_Transport')) else None,
                CDOC_Po_Rel=row.get('CDOC_Po_Rel') if not pd.isna(row.get('CDOC_Po_Rel')) else None,
                CDOC_Po_Rel_Date=row.get('CDOC_Po_Rel_Date') if not pd.isna(row.get('CDOC_Po_Rel_Date')) else None,
                Division=row.get('Division') if not pd.isna(row.get('Division')) else None,
                Suppiler_Details=row.get('Suppiler_Details') if not pd.isna(row.get('Suppiler_Details')) else None,
                IS_IGST=row.get('IS_IGST') if not pd.isna(row.get('IS_IGST')) else None,
                Place_Of_Supply=row.get('Place_Of_Supply') if not pd.isna(row.get('Place_Of_Supply')) else None,
                Preferred_Transport=row.get('Preferred_Transport') if not pd.isna(row.get('Preferred_Transport')) else None,
                Delivery_Terms=row.get('Delivery_Terms') if not pd.isna(row.get('Delivery_Terms')) else None,
                Terms_Conditions=row.get('Terms_Conditions') if not pd.isna(row.get('Terms_Conditions')) else None,
                LR_Date=row.get('LR_Date') if not pd.isna(row.get('LR_Date')) else None,
                Invoice_No=row.get('Invoice_No') if not pd.isna(row.get('Invoice_No')) else None,
                Invoice_Date=row.get('Invoice_Date') if not pd.isna(row.get('Invoice_Date')) else None,
                Bin=row.get('Bin') if not pd.isna(row.get('Bin')) else None,
                Part_No=row.get('Part_No') if not pd.isna(row.get('Part_No')) else None,
                Describtion=row.get('Describtion') if not pd.isna(row.get('Describtion')) else None,
                Type_Of_Purchase=row.get('Type_Of_Purchase') if not pd.isna(row.get('Type_Of_Purchase')) else None,
                CSI_Code=row.get('CSI_Code') if not pd.isna(row.get('CSI_Code')) else None,
                MOQ=row.get('MOQ') if not pd.isna(row.get('MOQ')) else None,
                Quantity=row.get('Quantity') if not pd.isna(row.get('Quantity')) else None,
                Link=row.get('Link') if not pd.isna(row.get('Link')) else None,
                Rate=row.get('Rate') if not pd.isna(row.get('Rate')) else None,
                Gross=row.get('Gross') if not pd.isna(row.get('Gross')) else None,
                Discount=row.get('Discount') if not pd.isna(row.get('Discount')) else None,
                Freight=row.get('Freight') if not pd.isna(row.get('Freight')) else None,
                CGST=row.get('CGST') if not pd.isna(row.get('CGST')) else None,
                SGST=row.get('SGST') if not pd.isna(row.get('SGST')) else None,
                IGST=row.get('IGST') if not pd.isna(row.get('IGST')) else None,
                Taxable_Value=row.get('Taxable_Value') if not pd.isna(row.get('Taxable_Value')) else None,
                Remarks=row.get('Remarks') if not pd.isna(row.get('Remarks')) else None,
                Vocher_Type=row.get('Vocher_Type') if not pd.isna(row.get('Vocher_Type')) else None,
                Units=row.get('Units') if not pd.isna(row.get('Units')) else None,
                Total_Amount=row.get('Total_Amount') if not pd.isna(row.get('Total_Amount')) else None,
                Created_By=row.get('Created_By') if not pd.isna(row.get('Created_By')) else None,

            )

        return True, "Excel file imported successfully"

    except Exception as e:
        import traceback
        traceback.print_exc()
        return False, str(e)


# def import_openingbalance_sales_excel(file):
#     try:
#         df = pd.read_excel(file)

#         df.columns = df.columns.str.strip()

#         for index, row in df.iterrows():
#             amount = row.get('Amount')
#             amount = abs(amount) if not pd.isna(amount) else None
#             Opening_Balance_Sales.objects.create(
#                 Document_No=row.get('Document_No') if not pd.isna(row.get('Document_No')) else None,
#                 Date=row.get('Date') if not pd.isna(row.get('Date')) else None,
#                 Invoice_No=row.get('Invoice_No') if not pd.isna(row.get('Invoice_No')) else None,
#                 Invoice_Date=(row.get('Invoice_Date')) if not pd.isna(row.get('Invoice_Date')) else None,
#                 Branch_Code=(row.get('Branch_Code')) if not pd.isna(row.get('Branch_Code')) else None,
#                 Division=row.get('Division') if not pd.isna(row.get('Division')) else None,
#                 Amount=amount,
#                 Created_By=row.get('Created_By') if not pd.isna(row.get('Created_By')) else None,
#                 Remarks=row.get('Remarks') if not pd.isna(row.get('Remarks')) else None,
#                 Type=row.get('Type') if not pd.isna(row.get('Type')) else None,
#                 Customer_Code=row.get('Customer_Code') if not pd.isna(row.get('Customer_Code')) else None,
#                 Customer_Name=row.get('Customer_Name') if not pd.isna(row.get('Customer_Name')) else None,
#                 Customer_Group_Code=row.get('Customer_Group_Code') if not pd.isna(row.get('Customer_Group_Code')) else None,
#                 Customer_Group_Name=row.get('Customer_Group_Name') if not pd.isna(row.get('Customer_Group_Name')) else None,
#                 Employee_Company=row.get('Employee_Company') if not pd.isna(row.get('Employee_Company')) else None,
#                 Cost_Center=row.get('Cost_Center') if not pd.isna(row.get('Cost_Center')) else None,
#                 Ref_Doc_No=row.get('Ref_Doc_No') if not pd.isna(row.get('Ref_Doc_No')) else None,
#             )

#         return True, "Excel file imported successfully"

#     except Exception as e:
#         import traceback
#         traceback.print_exc()
#         return False, str(e)



def import_master_parts_data_excel(Mas_parts_data):
    try:
        ms_parts_df = pd.read_excel(Mas_parts_data)
        for index,row in ms_parts_df.iterrows():
            mas_parts_data = Master_Parts_Data.objects.create(
                Part_No=row.get('Part_No')if not pd.isna(row.get('Part_No'))else None,
                Part_Desc=row.get('Part_Desc')if not pd.isna(row.get('Part_Desc'))else None,
                Alias=row.get('Alias')if not pd.isna(row.get('Alias'))else None,
                ltrs=row.get('ltrs')if not pd.isna(row.get('ltrs'))else None,
                Category1=row.get('Category1')if not pd.isna(row.get('Category1'))else None,
                Category2=row.get('Category2')if not pd.isna(row.get('Category2'))else None,
                Type = row.get('Type')if not pd.isna(row.get('Type'))else None,
                Basic_Unit = row.get('Basic_Unit')if not pd.isna(row.get('Basic_Unit'))else None,
                HSN_Code = row.get('HSN_Code')if not pd.isna(row.get('HSN_Code'))else None,
                Alt_Unit = row.get('Alt_Unit')if not pd.isna(row.get('Alt_Unit'))else None,
                Selling_With_Effect_From = row.get('Selling_With_Effect_From')if not pd.isna(row.get('Selling_With_Effect_From'))else None,
                Selling_CGST = row.get('Selling_CGST')if not pd.isna(row.get('Selling_CGST'))else None,
                Selling_SGST = row.get('Selling_SGST')if not pd.isna(row.get('Selling_SGST'))else None,
                Selling_IGST = row.get('Selling_IGST')if not pd.isna(row.get('Selling_IGST'))else None,
                Purchase_Price = row.get('Purchase_Price')if not pd.isna(row.get('Purchase_Price'))else None,
                Selling_Price = row.get('Selling_Price')if not pd.isna(row.get('Selling_Price'))else None,
                Selling_CESS = row.get('Selling_CESS')if not pd.isna(row.get('Selling_CESS'))else None,
                Product_Category = row.get('Product_Category')if not pd.isna(row.get('Product_Category'))else None,
                ECom_Product = row.get('ECom_Product')if not pd.isna(row.get('ECom_Product'))else None,
                Status = row.get('Status')if not pd.isna(row.get('Status'))else None,
                MOQ = row.get('MOQ')if not pd.isna(row.get('MOQ'))else None,
                Superseed = row.get('Superseed')if not pd.isna(row.get('Superseed'))else None,
                Category3 = row.get('Category3')if not pd.isna(row.get('Category3'))else None,
                Category4 = row.get('Category4')if not pd.isna(row.get('Category4'))else None,
                Category5 = row.get('Category5')if not pd.isna(row.get('Category5'))else None,
                Category6 = row.get('Category6')if not pd.isna(row.get('Category6'))else None,
                Brand = row.get('Division')if not pd.isna(row.get('Division'))else None,
                Sub_Type = row.get('Sub_Type')if not pd.isna(row.get('Sub_Type'))else None,
                Purchase_With_Effect_From = row.get('Purchase_With_Effect_From')if not pd.isna(row.get('Purchase_With_Effect_From'))else None,
                Purchase_CGST = row.get('Purchase_CGST')if not pd.isna(row.get('Purchase_CGST'))else None,
                Purchase_SGST = row.get('Purchase_SGST')if not pd.isna(row.get('Purchase_SGST'))else None,
                Purchase_IGST = row.get('Purchase_IGST')if not pd.isna(row.get('Purchase_IGST'))else None,
                Purchase_CESS = row.get('Purchase_CESS')if not pd.isna(row.get('Purchase_CESS'))else None,
                Created_By_Emp_No = row.get('Created_By_Emp_No')if not pd.isna(row.get('Created_By_Emp_No'))else None
            )
        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)



from django.core.files.storage import default_storage
from django.core.files.base import ContentFile
def import_openingbalance_sales_excel(file):
    try:
        df = pd.read_excel(file)

        df.columns = df.columns.str.strip()
        today_str = datetime.today().strftime('%Y%m%d')
        last_id = Opening_Balance_Sales.objects.filter(Unique_ID__startswith=today_str).aggregate(Max('Unique_ID'))['Unique_ID__max']
        next_number = int(last_id.split('-')[-1]) + 1 if last_id else 1
        unique_id = f"{today_str}-{next_number:03d}"

        # Save the file once
        file_name = f"opening_balance_{unique_id}.xlsx"
        saved_path = default_storage.save(f'opening_balance_sales/{file_name}', ContentFile(file.read()))

        for index, row in df.iterrows():
            amount = row.get('Amount')
            amount = abs(amount) if not pd.isna(amount) else None
            Opening_Balance_Sales.objects.create(
                Unique_ID=unique_id,
                Attachement=saved_path,
                Document_No=row.get('Document_No') if not pd.isna(row.get('Document_No')) else None,
                Date=row.get('Date') if not pd.isna(row.get('Date')) else None,
                Invoice_No=row.get('Invoice_No') if not pd.isna(row.get('Invoice_No')) else None,
                Invoice_Date=(row.get('Invoice_Date')) if not pd.isna(row.get('Invoice_Date')) else None,
                Branch_Code=(row.get('Branch_Code')) if not pd.isna(row.get('Branch_Code')) else None,
                Division=row.get('Division') if not pd.isna(row.get('Division')) else None,
                Amount=amount,
                Created_By=row.get('Created_By') if not pd.isna(row.get('Created_By')) else None,
                Remarks=row.get('Remarks') if not pd.isna(row.get('Remarks')) else None,
                Type=row.get('Type') if not pd.isna(row.get('Type')) else None,
                Customer_Code=row.get('Customer_Code') if not pd.isna(row.get('Customer_Code')) else None,
                Customer_Name=row.get('Customer_Name') if not pd.isna(row.get('Customer_Name')) else None,
                Customer_Group_Code=row.get('Customer_Group_Code') if not pd.isna(row.get('Customer_Group_Code')) else None,
                Customer_Group_Name=row.get('Customer_Group_Name') if not pd.isna(row.get('Customer_Group_Name')) else None,
                Employee_Company=row.get('Employee_Company') if not pd.isna(row.get('Employee_Company')) else None,
                Cost_Center=row.get('Cost_Center') if not pd.isna(row.get('Cost_Center')) else None,
                Ref_Doc_No=row.get('Ref_Doc_No') if not pd.isna(row.get('Ref_Doc_No')) else None,
                As_On_Date=row.get('As_On_Date') if not pd.isna(row.get('As_On_Date')) else None
            )

        return True, "Excel file imported successfully"

    except Exception as e:
        import traceback
        traceback.print_exc()
        return False, str(e)



def import_opening_purchase(file):
    try:
        df = pd.read_excel(file)
        df.columns = df.columns.str.strip()

        today_str = datetime.today().strftime('%Y%m%d')
        last_id = Opening_Balance_Purcharse.objects.filter(
            Unique_ID__startswith=today_str
        ).aggregate(Max('Unique_ID'))['Unique_ID__max']

        next_number = int(last_id.split('-')[-1]) + 1 if last_id else 1
        unique_id = f"{today_str}-{next_number:03d}"

        # Save uploaded file once
        file_name = f"opening_balance_{unique_id}.xlsx"
        saved_path = default_storage.save(f'opening_balance_sales/{file_name}', ContentFile(file.read()))

        for index, row in df.iterrows():
            invoice_date = None
            as_on_date = None

            # Handle Invoice_Date
            bill_date = row.get('Bill date')
            if pd.notna(bill_date):
                try:
                    invoice_date = pd.to_datetime(bill_date).date()
                except Exception:
                    invoice_date = None

            # Handle As_On_Date
            as_on = row.get('As on')
            if pd.notna(as_on):
                try:
                    as_on_date = pd.to_datetime(as_on).date()
                except Exception:
                    as_on_date = None

            Opening_Balance_Purcharse.objects.create(
                Unique_ID=unique_id,
                Attachement=saved_path,
                Document_No=row.get('Document_No') if pd.notna(row.get('Document_No')) else None,
                Part_No=row.get('Part No') if pd.notna(row.get('Part No')) else None,
                Part_Desc=row.get('Desc') if pd.notna(row.get('Desc')) else None,
                Qty=row.get('Qty') if pd.notna(row.get('Qty')) else None,
                Invoice_No=row.get('Bill') if pd.notna(row.get('Bill')) else None,
                Invoice_Date=invoice_date,
                Warehouse=row.get('Warehouse') if pd.notna(row.get('Warehouse')) else None,
                Vendor=row.get('Vendor Name') if pd.notna(row.get('Vendor Name')) else None,
                Rate=row.get('Rate') if pd.notna(row.get('Rate')) else None,
                Created_By=row.get('Created_By') if pd.notna(row.get('Created_By')) else None,
                As_On_Date=as_on_date,
                Division=row.get('Division') if pd.notna(row.get('Division')) else None,
            )

        return True, "Excel file imported successfully"

    except Exception as e:
        import traceback
        traceback.print_exc()
        return False, str(e)


def import_master_group_data_excel(Mas_group_code_data):
    try:
        ms_group_code_df = pd.read_excel(Mas_group_code_data)
        for index, row in ms_group_code_df.iterrows():
            ms_group_code_instance = Master_Group_Code.objects.create(
                Pan_Number=row.get('Pan_Number')if not pd.isna(row.get('Pan_Number'))else None,
                Type=row.get('Type')if not pd.isna(row.get('Type'))else None,
                Group_Customer_Name=row.get('Group_Customer_Name')if not pd.isna(row.get('Group_Customer_Name'))else None,
                Address=row.get('Address')if not pd.isna(row.get('Address'))else None,
                Area=row.get('Area')if not pd.isna(row.get('Area'))else None,
                City=row.get('City')if not pd.isna(row.get('City'))else None,
                District=row.get('District')if not pd.isna(row.get('District'))else None,
                State=row.get('State')if not pd.isna(row.get('State'))else None,
                Pincode=row.get('Pincode')if not pd.isna(row.get('Pincode'))else None,
                Created_By_Emp_No=row.get('Created_By_Emp_No')if not pd.isna(row.get('Created_By_Emp_No'))else None,
            )
        return True, 'Excel file imported successfully'
    except Exception as e:
        return False, str(e)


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

def import_quotation_excel(Quotation_file):
    try:
        df = pd.read_excel(Quotation_file)
        focus_doc_mapping = {}
        for index,row in df.iterrows():
            emp_no=row.get('Created_By_Emp_No')if not pd.isna(row.get('Created_By_Emp_No'))else None
            employee_division=None
            employee_company=None
            try:
                if emp_no:
                    employee_details=office_details_emp.objects.filter(Emp_No=emp_no).first()
                    if employee_details:
                        employee_division=employee_details.Division
                        employee_company=employee_details.Company
            except Exception as emp_error:
                    print(f"Error fetching employee details: {str(emp_error)}")
            customer_name=row.get('Customer_Name')if not pd.isna(row.get('Customer_Name'))else None
            customer_code=None
            customer_sub_code=None
            customer_address=None
            customer_city=None
            customer_pin_code=None
            customer_state=None
            customer_gst=None
            customer_email=None
            customer_contact_person=None
            customer_mobile_number=None
            customer_group_code=None
            try:
                if customer_name:
                    customer_details=Master_Customer_Billing.objects.filter(Customer_Name=customer_name).first()
                    if customer_details:
                        customer_code=customer_details.Customer_Code
                        customer_sub_code=customer_details.Sub_Code
                        customer_address=customer_details.Address1
                        customer_city=customer_details.City
                        customer_pin_code=customer_details.Pin_Code
                        customer_state=customer_details.State
                        customer_gst=customer_details.gst
                        customer_email=customer_details.email
                        customer_contact_person=customer_details.Contact_Person
                        customer_mobile_number=customer_details.Contact_Number
                        customer_group_code=customer_details.Group_Code
            except Exception as cust_error:
                print(f"Error fetching customer details: {str(cust_error)}")
            consignee_customer_name=row.get('Consignee_Customer_Name')if not pd.isna(row.get('Consignee_Customer_Name'))else None
            consignee_customer_code=None
            consignee_sub_code=None
            consignee_address=None
            consignee_city=None
            consignee_pin_code=None
            consignee_state=None
            consignee_gst=None
            consignee_email=None
            consignee_contact_person=None
            consignee_mobile_number=None
            try:
                if consignee_customer_name:
                    consignee_details=Master_Customer_Billing.objects.filter(Customer_Name=consignee_customer_name).first()
                    if consignee_details:
                        consignee_customer_code=consignee_details.Customer_Code
                        consignee_sub_code=consignee_details.Sub_Code
                        consignee_address=consignee_details.Address1
                        consignee_city=consignee_details.City
                        consignee_pin_code=consignee_details.Pin_Code
                        consignee_state=consignee_details.State
                        consignee_gst=consignee_details.gst
                        consignee_email=consignee_details.email
                        consignee_contact_person=consignee_details.Contact_Person
                        consignee_mobile_number=consignee_details.Contact_Number
            except Exception as con_cust_error:
                print(f"Error fetching consignee customer details: {str(con_cust_error)}")
            division=row.get('Division')if not pd.isna(row.get('Division'))else None
            branch=row.get('Branch')if not pd.isna(row.get('Branch'))else None
            document_date=row.get('Document_Date')if not pd.isna(row.get('Document_Date'))else None
            focus_doc_no = row.get('Focus_Document_No') if not pd.isna(row.get('Focus_Document_No')) else None
            existing_doc = None
            if focus_doc_no:
                existing_doc = Parent_Quotation.objects.filter(Focus_Document_No=focus_doc_no).order_by('-id').first()
                if focus_doc_no in focus_doc_mapping:
                    generate_doc_no = focus_doc_mapping[focus_doc_no]
                elif existing_doc:
                    generate_doc_no = existing_doc.Document_No
                    focus_doc_mapping[focus_doc_no] = generate_doc_no
                else:
                    generate_doc_no = generate_document_no(branch, division, document_date)
                    focus_doc_mapping[focus_doc_no] = generate_doc_no
            else:
                generate_doc_no = generate_document_no(branch, division, document_date)
            if not Parent_Quotation.objects.filter(Document_No=generate_doc_no).exists():
                parent_quotation_data_instance = Parent_Quotation.objects.create(
                    Created_By_Emp_No=emp_no,
                    Employee_Division=employee_division,
                    Employee_Company=employee_company,
                    Document_No=generate_doc_no,
                    Document_Date=document_date,
                    Customer_Name=customer_name,
                    Customer_Code=customer_code,
                    Customer_Sub_Code=customer_sub_code,
                    Customer_Address=customer_address,
                    Customer_City=customer_city,
                    Customer_Pin_Code=customer_pin_code,
                    Customer_State=customer_state,
                    Customer_Gst=customer_gst,
                    Customer_Email=customer_email,
                    Customer_Contact_Person=customer_contact_person,
                    Customer_Mobile_Number=customer_mobile_number,
                    Customer_Group_Code=customer_group_code,
                    Consignee_Customer_Name=consignee_customer_name,
                    Consignee_Customer_Code=consignee_customer_code,
                    Consignee_Sub_Code=consignee_sub_code,
                    Consignee_Address=consignee_address,
                    Consignee_City=consignee_city,
                    Consignee_Pin_Code=consignee_pin_code,
                    Consignee_State=consignee_state,
                    Consignee_Gst=consignee_gst,
                    Consignee_Email=consignee_email,
                    Consignee_Contact_Person=consignee_contact_person,
                    Consignee_Mobile_Number=consignee_mobile_number,
                    Branch=branch,
                    Cost_Center=row.get('Cost_Center')if not pd.isna(row.get('Cost_Center'))else None,
                    Division=division,
                    Sales_Executive=row.get('Sales_Executive')if not pd.isna(row.get('Sales_Executive'))else None,
                    Narration=row.get('Narration')if not pd.isna(row.get('Narration'))else None,
                    Customer_Enq_Ref=row.get('Customer_Enq_Ref')if not pd.isna(row.get('Customer_Enq_Ref'))else None,
                    Customer_Enq_Date=row.get('Customer_Enq_Date')if not pd.isna(row.get('Customer_Enq_Date'))else None,
                    Contact_Person=row.get('Contact_Person')if not pd.isna(row.get('Contact_Person'))else None,
                    Sales_Enq_No=row.get('Sales_Enq_No')if not pd.isna('Sales_Enq_No')else None,
                    Sales_Enq_Date=row.get('Sales_Enq_Date')if not pd.isna(row.get('Sales_Enq_Date'))else None,
                    Validity_Period=row.get('Validity_Period')if not pd.isna(row.get('Validity_Period'))else None,
                    Payment_Terms=row.get('Payment_Terms')if not pd.isna(row.get('Payment_Terms'))else None,
                    Cp_Mobile_No=row.get('Cp_Mobile_No')if not pd.isna(row.get('Cp_Mobile_No'))else None,
                    Dms_Ticket_No=row.get('Dms_Ticket_No')if not pd.isna(row.get('Dms_Ticket_No'))else None,
                    Dms_Ticket_Date=row.get('Dms_Ticket_Date')if not pd.isna(row.get('Dms_Ticket_Date'))else None,
                    Is_Igst=row.get('Is_Igst')if not pd.isna(row.get('Is_Igst')) else None,
                    Place_Of_Supply=row.get('Place_Of_Supply')if not pd.isna(row.get('Place_Of_Supply'))else None,
                    Es_En_No=row.get('Es_En_No')if not pd.isna(row.get('Es_En_No'))else None,
                    Template_Name='Notepad',
                    Shipping_Instructions=row.get('Shipping_Instructions')if not pd.isna('Shipping_Instructions')else None,
                    Dispatch_Through=row.get('Dispatch_Through')if not pd.isna(row.get('Dispatch_Through'))else None,
                    Destination=row.get('Destination')if not pd.isna(row.get('Destination'))else None,
                    Focus_Document_No=row.get('Focus_Document_No')if not pd.isna(row.get('Focus_Document_No'))else None
                )
                print(f"Quotation Parent Created for Document Number:{row['Document_No']}")
            else:
                print(f"Quotation Parent Already Exists for Document Number:{row['Document_No']}")
            Part_Serial_No_Value=row.get('Serial_No')if not pd.isna(row.get('Serial_No'))else None
            Document_No_Value=generate_doc_no
            if Part_Serial_No_Value and Document_No_Value and Parts_Parent.objects.filter(Part_Serial_No=Part_Serial_No_Value,Document_No=Document_No_Value).exists():
                continue
            part_data_instance = Parts_Parent.objects.create(
                Document_No=Document_No_Value,
                Document_Date=row.get('Document_Date')if not pd.isna(row.get('Document_Date'))else None,
                Part_Serial_No=Part_Serial_No_Value,
                item=row.get('Part_No')if not pd.isna(row.get('Part_No'))else None,
                Part_Desc=row.get('Description')if not pd.isna(row.get('Description'))else None,
                HSN_Code=row.get('HSN_Code')if not pd.isna(row.get('HSN_Code'))else None,
                Units=row.get('Units')if not pd.isna(row.get('Units'))else None,
                Quantity=row.get('Quantity')if not pd.isna(row.get('Quantity'))else None,
                Selling_Price=row.get('Selling_Price')if not pd.isna(row.get('Selling_Price'))else None,
                Rate_Difference=row.get('Rate_Difference')if not pd.isna(row.get('Rate_Difference'))else None,
                Rate=row.get('Rate')if not pd.isna(row.get('Rate'))else None,
                Gross=row.get('Gross')if not pd.isna(row.get('Gross'))else None,
                Discount=row.get('Discount')if not pd.isna(row.get('Discount'))else None,
                Discount_Amount=row.get('Discount_Amount')if not pd.isna(row.get('Discount_Amount'))else None,
                Taxable_Value=row.get('Taxable_Value')if not pd.isna(row.get('Taxable_Value'))else None,
                Tax_Percentage=row.get('Tax_Percentage')if not pd.isna(row.get('Tax_Percentage'))else None,
                Tax_Amount=row.get('Tax_Amount')if not pd.isna(row.get('Tax_Amount'))else None,
                Stock_Availability=row.get('Stock_Availability')if not pd.isna(row.get('Stock_Availability'))else None,
                CGST=row.get('CGST')if not pd.isna(row.get('CGST'))else None,
                CGST_Amount=row.get('CGST_Amount')if not pd.isna(row.get('CGST_Amount'))else None,
                SGST=row.get('SGST')if not pd.isna(row.get('SGST'))else None,
                SGST_Amount=row.get('SGST_Amount')if not pd.isna(row.get('SGST_Amount'))else None,
                IGST=row.get('IGST')if not pd.isna(row.get('IGST'))else None,
                IGST_Amount=row.get('IGST_Amount') if not pd.isna(row.get('IGST_Amount'))else None,
                Total_Amount=row.get('Total_Amount') if not pd.isna(row.get('Total_Amount'))else None,
                Cess=row.get('Cess')if not pd.isna(row.get('Cess'))else None,
                Remarks=row.get('Remarks')if not pd.isna(row.get('Remarks'))else None,
                Ltrs=row.get('Ltrs')if not pd.isna(row.get('Ltrs'))else None,
                Part_Date=row.get('Part_Date')if not pd.isna(row.get('Part_Date'))else None,
            )
        return True, "Quotation imported successfully"
    except Exception as e:
        return False, str(e)




# import pandas as pd
# from datetime import datetime
# from django.core.files.storage import default_storage
# from django.core.files.base import ContentFile
# from django.db.models import Max
# from .models import Form16Saving


# def import_form16_saving(file):
#     try:
    
#         df = pd.read_excel(file)
#         df.columns = df.columns.str.strip()   

        
#         today_str = datetime.today().strftime('%Y%m%d')
#         last_id = Form16Saving.objects.filter(
#             finance_year__startswith=today_str
#         ).aggregate(Max('finance_year'))['finance_year__max']

#         next_number = int(last_id.split('-')[-1]) + 1 if last_id else 1
#         unique_id = f"{today_str}-{next_number:03d}"

#         file_name = f"form16_saving_{unique_id}.xlsx"
#         saved_path = default_storage.save(
#             f'form16_saving/{file_name}',
#             ContentFile(file.read())
#         )

#         for index, row in df.iterrows():

#             emp_no = row.get('emp_no')
#             fy = row.get('finance_year')
#             saving_type = row.get('saving_type')
#             amount = row.get('amount')
#             lifetime = row.get('lifetime')

           
#             emp_no = emp_no if pd.notna(emp_no) else None
#             fy = fy if pd.notna(fy) else None
#             saving_type = saving_type if pd.notna(saving_type) else None

#             amount = float(amount) if pd.notna(amount) else 0
#             lifetime = lifetime if pd.notna(lifetime) else None

#             Form16Saving.objects.create(
#                 emp_no=emp_no,
#                 finance_year=fy,
#                 saving_type=saving_type,
#                 amount=amount,
#                 lifetime=lifetime,
#             )

#         return True, "Form16 Saving Excel imported successfully"

#     except Exception as e:
#         import traceback
#         traceback.print_exc()
#         return False, str(e)
#import_form16_saving(file):
from .models import Form16Saving
def import_form16_excel(file):
    try:
        df = pd.read_excel(file)

        #df.columns = df.columns.str.strip()
        #df = df.where(pd.notnull(df), None)
      
        for index, row in df.iterrows():

            try:
                amount = float(row.get('amount')) if row.get('amount') not in [None, ""] else 0
            except:
                amount = 0

            Form16Saving.objects.create(
                emp_no=row.get('emp_no') if pd.notna(row.get('emp_no')) else None,
                finance_year=row.get('finance_year') if pd.notna(row.get('finance_year')) else None,
                saving_type=row.get('saving_type') if pd.notna(row.get('saving_type')) else None,
                amount=amount,
                lifetime=row.get('lifetime') if pd.notna(row.get('lifetime')) else None,
            )

        return True, "Form16 Saving Excel imported successfully"

    except Exception as e:
        return False, str(e)
