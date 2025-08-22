from django.db import models
from helper.models import CreationModificationBase
from django.contrib.auth.models import PermissionsMixin
from helper import keys, choices_keys
from django.utils.timezone import now
from accounts.models import *
from master.models import *
from datetime import date
from dateutil.relativedelta import relativedelta




    
class Property(CreationModificationBase):
    """Model to store property datas"""

    name = models.CharField(max_length=255)
    address = models.TextField(blank=True, null=True)  # Optional additional fields
    nick_name = models.CharField(max_length=255, blank=True, null=True)
    property_count = models.IntegerField(default=0)
    latitude = gis_models.FloatField(blank=True, null=True)
    longitude = gis_models.FloatField(blank=True, null=True)
    location = gis_models.PointField(geography=True, blank=True, null=True)
    property_code = models.IntegerField(blank=True, null=True)
    assoc_type_id = models.IntegerField(blank=True, null=True)
    market = models.ForeignKey(MasterDivision, on_delete=models.PROTECT, related_name='_property', blank=True, null=True)
    city = models.CharField(max_length=100, blank=True, null=True)
    state = models.CharField(max_length=100, blank=True, null=True)
    zip_code = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.name    
    

class PropertyManagementFee(CreationModificationBase):
    """Model to store property monthly management fees"""

    property = models.OneToOneField(Property, on_delete=models.CASCADE, related_name='_management_fee')
    monthly_fee = models.DecimalField(max_digits=10, decimal_places=2)   


class PropertyManagementFeeRecord(CreationModificationBase):
    """Model to store property monthly management fees"""

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_management_fee_record')
    monthly_fee = models.DecimalField(max_digits=10, decimal_places=2)  
    date = models.DateField()  


class PropertyAssignment(CreationModificationBase):
    """Model to store property assignmnet details"""

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_property_assignments')
    property_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_pm_property_assignments', null=True, blank=True)
    division_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_dm_property_assignments', null=True, blank=True)
    regional_director = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_rd_property_assignments', null=True, blank=True)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)    


class LostProperty(CreationModificationBase):
    """Model to store lost property details"""

    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_lost_property')
    property_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_pm_lost_property')
    division_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_dm_lost_property')
    regional_director = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_rd_lost_property')
    date = models.DateField()
    monthly_fee = models.FloatField(default=0)


class EmployeeBonusDetails(CreationModificationBase):
    """Model to store employee bonus details"""

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_bonus_details')
    employee_type = models.CharField(max_length=40, choices=choices_keys.employee_type, null=True, blank=True)
    division_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, null=True, blank=True)
    quarter = models.IntegerField()
    year = models.IntegerField()
    sub_total_management_fee = models.FloatField(null=True, blank=True)
    total_quarterly_lost_fee = models.FloatField(null=True, blank=True)
    total_quarterly_management_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)    # after substracting total lost fees
    total_bonus = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)   
    bonus_details = models.JSONField(null=True, blank=True)
    is_published = models.BooleanField(default=False)     
    description = models.CharField(max_length=200, null=True, blank=True)
    status = models.CharField(max_length=50, choices=choices_keys.bonus_status, default=keys.PENDING)
    pm_approve_by_date = models.DateField(null=True, blank=True)
    dm_approve_by_date = models.DateField(null=True, blank=True)
    rm_approve_by_date = models.DateField(null=True, blank=True)
    bonus_payout_date = models.DateField(null=True, blank=True)


class PropertyManagerQuarterlyDetails(CreationModificationBase):
    """Model to store property manager quarterly bonus details"""

    bonus = models.ForeignKey(EmployeeBonusDetails, on_delete=models.CASCADE, related_name='_quarterly_details')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_quarterly_details')
    month1 = models.BooleanField(default=False)     
    month2 = models.BooleanField(default=False)     
    month3 = models.BooleanField(default=False)   
    total_months = models.IntegerField()  
    monthly_fee = models.FloatField()
    total_fee = models.FloatField()
    status = models.CharField(max_length=50, choices=choices_keys.pm_quarterly_detail_status, default=keys.PENDING)
    
class PropertyManagerLostPropertyDetails(CreationModificationBase):
    """Model to store property manager quarterly lost property details for bonus """

    bonus = models.ForeignKey(EmployeeBonusDetails, on_delete=models.CASCADE, related_name='_lost_property_details')
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_lost_property_details')
    date_lost = models.DateField()
    monthly_fee = models.FloatField()
    total_lost_fee = models.FloatField()

    
class DivisionManagerQuarterlyDetails(CreationModificationBase):
    """Model to store division manager quarterly details for bonus """

    bonus = models.ForeignKey(EmployeeBonusDetails, on_delete=models.CASCADE, related_name='_division_quarterly_details')
    property_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_division_quarterly_details')
    quarterly_management_fee = models.FloatField()
    status = models.CharField(max_length=50, choices=choices_keys.dm_quarterly_detail_status, default=keys.PM_REVIEW_PENDING)


class RegionalDirectorQuarterlyDetails(CreationModificationBase):
    """Model to store regional manager quarterly details for bonus """

    bonus = models.ForeignKey(EmployeeBonusDetails, on_delete=models.CASCADE, related_name='_regional_quarterly_details')
    division_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_regional_quarterly_details')
    quarterly_management_fee = models.FloatField()
    status = models.CharField(max_length=50, choices=choices_keys.rm_quarterly_detail_status, default=keys.PENDING_APPROVAL)


class EmployeeBonusDetailsLog(CreationModificationBase):
    """Model to store employee bonus details logs/edit history"""

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_bonus_details_logs')
    quarter = models.IntegerField()
    year = models.IntegerField()
    total_quarterly_management_fee = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)    # after substracting total lost fees
    total_bonus = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)   
    bonus_details = models.JSONField() 


class ReassignmentRequest(CreationModificationBase):
    """Model to store property reassignment requests"""

    requested_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='_reassignment', null=True, blank=True)
    property = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_reassignment')
    reason = models.CharField(max_length=500)
    suggested_property_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_reassignment', null=True, blank=True)
    due_date = models.DateField()
    status = models.CharField(max_length=40, choices=choices_keys.reassignment_status, default=keys.PENDING)
    assigned_property_manager = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_assigned_pm', null=True, blank=True)


class Joined_Assoc_Table(models.Model):
    """Model to store joined association and association region data"""

    id = models.IntegerField(primary_key=True, editable=False)
    assocname = models.TextField(null=True)
    nickname = models.TextField(null=True)
    assoccode = models.TextField(null=True)
    regionname = models.TextField(null=True)
    regionid = models.IntegerField(null=True)
    regiontypeid = models.IntegerField(null=True)
    createddate = models.DateField(null=True)
    employee = models.IntegerField(null=True)    



class PropertyManagedMonthlyReport(CreationModificationBase):
    """Model to store records of new properties and lost properties every month"""

    year = models.PositiveIntegerField()
    month = models.PositiveIntegerField()
    new_properties = models.PositiveIntegerField(default=0)
    lost_properties = models.PositiveIntegerField(default=0)
    total_managed = models.IntegerField(null=True, blank=True) 

    class Meta:
        unique_together = ('year', 'month')

    def save(self, *args, **kwargs):
        # Only calculate if it's not already provided
        if self.total_managed is None:
            # Find previous month
            current = date(self.year, self.month, 1)
            previous = current - relativedelta(months=1)
            previous_report = PropertyManagedMonthlyReport.objects.filter(
                year=previous.year,
                month=previous.month
            ).first()

            if previous_report and previous_report.total_managed is not None:
                self.total_managed = previous_report.total_managed + self.new_properties - self.lost_properties
            else:
                # Fallback: assume this is the starting point, only use new - lost
                self.total_managed = self.new_properties - self.lost_properties

        super().save(*args, **kwargs)    



class Dispute(CreationModificationBase):
    """Model to store PM quarterly details dispute"""

    quarterly_detail = models.ForeignKey(PropertyManagerQuarterlyDetails, on_delete=models.CASCADE, related_name='_dispute')
    reason = models.TextField()
    overridden_reason = models.TextField(null=True, blank=True)
    status = models.CharField(max_length=40, choices=choices_keys.dispute_status, default=keys.DISPUTED)