from django.contrib import admin
from property_management.models import * 
from import_export import resources
from import_export.admin import ImportExportModelAdmin

# Register your models here.

class PropertyResource(resources.ModelResource):

    class Meta:
        model = Property
        fields = ('name', 'latitude', 'longitude', 'address', 'nick_name', 'property_count', )
        export_order = ('name', 'latitude', 'longitude', 'address', 'nick_name', 'property_count',)

class PropertyManagementFeeResource(resources.ModelResource):

    class Meta:
        model = PropertyManagementFee
        fields = ('property', 'monthly_fee', )
        export_order = ('property', 'monthly_fee',)

class PropertyAssignmentResource(resources.ModelResource):

    class Meta:
        model = PropertyAssignment
        fields = ('property', 'property_manager', 'division_manager', 'regional_director', 'start_date', 'end_date', 'active', )
        export_order = ('property', 'property_manager', 'division_manager', 'regional_director', 'start_date', 'end_date', 'active',)


@admin.register(Property)
class myapp(ImportExportModelAdmin):
    resource_class = PropertyResource
    list_display = ['id', 'name', 'latitude', 'longitude', 'address', 'nick_name', 'property_code', 'property_count', 'assoc_type_id', 'created']

@admin.register(PropertyManagementFee)
class myapp(ImportExportModelAdmin):
    resource_class = PropertyManagementFeeResource
    list_display = ['id', 'property', 'monthly_fee', 'created']

@admin.register(PropertyManagementFeeRecord)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'property', 'monthly_fee', 'date', 'created']

@admin.register(PropertyAssignment)
class myapp(ImportExportModelAdmin):
    resource_class = PropertyAssignmentResource
    list_display = ['id', 'property', 'property_manager', 'division_manager', 'regional_director', 'start_date', 'end_date', 'active', 'created']

@admin.register(LostProperty)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'property', 'property_manager', 'division_manager', 'regional_director', 'date', 'monthly_fee', 'created']

@admin.register(EmployeeBonusDetails)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'employee', 'employee_type', 'division_manager', 'quarter', 'year', 'sub_total_management_fee', 'total_quarterly_lost_fee', 'total_quarterly_management_fee', 'total_bonus', 'status', 'created']

@admin.register(PropertyManagerQuarterlyDetails)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'bonus', 'property', 'month1', 'month2', 'month3', 'total_months', 'monthly_fee', 'total_fee', 'status', 'created']

@admin.register(PropertyManagerLostPropertyDetails)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'bonus', 'property', 'date_lost', 'monthly_fee', 'total_lost_fee', 'created']

@admin.register(DivisionManagerQuarterlyDetails)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'bonus', 'property_manager', 'quarterly_management_fee', 'status', 'created']

@admin.register(RegionalDirectorQuarterlyDetails)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'bonus', 'division_manager', 'quarterly_management_fee', 'status', 'created']


@admin.register(EmployeeBonusDetailsLog)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'employee', 'quarter', 'year', 'total_quarterly_management_fee', 'total_bonus', 'bonus_details', 'created']


@admin.register(ReassignmentRequest)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'requested_by', 'property', 'reason', 'suggested_property_manager', 'assigned_property_manager', 'due_date', 'created']


# @admin.register(Joined_Assoc_Table)
# class myapp(admin.ModelAdmin):
#     list_display = ['id', 'assocname', 'nickname', 'assoccode', 'regionname', 'regionid', 'regiontypeid', 'createddate', 'employee']


@admin.register(PropertyManagedMonthlyReport)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'year', 'month', 'new_properties', 'lost_properties', 'total_managed', 'created']


@admin.register(Dispute)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'quarterly_detail', 'reason', 'overridden_reason', 'status', 'created']
