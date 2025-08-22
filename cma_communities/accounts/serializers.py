from rest_framework import serializers
from helper import functions, keys
from accounts.models import *
from property_management.models import PropertyAssignment, EmployeeBonusDetails
from django.db.models import F, ExpressionWrapper, IntegerField, Case, When, Sum, Q, DecimalField
from django.utils.timezone import now


class ListEmployeeSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET EMPLOYEE LIST FROM JOB TITLE """

    market = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('id', 'full_name', 'job_title', 'job_type', 'market')

    def get_market(self, instance):
        if instance.market :
            return instance.market.name
        else :
            return ""  
        

class GetPropertyDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET LOST PROPERTY DETAILS """

    property_name = serializers.SerializerMethodField()
    address = serializers.SerializerMethodField()
    division_manager = serializers.SerializerMethodField()
    regional_director = serializers.SerializerMethodField()
    monthly_management_fee = serializers.SerializerMethodField()
    
    class Meta:
        model = PropertyAssignment
        fields = ('property_name', 'address', 'division_manager', 'regional_director', 'monthly_management_fee')  

    def get_property_name(self, instance):
        return instance.property.name
    
    def get_address(self, instance):
        return instance.property.address
    
    def get_division_manager(self, instance):
        return instance.division_manager.full_name
    
    def get_regional_director(self, instance):
        return instance.regional_director.full_name
    
    def get_monthly_management_fee(self, instance):
        if instance.property._management_fee :
            return instance.property._management_fee.monthly_fee
        else :
            return 0


class GetPropertyManagerPortfolioDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET EMPLOYEE LIST FROM JOB TITLE """

    market = serializers.SerializerMethodField()
    property_managing = serializers.SerializerMethodField()
    salary_multiplier_details = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('id', 'full_name', 'latitude', 'longitude', 'job_title', 'job_type', 'market', 'property_managing', 'salary_multiplier_details')

    def get_market(self, instance):
        if instance.market :
            return instance.market.name
        else :
            return ""  
        
    def get_property_managing(self, instance):
        queryset = PropertyAssignment.objects.filter(property_manager=instance, active=True)
        data = GetPropertyDetailsSerializer(queryset, many=True).data
        return data
        
    def get_salary_multiplier_details(self, instance):
        monthly_management_fee = PropertyAssignment.objects.filter(property_manager=instance, active=True).annotate(monthly_fee=F('property___management_fee__monthly_fee')).aggregate(total_fee=Sum('monthly_fee'))['total_fee'] or 0
        annual_management_fee = float(monthly_management_fee * 12)
        
        salary = instance.salary

        salary_multiplier = annual_management_fee/salary
        salary_multiplier = round(salary_multiplier, 2)

        if salary_multiplier < 2.3 :
            annaul_fee_needed = (2.3 * salary) - annual_management_fee
            annaul_fee_needed = round(annaul_fee_needed, 2)
            monthly_fee_needed = annaul_fee_needed/12
            monthly_fee_needed = round(monthly_fee_needed, 2)
        else :
            annaul_fee_needed = 0
            monthly_fee_needed = 0

        data = {"salary_multiplier" : salary_multiplier, "annaul_fee_needed" : annaul_fee_needed, "monthly_fee_needed" : monthly_fee_needed}    
        return data


class ListEmployeesLocationSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET EMPLOYEE LIST FROM JOB TITLE """
    
    class Meta:
        model = Employee
        fields = ('full_name', 'latitude', 'longitude')


class EmployeeSuggestionForPropertyAssignmentSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET EMPLOYEE LIST FOR PROPERTY ASSIGNMENT """

    market = serializers.SerializerMethodField()
    distance = serializers.SerializerMethodField()
    tenure = serializers.SerializerMethodField()
    salary_multiplier_details = serializers.SerializerMethodField()
    total_properties = serializers.SerializerMethodField()
    division_manager = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('id', 'full_name', 'job_title', 'job_type', 'market', 'salary_multiplier_details', 'distance', 'address', 'tenure', 'total_properties', 'division_manager')

    def get_market(self, instance):
        if instance.market :
            return instance.market.name
        else :
            return ""  
        
    def get_distance(self, instance):
        distance = instance.distance.mi
        return round(distance, 2)
    
    def get_tenure(self, instance):
        if not instance.joining_date :
            return 'Less than one year'
        
        today = now().date()
        years = today.year - instance.joining_date.year
        months = today.month - instance.joining_date.month

        if years < 1 :
            return 'Less than one year'
        return f'{years} years, {months} months'
    
    def get_salary_multiplier_details(self, instance):
        monthly_management_fee = PropertyAssignment.objects.filter(property_manager=instance, active=True).annotate(monthly_fee=F('property___management_fee__monthly_fee')).aggregate(total_fee=Sum('monthly_fee'))['total_fee'] or 0
        annual_management_fee = float(monthly_management_fee * 12)
        
        salary = instance.salary

        salary_multiplier = instance.salary_multiplier

        if salary_multiplier < 2.3 :
            annaul_fee_needed = (2.3 * salary) - annual_management_fee
            annaul_fee_needed = round(annaul_fee_needed, 2)
            monthly_fee_needed = annaul_fee_needed/12
            monthly_fee_needed = round(monthly_fee_needed, 2)
        else :
            annaul_fee_needed = 0
            monthly_fee_needed = 0

        data = {"salary_multiplier" : salary_multiplier, "monthly_management_fee" : monthly_management_fee, "monthly_fee_needed" : monthly_fee_needed, "annaul_fee_needed" : annaul_fee_needed}    
        return data
    
    def get_total_properties(self, instance):
        count = PropertyAssignment.objects.filter(property_manager=instance, active=True).count()
        return count
    
    def get_division_manager(self, instance):
        queryset = PropertyAssignment.objects.filter(property_manager=instance, division_manager__isnull=False, active=True).first()
        if queryset :
            return queryset.division_manager.full_name
        return ""
    


class GetRmAndDmListSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET RM AND DM LIST """

    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('id', 'full_name', 'job_title', 'status')

    def get_status(self, instance):
        request = self.context.get('request')
        quarter = request.GET.get('quarter')
        year = request.GET.get('year')

        bonus_obj = EmployeeBonusDetails.objects.filter(employee=instance, employee_type=instance.job_title, quarter=quarter, year=year).first()
        
        if bonus_obj :
            status = bonus_obj.status

            if status == keys.PENDING:
                return {'status':status,'bg_color':'#FFF0DA','text_color':'#A8690C'}
        
            else :
                return {'status': "Calculation Done",'bg_color':'#D9FFE6','text_color':'#167837'}
        
        else :
            return {}



class GetUserDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET EMPLOYEE LIST FROM JOB TITLE """

    employee_id = serializers.SerializerMethodField()
    email = serializers.SerializerMethodField()
    user_type = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('employee_id', 'email', 'full_name', 'user_type',)

    def get_employee_id(self, instance):
        return instance.id
    
    def get_email(self, instance):
        if instance.user : 
            return instance.user.email
        else :
            return ""
        
    def get_user_type(self, instance):
        return instance.job_title