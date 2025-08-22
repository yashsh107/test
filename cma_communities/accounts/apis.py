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
from accounts.serializers import *
from helper.pagination import CustomPagination





class GetEmployeeListFromJobTitle(generics.ListAPIView):
    """ 
    Api to list employees
    
    """
    serializer_class = ListEmployeeSerializer
    permission_classes = [IsAuthenticated]

    def list(self, request, *args, **kwargs):
        job_title = request.GET.get('job_title')

        queryset = Employee.objects.filter(job_title=job_title)

        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, []), status=status200)
        
        serializer = self.get_serializer(queryset, many=True)
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)
    

class ListJobTitle(generics.ListAPIView):
    """ 
    Api to list job title
    
    """

    def list(self, request, *args, **kwargs):
        data = [keys.PROPERTY_MANAGER, keys.DIVISION_MANAGERS, keys.REGIONAL_DIRECTOR]

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)
    


class GetManagerPortfolioDetails(generics.RetrieveAPIView):
    """ 
    API to get property manager portfolio details
    """
    serializer_class = GetPropertyManagerPortfolioDetailSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        id = request.GET.get('id')
        instance = Employee.objects.filter(id=id).first()
        serializer = self.get_serializer(instance, context={'request':request})
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)
    

class ListEmployeesLocations(generics.ListAPIView):
    """ 
    Api to list all employees locations
    
    """
    serializer_class = ListEmployeesLocationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):

        queryset = Employee.objects.all().order_by('full_name')
        
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)



class GetRmAndDmList(generics.ListAPIView):
    """ 
    Api to get RM and DM list
    
    """
    serializer_class = GetRmAndDmListSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):

        queryset = Employee.objects.filter(job_title__in=[keys.DIVISION_MANAGERS, keys.REGIONAL_DIRECTOR]).annotate(
            job_priority=Case(
            When(job_title=keys.REGIONAL_DIRECTOR, then=Value(0)),
            When(job_title=keys.DIVISION_MANAGERS, then=Value(1)),
            output_field=IntegerField(),)
            ).order_by('job_priority').distinct()

        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request' : request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)


class GetUserDetail(generics.RetrieveAPIView):
    """ 
    API to get user details
    """
    serializer_class = GetUserDetailSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        queryset = Employee.objects.filter(user=request.user).first()

        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.USER_NOT_EXIST, ""), status=status401)

        serializer = self.get_serializer(queryset)
        data = serializer.data
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)
    
