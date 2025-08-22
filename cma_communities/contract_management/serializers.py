from rest_framework import serializers
from helper import functions, keys
from accounts.models import *
from django.db.models import F, ExpressionWrapper, IntegerField, Case, When, Sum, Q, DecimalField
from django.utils.timezone import now
from contract_management.models import *
from datetime import datetime
from property_management.models import *
from django.utils.timezone import localtime




class ContractListForPMDMSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET CONTRACT LIST FOR PM/DM """

    contract_date = serializers.SerializerMethodField()
    assoc_code = serializers.SerializerMethodField()
    association = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    manager = serializers.SerializerMethodField()
    submitted_for_execution_date = serializers.SerializerMethodField()
    delivery_method = serializers.SerializerMethodField()
    outstanding_days = serializers.SerializerMethodField()
    executed_date = serializers.SerializerMethodField()
    finalized_date = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    
    class Meta:
        model = Contract
        fields = ('id', 'contract_date', 'assoc_code', 'association', 'start_date', 'manager', 'submitted_for_execution_date', 'delivery_method', 'outstanding_days', 'executed_date', 'finalized_date', 'created_by')

    def get_contract_date(self, instance):
        date = localtime(instance.created)
        return date.strftime("%m-%d-%y, %I:%M %p")
    
    def get_assoc_code(self, instance):
        if instance.association.property_code :
            return instance.association.property_code
        else :
            return ""
     
    def get_association(self, instance):
        return instance.association.name 
    
    def get_start_date(self, instance):
        if instance.start_month and instance.start_year :
            return f'{instance.start_month} {str(instance.start_year)}'
        return ""
    
    def get_manager(self, instance):
        # queryset = PropertyAssignment.objects.filter(property=instance.association, property_manager__isnull=False).last()
        # if queryset :
        #     return queryset.property_manager.full_name
        # else :
        #     return ""

        if instance.manager :
            return instance.manager
        else :
            return ""
    
    def get_submitted_for_execution_date(self, instance):
        if instance.submitted_for_execution_date :
            date = localtime(instance.submitted_for_execution_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_delivery_method(self, instance):
        if instance.delivery_method :
            return instance.delivery_method
        else :
            return ""
    
    def get_outstanding_days(self, instance):
        # if instance.submitted_for_execution_date :
        #     today = datetime.today().date()

        #     submitted_for_execution_date = instance.submitted_for_execution_date.date()

        #     delta = today - submitted_for_execution_date
        #     days = delta.days

        #     if days <= 5 :
        #         color = ""
        #     elif  10 < days > 5 :
        #         color = "#FF8400"
        #     else :
        #         color = "#E10A0A"    

        #     data = {"days" : days, "color" : color}
        #     return data
        
        # else :
        #     return {}

        if instance.outstanding_days :
            days = instance.outstanding_days
            
            if days <= 5 :
                color = ""
            elif  5 < days < 10 :
                color = "#FF8400"
            else :
                color = "#E10A0A"    

            data = {"days" : days, "color" : color}
            return data
        
        else :
            return {}
    
    def get_executed_date(self, instance):
        if instance.executed_date :
            date = localtime(instance.executed_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_finalized_date(self, instance):
        if instance.finalized_date :
            date = localtime(instance.finalized_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_created_by(self, instance):
        if instance.created_by :
            employee_obj = Employee.objects.filter(user=instance.created_by).first()
            if employee_obj :
                return employee_obj.full_name
            else :
                return ""
        else :
            return ""



class ContractListForContractTeamSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET CONTRACT LIST FOR CONTRACT TEAM """

    contract_date = serializers.SerializerMethodField()
    assoc_code = serializers.SerializerMethodField()
    association = serializers.SerializerMethodField()
    region = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    manager = serializers.SerializerMethodField()
    submitted_for_execution_date = serializers.SerializerMethodField()
    delivery_method = serializers.SerializerMethodField()
    outstanding_days = serializers.SerializerMethodField()
    executed_date = serializers.SerializerMethodField()
    finalized_date = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    
    class Meta:
        model = Contract
        fields = ('id', 'contract_date', 'assoc_code', 'association', 'region', 'start_date', 'manager', 'submitted_for_execution_date', 'special_notes', 'delivery_method', 'outstanding_days', 'executed_date', 'finalized_date', 'is_finalize_requested', 'created_by')

    def get_contract_date(self, instance):
        date = localtime(instance.created)
        return date.strftime("%m-%d-%y, %I:%M %p")
    
    def get_assoc_code(self, instance):
        if instance.association.property_code :
            return instance.association.property_code
        else :
            return ""
     
    def get_association(self, instance):
        return instance.association.name 
    
    def get_region(self, instance):
        if instance.market :
            return instance.market 
        else :
            return ""
    
    def get_start_date(self, instance):
        if instance.start_month and instance.start_year :
            return f'{instance.start_month} {str(instance.start_year)}'
        return ""
    
    def get_manager(self, instance):
        # queryset = PropertyAssignment.objects.filter(property=instance.association, property_manager__isnull=False).last()
        # if queryset :
        #     return queryset.property_manager.full_name
        # else :
        #     return ""

        if instance.manager :
            return instance.manager
        else :
            return ""
    
    def get_submitted_for_execution_date(self, instance):
        if instance.submitted_for_execution_date :
            date = localtime(instance.submitted_for_execution_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_delivery_method(self, instance):
        if instance.delivery_method :
            return instance.delivery_method
        else :
            return ""
    
    def get_outstanding_days(self, instance):
        # if instance.submitted_for_execution_date :
        #     today = datetime.today().date()

        #     submitted_for_execution_date = instance.submitted_for_execution_date.date()

        #     delta = today - submitted_for_execution_date
        #     days = delta.days

        #     if days <= 5 :
        #         color = ""
        #     elif  10 < days > 5 :
        #         color = "#FF8400"
        #     else :
        #         color = "#E10A0A"    

        #     data = {"days" : days, "color" : color}
        #     return data
        
        # else :
        #     return {}

        if instance.outstanding_days :
            days = instance.outstanding_days
            
            if days <= 5 :
                color = ""
            elif  5 < days < 10 :
                color = "#FF8400"
            else :
                color = "#E10A0A"    

            data = {"days" : days, "color" : color}
            return data
        
        else :
            return {}
    
    def get_executed_date(self, instance):
        if instance.executed_date :
            date = localtime(instance.executed_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_finalized_date(self, instance):
        if instance.finalized_date :
            date = localtime(instance.finalized_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""

    def get_created_by(self, instance):
        if instance.created_by :
            employee_obj = Employee.objects.filter(user=instance.created_by).first()
            if employee_obj :
                return employee_obj.full_name
            else :
                return ""
        else :
            return ""    
        


class CreateContractSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO CREATE CONTRACT """
    
    class Meta:
        model = Contract
        fields = ('contract_type', 'association', 'start_month', 'start_year', 'market', 'county', 'no_of_built_out_units', 'is_contract_term_gt_12_months', 'no_of_months') 


class AddMoreContractDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO ADD MORE CONTRACT DETAILS """
    
    class Meta:
        model = Contract
        fields = ('is_changing_service_type', 'service_type', 'is_changing_manager_meeting_schedule', 'virtual_manager_meetings_per_year', 'in_person_manager_meetings_per_year', 'is_changing_annual_meeting_schedule', 'additional_virtual_annual_meeting', 'additional_in_person_annual_meeting', 'is_changing_property_inspections', 'property_inspection_frequency', 'property_inspection_count', 'is_changing_management_fee', 'new_management_fee', 'fee_variance', 'fee_decrease_explanation', 'special_notes', 'delivery_method', 'previous_service_type', 'previous_virtual_manager_meetings_per_year', 'previous_in_person_manager_meetings_per_year', 'previous_additional_virtual_annual_meeting', 'previous_additional_in_person_annual_meeting', 'previous_property_inspection_frequency', 'previous_property_inspection_count', 'previous_management_fee') 


class EditContractDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO ADD MORE CONTRACT DETAILS """
    
    class Meta:
        model = Contract
        fields = ('contract_type', 'start_month', 'start_year', 'no_of_built_out_units', 'is_contract_term_gt_12_months', 'no_of_months', 'is_changing_service_type', 'service_type', 'is_changing_manager_meeting_schedule', 'virtual_manager_meetings_per_year', 'in_person_manager_meetings_per_year', 'is_changing_annual_meeting_schedule', 'additional_virtual_annual_meeting', 'additional_in_person_annual_meeting', 'is_changing_property_inspections', 'property_inspection_frequency', 'property_inspection_count', 'is_changing_management_fee', 'new_management_fee', 'fee_variance', 'fee_decrease_explanation', 'special_notes', 'delivery_method', 'previous_service_type', 'previous_virtual_manager_meetings_per_year', 'previous_in_person_manager_meetings_per_year', 'previous_additional_virtual_annual_meeting', 'previous_additional_in_person_annual_meeting', 'previous_property_inspection_frequency', 'previous_property_inspection_count', 'previous_management_fee') 


class GetContractDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET CONTRACT DETAILS """

    association = serializers.SerializerMethodField()
    association_id = serializers.SerializerMethodField()
    association_code = serializers.SerializerMethodField()
    fee_escalations = serializers.SerializerMethodField()
    
    class Meta:
        model = Contract
        fields = ('contract_type', 'association', 'association_id', 'association_code', 'start_month', 'start_year', 'no_of_built_out_units', 'is_contract_term_gt_12_months', 'no_of_months', 'is_changing_service_type', 'service_type', 'is_changing_manager_meeting_schedule', 'virtual_manager_meetings_per_year', 'in_person_manager_meetings_per_year', 'is_changing_annual_meeting_schedule', 'additional_virtual_annual_meeting', 'additional_in_person_annual_meeting', 'is_changing_property_inspections', 'property_inspection_frequency', 'property_inspection_count', 'is_changing_management_fee', 'new_management_fee', 'fee_variance', 'fee_decrease_explanation', 'has_management_fee_escalation', 'fee_escalations', 'special_notes', 'delivery_method') 


    def get_association(self, instance):
        return instance.association.name 
    
    def get_association_id(self, instance):
        return instance.association.id 
            
    def get_association_code(self, instance):
        return instance.association.property_code 
    
    def get_fee_escalations(self, instance):
        if instance._fee_escalations :
            data = ManagementFeeEscalationSerializer(instance._fee_escalations, many=True).data
            return data
        return []


class DownloadGeneratedContractSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO DOWNLOAD GENERATED CONTRACT """

    file_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Contract
        fields = ('generated_document', 'file_name') 

    def get_file_name(self, instance):
        if instance.contract_type == keys.ADDENDUM :
            return f'{instance.association.property_code} - {instance.association.name}_Addendum_{instance.start_month} {instance.start_year}'
        else :
            return f'{instance.association.property_code} - {instance.association.name}_Contract_{instance.start_month} {instance.start_year}'


class UploadExecutedContractSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO UPLOAD EXECUTED CONTRACT """
    
    class Meta:
        model = Contract
        fields = ('executed_document',) 


class DownloadExecutedContractSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO UPLOAD EXECUTED CONTRACT """

    file_name = serializers.SerializerMethodField()
    
    class Meta:
        model = Contract
        fields = ('executed_document', 'file_name') 

    def get_file_name(self, instance):
        if instance.contract_type == keys.ADDENDUM :
            return f'{instance.association.property_code} - {instance.association.name}_Addendum_{instance.start_month} {instance.start_year}'
        else :
            return f'{instance.association.property_code} - {instance.association.name}_Contract_{instance.start_month} {instance.start_year}'
    


class ListAssociationsForContractSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST ASSOCIATIONS FOR CONTRACT """

    assoc_code = serializers.SerializerMethodField()
    ongoing_contract_details = serializers.SerializerMethodField()

    
    class Meta:
        model = Property
        fields = ('id', 'name', 'assoc_code', 'ongoing_contract_details')  

    def get_assoc_code(self, instance):
        if instance.property_code :
            return instance.property_code
        return ""
    
    def get_ongoing_contract_details(self, instance):
        queryset = Contract.objects.filter(association=instance).exclude(status=keys.FINALIZED).first() 
        if queryset :
            ongoing = True
            created_by = queryset.created_by._employee.first().full_name
            contract_id = queryset.id

            data = {"ongoing" : ongoing, "created_by" : created_by, "contract_id" : contract_id}
            return data
        
        else :
            data = {"ongoing" : False, "created_by" : "", "contract_id" : ""}
            return data
    

class ManagementFeeEscalationSerializer(serializers.ModelSerializer):
    """ SERIALIZER FOR MANAGEMENT FEE ESCALATION """
    
    class Meta:
        model = ManagementFeeEscalation
        fields = ('escalation_number', 'start_month', 'start_year', 'monthly_fee') 


class UploadUpdatedContractSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO UPLOAD UPDATED CONTRACT """
    
    class Meta:
        model = Contract
        fields = ('generated_document',) 


class GetAssociationBoardDetailsSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET ASSOCIATION BOARD DETAILS """
    
    class Meta:
        model = AssociationBoard
        fields = ('name', 'email') 



class ContractListForDMRMSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO GET CONTRACT LIST FOR DM/RM """

    contract_date = serializers.SerializerMethodField()
    assoc_code = serializers.SerializerMethodField()
    association = serializers.SerializerMethodField()
    start_date = serializers.SerializerMethodField()
    manager = serializers.SerializerMethodField()
    submitted_for_execution_date = serializers.SerializerMethodField()
    delivery_method = serializers.SerializerMethodField()
    outstanding_days = serializers.SerializerMethodField()
    executed_date = serializers.SerializerMethodField()
    finalized_date = serializers.SerializerMethodField()
    created_by = serializers.SerializerMethodField()
    status = serializers.SerializerMethodField()
    
    class Meta:
        model = Contract
        fields = ('id', 'contract_date', 'assoc_code', 'association', 'start_date', 'manager', 'submitted_for_execution_date', 'delivery_method', 'outstanding_days', 'executed_date', 'finalized_date', 'created_by', 'status')

    def get_contract_date(self, instance):
        date = localtime(instance.created)
        return date.strftime("%m-%d-%y, %I:%M %p")
    
    def get_assoc_code(self, instance):
        if instance.association.property_code :
            return instance.association.property_code
        else :
            return ""
     
    def get_association(self, instance):
        return instance.association.name 
    
    def get_start_date(self, instance):
        if instance.start_month and instance.start_year :
            return f'{instance.start_month} {str(instance.start_year)}'
        return ""
    
    def get_manager(self, instance):
        # queryset = PropertyAssignment.objects.filter(property=instance.association, property_manager__isnull=False).last()
        # if queryset :
        #     return queryset.property_manager.full_name
        # else :
        #     return ""

        if instance.manager :
            return instance.manager
        else :
            return ""
    
    def get_submitted_for_execution_date(self, instance):
        if instance.submitted_for_execution_date :
            date = localtime(instance.submitted_for_execution_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_delivery_method(self, instance):
        if instance.delivery_method :
            return instance.delivery_method
        else :
            return ""
    
    def get_outstanding_days(self, instance):
        # if instance.submitted_for_execution_date :
        #     today = datetime.today().date()

        #     submitted_for_execution_date = instance.submitted_for_execution_date.date()

        #     delta = today - submitted_for_execution_date
        #     days = delta.days

        #     if days <= 5 :
        #         color = ""
        #     elif  10 < days > 5 :
        #         color = "#FF8400"
        #     else :
        #         color = "#E10A0A"    

        #     data = {"days" : days, "color" : color}
        #     return data
        
        # else :
        #     return {}

        if instance.outstanding_days :
            days = instance.outstanding_days
            
            if days <= 5 :
                color = ""
            elif  5 < days < 10 :
                color = "#FF8400"
            else :
                color = "#E10A0A"    

            data = {"days" : days, "color" : color}
            return data
        
        else :
            return {}
    
    def get_executed_date(self, instance):
        if instance.executed_date :
            date = localtime(instance.executed_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_finalized_date(self, instance):
        if instance.finalized_date :
            date = localtime(instance.finalized_date)
            return date.strftime("%m-%d-%y, %I:%M %p")
        else :
            return ""
        
    def get_created_by(self, instance):
        if instance.created_by :
            employee_obj = Employee.objects.filter(user=instance.created_by).first()
            if employee_obj :
                return employee_obj.full_name
            else :
                return ""
        else :
            return ""
        
    def get_status(self, instance):
        if instance.status :
            if instance.status in [keys.NEW, keys.SUBMITTED_FOR_BOARD_EXECUTION] :
                return {"status" : "New", 'bg_color':'#E3F0F1', 'text_color':'#147F87'}
            elif instance.status == keys.FINAL_REVIEW_PENDING :
                return {"status" : "Executed", 'bg_color':'#ECF3FF', 'text_color':'#0379F7'}
            elif instance.status == keys.FINALIZED :
                return {"status" : "Finalized", 'bg_color':'#DFF6D7', 'text_color':'#3FA831'}
            elif instance.status == keys.DRAFT :
                return {"status" : "Draft", 'bg_color':'#EFEFEF', 'text_color':'#333333'}
            else :
                return {}
        else :
            return {}


class AddContractHistorySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO ADD CONTRACT HISTORY """
    
    class Meta:
        model = ContractHistory
        fields = ('service_type', 'market', 'county', 'start_month', 'start_year', 'monthly_management_fee', 'previous_monthly_management_fee', 'fee_variance', 'fee_decrease_explanation', 'virtual_manager_meetings_per_year', 'in_person_manager_meetings_per_year', 'additional_virtual_annual_meeting', 'additional_in_person_annual_meeting', 'property_inspection_frequency', 'property_inspection_count', 'special_notes', 'has_management_fee_escalation') 


class AddContractFeeEscalatiomHistorySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO ADD CONTRACT FEE ESCALATION HISTORY """
    
    class Meta:
        model = ContractFeeEscalationHistory
        fields = ('escalation_number', 'start_month', 'start_year', 'monthly_fee') 


class AddAddendumHistorySerializer(serializers.ModelSerializer):
    """ SERIALIZER TO ADD ADDENDUM HISTORY """
    
    class Meta:
        model = AddendumHistory
        fields = ('market', 'county', 'start_month', 'start_year', 'changed_service_type', 'service_type', 'changed_manager_meeting_schedule', 'virtual_manager_meetings_per_year', 'in_person_manager_meetings_per_year', 'changed_annual_meeting_schedule', 'additional_virtual_annual_meeting', 'additional_in_person_annual_meeting', 'changed_property_inspections', 'property_inspection_frequency', 'property_inspection_count', 'changed_management_fee', 'new_management_fee', 'previous_management_fee', 'fee_variance', 'fee_decrease_explanation', 'special_notes') 
