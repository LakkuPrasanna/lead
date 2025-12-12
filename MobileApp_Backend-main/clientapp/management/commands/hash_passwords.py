from django.core.management.base import BaseCommand
from django.contrib.auth.hashers import make_password
from clientapp.models import EmployeeAuth,Candidate_Login

class Command(BaseCommand):
    help = 'Hashes the passwords in the EmployeeAuth and Candidate_Login models'

    def handle(self, *args, **kwargs):
        # Hash passwords for EmployeeAuth model
        for employee in EmployeeAuth.objects.all():
            employee.password = make_password(employee.password)
            employee.save()
        
        self.stdout.write(self.style.SUCCESS('Successfully hashed all passwords for EmployeeAuth'))

        # Hash passwords for Candidate_Login model
        for candidate in Candidate_Login.objects.all():
            candidate.password = make_password(candidate.password)
            candidate.save()
        
        self.stdout.write(self.style.SUCCESS('Successfully hashed all passwords for Candidate_Login'))