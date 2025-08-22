from rest_framework.response import Response
from rest_framework import generics 
from helper import keys, functions
from rest_framework.permissions import IsAuthenticated
from helper.functions import *
from helper import messages
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from django.db.models import Q
from accounts.models import *
from property_management.serializers import *
from django.http import HttpResponse
from helper.pagination import CustomPagination
from django.contrib.gis.db.models.functions import Distance
from django.contrib.gis.measure import D
from accounts.serializers import EmployeeSuggestionForPropertyAssignmentSerializer
import threading
from helper.custom_function5 import *
from django.conf import settings
from .authentication import ClientIDAuthentication
from helper.etl_function import *
from django.db import transaction




class CalculateQuarterlyBonus(generics.RetrieveAPIView):
    """ 
    API to calculate quarterly bonus
    """

    # serializer_class = CalculateQuarterlyBonusSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        quarter = int(request.GET.get('quarter'))
        year = int(request.GET.get('year'))
        employee_type = request.GET.get('employee_type')
        employee_id = request.GET.get('employee_id')

        if employee_type == keys.PROPERTY_MANAGER :
            employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee=employee_id, quarter=quarter, year=year).last()
            if employee_bonus_obj :
                data = employee_bonus_obj.bonus_details
                return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)

        start_date, end_date = get_quarter_dates(year, quarter)

        # data = calculate_bonus(employee_type, employee_id, start_date, end_date)

        employee_obj = Employee.objects.filter(id=employee_id).first()
        employee_market = employee_obj.market
        employee_name = employee_obj.full_name
        job_type = employee_obj.job_type

        if employee_type == keys.PROPERTY_MANAGER :
            #------getting quarterly details-------
            quarterly_management_queryset = property_manager_quaterly_management_details(employee_id, start_date, end_date)
            quarterly_details = QuarterlyDetailsForPropertyManagerSerializer(quarterly_management_queryset, many=True).data

            #------getting lost property details----
            lost_property_queryset = LostProperty.objects.filter(property_manager=employee_id, date__range=(start_date, end_date)).annotate(monthly_fee=F('property___management_fee__monthly_fee'))
            lost_property_details = LostPropertyDetailsSerializer(lost_property_queryset, many=True).data

            #-----getting bonus structure--------
            bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=employee_market)
            bonus_structure = ListBonusStructureDataSerializer(bonus_structure_objs, many=True).data

            data = {'quarterly_details' : quarterly_details, 'lost_property_details' : lost_property_details, 'bonus_structure' : bonus_structure, 'employee_name' : employee_name}
        
        elif employee_type == keys.DIVISION_MANAGERS :
            queryset = division_manager_quaterly_management_details(employee_id, start_date, end_date)
            quarterly_details = QuarterlyDetailsForDivisionManagerSerializer(queryset, many=True, context={'start_date' : start_date, 'end_date' : end_date, 'quarter' : quarter, 'year' : year}).data
       
            if job_type == keys.PORTFOLIO :
                flat_bonus = 500
            else :
                flat_bonus = 1500

            lost_fee, _ = quarterly_lost_fee(employee_type, employee_id, start_date, end_date)  
            annualized_lost_fee = lost_fee * 4  

            data = {'employee_name' : employee_name, 'quarterly_details' : quarterly_details, 'flat_bonus' : flat_bonus, 'total_lost_fee_for_quarter' : float(lost_fee), 'annualized_lost_fee' : float(annualized_lost_fee)}
            
        else :
            queryset = regional_director_quaterly_management_details(employee_id, start_date, end_date)  
            quarterly_details = QuarterlyDetailsForRegionalDirectorSerializer(queryset, many=True, context={'start_date' : start_date, 'end_date' : end_date, 'quarter' : quarter, 'year' : year}).data  

            lost_fee, _ = quarterly_lost_fee(employee_type, employee_id, start_date, end_date)  
            annualized_lost_fee = lost_fee * 4  
            
            data = {'employee_name' : employee_name, 'quarterly_details' : quarterly_details, 'total_lost_fee_for_quarter' : float(lost_fee), 'annualized_lost_fee' : float(annualized_lost_fee)}    
            
        EmployeeBonusDetails.objects.create(employee=employee_obj, quarter=quarter, year=year, bonus_details=data)    


        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)


class DownloadBonusReport(generics.CreateAPIView):
    """
    Api to download bonus report in excel file

    """
    permission_classes = [IsAuthenticated]
   
    def create(self, request, *args, **kwargs):
        data = request.data.get('data')
        employee_type = request.data.get('employee_type')

        if employee_type == keys.PROPERTY_MANAGER :
            file_stream, file_name = generate_property_manager_bonus_excel(data)
        elif employee_type == keys.DIVISION_MANAGERS :
            file_stream, file_name = generate_division_manager_bonus_excel(data) 
        elif employee_type == keys.REGIONAL_DIRECTOR :
            file_stream, file_name = generate_regional_director_bonus_excel(data)   
        else :
            return Response(ResponseHandling.failure_response_message(messages.PROVIDE_VALID_EMPLOYEE_TYPE, {}), status=status400)

        response = HttpResponse(file_stream, content_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
        response["Content-Disposition"] = f"attachment; filename={file_name}"
        response["Access-Control-Expose-Headers"] = "Content-Disposition"
        return response
        # return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)


class PublishBonus(generics.UpdateAPIView):

    serializer_class = PublishBonusDetailSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        employee_id = request.data.get('employee_id')
        quarter = request.data.get('quarter')
        year = request.data.get('year')

        queryset = EmployeeBonusDetails.objects.filter(employee=employee_id, quarter=quarter, year=year).first()

        serializer = self.get_serializer(queryset, data=request.data, partial=True)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save()
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    

class GetPropertyDetails(generics.RetrieveAPIView):
    """ 
    API to get get property details
    """
    serializer_class = GetPropertyDetailSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        id = request.GET.get('id')
        
        instance = Property.objects.filter(id=id).first()
        if not instance :
            return Response(ResponseHandling.failure_response_message(messages.PROPERTY_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(instance, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    
    

class EditBonusDetail(generics.UpdateAPIView):
    """ 
    API to edit employee bonus details

    """
    serializer_class = EditBonusDetailSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        quarter = int(request.data.get('quarter'))
        year = int(request.data.get('year'))
        employee_id = request.data.get('employee_id')

        queryset = EmployeeBonusDetails.objects.filter(employee=employee_id, quarter=quarter, year=year).first()

        #------storing bonus detail in another model before editing for maintaining logs-----
        EmployeeBonusDetailsLog.objects.create(employee=queryset.employee, quarter=queryset.quarter, year=queryset.year, total_quarterly_management_fee=queryset.total_quarterly_management_fee, total_bonus=queryset.total_bonus, bonus_details=queryset.bonus_details)
        
        serializer = self.get_serializer(queryset, data=request.data, partial=True)
        if not serializer.is_valid(raise_exception=False):
                errors = serializer.errors
                err = error_message_function(errors)
                return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save()
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class ListProperties(generics.ListAPIView):
    """ 
    Api to list all properties
    
    """
    serializer_class = GetPropertyDetailSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        search = request.GET.get('search', None)

        queryset = Property.objects.all().order_by('name')

        if search :
            queryset = queryset.filter(Q(name__icontains=search) | Q(nick_name__icontains=search) )
        
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)



class ListPropertiesLocations(generics.ListAPIView):
    """ 
    Api to list all properties locations
    
    """
    serializer_class = ListPropertiesLocationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):

        queryset = Property.objects.all().order_by('name')
        
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)



class ListPublishedBonus(generics.ListAPIView):
    """ 
    Api to list published bonus
    
    """
    serializer_class = ListPublishedBonusSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):

        queryset = EmployeeBonusDetails.objects.filter(is_published=True).order_by('-created')
        
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)



class EmployeeSuggestionForPropertyAssignment(generics.ListAPIView):
    """ 
    Api to list employee for property assignment
    
    """
    serializer_class = EmployeeSuggestionForPropertyAssignmentSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
    
        property_id = request.GET.get('property_id')
        distance = int(request.GET.get('distance', 30))
        salary_multiplier = float(request.GET.get('salary_multiplier', 2.3))

        property_obj = Property.objects.filter(id=property_id).first()
        property_location = property_obj.location

        if not  property_location :
            return Response(ResponseHandling.failure_response_message(messages.PROPERTY_LOCATION_NOT_FOUND, ""), status=status400)

        employees_queryset = Employee.objects.filter(job_title=keys.PROPERTY_MANAGER, salary_multiplier__lt=salary_multiplier, location__distance_lte=(property_location, D(mi=distance))).annotate(distance=Distance('location', property_location)).order_by('salary_multiplier')[:3]
            
        serializer = self.get_serializer(employees_queryset, many=True, context={'request':request})
        data = serializer.data
        
        return Response (ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class ListReassignmentRequest(generics.ListAPIView):
    """ 
    Api to list reassignment requests
    
    """
    serializer_class = ListReassignmentRequestSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        sort_by = request.GET.get('sort_by', None)
        order = request.GET.get('order', 'asc')

        queryset = ReassignmentRequest.objects.filter(status=keys.PENDING).order_by('created')

        current_order = "default"

        if sort_by == 'fee' :
            # queryset = queryset.annotate(monthly_fee=F('property___management_fee__monthly_fee'))
            queryset = queryset.annotate(monthly_fee=Coalesce(F('property___management_fee__monthly_fee'), Value(0), output_field=DecimalField(max_digits=10, decimal_places=2)))
            if order == 'asc' :
                queryset = queryset.order_by('monthly_fee')
            else :
                queryset = queryset.order_by('-monthly_fee')    

        elif sort_by == 'due_date' :
            if order == 'asc' :
                queryset = queryset.order_by('due_date')   
            else :  
                queryset = queryset.order_by('-due_date')   


        if sort_by :
            current_order = order                

        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info, 'current_order' : current_order}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)


class CreateReassignmentRequest(generics.CreateAPIView):
    """
    Api to create reassignment request

    """
    serializer_class = CreateReassignmentRequestSerializer
    permission_classes = [IsAuthenticated]
   
    def create(self, request, *args, **kwargs):
        properties = request.data.get('properties')
        reason = request.data.get('reason')
        due_date = request.data.get('due_date')
        suggested_property_manager = request.data.get('suggested_property_manager', None)

        serializer = self.get_serializer(data=properties, many=True)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        
        if suggested_property_manager :
            employee_obj = Employee.objects.filter(id=suggested_property_manager).first()
            serializer.save(requested_by=request.user, reason=reason, due_date=due_date, suggested_property_manager=employee_obj)
        else : 
            serializer.save(requested_by=request.user, reason=reason, due_date=due_date)   
        
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class GetReassignmentRequestDetails(generics.RetrieveAPIView):
    """ 
    API to get reassignment request
    """
    serializer_class = GetReassignmentRequestSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        id = request.GET.get('id')
        
        instance = ReassignmentRequest.objects.filter(id=id).first()
        if not instance :
            return Response(ResponseHandling.failure_response_message(messages.REASSIGNMENT_REQUEST_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(instance, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class ListPropertiesForReassignment(generics.ListAPIView):
    """ 
    Api to list properties for reassignment
    
    """
    serializer_class = ListPropertiesForReassignmentSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        search = request.GET.get('search', None)

        queryset = Property.objects.all().order_by('name')

        if search :
            queryset = queryset.filter(Q(name__icontains=search) | Q(nick_name__icontains=search) )
        
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)



class CalculateDivisionBonus(generics.CreateAPIView):
    """
    Api to create division bonus

    """
    # serializer_class = CreateReassignmentRequestSerializer
    permission_classes = [IsAuthenticated]
   
    def create(self, request, *args, **kwargs):
        quarter = int(request.data.get('quarter')) 
        year = int(request.data.get('year'))
        employee_id = request.data.get('employee_id')

        pm_approve_by_date = request.data.get('pm_approve_by_date')
        dm_approve_by_date = request.data.get('dm_approve_by_date')
        bonus_payout_date = request.data.get('bonus_payout_date')

        employee_obj = Employee.objects.filter(id=employee_id).first()
        dm_bonus_obj = EmployeeBonusDetails.objects.create(employee=employee_obj, employee_type=keys.DIVISION_MANAGERS, quarter=quarter, year=year, pm_approve_by_date=pm_approve_by_date, dm_approve_by_date=dm_approve_by_date, bonus_payout_date=bonus_payout_date)
        
        thread = threading.Thread(target=calculate_division_bonus, args=(year, quarter, employee_id, pm_approve_by_date, bonus_payout_date, employee_obj, dm_bonus_obj))
        thread.start()

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class GetDivisionBonus(generics.RetrieveAPIView):
    """ 
    API to get bonus for division manager and all it's employees
    """
    serializer_class = GetDivisionBonusSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        employee_id = request.GET.get('employee_id')
        quarter = request.GET.get('quarter')
        year = request.GET.get('year')
        
        instance = EmployeeBonusDetails.objects.filter(employee=employee_id, employee_type=keys.DIVISION_MANAGERS, quarter=quarter, year=year).first()
        if not instance :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {}), status=status400)

        serializer = self.get_serializer(instance, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    


class GetRegionalDirectorBonus(generics.RetrieveAPIView):
    """ 
    API to get bonus for regional director
    """
    serializer_class = GetRegionalDirectorBonusSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        employee_id = request.GET.get('employee_id')
        quarter = request.GET.get('quarter')
        year = request.GET.get('year')
        
        instance = EmployeeBonusDetails.objects.filter(employee=employee_id, employee_type=keys.REGIONAL_DIRECTOR, quarter=quarter, year=year).first()
        if not instance :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {}), status=status400)

        serializer = self.get_serializer(instance, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class PropertyAssignmentWebhookApi(APIView):
    """
    Webhook api for property assignment (for ETL pipeline)

    """
    authentication_classes = [ClientIDAuthentication] 
   
    def post(self, request, *args, **kwargs):
        
        thread = threading.Thread(target=run_etl_function)
        thread.start()
        
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class CalculateRegionalManagerBonus(generics.CreateAPIView):
    """
    Api to create regional manager's bonus

    """
    permission_classes = [IsAuthenticated]
   
    def create(self, request, *args, **kwargs):
        quarter = int(request.data.get('quarter')) 
        year = int(request.data.get('year'))
        employee_id = request.data.get('employee_id')

        rm_approve_by_date = request.data.get('rm_approve_by_date')
        bonus_payout_date = request.data.get('bonus_payout_date')

        division_managers = Employee.objects.filter(job_title=keys.DIVISION_MANAGERS, is_terminated=False)

        bonus_count = EmployeeBonusDetails.objects.filter(employee__in=division_managers, employee_type=keys.DIVISION_MANAGERS, quarter=quarter, year=year).exclude(status=keys.PENDING).count()

        if bonus_count < division_managers.count() :
            return Response(ResponseHandling.failure_response_message(messages.CANNOT_PROCEED, {}), status=status400)

        thread = threading.Thread(target=calculate_regional_director_bonus, args=(year, quarter, employee_id, rm_approve_by_date, bonus_payout_date))
        thread.start()

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class ListDivisionManagerBonusHistory(generics.ListAPIView):
    """ 
    API to view division manager's bonus detail
    """
    serializer_class = ListDivisionManagerBonusHistorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, []), status=status400)
        
        queryset = EmployeeBonusDetails.objects.filter(employee=employee_obj, employee_type=keys.DIVISION_MANAGERS).exclude(status=keys.PENDING).order_by('-created')
    
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class ViewDivisionManagerBonus(generics.RetrieveAPIView):
    """ 
    API to view bonus for division manager
    """
    serializer_class = ViewDivisionManagerBonusSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):

        employee_id = request.GET.get('employee_id')
        quarter = request.GET.get('quarter')
        year = request.GET.get('year')
        
        instance = EmployeeBonusDetails.objects.filter(employee=employee_id, employee_type=keys.DIVISION_MANAGERS, quarter=quarter, year=year).first()
        if not instance :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {}), status=status400)

        serializer = self.get_serializer(instance, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    


class ViewPropertyManagerBonus(generics.RetrieveAPIView):
    """ 
    API to view bonus for property manager
    """
    serializer_class = ViewPropertyManagerBonusSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        property_manager_id = request.GET.get('property_manager_id')
        division_manager_id = request.GET.get('division_manager_id')
        quarter = request.GET.get('quarter')
        year = request.GET.get('year')
        
        queryset = EmployeeBonusDetails.objects.filter(employee=property_manager_id, employee_type=keys.PROPERTY_MANAGER, division_manager=division_manager_id, quarter=quarter, year=year).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {}), status=status400)

        serializer = self.get_serializer(queryset, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    




class ListPropertyManagerBonusHistory(generics.ListAPIView):
    """ 
    API to view property manager's bonus detail
    """
    serializer_class = ListPropertyManagerBonusHistorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, []), status=status400)
        
        queryset = EmployeeBonusDetails.objects.filter(employee=employee_obj, employee_type=keys.PROPERTY_MANAGER).exclude(status=keys.PENDING).order_by('-created')
    
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   


class ListRegionalManagerBonusHistory(generics.ListAPIView):
    """ 
    API to view regional manager's bonus detail
    """
    serializer_class = ListRegionalManagerBonusHistorySerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, []), status=status400)
        
        queryset = EmployeeBonusDetails.objects.filter(employee=employee_obj, employee_type=keys.REGIONAL_DIRECTOR).exclude(status=keys.PENDING).order_by('-created')
    
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   



class ViewRegionalManagerBonus(generics.RetrieveAPIView):
    """ 
    API to view bonus for regional manager
    """
    serializer_class = ViewRegionalManagerBonusSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        regional_manager_id = request.GET.get('regional_manager_id')
        quarter = request.GET.get('quarter')
        year = request.GET.get('year')
        
        queryset = EmployeeBonusDetails.objects.filter(employee=regional_manager_id, employee_type=keys.REGIONAL_DIRECTOR, quarter=quarter, year=year).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {}), status=status400)

        serializer = self.get_serializer(queryset, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class ListPropertiesManagedMonthlyTrend(generics.ListAPIView):
    """ 
    API to list properties managed monthly trend
    """
    serializer_class = ListPropertiesManagedMonthlyTrendSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        start_year = int(request.GET.get('start_year'))
        end_year = int(request.GET.get('end_year'))
        
        queryset = PropertyManagedMonthlyReport.objects.filter(year__gte=start_year,year__lte=end_year).order_by('year', 'month')
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, []), status=status200)
        
        serializer = self.get_serializer(queryset, many=True, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   


class FinalApproval(APIView):
    """ 
    API for final approval of bonus
    
    """
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        bonus_id = request.GET.get('bonus_id')

        bonus_obj = EmployeeBonusDetails.objects.filter(id=bonus_id).first()
        if not bonus_obj :
            return Response(ResponseHandling.failure_response_message(messages.INCORRECT_BONUS_ID, ""), status=status400)

        if bonus_obj.employee_type == keys.PROPERTY_MANAGER :
            if PropertyManagerQuarterlyDetails.objects.filter(bonus=bonus_obj, status__in=[keys.APPROVED_DISPUTE_OVERRIDE, keys.APPROVED_DISPUTE_RESOLVED]).exists() :
                bonus_obj.status = keys.DISPUTE_RESOLVED_PENDING_DM_APPROVAL
                bonus_obj.save()

                dm_quarterly_detail_obj = DivisionManagerQuarterlyDetails.objects.filter(bonus__employee_type=keys.DIVISION_MANAGERS, bonus__employee=bonus_obj.division_manager, bonus__quarter=bonus_obj.quarter, bonus__year=bonus_obj.year, property_manager=bonus_obj.employee).first()
                if dm_quarterly_detail_obj :
                    dm_quarterly_detail_obj.status = keys.DISPUTE_RESOLVED_PENDING_APPROVAL
                    dm_quarterly_detail_obj.save()

            else :
                bonus_obj.status = keys.DM_APPROVAL_PENDING
                bonus_obj.save()    

                dm_quarterly_detail_obj = DivisionManagerQuarterlyDetails.objects.filter(bonus__employee_type=keys.DIVISION_MANAGERS, bonus__employee=bonus_obj.division_manager, bonus__quarter=bonus_obj.quarter, bonus__year=bonus_obj.year, property_manager=bonus_obj.employee).first()
                if dm_quarterly_detail_obj :
                    dm_quarterly_detail_obj.status = keys.PM_APPROVED
                    dm_quarterly_detail_obj.save()

        elif bonus_obj.employee_type == keys.DIVISION_MANAGERS :
            bonus_obj.status = keys.DM_APPROVED
            bonus_obj.save()

            rm_quarterly_detail_obj = RegionalDirectorQuarterlyDetails.objects.filter(bonus__employee_type=keys.REGIONAL_DIRECTOR, bonus__quarter=bonus_obj.quarter, bonus__year=bonus_obj.year, division_manager=bonus_obj.employee).first()
            if rm_quarterly_detail_obj :
                rm_quarterly_detail_obj.status = keys.APPROVED
                rm_quarterly_detail_obj.save()

        else :
            bonus_obj.status = keys.RM_APPROVED
            bonus_obj.save()            


        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    


class ApproveDMQuarterlyDetail(APIView):
    """ 
    API to approve DM quarterly detail
    
    """
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        id = request.GET.get('id')

        dm_quarterly_detail_obj = DivisionManagerQuarterlyDetails.objects.filter(id=id).first()
        if not dm_quarterly_detail_obj :
            return Response(ResponseHandling.failure_response_message(messages.INCORRECT_ID, ""), status=status400)

        dm_quarterly_detail_obj.status = keys.DM_APPROVED
        dm_quarterly_detail_obj.save()  

        bonus_id = dm_quarterly_detail_obj.bonus.id

        dm_bonus_obj = EmployeeBonusDetails.objects.filter(id=bonus_id).first()

        if not DivisionManagerQuarterlyDetails.objects.filter(bonus=dm_bonus_obj).exclude(status=keys.DM_APPROVED).exists() :
            dm_bonus_obj.status = keys.DM_APPROVAL_PENDING
            dm_bonus_obj.save()

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    
    
class RaiseDMDispute(APIView):
    """ 
    API to raise DM dispute
    
    """
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        id = request.GET.get('id')

        dm_quarterly_detail_obj = DivisionManagerQuarterlyDetails.objects.filter(id=id).first()
        if not dm_quarterly_detail_obj :
            return Response(ResponseHandling.failure_response_message(messages.INCORRECT_ID, ""), status=status400)

        dm_quarterly_detail_obj.status = keys.DM_DISPUTE_PENDING
        dm_quarterly_detail_obj.save()  

        bonus_id = dm_quarterly_detail_obj.bonus.id

        dm_bonus_obj = EmployeeBonusDetails.objects.filter(id=bonus_id).first()
        dm_bonus_obj.status = keys.DISPUTE_PENDING
        dm_bonus_obj.save()

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    

class ListDivisionMultipliers(generics.ListAPIView):
    """ 
    API to list division multiplier (multiplier by manager)
    """
    serializer_class = ListDivisionMultipliersSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None)
        property_managers_id = queryset.values('property_manager').distinct()

        employees = Employee.objects.filter(id__in=property_managers_id).order_by('full_name')
        
        serializer = self.get_serializer(employees, many=True)
        data = serializer.data

        multiplier_sum = employees.aggregate(total=Sum('salary_multiplier'))['total'] or 0
        total_count = employees.count()

        division_wide_workload = multiplier_sum/total_count
        division_wide_workload = round(division_wide_workload, 2)

        division_workload_percentage = (division_wide_workload/2.3)*100
        if division_workload_percentage > 100 :
            division_workload_percentage = 100

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {'division_multipliers' : data, 'division_wide_workload' : division_wide_workload, 'division_workload_percentage' : round(division_workload_percentage, 2)}), status=status200)   


class ListPropertiesByManager(generics.ListAPIView):
    """ 
    API to list total properties managed by PM
    """
    serializer_class = ListPropertiesByManagerSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None).order_by('property_manager__full_name')
        property_managers = queryset.values('property_manager').distinct()
        division_properties = queryset.values('property').distinct()
        
        serializer = self.get_serializer(property_managers, many=True, context={'division_properties': division_properties, 'division_manager_id' : division_manager_id})
        data = serializer.data

        total_properties_managed = division_properties.count()

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {'managers_data' : data, 'total_properties_managed' : total_properties_managed}), status=status200)   



class ListDivisonRevenueBreakdown(generics.ListAPIView):
    """ 
    API to list division revenue by percentage
    """
    serializer_class = ListDivisionRevenueBreakdownSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None).order_by('property_manager__full_name')
        property_managers = queryset.values('property_manager').distinct()
        division_properties = queryset.values('property').distinct()

        today = timezone.now()
        current_month = today.month
        current_year = today.year

        total_fee = PropertyManagementFeeRecord.objects.filter(property__in=division_properties, date__year=current_year, date__month=current_month).aggregate(total=Sum('monthly_fee'))['total'] or 0
        if total_fee == 0 :
            total_fee = PropertyManagementFeeRecord.objects.filter(property__in=division_properties, date__year=current_year, date__month=3).aggregate(total=Sum('monthly_fee'))['total'] or 0

        division_revenue = total_fee * 12    
        division_revenue = round(division_revenue, 2)

        serializer = self.get_serializer(property_managers, many=True, context={'division_properties': division_properties, 'division_manager_id' : division_manager_id, 'division_revenue' : division_revenue})
        data = serializer.data

        total_monthly_management_fee = round(total_fee, 2)

        #----calculating bonus projection
        employee_obj = Employee.objects.filter(id=division_manager_id).first()
        job_type = employee_obj.job_type

        if job_type == keys.PORTFOLIO :
            flat_bonus = 500
        else :
            flat_bonus = 1500 

        quarterly_fee = total_monthly_management_fee * 3
        bonus_projection = (quarterly_fee*1)/100 + flat_bonus

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {'managers_data' : data, 'total_monthly_management_fee' : total_monthly_management_fee, 'bonus_projection' : round(bonus_projection, 2)}), status=status200)   



class ListYearlyFeesByManager(generics.ListAPIView):
    """ 
    API to list yeraly fees by manager
    """
    serializer_class = ListYearlyFeesByManagerSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None).order_by('property_manager__full_name')
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, []), status=status200)
        
        property_managers = queryset.values('property_manager').distinct()
        division_properties = queryset.values('property').distinct()
        
        serializer = self.get_serializer(property_managers, many=True, context={'division_properties': division_properties, 'division_manager_id' : division_manager_id})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   




class ApprovePMQuarterlyDetail(APIView):
    """ 
    API to approve PM quarterly detail
    
    """
    permission_classes = [IsAuthenticated]

    def put(self, request, *args, **kwargs):
        id = request.GET.get('id')

        pm_quarterly_detail_obj = PropertyManagerQuarterlyDetails.objects.filter(id=id).first()
        if not pm_quarterly_detail_obj :
            return Response(ResponseHandling.failure_response_message(messages.INCORRECT_ID, ""), status=status400)

        pm_quarterly_detail_obj.status = keys.APPROVED
        pm_quarterly_detail_obj.save()  

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    


class CreateDispute(generics.CreateAPIView):
    """
    Api to create dispute

    """
    serializer_class = CreateDisputeSerializer
    permission_classes = [IsAuthenticated]
   
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save()   

        #-------changing status of PM quarterly detail-----------
        quarterly_detail_id = request.data.get('quarterly_detail')

        pm_quarterly_detail = PropertyManagerQuarterlyDetails.objects.filter(id=quarterly_detail_id).first()
        pm_quarterly_detail.status = keys.DISPUTED
        pm_quarterly_detail.save()

        #-------changing status of PM bonus-------------------
        bonus_id = pm_quarterly_detail.bonus.id

        bonus_obj = EmployeeBonusDetails.objects.filter(id=bonus_id).first()
        bonus_obj.status = keys.DISPUTE_PENDING
        bonus_obj.save()


        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class ViewDisputeReason(generics.RetrieveAPIView):
    """ 
    API to view dispute reason
    """
    serializer_class = ViewDisputeReasonSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        quarterly_detail_id = request.GET.get('quarterly_detail_id')
        
        queryset = Dispute.objects.filter(quarterly_detail=quarterly_detail_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.DISPUTE_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(queryset)
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class GetPMDetailsForDashboard(APIView):
    """ 
    API to get pm details for dashboard
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        
        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, {}), status=status400)

        #---workload------
        pm_workload = employee_obj.salary_multiplier

        #-----total_associations-------
        properties = PropertyAssignment.objects.filter(property_manager=employee_obj, active=True).values('property').distinct()
        total_association = properties.count()

        #-----management fees-------
        latest_date_subquery = PropertyManagementFeeRecord.objects.filter(
        property=OuterRef('property')
        ).order_by('-date').values('date')[:1]

        
        monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        quarterly_fee = monthly_fees * 3
        annual_fee = monthly_fees * 12

        #---------calculating bonus projection---------------
        bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=employee_obj.market)
        bonus_structure_obj = bonus_structure_objs.filter(start_range__lte=annual_fee).filter(Q(end_range__gte=annual_fee) | Q(end_range__isnull=True)).first()
        if bonus_structure_obj :
            bonus_percentage = bonus_structure_obj.percentage
        else :
            bonus_percentage = 0    

        if employee_obj.job_type == keys.ON_SITE :  
            bonus_percentage = 0  

        bonus_projection = (quarterly_fee * bonus_percentage)/100    
        bonus_projection = round(bonus_projection, 2)

        current_year = datetime.now().year
        current_month = datetime.now().month
        if current_month in [1, 2, 3]:
            current_quarter =  1  # Q1
        elif current_month in [4, 5, 6]:
            current_quarter = 2  # Q2
        elif current_month in [7, 8, 9]:
            current_quarter = 3  # Q3
        else:
            current_quarter = 4  # Q4

        last_quarter_bonus_obj = EmployeeBonusDetails.objects.filter(employee=employee_obj, employee_type=keys.PROPERTY_MANAGER, status=keys.PAID).exclude(quarter=current_quarter, year=current_year).last()
        if last_quarter_bonus_obj :
            last_quarter_bonus = last_quarter_bonus_obj.total_bonus
        else :
            last_quarter_bonus = 0    

        change_in_bonus = bonus_projection - last_quarter_bonus

        bonus_obj = EmployeeBonusDetails.objects.filter(employee=employee_obj, employee_type=keys.PROPERTY_MANAGER, status=keys.PAID, quarter=current_quarter, year=current_year).first()
        if bonus_obj :
            current_bonus = bonus_obj.total_bonus
        else :
            current_bonus = ""  

        #--------calculating changes (workload, associations, fees)---------------
        current_month = datetime.now().month
        current_year = datetime.now().year
        properties_gain = PropertyAssignment.objects.filter(property_manager=employee_obj, start_date__year=current_year, start_date__month=current_month).values('property').distinct()
        properties_lost = PropertyAssignment.objects.filter(property_manager=employee_obj, end_date__year=current_year, end_date__month=current_month).values('property').distinct()
        
        change_in_associations = properties_gain.count() - properties_lost.count()

        properties_gain_monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties_gain
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        properties_lost_monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties_lost
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        change_in_monthly_fees = properties_gain_monthly_fees - properties_lost_monthly_fees
        change_in_annual_fees = change_in_monthly_fees * 12 

        pm_salary = employee_obj.salary
        change_in_workload = change_in_annual_fees/pm_salary


        data = {"pm_workload" : pm_workload, "change_in_workload" : change_in_workload, "total_association" : total_association, "change_in_associations" : change_in_associations, "monthly_fees" : monthly_fees, "change_in_monthly_fees" : change_in_monthly_fees, "annual_fee" : annual_fee, "change_in_annual_fees" : change_in_annual_fees, "bonus_projection" : bonus_projection, "change_in_bonus" : change_in_bonus, "current_bonus" : current_bonus}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class ListCompletedReassignment(generics.ListAPIView):
    """ 
    Api to list completed reassignment
    
    """
    serializer_class = ListCompletedReassignmentSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
    
        queryset = ReassignmentRequest.objects.filter(status=keys.COMPLETED).order_by('created')

        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)



class AssignPropertyManager(generics.UpdateAPIView):

    serializer_class = AssignPropertyManagerSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        try :
            with transaction.atomic():
                reassignment_request_id = request.data.get('reassignment_request_id')

                queryset = ReassignmentRequest.objects.filter(id=reassignment_request_id).first()

                serializer = self.get_serializer(queryset, data=request.data, partial=True)
                if not serializer.is_valid(raise_exception=False):
                    errors = serializer.errors
                    err = error_message_function(errors)
                    return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
                serializer.save()

                #--------calling rpa apis-------

                response = rpa_to_update_association()
                if response == "success" : 
                    return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
                else :
                    raise Exception(f"RPA process failed")
        
        except Exception as e :   
            return Response(ResponseHandling.failure_response_message("", str(e)), status=status400)




class ListPMPerformanceDetails(generics.ListAPIView):
    """ 
    API to list property manager performance details
    """
    serializer_class = ListPMPerformanceDetailsSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None)
        property_managers_id = queryset.values('property_manager').distinct()

        employees = Employee.objects.filter(id__in=property_managers_id).order_by('full_name')
        
        serializer = self.get_serializer(employees, many=True, context={'division_manager_id' : division_manager_id})
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   



class GetDMDashboardDetails(APIView):
    """ 
    API to get dm details for dashboard
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
    
        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None)
        property_managers = queryset.values('property_manager').distinct()
        properties = queryset.values('property').distinct()

        total_properties = properties.count()

        #----calculating division workload------

        employees = Employee.objects.filter(id__in=property_managers)

        multiplier_sum = employees.aggregate(total=Sum('salary_multiplier'))['total'] or 0
        total_count = employees.count()

        division_wide_workload = multiplier_sum/total_count
        division_wide_workload = round(division_wide_workload, 2)


        #------calculating monthly fees and bonus projection

        latest_date_subquery = PropertyManagementFeeRecord.objects.filter(
        property=OuterRef('property')
        ).order_by('-date').values('date')[:1]

        
        monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        #----calculating bonus projection
        employee_obj = Employee.objects.filter(id=division_manager_id).first()
        job_type = employee_obj.job_type

        if job_type == keys.PORTFOLIO :
            flat_bonus = 500
        else :
            flat_bonus = 1500 

        quarterly_fee = monthly_fees * 3
        bonus_projection = (quarterly_fee*1)/100 + flat_bonus
        bonus_projection = round(bonus_projection, 2)


        data = {"division_workload" : division_wide_workload, "change_in_workload" : 0.08, "total_properties" : total_properties, "change_in_properties" : 2, "total_monthhly_management_fee" : monthly_fees, "change_in_fee" : 3000, "bonus_projection" : bonus_projection, "change_in_bonus" : 3000}

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   
        


class ListPMLocationUnderDM(generics.ListAPIView):
    """ 
    API to list property manager locations under DM
    """
    serializer_class = ListPMLocationUnderDMSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        
        queryset = PropertyAssignment.objects.filter(division_manager=division_manager_id, active=True).exclude(property_manager=None)
        property_managers_id = queryset.values('property_manager').distinct()

        employees = Employee.objects.filter(id__in=property_managers_id).order_by('full_name')
        
        serializer = self.get_serializer(employees, many=True)
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   



class GetPMDetailsForMap(generics.RetrieveAPIView):
    """ 
    API to get pm details for map (in DM dashboard)
    """
    serializer_class = GetPMDetailsForMapSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):

        division_manager_id = request.GET.get('division_manager_id')
        property_manager_id = request.GET.get('property_manager_id')
        
        queryset = Employee.objects.filter(id=property_manager_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(queryset, context={'division_manager_id' : division_manager_id})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class ListAssociationsLocationUnderPM(generics.ListAPIView):
    """ 
    API to list associations location under PM
    """
    serializer_class = ListAssociationsLocationUnderPMSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, {}), status=status400)

        properties_id = PropertyAssignment.objects.filter(property_manager=employee_obj, active=True).values('property').distinct()
        
        property_obj = Property.objects.filter(id__in=properties_id)
        
        serializer = self.get_serializer(property_obj, many=True)
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   


class ListAssociationsUnderPM(generics.ListAPIView):
    """ 
    API to list associations under PM
    """
    serializer_class = ListAssociationsUnderPMSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, {}), status=status400)

        properties_id = PropertyAssignment.objects.filter(property_manager=employee_obj, active=True).values('property').distinct()
        
        property_obj = Property.objects.filter(id__in=properties_id)
        
        serializer = self.get_serializer(property_obj, many=True, context={'employee_obj' : employee_obj})
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   


class GetAssociationDetailsForMap(generics.RetrieveAPIView):
    """ 
    API to get association details for map (in DM dashboard)
    """
    serializer_class = GetAssociationDetailsForMapSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        property_id = request.GET.get('property_id')

        employee_obj = Employee.objects.filter(user=request.user).first()
        if not employee_obj :
            return Response(ResponseHandling.failure_response_message(messages.EMPLOYEE_DATA_NOT_FOUND, {}), status=status400)
        
        property_obj = Property.objects.filter(id=property_id).first()
        
        serializer = self.get_serializer(property_obj, context={'employee_obj' : employee_obj})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    


class GetRMDashboardDetails(APIView):
    """ 
    API to get rm details for dashboard
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
    
        regional_manager_id = request.GET.get('regional_manager_id')
        
        queryset = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True)
        properties = queryset.values('property').distinct()

        total_properties = properties.count()

        #------calculating monthly fees and bonus projection

        latest_date_subquery = PropertyManagementFeeRecord.objects.filter(
        property=OuterRef('property')
        ).order_by('-date').values('date')[:1]

        
        monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        #----calculating bonus projection----------------

        quarterly_fee = float(monthly_fees) * 3
        bonus_projection = (quarterly_fee * 0.25)/100  
        bonus_projection = round(bonus_projection, 2)  

        current_year = datetime.now().year
        current_month = datetime.now().month
        if current_month in [1, 2, 3]:
            current_quarter =  1  # Q1
        elif current_month in [4, 5, 6]:
            current_quarter = 2  # Q2
        elif current_month in [7, 8, 9]:
            current_quarter = 3  # Q3
        else:
            current_quarter = 4  # Q4

        employee_obj = Employee.objects.filter(id=regional_manager_id).first()    

        last_quarter_bonus_obj = EmployeeBonusDetails.objects.filter(employee=employee_obj, employee_type=keys.REGIONAL_DIRECTOR, status=keys.PAID).exclude(quarter=current_quarter, year=current_year).last()
        if last_quarter_bonus_obj :
            last_quarter_bonus = last_quarter_bonus_obj.total_bonus
        else :
            last_quarter_bonus = 0    

        change_in_bonus = bonus_projection - last_quarter_bonus


        #--------calculating changes (associations, fees)---------------
        current_month = datetime.now().month
        current_year = datetime.now().year
        properties_gain_this_month = PropertyAssignment.objects.filter(regional_director=employee_obj, start_date__year=current_year, start_date__month=current_month).values('property').distinct()
        properties_lost_this_month = PropertyAssignment.objects.filter(regional_director=employee_obj, end_date__year=current_year, end_date__month=current_month).values('property').distinct()
        
        change_in_properties_this_month = properties_gain_this_month.count() - properties_lost_this_month.count()

        properties_gain_monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties_gain_this_month
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        properties_lost_monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties_lost_this_month
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        change_in_monthly_fees = properties_gain_monthly_fees - properties_lost_monthly_fees

        #-----year to date property growth---------
        properties_gain_this_year = PropertyAssignment.objects.filter(regional_director=employee_obj, start_date__year=current_year).values('property').distinct()
        properties_lost_this_year = PropertyAssignment.objects.filter(regional_director=employee_obj, end_date__year=current_year).values('property').distinct()

        change_in_properties_this_year = properties_gain_this_year.count() - properties_lost_this_year.count()

        total_properties_last_year = total_properties - change_in_properties_this_year

        ytd_properties_growth_percentage = ((total_properties - total_properties_last_year)/total_properties_last_year) * 100
        ytd_properties_growth_percentage = round(ytd_properties_growth_percentage, 2)

        #----year to date revenue growth----------
        properties_gain_this_year_monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties_gain_this_year
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        properties_lost_this_yaer_monthly_fees = PropertyManagementFeeRecord.objects.filter(
        property__in=properties_lost_this_year
        ).annotate(
            latest_date_for_property=Subquery(latest_date_subquery)
        ).filter(
            date__year=Extract('latest_date_for_property', 'year'),
            date__month=Extract('latest_date_for_property', 'month')
        ).aggregate(total=Sum('monthly_fee'))['total'] or 0

        change_in_monthly_fees_this_year = properties_gain_this_year_monthly_fees - properties_lost_this_yaer_monthly_fees

        total_monthly_fees_last_year = monthly_fees - change_in_monthly_fees_this_year

        ytd_revenue_growth_percentage = ((monthly_fees - total_monthly_fees_last_year)/total_monthly_fees_last_year) * 100
        ytd_revenue_growth_percentage = round(ytd_revenue_growth_percentage, 2)

        data = {"total_properties" : total_properties, "change_in_properties" : change_in_properties_this_month, "total_monthly_management_fee" : monthly_fees, "change_in_fee" : change_in_monthly_fees, "bonus_projection" : bonus_projection, "change_in_bonus" : change_in_bonus, "ytd_properties_growth_percentage" : ytd_properties_growth_percentage, "ytd_revenue_growth_percentage" : ytd_revenue_growth_percentage}

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   



class ListDMUnderRM(generics.ListAPIView):
    """ 
    API to list division manager under Regionnal mannager
    """
    serializer_class = ListDMUnderRMSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        regional_manager_id = request.GET.get('regional_manager_id')
        
        queryset = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True).exclude(division_manager=None)
        division_managers_id = queryset.values('division_manager').distinct()

        employees = Employee.objects.filter(id__in=division_managers_id).order_by('full_name')
        
        serializer = self.get_serializer(employees, many=True)
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   




class ListDivisionPerformanceMatrix(generics.ListAPIView):
    """ 
    API to list division performance matrix
    """
    serializer_class = ListDivisionPerformanceMatrixSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        regional_manager_id = request.GET.get('regional_manager_id')
        
        property_assignment_queryset = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True)
        markets_ids = property_assignment_queryset.annotate(market=F('property__market')).values('market').distinct()
        
        queryset = MasterDivision.objects.filter(id__in=markets_ids)
        serializer = self.get_serializer(queryset, many=True, context={'regional_manager_id' : regional_manager_id})
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   



class ListRegionWiseFeeGeneration(generics.ListAPIView):
    """ 
    API to list division performance matrix
    """
    serializer_class = ListRegionWiseFeeGenerationSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        regional_manager_id = request.GET.get('regional_manager_id')
        year = request.GET.get('year')
        
        property_assignment_queryset = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True)
        markets_ids = property_assignment_queryset.annotate(market=F('property__market')).values('market').distinct()
        
        queryset = MasterDivision.objects.filter(id__in=markets_ids)
        serializer = self.get_serializer(queryset, many=True, context={'regional_manager_id' : regional_manager_id, "year" : year})
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   



class ListDivisionGrowthRate(generics.ListAPIView):
    """ 
    API to list division growth rate
    """
    serializer_class = ListDivisionGrowthRateSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):

        regional_manager_id = request.GET.get('regional_manager_id')
        
        property_assignment_queryset = PropertyAssignment.objects.filter(regional_director=regional_manager_id, active=True)
        markets_ids = property_assignment_queryset.annotate(market=F('property__market')).values('market').distinct()
        
        queryset = MasterDivision.objects.filter(id__in=markets_ids)
        serializer = self.get_serializer(queryset, many=True, context={'regional_manager_id' : regional_manager_id})
        data = serializer.data

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)   

