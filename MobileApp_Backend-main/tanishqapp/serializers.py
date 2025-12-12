from rest_framework import serializers
from tanishqapp.models import ( StockEntry,Master_Counter_Category,Master_Counter_Name,Ticket_For_Stock,Coins,Master_Audit,Audit_Assign_Details,
                               Audit_Info,Master_Of_Mj_Sales,Mj_Sales_Form,MJ_Customer_Purple,Pending_Payments,Pending_Payments_Feedback,
                               Sales_Report,Maturity_Payments,Daily_Stock_Upload,Daily_Stock_Task_Entry,Best_Deal_Upload,Best_Deal )

class StockEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = StockEntry
        fields = '__all__'    
class Master_Counter_CategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Counter_Category
        fields = '__all__'

class Master_Counter_NameSerializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Counter_Name
        fields = '__all__'
class Ticket_For_StockSerializer(serializers.ModelSerializer):
    class Meta:
        model = Ticket_For_Stock
        fields = '__all__'   
                
        
class CoinEntrySerializer(serializers.ModelSerializer):
    class Meta:
        model = Coins
        fields = '__all__'

class Master_Audit_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Audit
        fields = '__all__'
class Audit_Assign_Details_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Audit_Assign_Details
        fields = '__all__'
class Audit_Info_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Audit_Info
        fields = '__all__'
        
class Master_Of_Mj_Sales_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Master_Of_Mj_Sales
        fields = '__all__'
class Mj_Sales_Form_View_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Mj_Sales_Form
        fields = '__all__'

class MJ_Customer_Purple_Serializer(serializers.ModelSerializer):
    class Meta:
        model = MJ_Customer_Purple
        fields = '__all__'


class Pending_Payments_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Pending_Payments
        fields = '__all__'
class Pending_Payments_Feedback_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Pending_Payments_Feedback
        fields = '__all__'

class Sales_Report_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Sales_Report
        fields = '__all__'

class Maturity_Payments_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Maturity_Payments
        fields = '__all__'

class Daily_Stock_Upload_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Daily_Stock_Upload
        fields = '__all__'

class Daily_Stock_Task_Entry_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Daily_Stock_Task_Entry
        fields = '__all__'

class Best_Deal_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Best_Deal
        fields = '__all__'
class Best_Deal_Upload_Serializer(serializers.ModelSerializer):
    class Meta:
        model = Best_Deal_Upload
        fields = '__all__'