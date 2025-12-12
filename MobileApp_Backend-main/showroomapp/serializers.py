from rest_framework import serializers
from showroomapp.models import (Appointment_Booking,Service_Types,Master_Cars,Job_Card,Feedback,Employees,Master_Custmer,Test_Drive_Details,Service_Calls_Info,
                                Service_Info)

class Appointment_Booking_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Appointment_Booking
        fields = '__all__'
        
class Service_Types_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Service_Types
        fields = '__all__'
class Master_Cars_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Cars
        fields = '__all__'

class Job_Card_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Job_Card
        fields = '__all__'
class Feedback_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Feedback
        fields = '__all__'
class Employees_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Employees
        fields = '__all__'
class Master_Custmer_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Custmer
        fields = '__all__'
class Test_Drive_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Test_Drive_Details
        fields = '__all__'

class Service_Calls_Info_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Service_Calls_Info
        fields = '__all__'
class Service_Info_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Service_Info
        fields = '__all__'