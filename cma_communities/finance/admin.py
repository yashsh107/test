from django.contrib import admin
from finance.models import *

# Register your models here.

@admin.register(RevenueExpenseCategory)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'code', 'description', 'type', 'created']

@admin.register(RevenueExpenseRecord)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'category', 'market', 'month', 'year', 'actual_amount', 'budget_amount', 'created']

@admin.register(AnnualBudget)
class myapp(admin.ModelAdmin):
    list_display = ['id', 'category', 'year', 'amount', 'created']
