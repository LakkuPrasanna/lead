# from django.core.management.base import BaseCommand
# from django.utils import timezone
# from clientapp.models import Other_Claims


# class Command(BaseCommand):
#     help = 'Update BH_Escalation_status for claims where Bh_Status was not updated within the specified time'


#     def handle(self, *args, **kwargs):
#         now = timezone.now()
#         cutoff_time_for_pending = now - timezone.timedelta(minutes=1)
#         cutoff_time_for_approved = now - timezone.timedelta(minutes=1)
#         cutoff_time_for_approved2 = now - timezone.timedelta(minutes=1)


#         # Scenario 1: Bh_Status is 'Pending' and Hr_Status is 'Pending'
#         claims_to_update_pending = Other_Claims.objects.filter(
#             Bh_Status='Pending',
#             Hr_Status='Pending',
#             BH_Escalation_status='Pending',
#             HR_Escalation_status_BH='pending',
#             Timestamp__lt=cutoff_time_for_pending
#         )


#         # Scenario 2: Bh_Status is 'approved' and Hr_Status is 'Pending', check Hr_Timestamp
#         claims_to_update_approved = Other_Claims.objects.filter(
#             Bh_Status='approved',
#             Hr_Status='Pending',
#             HR_Escalation_status='Pending',
#             Finance_Escalation_status_Hr ='Pending',
#             Hr_Timestamp__lt=cutoff_time_for_approved
#         )


#         # Scenario 3: Hr_Status is 'approved' and Finance_Status is 'Pending', check Finance_Timestamp
#         claims_to_update_approved2 = Other_Claims.objects.filter(
#             Hr_Status='approved',
#             Finance_Status='Pending',
#             Finance_Escalation_status = 'Pending',
#             Finance_Timestamp__lt=cutoff_time_for_approved2
#         )


#         claims_updated = 0


#         # Handle Scenario 1
#         if claims_to_update_pending.exists():
#             for claim in claims_to_update_pending:
#                 claim.BH_Escalation_status = 'Not updated value'
#                 claim.HR_Escalation_status_BH = 'Not updated value'
#                 claim.save()
#                 claims_updated += 1
       
#         # Handle Scenario 2
#         if claims_to_update_approved.exists():
#             for claim in claims_to_update_approved:
#                 claim.HR_Escalation_status = 'Not updated value'
#                 claim.Finance_Escalation_status_Hr = 'Not updated value'
#                 claim.save()
#                 claims_updated += 1


#         # Handle Scenario 3
#         if claims_to_update_approved2.exists():
#             for claim in claims_to_update_approved2:
#                 claim.Finance_Escalation_status = 'Not updated value'
#                 claim.save()
#                 claims_updated += 1


#         if claims_updated > 0:
#             self.stdout.write(self.style.SUCCESS(f'Successfully updated {claims_updated} claims'))
#         else:
#             self.stdout.write(self.style.SUCCESS('No claims need to be updated'))


from django.core.management.base import BaseCommand
from clientapp.models import Other_Claims, Reporting_Manager_Leaves, Depart_Head_Leaves, HR_Leaves, Salary_Advance
from datetime import datetime, timedelta
import pytz
from django.db.models import Q


class Command(BaseCommand):
    help = 'Update Status that was not updated within the specified time'


    def handle(self, *args, **kwargs):
        now = datetime.now(pytz.timezone('Asia/Kolkata'))
        cutoff_times = {
            'claims_pending': now - timedelta(minutes=1),
            'claims_approved': now - timedelta(minutes=1),
            'claims_approved2': now - timedelta(minutes=1),
            'leaves_pending': now - timedelta(minutes=1),
            'leaves_approved': now - timedelta(minutes=1),
            'leaves_approved2': now - timedelta(minutes=1),
            'salary_advance_pending': now - timedelta(minutes=1),
            'salary_advance_approved': now - timedelta(minutes=1),
            'salary_advance_approved2': now - timedelta(minutes=1),
            'salary_advance_approved3': now - timedelta(minutes=1),
            'salary_advance_approved4': now - timedelta(minutes=1),
        }


        claims_updated = self.update_claims(cutoff_times)
        leaves_updated = self.update_leaves(cutoff_times)
        salary_advance_updated = self.update_salary_advances(cutoff_times)


        if claims_updated or leaves_updated or salary_advance_updated:
            self.stdout.write(self.style.SUCCESS(f'Successfully updated {claims_updated} claims, {leaves_updated} leaves, and {salary_advance_updated} Salary Advances.'))
        else:
            self.stdout.write(self.style.SUCCESS('No updates required.'))


    def update_claims(self, cutoff_times):
        claims_updated = 0


        # Scenario 1
        claims_to_update_pending = Other_Claims.objects.filter(
            Bh_Status='Pending',
            Hr_Status='Pending',
            BH_Escalation_status='Pending',
            HR_Escalation_status_BH='Pending',
            Timestamp__lt=cutoff_times['claims_pending']
        )
        for claim in claims_to_update_pending:
            claim.BH_Escalation_status = 'Status not updated'
            claim.HR_Escalation_status_BH = 'Status not updated'
            claim.save()
            claims_updated += 1


        # Scenario 2
        claims_to_update_approved = Other_Claims.objects.filter(
            Bh_Status='approved',
            Hr_Status='Pending',
            HR_Escalation_status='Pending',
            Finance_Escalation_status_Hr='Pending',
            Hr_Timestamp__lt=cutoff_times['claims_approved']
        )
        for claim in claims_to_update_approved:
            claim.HR_Escalation_status = 'Status not updated'
            claim.Finance_Escalation_status_Hr = 'Status not updated'
            claim.save()
            claims_updated += 1


        # Scenario 3
        claims_to_update_approved2 = Other_Claims.objects.filter(
            Hr_Status='approved',
            Finance_Status='Pending',
            Finance_Escalation_status='Pending',
            Finance_Timestamp__lt=cutoff_times['claims_approved2']
        )
        for claim in claims_to_update_approved2:
            claim.Finance_Escalation_status = 'Status not updated'
            claim.save()
            claims_updated += 1


        return claims_updated


    def update_leaves(self, cutoff_times):
        leaves_updated = 0


        # Reporting Manager Leaves - Pending
        leaves_update_pending = Reporting_Manager_Leaves.objects.filter(
            Leave_Status_From_RM=None,
            RM_Escalation_status='Pending',
            BH_Escalation_status_RM='Pending',
            Timestamp__lt=cutoff_times['leaves_pending']
        )
        for leave in leaves_update_pending:
            leave.RM_Escalation_status = 'Status not updated'
            leave.BH_Escalation_status_RM = 'Status not updated'
            leave.save()
            leaves_updated += 1


        # Reporting Manager Leaves - Approved
        leaves_update_pending_approved = Depart_Head_Leaves.objects.filter(
            Q(Leave_Status_From_RM='approved') | Q(Leave_Status_From_RM='rejected'),
            Leave_Status_From_DH=None,
            BH_Escalation_status='Pending',
            HR_Escalation_status_BH='Pending',
            Timestamp__lt=cutoff_times['leaves_approved']
        )
        for leave in leaves_update_pending_approved:
            leave.BH_Escalation_status = 'Status not updated'
            leave.HR_Escalation_status_BH = 'Status not updated'
            leave.save()
            leaves_updated += 1


        # HR Leaves - Approved
        leaves_update_pending_approved2 = HR_Leaves.objects.filter(
            Q(Leave_Status_From_DH='approved') | Q(Leave_Status_From_DH='rejected'),
            Leave_Status_From_HR=None,
            HR_Escalation_status='Pending',
            Timestamp__lt=cutoff_times['leaves_approved2']
        )
        for leave in leaves_update_pending_approved2:
            leave.HR_Escalation_status = 'Status not updated'
            leave.save()
            leaves_updated += 1


        return leaves_updated


    def update_salary_advances(self, cutoff_times):
        salary_advance_updated = 0


        # Scenario 1
        salary_advance_update_pending = Salary_Advance.objects.filter(
            Guarantors_Status=None,
            Guarantor_Escalation_status='Pending',
            Guarantor_Escalation_status_Emp='Pending',
            Timestamp__lt=cutoff_times['salary_advance_pending']
        )
        for advance in salary_advance_update_pending:
            advance.Guarantor_Escalation_status = 'Status not updated'
            advance.Guarantor_Escalation_status_Emp = 'Status not updated'
            advance.save()
            salary_advance_updated += 1


        # Scenario 2
        salary_advance_update_pending_approved = Salary_Advance.objects.filter(
            Guarantors_Status=True,
            Business_Head_Status=None,
            BH_Escalation_status='Pending',
            DR_Escalation_status_BH='Pending',
            BH_Timestamp__lt=cutoff_times['salary_advance_approved']
        )
        for advance in salary_advance_update_pending_approved:
            advance.BH_Escalation_status = 'Status not updated'
            advance.DR_Escalation_status_BH = 'Status not updated'
            advance.save()
            salary_advance_updated += 1


        # Scenario 3
        salary_advance_update_pending_approved2 = Salary_Advance.objects.filter(
            Business_Head_Status__isnull=False,
            Director_Status=None,
            DR_Escalation_status='Pending',
            HR_Escalation_status_DR='Pending',
            DR_Timestamp__lt=cutoff_times['salary_advance_approved2']
        )
        for advance in salary_advance_update_pending_approved2:
            advance.DR_Escalation_status = 'Status not updated'
            advance.HR_Escalation_status_DR = 'Status not updated'
            advance.save()
            salary_advance_updated += 1


        # Scenario 4
        salary_advance_update_pending_approved3 = Salary_Advance.objects.filter(
            Director_Status__isnull=False,
            Hr_Status=None,
            HR_Escalation_status='Pending',
            FN_Escalation_status_HR='Pending',
            HR_Timestamp__lt=cutoff_times['salary_advance_approved3']
        )
        for advance in salary_advance_update_pending_approved3:
            advance.HR_Escalation_status = 'Status not updated'
            advance.FN_Escalation_status_HR = 'Status not updated'
            advance.save()
            salary_advance_updated += 1


        # Scenario 5
        salary_advance_update_pending_approved4 = Salary_Advance.objects.filter(
            Hr_Status__isnull=False,
            Finance_Status='pending',
            FN_Escalation_status='Pending',
            FN_Timestamp__lt=cutoff_times['salary_advance_approved4']
        )
        for advance in salary_advance_update_pending_approved4:
            advance.FN_Escalation_status = 'Status not updated'
            advance.save()
            salary_advance_updated += 1


        return salary_advance_updated
