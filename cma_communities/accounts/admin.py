from django.contrib import admin
from accounts.models import * 
from import_export import resources
from import_export.admin import ImportExportModelAdmin

# Register your models here.


class EmployeeResource(resources.ModelResource):

    class Meta:
        model = Employee
        fields = ('full_name', 'email', 'latitude', 'longitude', 'job_title', 'job_type', 'market', 'salary',)
        export_order = ('full_name', 'email', 'latitude', 'longitude', 'job_title', 'job_type', 'market', 'salary',)


@admin.register(Employee)
class myapp(ImportExportModelAdmin):
    resource_class = EmployeeResource
    list_display = ['id', 'user', 'full_name', 'email', 'latitude', 'longitude', 'job_title', 'job_type', 'market', 'salary', 'created']


@admin.register(VantacaId)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'employee', 'vantaca_id', 'created']
