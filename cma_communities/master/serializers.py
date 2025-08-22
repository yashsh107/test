from rest_framework import serializers
from helper import functions, keys
from master.models import *



class ListBonusStructureDataSerializer(serializers.ModelSerializer):
    """ SERIALIZER TO LIST BONUS STRUCTURE DATA """
    
    class Meta:
        model = BonusStructure
        fields = ('start_range', 'end_range', 'percentage')
