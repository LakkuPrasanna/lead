# from django.db.models.signals import post_save
# from django.dispatch import receiver
# from django.utils import timezone
# from datetime import timedelta, datetime, time
# from clientapp.models import UserProfile, Notifications
# from tanishqapp.models import Pending_Payments,MJ_Customer_Purple,MJ_Customer_Purple_Feedback
# from collections import defaultdict
# from django.utils.timezone import now
# from django.utils import timezone
# from django.utils.timezone import make_aware
# import json

# @receiver(post_save, sender=UserProfile)
# def generate_notification(sender, instance, **kwargs):
#     today = timezone.now().date()
#     if not Notifications.objects.filter(
#             # Assigned_Emp_No=rso_key[0],
#             Table_Name="Installment Reminders",
#             Date=today
#         ).exists():
#             return
#     due_soon_date = today + timedelta(days=7)
#     due_soon_str = str(due_soon_date)

#     due_payments = Pending_Payments.objects.all()

#     rso_due_soon = defaultdict(int)
#     rso_due_or_missed = defaultdict(int)

#     for payment in due_payments:
#         # Check if payment is due in 7 days
#         if due_soon_str in payment.Installment_Dates:
#             if not any(due_soon_str in update for update in payment.Installment_Dates_Update):
#                 rso_due_soon[(payment.RSO_No, payment.RSO_Name)] += 1

#         # Check for overdue or due today
#         for date_str in payment.Installment_Dates:
#             try:
#                 installment_date = timezone.datetime.strptime(date_str, "%Y-%m-%d").date()
#             except ValueError:
#                 continue

#             if installment_date <= today:
#                 if not any(date_str in update for update in payment.Installment_Dates_Update):
#                     rso_due_or_missed[(payment.RSO_No, payment.RSO_Name)] += 1
#                     break

#     all_rsos = set(rso_due_soon.keys()) | set(rso_due_or_missed.keys())

#     for rso_key in all_rsos:
#         due_soon_count = rso_due_soon.get(rso_key, 0)
#         overdue_count = rso_due_or_missed.get(rso_key, 0)

#         message_parts = []

#         if due_soon_count:
#             message_parts.append(
#                 f"{due_soon_count} installments due in 7 days ({due_soon_str})"
#             )

#         if overdue_count:
#             message_parts.append(
#                 f"{overdue_count} installments overdue as of today ({today})"
#             )

#         final_message = " | ".join(message_parts)

        
#         Notifications.objects.create(
#             Emp_No="Installments",
#             Emp_Name="",
#             Assigned_Emp_No=rso_key[0],
#             Assigned_Emp_Name=rso_key[1],
#             Table_Name="Installment Reminders",
#             Date=today,
#             Message=final_message
#         )

# @receiver(post_save, sender=UserProfile)
# def generate_notification_purple(sender, instance, **kwargs):
#     today = timezone.localtime(timezone.now()).date()
#     if not Notifications.objects.filter(
#             # Assigned_Emp_No=rso_key[0],
#             Date=today,
#             Table_Name="Event Reminders Purple"
#         ).exists():
#             return

#     latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
#     if not latest_row:
#         return

#     latest_date = latest_row.Uploaded_Date.date()
#     start_datetime = make_aware(datetime.combine(latest_date, time.min))
#     end_datetime = make_aware(datetime.combine(latest_date, time.max))

#     last_batch = MJ_Customer_Purple.objects.filter(
#         Uploaded_Date__range=(start_datetime, end_datetime)
#     )

#     rso_to_count = defaultdict(int)

#     for cust in last_batch:
#         emp_no = cust.RSO_No

#         feedback_today = MJ_Customer_Purple_Feedback.objects.filter(
#             RSO_No=emp_no,
#             Encircle_Id=cust.Encircle_Id,
#             Updated_Date__date=today
#         )
#         if feedback_today.exists():
#             continue

#         match_found = False
#         matched_fields = set()
#         today_matched_fields = set()

#         for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
#             date_field = getattr(cust, field_name)
#             if date_field:
#                 try:
#                     adjusted_date = date_field.replace(year=today.year)
#                 except ValueError:
#                     adjusted_date = date_field.replace(year=today.year, day=28)

#                 delta_days = (adjusted_date - today).days

#                 if delta_days in [-20, -15, -7, 7, 15, 20]:
#                     matched_fields.add(field_name)
#                     match_found = True

#                 if delta_days == 0:
#                     today_matched_fields.add(field_name)
#                     matched_fields.add(field_name)
#                     match_found = True

#         update_dict = {}
#         try:
#             update_dict = json.loads(cust.Update) if isinstance(cust.Update, str) else (cust.Update or {})
#         except:
#             pass

#         year_str = str(today.year)
#         existing_events = set()
#         if year_str in update_dict:
#             for record in update_dict[year_str]:
#                 if isinstance(record, dict):
#                     events = [e.strip() for e in record.get("events", "").split(",") if e.strip()]
#                     existing_events.update(events)

#         if matched_fields and matched_fields.issubset(existing_events):
#             continue

#         has_follow_up_today = False

#         try:
#             latest_feedback = MJ_Customer_Purple_Feedback.objects.filter(
#                 RSO_No=emp_no,
#                 Encircle_Id=cust.Encircle_Id
#             ).exclude(Next_Follow_Up__isnull=True).latest('id')
#         except MJ_Customer_Purple_Feedback.DoesNotExist:
#             latest_feedback = None

#         if latest_feedback:
#             if latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up == today:
#                 has_follow_up_today = True

#         # if not match_found and not has_follow_up_today:
#         #     continue
#         if matched_fields and not today_matched_fields and matched_fields.issubset(existing_events):
#                 continue

#         if matched_fields and not today_matched_fields and not has_follow_up_today:
#             if latest_feedback:
#                 if latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up > today:
#                     continue

#         rso_key = (cust.RSO_No, cust.RSO_Name)
#         rso_to_count[rso_key] += 1

#     for rso_key, count in rso_to_count.items():
#         final_message = f"Today: {count} customers to follow up today."

       
#         Notifications.objects.create(
#             Emp_No="Purple",
#             Emp_Name="",
#             Assigned_Emp_No=rso_key[0],
#             Assigned_Emp_Name=rso_key[1],
#             Table_Name="Event Reminders Purple",
#             Date=today,
#             Message=final_message
#         )


from django.db.models.signals import post_save
from django.dispatch import receiver
from django.utils import timezone
from datetime import timedelta, datetime, time
from clientapp.models import UserProfile, Notifications
from tanishqapp.models import Pending_Payments,MJ_Customer_Purple,MJ_Customer_Purple_Feedback,EmployeeAuth,Daily_Stock_Task,StockEntry,Daily_Stock_Upload,Master_Counter
from collections import defaultdict
from django.utils.timezone import now
from django.utils import timezone
from django.utils.timezone import make_aware
import json
from django.db import transaction

@receiver(post_save, sender=UserProfile)
def generate_notification(sender, instance, **kwargs):
    today = timezone.now().date()
    if Notifications.objects.filter(
        Table_Name="Installment Reminders",
        Date=today
    ).exists():
        return

    due_soon_date = today + timedelta(days=7)
    due_soon_str = due_soon_date.strftime("%Y-%m-%d")

    due_payments = Pending_Payments.objects.all()

    rso_due_soon = defaultdict(int)
    rso_due_or_missed = defaultdict(int)

    for payment in due_payments:
        # Check if payment is due in 7 days
        if due_soon_str in payment.Installment_Dates:
            if not any(due_soon_str in update for update in payment.Installment_Dates_Update):
                rso_due_soon[(payment.RSO_No, )] += 1  
                
        for date_str in payment.Installment_Dates:
            try:
                installment_date = timezone.datetime.strptime(date_str, "%Y-%m-%d").date()
            except ValueError:
                continue

            if installment_date <= today:
                if not any(date_str in update for update in payment.Installment_Dates_Update):
                    rso_due_or_missed[(payment.RSO_No, )] += 1  # ✅ Use only RSO_No
                    break

    all_rsos = set(rso_due_soon.keys()) | set(rso_due_or_missed.keys())

    for rso_key in all_rsos:
        rso_no = rso_key[0]

        try:
            emp = EmployeeAuth.objects.get(emp_id=rso_no)
            rso_name = emp.name
        except EmployeeAuth.DoesNotExist:
            rso_name = ""

        due_soon_count = rso_due_soon.get(rso_key, 0)
        overdue_count = rso_due_or_missed.get(rso_key, 0)

        message_parts = []

        if due_soon_count:
            message_parts.append(
                f"{due_soon_count} installments due in 7 days ({due_soon_str})"
            )

        if overdue_count:
            message_parts.append(
                f"{overdue_count} installments overdue as of today ({today})"
            )

        final_message = " | ".join(message_parts)

        Notifications.objects.create(
            Emp_No="Installments",
            Emp_Name="",
            Assigned_Emp_No=rso_no,
            Assigned_Emp_Name=rso_name,
            Table_Name="Installment Reminders",
            Date=today,
            Message=final_message
        )

@receiver(post_save, sender=UserProfile)
def generate_notification_purple(sender, instance, **kwargs):
    today = timezone.localtime(timezone.now()).date()
    if Notifications.objects.filter(
        Date=today,
        Table_Name="Event Reminders Purple"
    ).exists():
        return

    latest_row = MJ_Customer_Purple.objects.order_by('-Uploaded_Date').first()
    if not latest_row:
        return

    latest_date = latest_row.Uploaded_Date.date()
    start_datetime = make_aware(datetime.combine(latest_date, time.min))
    end_datetime = make_aware(datetime.combine(latest_date, time.max))

    last_batch = MJ_Customer_Purple.objects.filter(
        Uploaded_Date__range=(start_datetime, end_datetime)
    )

    rso_to_count = defaultdict(int)

    for cust in last_batch:
        emp_no = cust.RSO_No

        feedback_today = MJ_Customer_Purple_Feedback.objects.filter(
            RSO_No=emp_no,
            Encircle_Id=cust.Encircle_Id,
            Updated_Date__date=today
        )
        if feedback_today.exists():
            continue

        match_found = False
        matched_fields = set()
        today_matched_fields = set()

        for field_name in ['Birthday', 'Anniversary', 'Spouse_Birthday']:
            date_field = getattr(cust, field_name)
            if date_field:
                try:
                    adjusted_date = date_field.replace(year=today.year)
                except ValueError:
                    adjusted_date = date_field.replace(year=today.year, day=28)

                delta_days = (adjusted_date - today).days

                if delta_days in [-20, -15, -7, 7, 15, 20]:
                    matched_fields.add(field_name)
                    match_found = True

                if delta_days == 0:
                    today_matched_fields.add(field_name)
                    matched_fields.add(field_name)
                    match_found = True

        update_dict = {}
        try:
            update_dict = json.loads(cust.Update) if isinstance(cust.Update, str) else (cust.Update or {})
        except Exception:
            pass

        year_str = str(today.year)
        existing_events = set()
        if year_str in update_dict:
            for record in update_dict[year_str]:
                if isinstance(record, dict):
                    events = [e.strip() for e in record.get("events", "").split(",") if e.strip()]
                    existing_events.update(events)

        if matched_fields and matched_fields.issubset(existing_events):
            continue

        has_follow_up_today = False
        try:
            latest_feedback = MJ_Customer_Purple_Feedback.objects.filter(
                RSO_No=emp_no,
                Encircle_Id=cust.Encircle_Id
            ).exclude(Next_Follow_Up__isnull=True).latest('id')
        except MJ_Customer_Purple_Feedback.DoesNotExist:
            latest_feedback = None

        if latest_feedback and latest_feedback.Next_Follow_Up == today:
            has_follow_up_today = True

        if matched_fields and not today_matched_fields and matched_fields.issubset(existing_events):
            continue

        if matched_fields and not today_matched_fields and not has_follow_up_today:
            if latest_feedback and latest_feedback.Next_Follow_Up and latest_feedback.Next_Follow_Up > today:
                continue

        rso_key = (cust.RSO_No, )  # only use RSO_No now
        rso_to_count[rso_key] += 1

    for rso_key, count in rso_to_count.items():
        rso_no = rso_key[0]

        try:
            emp = EmployeeAuth.objects.get(emp_id=rso_no)
            rso_name = emp.name
        except EmployeeAuth.DoesNotExist:
            rso_name = ""

        final_message = f"Today: {count} customers to follow up today."

        Notifications.objects.create(
            Emp_No="Purple",
            Emp_Name="",
            Assigned_Emp_No=rso_no,
            Assigned_Emp_Name=rso_name,
            Table_Name="Event Reminders Purple",
            Date=today,
            Message=final_message
        )

@receiver(post_save, sender=StockEntry)
def create_tasks_after_upload(sender, instance, created, **kwargs):
    if not created:
        return

    today = timezone.now().date()
    yesterday = today - timedelta(days=1)

    possible_counters = (
        Master_Counter.objects
        .exclude(Counter_Name=instance.Counter_Name)
        .exclude(
            Counter_Name__in=Daily_Stock_Task.objects.filter(Date=today).values_list('Counter_Name', flat=True)
        )
        .values_list('Counter_Name', flat=True)
        .distinct()
    )

    counter = None
    for counter_name in possible_counters:
        if Daily_Stock_Upload.objects.filter(Counter_Name=counter_name, Uploaded_Date__contains=[str(yesterday)]).exists():
            counter = counter_name
            break

    if Daily_Stock_Task.objects.filter(Counter_Name=counter, Date=today).exists():
        return
    
    if Daily_Stock_Task.objects.filter( Rso_No=instance.Emp_No,
        Date=today
    ).exists():
         return

    all_uploads = Daily_Stock_Upload.objects.filter(
        Counter_Name=counter,
        Uploaded_Date__contains=[str(yesterday)]
    ).exclude(Bin_Code__in=['GEP', 'TEP', 'SERVICE'])

    used_item_codes = Daily_Stock_Task.objects.filter(
        Counter_Name=counter
    ).values_list('Item_Code', flat=True)

    unused_uploads = all_uploads.exclude(Item_Code__in=used_item_codes)

    if not unused_uploads.exists():
        unused_uploads = all_uploads  

    uploads = unused_uploads.order_by("?")[:20]

    if not uploads:
        return

    latest_entry = StockEntry.objects.filter(Counter_Name=instance.Counter_Name).order_by("-id").first()
    rso_no = latest_entry.Emp_No if latest_entry else instance.Emp_No
    rso_name = latest_entry.Emp_Name if latest_entry else instance.Emp_Name

    last_task = Daily_Stock_Task.objects.order_by('-id').first()
    if last_task and last_task.Task_Id:
        last_id = int(last_task.Task_Id)
        new_task_id = str(last_id + 1).zfill(5)
    else:
        new_task_id = "00001"

    created_at = timezone.now().strftime("%Y-%m-%d %H:%M:%S")

    task_objects = [
        Daily_Stock_Task(
            Task_Id=new_task_id,
            Counter_Name=counter,
            Date=today,
            Uploaded_Date=yesterday,
            Item_Code=upload.Item_Code,
            LOT_Number=upload.LOT_Number,
            Unit_Weight=upload.Unit_Weight,
            Quantity=upload.Quantity,
            Actual_Quantity=upload.Actual_Quantity,
            Final_Price_Pre_Tax_Value=upload.Final_Price_Pre_Tax_Value,
            Product_Category_Description=upload.Product_Category_Description,
            Product_Group_Description=upload.Product_Group_Description,
            Created_At=created_at,
            Rso_No=rso_no,
            Rso_Name=rso_name,
        )
        for upload in uploads
    ]

    with transaction.atomic():
        Daily_Stock_Task.objects.bulk_create(task_objects)
        


