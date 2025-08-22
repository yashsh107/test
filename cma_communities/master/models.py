from django.db import models
from helper.models import CreationModificationBase
from helper import keys


class MasterDivision(CreationModificationBase):
    """Model to store division/markets"""
    
    name = models.CharField(max_length=100, unique=True)
    
    def __str__(self):
        return str(self.name)
    

class MasterDivisionGroup(CreationModificationBase):
    """Model to store division/markets groups"""

    name = models.CharField(max_length=100)
    divisions = models.ManyToManyField(MasterDivision, related_name='_division')

    def __str__(self):
        return str(self.name)
    

class BonusStructure(CreationModificationBase):
    """Model to store bonus structure of a division"""

    division_group = models.ForeignKey(MasterDivisionGroup, on_delete=models.CASCADE, related_name='_bonus_structure')
    start_range = models.DecimalField(max_digits=10,decimal_places=2)
    end_range = models.DecimalField(max_digits=10,decimal_places=2, null=True)
    percentage = models.IntegerField()


class TemplateImage(CreationModificationBase):
    """Model to store images needed in contract template"""

    name = models.CharField(max_length=100)
    image = models.ImageField(upload_to='template_image')
