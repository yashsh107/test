from rest_framework import serializers
from helper import keys, functions
from master.models import *
from decimal import Decimal
from rest_framework.serializers import BooleanField, IntegerField, DecimalField
from accounts.models import *
from property_management.models import *
# from helper.functions import quarterly_lost_fee, quaterly_management_fees
from master.serializers import *
from django.db.models import F, ExpressionWrapper, IntegerField, Case, When, Sum, Q, DecimalField, Subquery, OuterRef, Max, Avg
import calendar
from django.utils import timezone
from datetime import datetime, date, timedelta
from django.db.models.functions import Extract
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
from helper.cma_database_service import *

class CalculateQuarterlyBonusSerializer(serializers.Serializer):
    """ SERIALIZER TO CALCULATE QUARTERLY BONUS """
    
    bonus = serializers.SerializerMethodField()
    bonus = serializers.SerializerMethodField()

    def get_bonus(self, obj):
        pass


class QuarterlyDetailsForPropertyManagerSerializer(serializers.Serializer):
    """ SERIALIZER TO GET PROPERTY MANAGER'S QUARTERLY MANAGEMENT DETAILS  """
    
    property_name = serializers.SerializerMethodField()
    month_1 = serializers.BooleanField()
    month_2 = serializers.BooleanField()
    month_3 = BooleanField()
    # total_months = IntegerField()
    total_months = serializers.SerializerMethodField()
    # management_fees = serializers.SerializerMethodField()
    # monthly_fee = DecimalField(max_digits=10, decimal_places=2)
    monthly_fee = serializers.SerializerMethodField()
    # total_fee = DecimalField(max_digits=10, decimal_places=2)
    total_fee = serializers.SerializerMethodField()

    def get_property_name(self, instance):
        return instance.property.name
    
    def get_total_months(self, instance):
        total = 0
        if instance.month_1 == True :
            total += 1
        if instance.month_2 == True :
            total +=1
        if instance.month_3 == True :
            total +=1        
        return total

    def get_monthly_fee(self, instance):
        if hasattr(instance.property, "_management_fee") :
            return float(instance.property._management_fee.monthly_fee)
        return 0
    
    def get_total_fee(self, instance):
        total = 0
        if instance.month_1 == True :
            total += 1
        if instance.month_2 == True :
            total +=1
        if instance.month_3 == True :
            total +=1    

        if hasattr(instance.property, "_management_fee") :
            fee = float(instance.property._management_fee.monthly_fee)
        else :
            fee = 0  

        return total*fee        

class QuarterlyDetailsForPropertyManagerSerializer2(serializers.Serializer):
    """ SERIALIZER TO GET PROPERTY MANAGER'S QUARTERLY MANAGEMENT DETAILS  """
    
    property_name = serializers.SerializerMethodField()
    property = serializers.SerializerMethodField()
    month1 = serializers.SerializerMethodField()
    month2 = serializers.SerializerMethodField()
    month3 = serializers.SerializerMethodField()
    total_months = serializers.SerializerMethodField()
    monthly_fee = serializers.SerializerMethodField()
    # total_fee = serializers.SerializerMethodField()

    def get_property_name(self, instance):
        return instance.property.name
    
    def get_property(self, instance):
        return instance.property.id
    
    def get_month1(self, instance):
        if instance.month_1 == True :
            return True
        return False
    
    def get_month2(self, instance):
        if instance.month_2 == True :
            return True
        return False
    
    def get_month3(self, instance):
        if instance.month_3 == True :
            return True
        return False
    
    def get_total_months(self, instance):
        total = 0
        if instance.month_1 == True :
            total += 1
        if instance.month_2 == True :
            total +=1
        if instance.month_3 == True :
            total +=1        
        return total

    def get_monthly_fee(self, instance):
        quarter_months = {
        1: (1, 2, 3),   # Q1 -> Jan, Feb, Mar
        2: (4, 5, 6),   # Q2 -> Apr, May, Jun
        3: (7, 8, 9),   # Q3 -> Jul, Aug, Sep
        4: (10, 11, 12) # Q4 -> Oct, Nov, Dec
        }

        quarter = self.context.get('quarter')
        year = self.context.get('year')
        
        total = 0
        if instance.month_1 == True :
            total += 1
            first_month = quarter_months.get(quarter, [])[0]
            first_month_fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__year=year, date__month=first_month).aggregate(total = Sum(F('monthly_fee')))['total'] or 0
        else :
            first_month_fee = 0

        if instance.month_2 == True :
            total +=1
            second_month = quarter_months.get(quarter, [])[1]
            second_month_fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__year=year, date__month=second_month).aggregate(total = Sum(F('monthly_fee')))['total'] or 0
        else :
            second_month_fee = 0
        
        if instance.month_3 == True :
            total +=1      
            third_month = quarter_months.get(quarter, [])[2]
            third_month_fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__year=year, date__month=third_month).aggregate(total = Sum(F('monthly_fee')))['total'] or 0  
        else :
            third_month_fee = 0


        if total == 0 :    
            total = 1
        
        fee = (first_month_fee + second_month_fee + third_month_fee)/total
        fee = round(fee, 2)
        
        return float(fee)
        
        # start_period = self.context.get('start_period')
        # end_period = self.context.get('end_period')

        # # start_period = "2024-09-01"
        # # end_period = "2024-12-31"

        # fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__gte=start_period, date__lte=end_period).aggregate(total = Sum(F('monthly_fee')))['total'] or 0
        # # fee = PropertyManagementFeeRecord.objects.filter(property=instance.property).aggregate(total = Sum(F('monthly_fee')))['total'] or 0
        # fee = fee/3
        # fee = round(fee, 2)

        # return float(fee)
    
    
    def get_total_fee(self, instance):
        total = 0
        if instance.month_1 == True :
            total += 1
        if instance.month_2 == True :
            total +=1
        if instance.month_3 == True :
            total +=1    


        start_period = self.context.get('start_period')
        end_period = self.context.get('end_period')

        # start_period = "2024-09-01"
        # end_period = "2024-12-31"
        fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__gte=start_period, date__lte=end_period).aggregate(total = Sum(F('monthly_fee')))['total'] or 0
        # fee = PropertyManagementFeeRecord.objects.filter(property=instance.property).aggregate(total = Sum(F('monthly_fee')))['total'] or 0
        fee = float(fee/3)
        # fee = round(fee, 2)
        total = round(total*fee, 2)    

        return total      


class QuarterlyDetailsForDivisionManagerSerializer(serializers.Serializer):
    """ SERIALIZER TO GET DIVISION MANAGER'S QUARTERLY MANAGEMENT DETAILS  """
    
    property_manager = serializers.SerializerMethodField()
    total_management_fee_of_quarter = serializers.SerializerMethodField()
    # property_manager_quarterly_details = serializers.SerializerMethodField()

    def get_property_manager(self, instance):
        name = Employee.objects.filter(id=instance.get('property_manager')).first()
        return name.full_name

    def get_total_management_fee_of_quarter(self, instance):
        quarter = self.context.get('quarter')
        year = self.context.get('year')

        employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee=instance.get('property_manager'), quarter=quarter, year=year).last()
        if employee_bonus_obj and employee_bonus_obj.total_quarterly_management_fee :
            total_management_fee_of_quarter = employee_bonus_obj.total_quarterly_management_fee

        else :    

            start_period = self.context.get('start_date')
            end_period = self.context.get('end_date')

            employee_type = keys.PROPERTY_MANAGER
            employee_id = instance.get('property_manager')

            sub_total_management_fee_of_quarter, records = functions.quaterly_management_fees(employee_type, employee_id, start_period, end_period)
            total_lost_fee_of_quarter, lost_property_records = functions.quarterly_lost_fee(employee_type, employee_id, start_period, end_period)
            
            total_management_fee_of_quarter = sub_total_management_fee_of_quarter - total_lost_fee_of_quarter

        return float(total_management_fee_of_quarter)
    

    # def get_property_manager_quarterly_details(self, instance):
    #     quarter = self.context.get('quarter')
    #     year = self.context.get('year')

    #     employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee=instance.get('property_manager'), quarter=quarter, year=year).last()
    #     if employee_bonus_obj and employee_bonus_obj.total_quarterly_management_fee :
    #         total_management_fee_of_quarter = employee_bonus_obj.total_quarterly_management_fee
    #         bonus_details = employee_bonus_obj.bonus_details

    #         data = {"total_management_fee_of_quarter" : float(total_management_fee_of_quarter), "details" : bonus_details}

    #     else :    

    #         start_period = self.context.get('start_date')
    #         end_period = self.context.get('end_date')

    #         employee_type = keys.PROPERTY_MANAGER
    #         employee_id = instance.get('property_manager')

    #         employee_obj = Employee.objects.filter(id=employee_id).first()
    #         employee_market = employee_obj.market
    #         employee_name = employee_obj.full_name

    #         sub_total_management_fee_of_quarter, records = functions.quaterly_management_fees(employee_type, employee_id, start_period, end_period)
    #         total_lost_fee_of_quarter, lost_property_records = functions.quarterly_lost_fee(employee_type, employee_id, start_period, end_period)
            
    #         total_management_fee_of_quarter = sub_total_management_fee_of_quarter - total_lost_fee_of_quarter

    #         quarterly_details = QuarterlyDetailsForPropertyManagerSerializer(records, many=True).data
    #         lost_property_details = LostPropertyDetailsSerializer(lost_property_records, many=True).data

    #         bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=employee_market)
    #         bonus_structure = ListBonusStructureDataSerializer(bonus_structure_objs, many=True).data

    #         details = {'quarterly_details' : quarterly_details, 'lost_property_details' : lost_property_details, 'bonus_structure' : bonus_structure, 'employee_name' : employee_name}

    #         data = {"total_management_fee_of_quarter" : float(total_management_fee_of_quarter), "details" : details}

    #     return data


class QuarterlyDetailsForRegionalDirectorSerializer(serializers.Serializer):
    """ SERIALIZER TO GET DIVISION MANAGER'S QUARTERLY MANAGEMENT DETAILS  """
    
    division_manager = serializers.SerializerMethodField()
    total_management_fee_of_quarter = serializers.SerializerMethodField()

    def get_division_manager(self, instance):
        name = Employee.objects.filter(id=instance.get('division_manager')).first()
        if name :
            return name.full_name
        return ""

    def get_total_management_fee_of_quarter(self, instance):
        quarter = self.context.get('quarter')
        year = self.context.get('year')

        employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee=instance.get('division_manager'), quarter=quarter, year=year).last()
        if employee_bonus_obj and employee_bonus_obj.total_quarterly_management_fee :
            total_management_fee_of_quarter = employee_bonus_obj.total_quarterly_management_fee

        else :    
            start_period = self.context.get('start_date')
            end_period = self.context.get('end_date')

            employee_type = keys.DIVISION_MANAGERS
            employee_id = instance.get('division_manager')

            sub_total_management_fee_of_quarter, records = functions.quaterly_management_fees(employee_type, employee_id, start_period, end_period)
            total_lost_fee_of_quarter, lost_property_records = functions.quarterly_lost_fee(employee_type, employee_id, start_period, end_period)
            
            total_management_fee_of_quarter = sub_total_management_fee_of_quarter - total_lost_fee_of_quarter

        return float(total_management_fee_of_quarter)
       

class LostPropertyDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET LOST PROPERTY DETAILS """

    property_name = serializers.SerializerMethodField()
    lost_date = serializers.SerializerMethodField()
    monthly_management_fee = serializers.SerializerMethodField()
    quarterly_lost_fee = serializers.SerializerMethodField()
    
    class Meta:
        model = LostProperty
        fields = ('property_name', 'lost_date', 'monthly_management_fee', 'quarterly_lost_fee')  

    def get_property_name(self, instance):
        return instance.property.name
    
    def get_lost_date(self, instance):
        return instance.date.strftime("%d/%m/%y")
    
    def get_monthly_management_fee(self, instance):
        return float(instance.monthly_fee)
    
    def get_quarterly_lost_fee(self, instance):
        return float(instance.monthly_fee * 3)
    

class PublishBonusDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO PUBLISH BONUS DETAILS """
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('total_quarterly_management_fee', 'total_bonus', 'bonus_details', 'is_published')  


class GetPropertyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PROPERTY DETAILS """

    monthly_management_fee = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = ('id', 'name', 'latitude', 'longitude', 'address', 'nick_name', 'property_count', 'monthly_management_fee')  

    def get_monthly_management_fee(self, instance):
        return instance._management_fee.monthly_fee    
    

class EditBonusDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO EDIT BONUS DETAILS """
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('total_quarterly_management_fee', 'total_bonus', 'bonus_details')  


class ListPropertiesLocationSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST ALL PROPERTY LOCATION """
    
    class Meta:
        model = Property
        fields = ('name', 'latitude', 'longitude')  


class ListPublishedBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST PUBLISHED BONUS """
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'employee', 'quarter', 'year', 'total_quarterly_management_fee', 'total_bonus', 'bonus_details')  


class DivisionManagerQuarterlyDetailSerializer(serializers.Serializer):
    """ SERIALIZER TO GET DIVISION MANAGER'S QUARTERLY MANAGEMENT DETAILS  """
    
    property_manager = serializers.SerializerMethodField()
    quarterly_management_fee = serializers.SerializerMethodField()
    
    def get_property_manager(self, instance):
        # name = Employee.objects.filter(id=instance.get('property_manager')).first()
        return instance.get('property_manager')

    def get_quarterly_management_fee(self, instance):
        quarter = self.context.get('quarter')
        year = self.context.get('year')
        division_manager = self.context.get('division_manager')

        employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee=instance.get('property_manager'), employee_type=keys.PROPERTY_MANAGER, division_manager=division_manager, quarter=quarter, year=year).first()
        if employee_bonus_obj and employee_bonus_obj.total_quarterly_management_fee :
            total_management_fee_of_quarter = employee_bonus_obj.total_quarterly_management_fee
        else :
            total_management_fee_of_quarter = 0

        return float(total_management_fee_of_quarter)
    


class ListReassignmentRequestSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST REASSIGNMENT REQUESTS """

    property_id = serializers.SerializerMethodField()
    property_name = serializers.SerializerMethodField()
    property_code = serializers.SerializerMethodField()
    current_property_manager = serializers.SerializerMethodField()
    monthly_management_fee = serializers.SerializerMethodField()
    suggested_property_manager = serializers.SerializerMethodField()
    address = serializers.SerializerMethodField()
    requested_by = serializers.SerializerMethodField()
    due_date = serializers.DateField(format="%d %b %y")
    
    class Meta:
        model = ReassignmentRequest
        fields = ('id', 'property_id', 'property_name', 'property_code', 'current_property_manager', 'monthly_management_fee', 'suggested_property_manager', 'address', 'requested_by', 'due_date', )  

    def get_property_id(self, instance):
        return instance.property.id   
    
    def get_property_name(self, instance):
        return instance.property.name   
    
    def get_property_code(self, instance):
        if instance.property.property_code :
            return instance.property.property_code
        return ""
    
    def get_current_property_manager(self, instance):
        queryset = PropertyAssignment.objects.filter(property=instance.property, active=True).first()
        if queryset :
            if queryset.property_manager :
                return queryset.property_manager.full_name
            return ""
        else :
            return ""
    
    def get_monthly_management_fee(self, instance):
        # if hasattr(instance.property, "_management_fee") :
        #     return instance.property._management_fee.monthly_fee    
        # return 0
        queryset = PropertyManagementFeeRecord.objects.filter(property=instance.property).last()
        if queryset :
            month = queryset.date.month

            fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__month=month).aggregate(total=Sum('monthly_fee'))['total'] or 0
            return fee 
        
        else :
            return 0
    
    def get_suggested_property_manager(self, instance):
        if instance.suggested_property_manager :
            return instance.suggested_property_manager.full_name 
        return ""
    
    def get_address(self, instance):
        if instance.property.address  :
            return instance.property.address 
        return ""
    
    def get_requested_by(self, instance):
        queryset = Employee.objects.filter(user=instance.requested_by).first()
        if queryset :
            return queryset.full_name
        return ""


class CreateReassignmentRequestSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE REASSIGNMENT REQUESTS """

    class Meta:
        model = ReassignmentRequest
        fields = ('property',)  


class PropertyInformationForReassignmentSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PROPERTY INFORMATION FOR REASSIGNMENT """

    property_id = serializers.SerializerMethodField()
    monthly_management_fee = serializers.SerializerMethodField()
    current_pm = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = ('property_id', 'name', 'address', 'monthly_management_fee', 'property_code', 'current_pm')  

    def get_property_id(self, instance):
        return instance.id 

    def get_monthly_management_fee(self, instance):
        return instance._management_fee.monthly_fee    
    
    def get_current_pm(self, instance):
        queryset = PropertyAssignment.objects.filter(property=instance, active=True).last()
        if queryset :
            if queryset.property_manager :
                return queryset.property_manager.full_name
            return ""
        return ""


class SuggestedPMInformationForReassignmentSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PROPERTY INFORMATION FOR REASSIGNMENT """

    salary_multiplier_details = serializers.SerializerMethodField()
    tenure = serializers.SerializerMethodField()
    total_properties = serializers.SerializerMethodField()
    distance_from_property = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('id', 'full_name', 'salary_multiplier_details', 'address', 'tenure', 'total_properties', 'distance_from_property')  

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
    
    def get_tenure(self, instance):
        if not instance.joining_date :
            return 'Less than one year'
        
        today = now().date()
        years = today.year - instance.joining_date.year
        months = today.month - instance.joining_date.month

        if years < 1 :
            return 'Less than one year'
        return f'{years} years, {months} months'
        
    def get_total_properties(self, instance):
        count = PropertyAssignment.objects.filter(property_manager=instance, active=True).count()
        return count
    
    def get_distance_from_property(self, instance):
        property = self.context.get('property')
        
        if instance.location and property.location :
            employee_location = instance.location.transform(3857, clone=True)
            property_location = property.location.transform(3857, clone=True)

            # distance = instance.location.distance(property.location) * 0.000621371  # Convert meters to miles
            distance = employee_location.distance(property_location) * 0.000621371  # Convert meters to miles
            return round(distance, 2) 
        return None


class GetReassignmentRequestSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE REASSIGNMENT REQUESTS """

    reassignment_request_id = serializers.SerializerMethodField()  
    property_information = serializers.SerializerMethodField()  
    suggested_pm_details = serializers.SerializerMethodField()  
    due_date = serializers.DateField(format="%d %b %y")
    requested_by = serializers.SerializerMethodField()  

    class Meta:
        model = ReassignmentRequest
        fields = ('reassignment_request_id', 'property_information', 'suggested_pm_details', 'reason', 'due_date', 'requested_by')  

    def get_reassignment_request_id(self, instance):
        return instance.id
    
    def get_property_information(self, instance):
        data = PropertyInformationForReassignmentSerializer(instance.property).data
        return data
    
    def get_suggested_pm_details(self, instance):
        if instance.suggested_property_manager :
            data = SuggestedPMInformationForReassignmentSerializer(instance.suggested_property_manager, context={'property':instance.property}).data
            return data
        return None
    
    def get_requested_by(self, instance):
        queryset = Employee.objects.filter(user=instance.requested_by).first()
        if queryset :
            return queryset.full_name
        return ""



class ListPropertiesForReassignmentSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST PROPERTIES FOR REASSIGNMENT """

    pending_request = serializers.SerializerMethodField()  
    
    class Meta:
        model = Property
        fields = ('id', 'name', 'property_code', 'pending_request')  

    def get_pending_request(self, instance):
        if ReassignmentRequest.objects.filter(property=instance, status=keys.PENDING).exists() :
            return True
        return False



class LostPropertySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET LOST PROPERTY DETAILS """

    property = serializers.SerializerMethodField()
    date_lost = serializers.SerializerMethodField()
    total_lost_fee = serializers.SerializerMethodField()
    
    class Meta:
        model = LostProperty
        fields = ('property', 'date_lost', 'monthly_fee', 'total_lost_fee')  

    def get_property(self, instance):
        return instance.property.id
    
    def get_date_lost(self, instance):
        return instance.date.strftime("%Y-%m-%d")
    
    def get_total_lost_fee(self, instance):
        return float(instance.monthly_fee * 3)
    

class PMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE PROPERTY MANAGER QUARTERLY DETAILS """
    
    class Meta:
        model = PropertyManagerQuarterlyDetails
        fields = ('property', 'month1', 'month2', 'month3', 'total_months', 'monthly_fee', )

    def create(self,validated_data):
        total_months = validated_data.get('total_months')
        monthly_fee = validated_data.get('monthly_fee')

        total_fee = total_months * monthly_fee
        total_fee = round(total_fee, 2)

        validated_data['total_fee'] = total_fee
        
        quarterly_detail_instance = PropertyManagerQuarterlyDetails.objects.create(**validated_data)

        return quarterly_detail_instance      

    
class PMLostPropertyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE PROPERTY MANAGER QUARTERLY DETAILS """
    
    class Meta:
        model = PropertyManagerLostPropertyDetails
        fields = ('property', 'date_lost', 'monthly_fee', 'total_lost_fee',)  

    
class DMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE PROPERTY MANAGER QUARTERLY DETAILS """
    
    class Meta:
        model = DivisionManagerQuarterlyDetails
        fields = ('property_manager', 'quarterly_management_fee')  


class GetDMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET DIVISION MANAGER QUARTERLY DETAILS """

    property_manager = serializers.SerializerMethodField()
    total_management_fee_of_quarter = serializers.SerializerMethodField()
    
    class Meta:
        model = DivisionManagerQuarterlyDetails
        fields = ('property_manager', 'total_management_fee_of_quarter')  

    def get_property_manager(self, instance):
        return instance.property_manager.full_name    
    
    def get_total_management_fee_of_quarter(self, instance):
        return instance.quarterly_management_fee 

    

class GetDivisionManagerBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET DIVISION PROPERTY DETAILS """

    quarter = serializers.SerializerMethodField()
    employee_name = serializers.SerializerMethodField()
    quarterly_details = serializers.SerializerMethodField()
    total_management_fee_for_quarter = serializers.SerializerMethodField()
    total_lost_fee_for_quarter = serializers.SerializerMethodField()
    annualized_lost_fee = serializers.SerializerMethodField()
    bonus_on_management_fees = serializers.SerializerMethodField()
    flat_bonus = serializers.SerializerMethodField()
    total_bonus = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('quarter', 'employee_name', 'quarterly_details', 'total_management_fee_for_quarter', 'total_lost_fee_for_quarter', 'annualized_lost_fee', 'bonus_on_management_fees', 'flat_bonus', 'total_bonus')  

    def get_quarter(self, instance):
        return instance.quarter
    
    def get_employee_name(self, instance):
        return instance.employee.full_name
    
    def get_quarterly_details(self, instance):
        # queryset = DivisionManagerQuarterlyDetails.objects.filter(bonus=instance)
        data = GetDMQuarterlyDetailSerializer(instance._division_quarterly_details, many=True).data
        return data
    
    def get_total_management_fee_for_quarter(self, instance):
        if instance.total_quarterly_management_fee :
            return instance.total_quarterly_management_fee
        return ""
    
    def get_total_lost_fee_for_quarter(self, instance):
        if instance.total_quarterly_lost_fee :
            return instance.total_quarterly_lost_fee
        return 0
    
    def get_annualized_lost_fee(self, instance):
        if instance.total_quarterly_lost_fee :
            return (instance.total_quarterly_lost_fee * 4)
        return 0
    
    def get_bonus_on_management_fees(self, instance):
        if instance.employee.job_type == keys.PORTFOLIO :
            flat_bonus = 500
            return (instance.total_bonus - flat_bonus)
        else :
            flat_bonus = 1500 
            return (instance.total_bonus - flat_bonus)
    
    def get_flat_bonus(self, instance):
        if instance.employee.job_type == keys.PORTFOLIO :
            flat_bonus = 500
            return flat_bonus
        else :
            flat_bonus = 1500 
            return flat_bonus
    
    def get_total_bonus(self, instance):
        if instance.total_bonus :
            return instance.total_bonus
        else :
            return 0
    


class GetPMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PROPERTY MANAGER QUARTERLY DETAILS """

    property_name = serializers.SerializerMethodField()
    month_1 = serializers.SerializerMethodField()
    month_2 = serializers.SerializerMethodField()
    month_3 = serializers.SerializerMethodField()
    
    class Meta:
        model = PropertyManagerQuarterlyDetails
        fields = ('property_name', 'month_1', 'month_2', 'month_3', 'total_months', 'monthly_fee', 'total_fee')

    def get_property_name(self, instance):
        return instance.property.name   
     
    def get_month_1(self, instance):
        return instance.month1    
    
    def get_month_2(self, instance):
        return instance.month2
       
    def get_month_3(self, instance):
        return instance.month3   


class GetPMLostPropertyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE PROPERTY MANAGER QUARTERLY DETAILS """

    property_name = serializers.SerializerMethodField()
    
    class Meta:
        model = PropertyManagerLostPropertyDetails
        fields = ('property_name', 'date_lost', 'monthly_fee', 'total_lost_fee')  

    def get_property_name(self, instance):
        return instance.property.name       


class GetPropertyManagerBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PROPERTY MANAGER DETAILS """

    quarter = serializers.SerializerMethodField()
    employee_name = serializers.SerializerMethodField()
    quarterly_details = serializers.SerializerMethodField()
    # sub_total_management_fee = serializers.SerializerMethodField()
    lost_property_details = serializers.SerializerMethodField()
    total_lost_fee_for_quarter = serializers.SerializerMethodField()
    total_management_fee_for_quarter = serializers.SerializerMethodField()
    annualized_management_fee = serializers.SerializerMethodField()
    total_bonus = serializers.SerializerMethodField()
    bonus_structure = serializers.SerializerMethodField()
    

    class Meta:
        model = EmployeeBonusDetails
        fields = ('quarter', 'employee_name', 'quarterly_details', 'sub_total_management_fee', 'lost_property_details', 'total_lost_fee_for_quarter', 'total_management_fee_for_quarter', 'annualized_management_fee', 'total_bonus', 'bonus_structure')  

    def get_quarter(self, instance):
        return instance.quarter

    def get_employee_name(self, instance):
        return instance.employee.full_name
    
    def get_quarterly_details(self, instance):
        data = GetPMQuarterlyDetailSerializer(instance._quarterly_details, many=True).data
        return data 
    
    def get_lost_property_details(self, instance):
        data = GetPMLostPropertyDetailSerializer(instance._lost_property_details, many=True).data
        return data 
    
    def get_total_lost_fee_for_quarter(self, instance):
        if instance.total_quarterly_lost_fee :
            return instance.total_quarterly_lost_fee
        return 0
    
    def get_total_management_fee_for_quarter(self, instance):
        if instance.total_quarterly_management_fee :
            return instance.total_quarterly_management_fee
        return "" 
    
    def get_annualized_management_fee(self, instance):
        if instance.total_quarterly_management_fee :
            return (instance.total_quarterly_management_fee * 4)
        return "" 
    
    def get_total_bonus(self, instance):
        if instance.total_bonus :
            return instance.total_bonus
        return "" 
    
    def get_bonus_structure(self, instance):
        bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=instance.employee.market)
        bonus_structure = ListBonusStructureDataSerializer(bonus_structure_objs, many=True).data
        return bonus_structure
    


class GetDivisionBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET LOST PROPERTY DETAILS """

    division_manager = serializers.SerializerMethodField()
    property_manager = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('division_manager', 'property_manager', )  

    def get_division_manager(self, instance):
        data = GetDivisionManagerBonusSerializer(instance).data
        return data
    
    def get_property_manager(self, instance):
        queryset = EmployeeBonusDetails.objects.filter(employee_type=keys.PROPERTY_MANAGER, division_manager=instance.employee, quarter=instance.quarter, year=instance.year)
        data = GetPropertyManagerBonusSerializer(queryset, many=True).data
        return data
    


class RegionalDirectorQuarterlyDetailSerializer(serializers.Serializer):
    """ SERIALIZER TO GET DIVISION MANAGER'S QUARTERLY MANAGEMENT DETAILS  """
    
    division_manager = serializers.SerializerMethodField()
    quarterly_management_fee = serializers.SerializerMethodField()

    def get_division_manager(self, instance):
        return instance.get('division_manager')

    def get_quarterly_management_fee(self, instance):
        quarter = self.context.get('quarter')
        year = self.context.get('year')

        employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee=instance.get('division_manager'), employee_type=keys.DIVISION_MANAGERS, quarter=quarter, year=year).first()
        if employee_bonus_obj and employee_bonus_obj.total_quarterly_management_fee :
            quarterly_management_fee = employee_bonus_obj.total_quarterly_management_fee
        else :
            quarterly_management_fee = 0   

        return quarterly_management_fee     
    

class RDQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE REGIONAL DIRECTOR QUARTERLY DETAILS """
    
    class Meta:
        model = RegionalDirectorQuarterlyDetails
        fields = ('division_manager', 'quarterly_management_fee')      



class GetRDQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET REGIONAL MANAGER QUARTERLY DETAILS """

    division_manager = serializers.SerializerMethodField()
    total_management_fee_of_quarter = serializers.SerializerMethodField()
    
    class Meta:
        model = RegionalDirectorQuarterlyDetails
        fields = ('division_manager', 'total_management_fee_of_quarter')  

    def get_division_manager(self, instance):
        return instance.division_manager.full_name    
    
    def get_total_management_fee_of_quarter(self, instance):
        return instance.quarterly_management_fee 


class GetRegionalDirectorBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET REGIONAL DIRECTOR BONUS """

    quarter = serializers.SerializerMethodField()
    employee_name = serializers.SerializerMethodField()
    quarterly_details = serializers.SerializerMethodField()
    total_management_fee_for_quarter = serializers.SerializerMethodField()
    bonus_on_management_fees = serializers.SerializerMethodField()
    total_bonus = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('quarter', 'employee_name', 'quarterly_details', 'total_management_fee_for_quarter', 'bonus_on_management_fees', 'total_bonus')  

    def get_quarter(self, instance):
        return instance.quarter
    
    def get_employee_name(self, instance):
        return instance.employee.full_name
    
    def get_quarterly_details(self, instance):
        # queryset = DivisionManagerQuarterlyDetails.objects.filter(bonus=instance)
        data = GetRDQuarterlyDetailSerializer(instance._regional_quarterly_details, many=True).data
        return data
    
    def get_total_management_fee_for_quarter(self, instance):
        if instance.total_quarterly_management_fee :
            return instance.total_quarterly_management_fee
        return ""

    def get_bonus_on_management_fees(self, instance):
        return instance.total_bonus
    
    def get_total_bonus(self, instance):
        return instance.total_bonus
    


class ListDivisionManagerBonusHistorySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST DIVISION MANAGER BONUS HISTORY """

    outstanding_pm_approvals = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'quarter', 'year', 'description', 'pm_approve_by_date', 'dm_approve_by_date', 'bonus_payout_date', 'outstanding_pm_approvals', 'status')  

    def get_outstanding_pm_approvals(self, instance):
        count = DivisionManagerQuarterlyDetails.objects.filter(bonus=instance, status__in=[keys.PM_REVIEW_PENDING, keys.PM_DISPUTE_PENDING, keys.DM_DISPUTE_PENDING]).count()
        return count
    
    def get_status(self, instance):
        status = instance.status

        if status == keys.PM_APPROVAL_PENDING:
            return {'status':status,'bg_color':'#FFEDDB','text_color':'#F77F00'}
    
        elif status == keys.DM_APPROVAL_PENDING:
            return {'status':status,'bg_color':'#FEE7D5','text_color':'#D76F01'}
    
        elif status == keys.DISPUTE_PENDING:
            return {'status':status,'bg_color':'#FFEDED','text_color':'#F32D30'}
    
        elif status == keys.DISPUTE_RESOLVED_PENDING_DM_APPROVAL:
            return {'status':status,'bg_color':'#FFEDF1','text_color':'#9D6873'}
        
        elif status == keys.DM_APPROVED:
            return {'status':status,'bg_color':'#D9E9FF','text_color':'#165778'}
    
        elif status == keys.PAYMENT_PROCESSING:
            return {'status':status,'bg_color':'#FFE0BD','text_color':'#784A16'}
    
        elif status == keys.PAID:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}



class ViewDMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET DIVISION MANAGER QUARTERLY DETAILS """

    property_manager = serializers.SerializerMethodField()
    property_manager_id = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = DivisionManagerQuarterlyDetails
        fields = ('id', 'property_manager', 'property_manager_id', 'quarterly_management_fee', 'status')  

    def get_property_manager(self, instance):
        return instance.property_manager.full_name    
    
    def get_property_manager_id(self, instance):
        return instance.property_manager.id    
    
    def get_status(self, instance):
        status = instance.status

        if status == keys.PM_REVIEW_PENDING:
            return {'status':status,'bg_color':'#FFEDDB','text_color':'#F77F00'}
    
        elif status == keys.PM_APPROVED:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}
    
        elif status == keys.PM_DISPUTE_PENDING:
            return {'status':status,'bg_color':'#FFEDED','text_color':'#F32D30'}
    
        elif status == keys.DM_DISPUTE_PENDING:
            return {'status':status,'bg_color':'#FFEDED','text_color':'#F32D30'}
    
        elif status == keys.DM_APPROVED:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}
        
        elif status == keys.DISPUTE_RESOLVED_PENDING_APPROVAL:
            return {'status':status,'bg_color':'#FFEDF1','text_color':'#9D6873'}


class ViewDivisionManagerBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO VIEW DIVISION MANAGER BONUS """

    division_manager = serializers.SerializerMethodField()
    division_manager_id = serializers.SerializerMethodField()
    quarterly_details = serializers.SerializerMethodField()
    quarterly_adjustment_details = serializers.SerializerMethodField()
    bonus_on_management_fees = serializers.SerializerMethodField()
    flat_bonus = serializers.SerializerMethodField()
    total_bonus = serializers.SerializerMethodField()
    quarterly_bonus_adjustment = serializers.SerializerMethodField()
    total_bonus_after_adjustment = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'division_manager', 'division_manager_id', 'quarter', 'year', 'quarterly_details', 'quarterly_adjustment_details', 'total_quarterly_management_fee', 'bonus_on_management_fees', 'flat_bonus', 'total_bonus', 'quarterly_bonus_adjustment', 'total_bonus_after_adjustment')  

    def get_division_manager(self, instance):
        return instance.employee.full_name
    
    def get_division_manager_id(self, instance):
        return instance.employee.id
    
    def get_quarterly_details(self, instance):
        queryset = DivisionManagerQuarterlyDetails.objects.filter(bonus=instance)
        data = ViewDMQuarterlyDetailSerializer(queryset, many=True).data
        return data
    
    def get_quarterly_adjustment_details(self, instance):
        amount = 0
        reason = ""

        data = {"amount" : amount, "reason" : reason}

        return data
    
    def get_bonus_on_management_fees(self, instance):
        if instance.employee.job_type == keys.PORTFOLIO :
            flat_bonus = 500
            return (instance.total_bonus - flat_bonus)
        else :
            flat_bonus = 1500 
            return (instance.total_bonus - flat_bonus)
    
    def get_flat_bonus(self, instance):
        if instance.employee.job_type == keys.PORTFOLIO :
            flat_bonus = 500
            return flat_bonus
        else :
            flat_bonus = 1500 
            return flat_bonus
    
    def get_total_bonus(self, instance):
        if instance.total_bonus :
            return instance.total_bonus
        else :
            return 0
        
    def get_quarterly_bonus_adjustment(self, instance):
        return 0
        
    def get_total_bonus_after_adjustment(self, instance):
        return 0



class ViewPMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO view PROPERTY MANAGER QUARTERLY DETAILS """

    property_name = serializers.SerializerMethodField()
    month_1 = serializers.SerializerMethodField()
    month_2 = serializers.SerializerMethodField()
    month_3 = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = PropertyManagerQuarterlyDetails
        fields = ('id', 'property_name', 'month_1', 'month_2', 'month_3', 'total_months', 'monthly_fee', 'total_fee', 'status')

    def get_property_name(self, instance):
        return instance.property.name   
     
    def get_month_1(self, instance):
        return instance.month1    
    
    def get_month_2(self, instance):
        return instance.month2
       
    def get_month_3(self, instance):
        return instance.month3   
    
    def get_status(self, instance):
        status = instance.status

        if status == keys.PENDING:
            return {'status':status,'bg_color':'#FFEDDB','text_color':'#F77F00'}
    
        elif status == keys.DISPUTED:
            return {'status':status,'bg_color':'#FFEDED','text_color':'#F32D30'}
    
        elif status == keys.APPROVED:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}
    
        elif status == keys.APPROVED_DISPUTE_OVERRIDE:
            return {'status':status,'bg_color':'#B6F6CC','text_color':'#007E2A'}
    
        elif status == keys.APPROVED_DISPUTE_RESOLVED:
            return {'status':status,'bg_color':'#B6F6CC','text_color':'#007E2A'}
        


class ViewPropertyManagerBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO VIEW PROPERTY MANAGER BONUS """

    property_manager = serializers.SerializerMethodField()
    property_manager_id = serializers.SerializerMethodField()
    quarterly_details = serializers.SerializerMethodField()
    quarterly_adjustment_details = serializers.SerializerMethodField()
    lost_property_details = serializers.SerializerMethodField()
    annualized_management_fee = serializers.SerializerMethodField()
    quarterly_bonus_adjustment = serializers.SerializerMethodField()
    total_bonus_after_adjustment = serializers.SerializerMethodField()
    bonus_structure = serializers.SerializerMethodField()
    
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'property_manager', 'property_manager_id', 'quarter', 'year', 'quarterly_details', 'sub_total_management_fee', 'quarterly_adjustment_details', 'lost_property_details', 'total_quarterly_lost_fee', 'total_quarterly_management_fee', 'annualized_management_fee', 'total_bonus', 'quarterly_bonus_adjustment', 'total_bonus_after_adjustment', 'bonus_structure')  

    def get_property_manager(self, instance):
        return instance.employee.full_name
    
    def get_property_manager_id(self, instance):
        return instance.employee.id
    
    def get_quarterly_details(self, instance):
        queryset = PropertyManagerQuarterlyDetails.objects.filter(bonus=instance)
        data = ViewPMQuarterlyDetailSerializer(queryset, many=True).data
        return data
    
    def get_quarterly_adjustment_details(self, instance):
        amount = 0
        reason = ""

        data = {"amount" : amount, "reason" : reason}

        return data
    
    def get_lost_property_details(self, instance):
        data = GetPMLostPropertyDetailSerializer(instance._lost_property_details, many=True).data
        return data 
    
    def get_annualized_management_fee(self, instance):
        if instance.total_quarterly_management_fee :
            return (instance.total_quarterly_management_fee * 4)
        return "" 
    
    def get_quarterly_bonus_adjustment(self, instance):
        return 0
        
    def get_total_bonus_after_adjustment(self, instance):
        return 0
    
    def get_bonus_structure(self, instance):
        bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=instance.employee.market)
        bonus_structure = ListBonusStructureDataSerializer(bonus_structure_objs, many=True).data
        return bonus_structure



class ListPropertyManagerBonusHistorySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST PROPERTY MANAGER BONUS HISTORY """

    status = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'division_manager', 'quarter', 'year', 'description', 'pm_approve_by_date', 'bonus_payout_date', 'status')  

    
    def get_status(self, instance):
        status = instance.status

        if status == keys.PM_APPROVAL_PENDING:
            return {'status':status,'bg_color':'#FFEDDB','text_color':'#F77F00'}
    
        elif status == keys.DM_APPROVAL_PENDING:
            return {'status':status,'bg_color':'#FEE7D5','text_color':'#D76F01'}
    
        elif status == keys.DISPUTE_PENDING:
            return {'status':status,'bg_color':'#FFEDED','text_color':'#F32D30'}
    
        elif status == keys.DISPUTE_RESOLVED_PENDING_DM_APPROVAL:
            return {'status':status,'bg_color':'#FFEDF1','text_color':'#9D6873'}
        
        elif status == keys.DM_APPROVED:
            return {'status':status,'bg_color':'#D9E9FF','text_color':'#165778'}
    
        elif status == keys.PAYMENT_PROCESSING:
            return {'status':status,'bg_color':'#FFE0BD','text_color':'#784A16'}
    
        elif status == keys.PAID:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}



class ListRegionalManagerBonusHistorySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST REGIONAL MANAGER BONUS HISTORY """

    status = serializers.SerializerMethodField()
    outstanding_dm_approvals = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'quarter', 'year', 'description', 'rm_approve_by_date', 'bonus_payout_date', 'outstanding_dm_approvals', 'status')  

    
    def get_outstanding_dm_approvals(self, instance):
        count = RegionalDirectorQuarterlyDetails.objects.filter(bonus=instance, status=keys.PENDING_APPROVAL).count()
        return count
    
    def get_status(self, instance):
        status = instance.status
    
        if status == keys.DM_APPROVAL_PENDING:
            return {'status':status,'bg_color':'#FFEDDB','text_color':'#F77F00'}
    
        elif status == keys.RM_APPROVAL_PENDING:
            return {'status':status,'bg_color':'#FFEDF1','text_color':'#9D6873'}
        
        elif status == keys.RM_APPROVED:
            return {'status':status,'bg_color':'#D9E9FF','text_color':'#165778'}

        elif status == keys.PAYMENT_PROCESSING:
            return {'status':status,'bg_color':'#FFE0BD','text_color':'#784A16'}
    
        elif status == keys.PAID:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}


class ViewRMQuarterlyDetailSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET REGIONAL MANAGER QUARTERLY DETAILS """

    division_manager = serializers.SerializerMethodField()
    division_manager_id = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = RegionalDirectorQuarterlyDetails
        fields = ('division_manager', 'division_manager_id', 'quarterly_management_fee', 'status')  

    def get_division_manager(self, instance):
        return instance.division_manager.full_name    
    
    def get_division_manager_id(self, instance):
        return instance.division_manager.id    
    
    def get_status(self, instance):
        status = instance.status
    
        if status == keys.PENDING_APPROVAL:
            return {'status':status,'bg_color':'#FFEDDB','text_color':'#F77F00'}
    
        elif status == keys.APPROVED:
            return {'status':status,'bg_color':'#D9FFE6','text_color':'#167837'}
        

class ViewRegionalManagerBonusSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO VIEW REGIONAL MANAGER BONUS """

    regional_manager = serializers.SerializerMethodField()
    regional_manager_id = serializers.SerializerMethodField()
    quarterly_details = serializers.SerializerMethodField()
    quarterly_adjustment_details = serializers.SerializerMethodField()
    total_bonus = serializers.SerializerMethodField()
    quarterly_bonus_adjustment = serializers.SerializerMethodField()
    total_bonus_after_adjustment = serializers.SerializerMethodField()
    
    class Meta:
        model = EmployeeBonusDetails
        fields = ('id', 'regional_manager', 'regional_manager_id', 'quarter', 'year', 'quarterly_details', 'quarterly_adjustment_details', 'total_quarterly_management_fee', 'total_bonus', 'quarterly_bonus_adjustment', 'total_bonus_after_adjustment')  

    def get_regional_manager(self, instance):
        return instance.employee.full_name
    
    def get_regional_manager_id(self, instance):
        return instance.employee.id
    
    def get_quarterly_details(self, instance):
        queryset = RegionalDirectorQuarterlyDetails.objects.filter(bonus=instance)
        data = ViewRMQuarterlyDetailSerializer(queryset, many=True).data
        return data
    
    def get_quarterly_adjustment_details(self, instance):
        amount = 0
        reason = ""

        data = {"amount" : amount, "reason" : reason}

        return data
 
    def get_total_bonus(self, instance):
        if instance.total_bonus :
            return instance.total_bonus
        else :
            return 0
        
    def get_quarterly_bonus_adjustment(self, instance):
        return 0
        
    def get_total_bonus_after_adjustment(self, instance):
        return 0
    


class ListPropertiesManagedMonthlyTrendSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET REGIONAL MANAGER QUARTERLY DETAILS """

    month_year = serializers.SerializerMethodField()
    
    class Meta:
        model = PropertyManagedMonthlyReport
        fields = ('month_year', 'total_managed',)  

    def get_month_year(self, instance):
        month = calendar.month_abbr[instance.month]    
        year = str(instance.year)

        data = month + " " + year
        return data


class List(serializers.ModelSerializer):
    """ SERIALIZER TO GET REGIONAL MANAGER QUARTERLY DETAILS """
    
    class Meta:
        model = PropertyManagedMonthlyReport
        fields = ('month', 'year', 'new_properties', 'lost_properties', 'total_managed',)  

    def get_month_year(self, instance):
        month = calendar.month_abbr[instance.month]    
        year = str(instance.year)

        data = month + " " + year
        return data


class ListDivisionMultipliersSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST DIVISION MULTIPLIERS (MULTIPLIER BY MANAGERS) """

    property_manager = serializers.SerializerMethodField()
    color = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('property_manager', 'salary_multiplier', 'color')

    def get_property_manager(self, instance):
        return instance.full_name.split()[0]
    
    def get_color(self, instance):
        if instance.salary_multiplier >= 2.3 :
            return '#62B239'
        elif 1.8 < instance.salary_multiplier < 2.3 :
            return '#E7AC22'
        else :
            return '#E33535'



class ListPropertiesByManagerSerializer(serializers.Serializer):
    """ SERIALIZER TO LIST TOTAL PROPERTIES MANAGED BY PM  """
    
    property_manager = serializers.SerializerMethodField()
    total_properties = serializers.SerializerMethodField()
    
    def get_property_manager(self, instance):
        employee_obj = Employee.objects.filter(id=instance.get('property_manager')).first()
        return employee_obj.full_name.split()[0]
    
    def get_total_properties(self, instance):
        division_properties = self.context.get('division_properties')
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property__in=division_properties, property_manager=instance.get('property_manager'), active=True).filter(Q(division_manager=division_manager_id) | Q(division_manager=None)).values('property').distinct()
        total_count = properties.count()
        return total_count



class ListDivisionRevenueBreakdownSerializer(serializers.Serializer):
    """ SERIALIZER TO LIST DIVISION REVENUE BY PERCENTAGE  """
    
    property_manager = serializers.SerializerMethodField()
    revenue = serializers.SerializerMethodField()
    
    def get_property_manager(self, instance):
        employee_obj = Employee.objects.filter(id=instance.get('property_manager')).first()
        return employee_obj.full_name.split()[0]
    
    def get_revenue(self, instance):
        division_properties = self.context.get('division_properties')
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property__in=division_properties, property_manager=instance.get('property_manager'), active=True).filter(Q(division_manager=division_manager_id) | Q(division_manager=None)).values('property').distinct()

        today = timezone.now()
        current_month = today.month
        current_year = today.year

        total_fee = PropertyManagementFeeRecord.objects.filter(property__in=properties, date__year=current_year, date__month=current_month).aggregate(total=Sum('monthly_fee'))['total'] or 0
        if total_fee == 0 :
            total_fee = PropertyManagementFeeRecord.objects.filter(property__in=properties, date__year=current_year, date__month=3).aggregate(total=Sum('monthly_fee'))['total'] or 0

        revenue = total_fee * 12

        return revenue



class ListYearlyFeesByManagerSerializer(serializers.Serializer):
    """ SERIALIZER TO LIST YEARLY FEES BY MANAGER """

    property_manager = serializers.SerializerMethodField()
    yearly_fees = serializers.SerializerMethodField()
    

    def get_property_manager(self, instance):
        employee_obj = Employee.objects.filter(id=instance.get('property_manager')).first()
        return employee_obj.full_name.split()[0]
    
    def get_yearly_fees(self, instance):
        division_properties = self.context.get('division_properties')
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property__in=division_properties, property_manager=instance.get('property_manager'), active=True).filter(Q(division_manager=division_manager_id) | Q(division_manager=None)).values('property').distinct()
       
        today = timezone.now()
        current_month = today.month
        current_year = today.year

        total_fee = PropertyManagementFeeRecord.objects.filter(property__in=properties, date__year=current_year, date__month=current_month).aggregate(total=Sum('monthly_fee'))['total'] or 0
        if total_fee == 0 :
            total_fee = PropertyManagementFeeRecord.objects.filter(property__in=properties, date__year=current_year, date__month=3).aggregate(total=Sum('monthly_fee'))['total'] or 0

        return total_fee * 12


class CreateDisputeSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE DISPUTES """
    
    class Meta:
        model = Dispute
        fields = ('quarterly_detail', 'reason',) 


class ViewDisputeReasonSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO VIEW DISPUTE REASON """

    duspute_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Dispute
        fields = ('duspute_id', 'reason', 'overridden_reason')  

    def get_duspute_id(self, instance):
        return instance.id
    


class ListCompletedReassignmentSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST COMPLETED REASSIGNMENT REQUESTS """

    property_id = serializers.SerializerMethodField()
    property_name = serializers.SerializerMethodField()
    property_code = serializers.SerializerMethodField()
    assigned_property_manager = serializers.SerializerMethodField()
    monthly_management_fee = serializers.SerializerMethodField()
    address = serializers.SerializerMethodField()
    requested_by = serializers.SerializerMethodField()
    due_date = serializers.DateField(format="%d %b %y")
    
    class Meta:
        model = ReassignmentRequest
        fields = ('id', 'property_id', 'property_name', 'property_code', 'assigned_property_manager', 'monthly_management_fee', 'address', 'requested_by', 'due_date', )  

    def get_property_id(self, instance):
        return instance.property.id   
    
    def get_property_name(self, instance):
        return instance.property.name   
    
    def get_property_code(self, instance):
        if instance.property.property_code :
            return instance.property.property_code
        return ""
    
    def get_assigned_property_manager(self, instance):
        if instance.assigned_property_manager :
            return instance.assigned_property_manager.full_name 
        return ""
    
    def get_monthly_management_fee(self, instance):
        queryset = PropertyManagementFeeRecord.objects.filter(property=instance.property).last()
        if queryset :
            month = queryset.date.month
            year = queryset.date.year

            fee = PropertyManagementFeeRecord.objects.filter(property=instance.property, date__year=year, date__month=month).aggregate(total=Sum('monthly_fee'))['total'] or 0
            return fee 
        
        else :
            return 0

    
    def get_address(self, instance):
        if instance.property.address  :
            return instance.property.address 
        return ""
    
    def get_requested_by(self, instance):
        queryset = Employee.objects.filter(user=instance.requested_by).first()
        if queryset :
            return queryset.full_name
        return ""


class AssignPropertyManagerSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO ASSIGN PROPERTY MANAGER """

    class Meta:
        model = ReassignmentRequest
        fields = ('assigned_property_manager', 'status', )  



class ListPMPerformanceDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST PROPERTY MANAGER PERFORMANCE DETAILS """

    property_manager = serializers.SerializerMethodField()
    total_properties = serializers.SerializerMethodField()
    monthly_fees = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('property_manager', 'salary_multiplier', 'total_properties', 'monthly_fees', 'status')

    def get_property_manager(self, instance):
        return instance.full_name.split()[0]
    
    def get_total_properties(self, instance):
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property_manager=instance, division_manager=division_manager_id, active=True).values('property').distinct()
        total_count = properties.count()
        return total_count
    
    def get_monthly_fees(self, instance):
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property_manager=instance, division_manager=division_manager_id, active=True).values('property').distinct()
        
        latest_date_subquery = PropertyManagementFeeRecord.objects.filter(
        property=OuterRef('property')
        ).order_by('-date').values('date')[:1]

        
        monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0
    
        return monthly_fees
    
    def get_status(self, instance):
        if instance.salary_multiplier < 2.1 :
            return {'status': 'Underutilized', 'bg_color':'#E3F0F1', 'text_color':'#147F87'}
        elif  2.6 > instance.salary_multiplier >= 2.1 :
            return {'status': 'Normal', 'bg_color':'#FFEDDB', 'text_color':'#F77F00'}
        else :
            return {'status': 'Overburdened', 'bg_color':'#FAE3E3', 'text_color':'#D8181B'}



class ListPMLocationUnderDMSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PROPERTY MANAGER LOCATIONS UNDER DM """

    property_manager_id = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('property_manager_id', 'latitude', 'longitude',)

    def get_property_manager_id(self, instance):
        return instance.id



class GetPMDetailsForMapSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET PM DETAILS FOR MAP"""

    total_associations = serializers.SerializerMethodField()
    avg_distance_from_association = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('full_name', 'total_associations', 'avg_distance_from_association')  

    def get_total_associations(self, instance):
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property_manager=instance, division_manager=division_manager_id, active=True).values('property').distinct()
        total_count = properties.count()
        return total_count
    
    def get_avg_distance_from_association(self, instance):
        division_manager_id = self.context.get('division_manager_id')

        properties = PropertyAssignment.objects.filter(property_manager=instance, division_manager=division_manager_id, active=True).values('property').distinct()

        property_queryset = Property.objects.annotate(id__in=properties, distance=Distance('location', instance.location) * 0.000621371)
        avg_distance = property_queryset.aggregate(Avg('distance'))['distance__avg']
        avg_distance = round(avg_distance, 2)

        return avg_distance
    


class ListAssociationsLocationUnderPMSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST ASSOCIATIONS LOCATION UNDER DM """
    
    class Meta:
        model = Property
        fields = ('id', 'latitude', 'longitude',)


class ListAssociationsUnderPMSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST ASSOCIATIONS LOCATION UNDER DM """

    no_of_properties = serializers.SerializerMethodField()
    fees = serializers.SerializerMethodField()
    distance = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = ('name', 'no_of_properties', 'fees', 'distance')

    def get_no_of_properties(self, instance):
        return instance.property_count
    
    def get_fees(self, instance):
        queryset = PropertyManagementFeeRecord.objects.filter(property=instance).last()
        if queryset :
            month = queryset.date.month
            year = queryset.date.year

            monthly_fees = PropertyManagementFeeRecord.objects.filter(property=instance, date__year=year, date__month=month).aggregate(total=Sum('monthly_fee'))['total'] or 0
        
        else :
            monthly_fees = 0

        annual_fees = monthly_fees * 12

        data = {"monthly_fees" : monthly_fees, "annual_fees" : annual_fees}    
        
        return data
    
    def get_distance(self, instance) :
        employee_obj = self.context.get('employee_obj')

        distance_obj = Property.objects.filter(id=instance.id).annotate(distance_to_manager=Distance('location', employee_obj.location) * 0.000621371).values('distance_to_manager').first()
        if distance_obj and distance_obj['distance_to_manager'] is not None:
            distance = distance_obj['distance_to_manager']
            distance = round(distance, 2)
            return distance
        else :
            return 0
        


class GetAssociationDetailsForMapSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET ASSOCIATION DETAILS FOR MAP"""

    no_of_properties = serializers.SerializerMethodField()
    distance = serializers.SerializerMethodField()
    current_drives = serializers.SerializerMethodField()
    
    class Meta:
        model = Property
        fields = ('name', 'no_of_properties', 'distance', 'current_drives')  

    def get_no_of_properties(self, instance):
        return instance.property_count
    
    def get_distance(self, instance):
        employee_obj = self.context.get('employee_obj')

        distance_obj = Property.objects.filter(id=instance.id).annotate(distance_to_manager=Distance('location', employee_obj.location) * 0.000621371).values('distance_to_manager').first()
        if distance_obj and distance_obj['distance_to_manager'] is not None:
            distance = distance_obj['distance_to_manager']
            distance = round(distance, 2)
            return distance
        else :
            return 0
        
    def get_current_drives(self, instance):
        cma_servicve = ContractService()
        details = cma_servicve.get_current_drives(instance.property_code)

        if details :

            visit_frequency = details.get('visit_frequency')
            number_of_property_visits = details.get('number_of_property_visits')

            if number_of_property_visits == 0 :
                data = "No Drives"
            else :
                if visit_frequency == "annually" :
                    data = f'{number_of_property_visits} per year'
                else :
                    data = f'{number_of_property_visits} per {visit_frequency[:-2]}' 

            return data        
        
        else :
            return "No Drives"



class ListDMUnderRMSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET DIVISION MANAGER LIST UNDER RM """

    market = serializers.SerializerMethodField()
    
    class Meta:
        model = Employee
        fields = ('full_name', 'market',)

    def get_market(self, instance):
        return instance.market.name
    

class ListDivisionPerformanceMatrixSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST DIVISION PERFORMANCE MATRIX """

    division = serializers.SerializerMethodField()
    properties_and_fees = serializers.SerializerMethodField()
    
    class Meta:
        model = MasterDivision
        fields = ('division', 'properties_and_fees',)

    def get_division(self, instance):
        return instance.name
    
    def get_properties_and_fees(self, instance):
        regional_manager_id = self.context.get('regional_manager_id')

        properties = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True, property__market=instance).values('property').distinct()
        
        latest_date_subquery = PropertyManagementFeeRecord.objects.filter(
        property=OuterRef('property')
        ).order_by('-date').values('date')[:1]

        
        monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        data = {"no_of_properties" : properties.count(), "monthly_fees" : monthly_fees}

        return data



class ListRegionWiseFeeGenerationSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST REGION WISE FEE GENERATION """

    fee_data = serializers.SerializerMethodField()
    
    class Meta:
        model = MasterDivision
        fields = ('name', 'fee_data',)

    def get_fee_data(self, instance):
        regional_manager_id = self.context.get('regional_manager_id')
        year = int(self.context.get('year'))

        months_dict = {1 : "JAN", 2 : "FEB", 3 : "MAR", 4 : "APR", 5 : "MAY", 6 : "JUN", 7 : "JUL", 8 : "AUG", 9 : "SEP", 10 : "OCT", 11 : "NOV", 12 : "DEC"}

        latest_date_subquery = PropertyManagementFeeRecord.objects.filter(
        property=OuterRef('property')
        ).order_by('-date').values('date')[:1]

        current_date = timezone.now()
        current_month = current_date.month

        if year == current_date.year:
            months_to_calculate = range(1, current_month + 1)
        else:
            months_to_calculate = range(1, 13)

        list = []

        for month in months_to_calculate :

            start_of_month = date(year, month, 1)
            end_of_month = date(year, month, 1).replace(day=28) + timedelta(days=4)  # Next month and subtract days
            end_of_month = end_of_month - timedelta(days=end_of_month.day)

            properties = PropertyAssignment.objects.filter(regional_director=regional_manager_id, property__market=instance, start_date__lte=end_of_month).filter(Q(end_date__gte=start_of_month,) | Q(end_date__isnull=True)).values('property').distinct()
        
            monthly_fees = PropertyManagementFeeRecord.objects.filter(
            property__in=properties
            ).annotate(
                latest_date_for_property=Subquery(latest_date_subquery)
            ).filter(
                date__year=Extract('latest_date_for_property', 'year'),
                date__month=Extract('latest_date_for_property', 'month')
            ).aggregate(total=Sum('monthly_fee'))['total'] or 0

            data = {"month" : months_dict.get(month), "monthly_fees" : monthly_fees}
            list.append(data)

        return list    
    

class ListDivisionGrowthRateSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST REGION WISE FEE GENERATION """

    growth_rate = serializers.SerializerMethodField()
    
    class Meta:
        model = MasterDivision
        fields = ('name', 'growth_rate',)

    def get_growth_rate(self, instance):
        regional_manager_id = self.context.get('regional_manager_id')
        
        queryset = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True)
        properties = queryset.values('property').distinct()

        total_properties = properties.count()

        current_year = datetime.now().year

        properties_gain_this_year = PropertyAssignment.objects.filter(regional_director=regional_manager_id, property__market=instance, start_date__year=current_year).values('property').distinct()
        properties_lost_this_year = PropertyAssignment.objects.filter(regional_director=regional_manager_id, property__market=instance, end_date__year=current_year).values('property').distinct()

        change_in_properties_this_year = properties_gain_this_year.count() - properties_lost_this_year.count()

        total_properties_last_year = total_properties - change_in_properties_this_year

        growth_rate_percentage = ((total_properties - total_properties_last_year)/total_properties_last_year) * 100
        growth_rate_percentage = round(growth_rate_percentage, 2)

        return growth_rate_percentage
