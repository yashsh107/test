from property_management.models import *
from accounts.models import *
from django.utils import timezone


def run_etl_function() :
    today = timezone.now().date()

    if PropertyAssignment.objects.count() == 0 :
        data = Joined_Assoc_Table.objects.all()
    else :
        data = Joined_Assoc_Table.objects.filter(created__date=today)    


    for record in data :
        if record.assoccode.isdigit() :

            property_obj =  Property.objects.filter(property_code=int(record.assoccode))
            if property_obj.exists() :
                property = property_obj.first()
                # property_obj.update(nick_name=record['NickName'], property_code=int(record['AssocCode']))  
            else :
                property = Property.objects.create(name=record.assocname, nick_name=record.nickname, property_code=int(record.assoccode))  

            if record.regiontypeid == 2 :
                property_manager = Employee.objects.filter(id=record.employee).first()

                property_assignment_obj = PropertyAssignment.objects.filter(property=property)
                if property_assignment_obj.exists() :
                    property_assignment_obj = property_assignment_obj.last()
                    property_assignment_obj.end_date = record.createddate
                    property_assignment_obj.active = False
                    property_assignment_obj.save()

                    division_manager = property_assignment_obj.division_manager
                    regional_director = property_assignment_obj.regional_director
                else :
                    division_manager = None
                    regional_director = None

                PropertyAssignment.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_director, start_date=record.createddate)    

            elif record.regiontypeid == 7 :
                division_manager = Employee.objects.filter(id=record.employee).first()
            
                property_assignment_obj = PropertyAssignment.objects.filter(property=property)
                if property_assignment_obj.exists() :
                    property_assignment_obj = property_assignment_obj.last()
                    property_assignment_obj.end_date = record.createddate
                    property_assignment_obj.active = False
                    property_assignment_obj.save()

                    property_manager = property_assignment_obj.property_manager
                    regional_director = property_assignment_obj.regional_director
                else :
                    property_manager = None
                    regional_director = None

                PropertyAssignment.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_director, start_date=record.createddate)    

            elif record.regiontypeid == 17 :
                regional_director = Employee.objects.filter(id=record.employee).first()

                property_assignment_obj = PropertyAssignment.objects.filter(property=property)
                if property_assignment_obj.exists() :
                    property_assignment_obj = property_assignment_obj.last()
                    property_assignment_obj.end_date = record.createddate
                    property_assignment_obj.active = False
                    property_assignment_obj.save()

                    property_manager = property_assignment_obj.property_manager
                    division_manager = property_assignment_obj.division_manager
                else :
                    property_manager = None
                    division_manager = None

                PropertyAssignment.objects.create(property=property, property_manager=property_manager, division_manager=division_manager, regional_director=regional_director, start_date=record.createddate)    

    # PropertyAssignment.objects.filter(property_manager__full_name="None").update(property_manager=None) 
    # PropertyAssignment.objects.filter(division_manager__full_name="None").update(division_manager=None) 
    # PropertyAssignment.objects.filter(regional_director__full_name="None").update(regional_director=None) 

    # PropertyAssignment.objects.filter(property_manager__full_name="Inactive").update(property_manager=None) 
    # PropertyAssignment.objects.filter(division_manager__full_name="Inactive").update(division_manager=None) 
    # PropertyAssignment.objects.filter(regional_director__full_name="Inactive").update(regional_director=None) 

