
from rest_framework import serializers
from appraisalapp.models import Peer_Assessment,Superior_Assessment,Subordinate_Assessment,Skill_Evaluation,Kpi_Assessment,Self_Assessment,Appraisal_Increment,Okr_Assessment

class PeerAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Peer_Assessment
        fields='__all__'


class SuperiorAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Superior_Assessment
        fields='__all__'


class SubordinateAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Subordinate_Assessment
        fields='__all__'


class SkillEvaluationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Skill_Evaluation
        fields = "__all__"


class KpiAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Kpi_Assessment
        fields="__all__"

class SelfAssessmentViewSerializer(serializers.ModelSerializer):
    class Meta:
        model=Self_Assessment
        fields='__all__'



class AppraisalIncrementSerializer(serializers.ModelSerializer):
    class Meta:
        model = Appraisal_Increment
        fields="__all__"

class OkrAssessmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Okr_Assessment
        fields="__all__"

