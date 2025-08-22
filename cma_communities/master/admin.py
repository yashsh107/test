from django.contrib import admin
from master.models import * 

# Register your models here.

@admin.register(MasterDivision)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'name',]

@admin.register(MasterDivisionGroup)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'name',]

@admin.register(BonusStructure)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'division_group', 'start_range', 'end_range', 'percentage']

@admin.register(TemplateImage)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'name', 'image',]
