from rest_framework import serializers
from webserviceapp.models import Issue_Raise,Issue_Discussion
class Issue_Raise_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Issue_Raise
        fields = '__all__'

class IssueDiscussionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Issue_Discussion
        fields = '__all__'


