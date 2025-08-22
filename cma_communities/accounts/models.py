from django.db import models
from helper.models import CreationModificationBase
from django.contrib.auth.models import PermissionsMixin
from helper import keys, choices_keys
from django.utils.timezone import now
from user.models import *
from master.models import *
from django.contrib.gis.db import models as gis_models

# Create your models here.

class Employee(CreationModificationBase):
    """Model to store employee data"""

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='_employee', null=True, blank=True)
    full_name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    job_title = models.CharField(max_length=40, choices=choices_keys.job_title)
    job_type = models.CharField(max_length=40, choices=choices_keys.job_type)
    market = models.ForeignKey(MasterDivision, on_delete=models.PROTECT, related_name='_employee')
    salary = models.FloatField(default=0) 
    latitude = gis_models.FloatField(blank=True, null=True)
    longitude = gis_models.FloatField(blank=True, null=True)
    location = gis_models.PointField(geography=True, blank=True, null=True)
    salary_multiplier = models.FloatField(default=0) 
    address = models.TextField(blank=True, null=True)
    joining_date = models.DateField(blank=True, null=True)
    cma_employee_id = models.IntegerField(blank=True, null=True)  # cma employee id
    file_number = models.IntegerField(blank=True, null=True)  
    personal_email = models.EmailField(blank=True, null=True)
    is_terminated = models.BooleanField(default=False)
    terminated_date = models.DateField(blank=True, null=True)

    def __str__(self):
        return str(self.full_name)
    

class VantacaId(CreationModificationBase):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE, related_name='_vantaca_id')
    vantaca_id = models.IntegerField()  #this is region id in vantaca
