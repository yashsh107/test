from django.contrib import admin
from contract_management.models import *

# Register your models here.


@admin.register(Contract)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'contract_type', 'association', 'start_month', 'start_year', 'delivery_method', 'status', 'created_by', 'created']

@admin.register(ManagementFeeEscalation)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'contract', 'escalation_number', 'start_month', 'start_year', 'monthly_fee', 'created']

@admin.register(AssociationBoard)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'association', 'name', 'email', 'created']

@admin.register(ContractHistory)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'contract_id', 'association', 'service_type', 'market', 'county', 'start_month', 'start_year', 'monthly_management_fee', 'created']


@admin.register(ContractFeeEscalationHistory)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'contract_history', 'escalation_number', 'start_month', 'start_year', 'monthly_fee', 'created']


@admin.register(AddendumHistory)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'contract_id', 'association', 'service_type', 'market', 'county', 'start_month', 'start_year', 'created']

