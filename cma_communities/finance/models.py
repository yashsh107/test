from django.db import models
from helper.models import CreationModificationBase
from helper import keys, choices_keys
from django.utils.timezone import now
from master.models import *



class RevenueExpenseCategory(CreationModificationBase):
    """Model to store financial category"""

    code = models.CharField(max_length=50, unique=True)   
    description = models.CharField(max_length=255)              
    type = models.CharField(max_length=10, choices=choices_keys.financial_type)

    def __str__(self):
        return f"{self.code} - {self.description}"
    


class RevenueExpenseRecord(CreationModificationBase):
    """Model to store revenue exxpense records"""

    category = models.ForeignKey(RevenueExpenseCategory, on_delete=models.CASCADE, related_name="_revemue_expense_records")
    market = models.ForeignKey(MasterDivision, on_delete=models.PROTECT, related_name='_revemue_expense_records')
    month = models.IntegerField()
    year = models.PositiveIntegerField()
    actual_amount = models.FloatField()
    budget_amount = models.FloatField()

    class Meta:
        unique_together = ('category', 'month', 'year')

    @property
    def variance(self):
        """Calculate variance: Actual - Budget"""
        return self.actual_amount - self.budget_amount



class AnnualBudget(CreationModificationBase):
    """Model to store annual budget"""

    category = models.ForeignKey(RevenueExpenseCategory, on_delete=models.CASCADE, related_name="_annual_budget")
    year = models.PositiveIntegerField()
    amount = models.FloatField()

    class Meta:
        unique_together = ('category', 'year')