from rest_framework.response import Response
from rest_framework import generics 
from helper import keys, functions
from rest_framework.permissions import IsAuthenticated
from helper.functions import *
from helper import messages
from django.contrib.auth import authenticate
from rest_framework.views import APIView
from django.db.models import Q
from helper.pagination import CustomPagination
from contract_management.models import *
from contract_management.serializers import *
from helper.cma_database_service import *
from django.utils import timezone
from helper.docusign_functions import *
from django.core.files import File
from django.http import HttpResponse
from django.core.files.base import ContentFile
from django.db import transaction
from django.db.models import F, ExpressionWrapper, fields, Case, When
from django.db.models.functions import Now, Extract
from django.conf import settings
from property_management.authentication import ClientIDAuthentication



class ContractListForPMDM(generics.ListAPIView):
    """Api to get contract list for PM/DM"""

    serializer_class = ContractListForPMDMSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    
    def list(self, request, *args, **kwargs):
        contract_type = request.GET.get('contract_type')

        list_filter = request.GET.get('filter', 'new')

        start_month = request.GET.get('start_month')
        start_year = request.GET.get('start_year')
        search = request.GET.get('search')
        delivery_method = request.GET.get('delivery_method', 'both')
        sort_by = request.GET.get('sort_by')

        queryset = []
        
        if not contract_type : 
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_TYPE_REQUIRED, []), status=status400)
        
        employee_obj = Employee.objects.filter(user=request.user).first()
        if employee_obj :
            employee_type = employee_obj.job_title
        else :
            employee_type = ""           
        
        months = {
            "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
            "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12
        }

        latest_manager_subquery = PropertyAssignment.objects.filter(
            property=OuterRef('association'),
            active=True  # Only active assignments
        ).order_by('-start_date')

        if employee_type == keys.PROPERTY_MANAGER :
            queryset = Contract.objects.filter(created_by=request.user, contract_type=contract_type)
        else :    
            queryset = Contract.objects.filter(contract_type=contract_type)

        queryset = queryset.annotate(
            manager=Subquery(latest_manager_subquery.values('property_manager__full_name')[:1]),
            outstanding_days=Case(
            When(submitted_for_execution_date__isnull=False,
                then=Extract(
                    ExpressionWrapper(
                        timezone.now() - F('submitted_for_execution_date'),
                        output_field=fields.DurationField()
                    ),
                    'day'
                )),
            default=None,
            output_field=fields.IntegerField()
            ),
            start_month_number=Case(
            *[When(start_month=month, then=Value(number)) for month, number in months.items()],
            default=Value(0),  # default to 0 if month is not found (e.g., invalid data)
            output_field=IntegerField()
            )
        )

        
        #-------New Contracts queryset--------------
        
        # new_contracts_queryset = Contract.objects.filter(created_by=request.user, contract_type=contract_type, status__in=[keys.NEW, keys.SUBMITTED_FOR_BOARD_EXECUTION])
        new_contracts_queryset = queryset.filter(status__in=[keys.NEW, keys.SUBMITTED_FOR_BOARD_EXECUTION])

        new_count = new_contracts_queryset.count()
     
        #-------Executed (Pending Final Review) queryset--------------
    
        # executed_queryset = Contract.objects.filter(created_by=request.user, contract_type=contract_type, status=keys.FINAL_REVIEW_PENDING)
        executed_queryset = queryset.filter(status=keys.FINAL_REVIEW_PENDING)
        
        executed_count = executed_queryset.count()
        
        #-------finalized queryset--------------
        
        # finalized_queryset = Contract.objects.filter(created_by=request.user, contract_type=contract_type, status=keys.FINALIZED)
        finalized_queryset = queryset.filter(status=keys.FINALIZED)
        
        finalized_count = finalized_queryset.count()

        #-------draft queryset--------------
        
        # draft_queryset = Contract.objects.filter(created_by=request.user, contract_type=contract_type, status=keys.DRAFT)
        # draft_queryset = queryset.filter(status=keys.DRAFT)

        if employee_type == keys.PROPERTY_MANAGER:
            draft_queryset = queryset.filter(status=keys.DRAFT)
        else:
            draft_queryset = queryset.filter(created_by=request.user, status=keys.DRAFT)
        
        draft_count = draft_queryset.count()

        
        
        if list_filter == "new" :
            queryset = new_contracts_queryset.order_by('created')
            
        elif list_filter == "executed" :
            queryset = executed_queryset.order_by('created')
            
        elif list_filter == "finalized" :
            queryset = finalized_queryset.order_by('created')
            
        elif list_filter == "drafts" :
            queryset = draft_queryset.order_by('created')

        print(queryset)    


        if start_month and start_year :
            queryset = queryset.filter(start_month=start_month, start_year=start_year)   

        if search :
            try:
                search_id = int(search)
                queryset = queryset.filter(Q(association__property_code__contains=search_id))
            except ValueError:
                queryset = queryset.filter(Q(association__name__icontains=search) | Q(manager__icontains=search))

        if delivery_method == keys.EMAIL :
            queryset = queryset.filter(delivery_method=keys.EMAIL)
        elif delivery_method == keys.DOCUSIGN :
            queryset = queryset.filter(delivery_method=keys.DOCUSIGN)   

        if sort_by :
            if sort_by == "outstanding_days_desc" :
                queryset = queryset.order_by('-outstanding_days')  
            elif sort_by == "outstanding_days_asc" :
                queryset = queryset.order_by('outstanding_days')         
            elif sort_by == "added_date_desc" :
                queryset = queryset.order_by('-created')         
            elif sort_by == "added_date_asc" :
                queryset = queryset.order_by('created')         
            elif sort_by == "manager_desc" :
                queryset = queryset.order_by('-manager')         
            elif sort_by == "manager_asc" :
                queryset = queryset.order_by('manager')         
            elif sort_by == "start_date_desc" :
                queryset = queryset.order_by('-start_year', '-start_month_number')   
            elif sort_by == "start_date_asc" :
                queryset = queryset.order_by('start_year', 'start_month_number')   
    
                
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.OPERATION_SUCCESS, {'data': [], 'allcount': [{'title': 'New', 'count': new_count, 'param': 'new'},
            {'title': 'Executed (Pending Final Review)', 'count': executed_count, 'param': 'executed'},
            {'title': 'Finalized', 'count': finalized_count, 'param': 'finalized'},
            {'title': 'Drafts', 'count': draft_count, 'param': 'drafts'},], 'page_info':page_info}),status=status200)
  

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {'data': serializer.data, 'allcount': [{'title': 'New', 'count': new_count, 'param': 'new'},
            {'title': 'Executed (Pending Final Review)', 'count': executed_count, 'param': 'executed'},
            {'title': 'Finalized', 'count': finalized_count, 'param': 'finalized'},
            {'title': 'Drafts', 'count': draft_count, 'param': 'drafts'},], 'page_info':page_info}),status=status200)



class ContractListForContractTeam(generics.ListAPIView):
    """Api to get contracts list for contract team"""

    serializer_class = ContractListForContractTeamSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    
    def list(self, request, *args, **kwargs):
        contract_type = request.GET.get('contract_type')

        list_filter = request.GET.get('filter', 'review_pending')

        start_month = request.GET.get('start_month')
        start_year = request.GET.get('start_year')
        search = request.GET.get('search')
        region = request.GET.get('region')
        delivery_method = request.GET.get('delivery_method', 'both')
        sort_by = request.GET.get('sort_by')

        queryset = []
        
        if not contract_type : 
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_TYPE_REQUIRED, []), status=status400)
        
        months = {
            "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
            "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12
        }
        
        
        latest_manager_subquery = PropertyAssignment.objects.filter(
            property=OuterRef('association'),
            active=True  # Only active assignments
        ).order_by('-start_date')

        queryset = Contract.objects.filter(contract_type=contract_type).annotate(
            manager=Subquery(latest_manager_subquery.values('property_manager__full_name')[:1]),
            outstanding_days=Case(
            When(submitted_for_execution_date__isnull=False,
                then=Extract(
                    ExpressionWrapper(
                        timezone.now() - F('submitted_for_execution_date'),
                        output_field=fields.DurationField()
                    ),
                    'day'
                )),
            default=None,
            output_field=fields.IntegerField()
            ),
            start_month_number=Case(
            *[When(start_month=month, then=Value(number)) for month, number in months.items()],
            default=Value(0),  # default to 0 if month is not found (e.g., invalid data)
            output_field=IntegerField()
            )
        )


        #-------Review Pending queryset--------------
        
        # review_pending_queryset = Contract.objects.filter(contract_type=contract_type, status=keys.NEW)
        review_pending_queryset = queryset.filter(status=keys.NEW) 
        
        review_pending_count = review_pending_queryset.count()
     
        #-------submitted for board queryset--------------
    
        # submitted_for_board_queryset = Contract.objects.filter(contract_type=contract_type, status=keys.SUBMITTED_FOR_BOARD_EXECUTION)
        submitted_for_board_queryset = queryset.filter(status=keys.SUBMITTED_FOR_BOARD_EXECUTION)
        
        submitted_for_board_count = submitted_for_board_queryset.count()
        
        #-------final review pending queryset--------------
        
        # final_review_pending_queryset = Contract.objects.filter(contract_type=contract_type, status=keys.FINAL_REVIEW_PENDING)
        final_review_pending_queryset = queryset.filter(status=keys.FINAL_REVIEW_PENDING)
        
        final_review_pending_count = final_review_pending_queryset.count()

        #-------finalized queryset--------------
        
        # finalized_queryset = Contract.objects.filter(contract_type=contract_type, status=keys.FINALIZED)
        finalized_queryset = queryset.filter(status=keys.FINALIZED)

        finalized_count = finalized_queryset.count()

        #--------draft queryset-----------------
        
        # draft_queryset = Contract.objects.filter(created_by=request.user, contract_type=contract_type, status=keys.DRAFT)
        draft_queryset = queryset.filter(created_by=request.user, status=keys.DRAFT)
        
        draft_count = draft_queryset.count()

        
        if list_filter == "review_pending" :
            queryset = review_pending_queryset.order_by('created')
            
        elif list_filter == "submitted_for_board" :
            queryset = submitted_for_board_queryset.order_by('created')
            
        elif list_filter == "final_review_pending" :
            queryset = final_review_pending_queryset.order_by('created')

        elif list_filter == "finalized" :
            queryset = finalized_queryset.order_by('created')
            
        elif list_filter == "drafts" :
            queryset = draft_queryset.order_by('created')


        if start_month and start_year :
            queryset = queryset.filter(start_month=start_month, start_year=start_year)   

        if search :
            try:
                search_id = int(search)
                queryset = queryset.filter(Q(association__property_code__contains=search_id))
            except ValueError:
                queryset = queryset.filter(Q(association__name__icontains=search) | Q(manager__icontains=search))

        if region :
            queryset = queryset.filter(market=region)                   

        if delivery_method == keys.EMAIL :
            queryset = queryset.filter(delivery_method=keys.EMAIL)
        elif delivery_method == keys.DOCUSIGN :
            queryset = queryset.filter(delivery_method=keys.DOCUSIGN)   

        if sort_by :
            if sort_by == "outstanding_days_desc" :
                queryset = queryset.order_by('-outstanding_days')  
            elif sort_by == "outstanding_days_asc" :
                queryset = queryset.order_by('outstanding_days')         
            elif sort_by == "added_date_desc" :
                queryset = queryset.order_by('-created')         
            elif sort_by == "added_date_asc" :
                queryset = queryset.order_by('created')         
            elif sort_by == "manager_desc" :
                queryset = queryset.order_by('-manager')         
            elif sort_by == "manager_asc" :
                queryset = queryset.order_by('manager')         
            elif sort_by == "start_date_desc" :
                queryset = queryset.order_by('-start_year', '-start_month_number')   
            elif sort_by == "start_date_asc" :
                queryset = queryset.order_by('start_year', 'start_month_number')          

                
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.OPERATION_SUCCESS, {'data': [], 'allcount': [{'title': 'Review Pending', 'count': review_pending_count, 'param': 'review_pending'},
            {'title': 'Submitted For Board Execution', 'count': submitted_for_board_count, 'param': 'submitted_for_board'},
            {'title': 'Final Review Pending', 'count': final_review_pending_count, 'param': 'final_review_pending'},
            {'title': 'Finalized', 'count': finalized_count, 'param': 'finalized'},
            {'title': 'Drafts', 'count': draft_count, 'param': 'drafts'},], 'page_info':page_info}),status=status200)
  

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {'data': serializer.data, 'allcount': [{'title': 'Review Pending', 'count': review_pending_count, 'param': 'review_pending'},
            {'title': 'Submitted For Board Execution', 'count': submitted_for_board_count, 'param': 'submitted_for_board'},
            {'title': 'Final Review Pending', 'count': final_review_pending_count, 'param': 'final_review_pending'},
            {'title': 'Finalized', 'count': finalized_count, 'param': 'finalized'},
            {'title': 'Drafts', 'count': draft_count, 'param': 'drafts'},], 'page_info':page_info}),status=status200)




class GetAssociationDetailsForContract(APIView):
    """
    Api to get associations details for contract

    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs): 
        association_code = request.GET.get('association_code', None)

        if not association_code :
            return Response(ResponseHandling.failure_response_message(messages.ASSOCIATION_CODE_REQUIRED, ""), status=status400)
        
        cma_servicve = ContractService()

        if not cma_servicve.test_connection() :
            return Response(ResponseHandling.failure_response_message(messages.FAILED_TO_CONNECT_CMA_DATABASE, ""), status=status400)
        
        
        data = cma_servicve.get_association_data_by_code(association_code)

        if not data :
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, ""), status=status200)
        
        property_obj = Property.objects.filter(property_code=association_code).first()
        if property_obj :
            no_of_properties = property_obj.property_count
            data['no_of_properties'] = no_of_properties
        
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)




class CreateContract(generics.CreateAPIView):
    """
    Api to create contract

    """
    serializer_class = CreateContractSerializer
    permission_classes = [IsAuthenticated]
   
    def create(self, request, *args, **kwargs):

        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        instance = serializer.save(created_by=request.user, last_modified_by=request.user)   

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {"contract_id" : instance.id}), status=status200)



class AddMoreContractDetails(generics.UpdateAPIView):
    """Api to add more contract details"""

    serializer_class = AddMoreContractDetailsSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.data.get('contract_id')

        contract_obj = Contract.objects.filter(id=contract_id).first()
        if not contract_obj :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)


        serializer = self.get_serializer(contract_obj, data=request.data, partial=True)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save()

        if 'has_management_fee_escalation' in request.data :
            has_escalation = request.data.get('has_management_fee_escalation')
            contract_obj.has_management_fee_escalation = has_escalation
            contract_obj.save()

            contract_obj._fee_escalations.all().delete()

            fee_escalations_data = request.data.get('fee_escalations', [])

            if has_escalation is True and fee_escalations_data :
                fee_escalation_serializer = ManagementFeeEscalationSerializer(data=fee_escalations_data, many=True)
                if not fee_escalation_serializer.is_valid(raise_exception=False):
                    errors = fee_escalation_serializer.errors
                    err = error_message_function(errors)
                    return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
                fee_escalation_serializer.save(contract=contract_obj)


        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    

class EditContractDetails(generics.UpdateAPIView):
    """Api to edit contract details"""

    serializer_class = EditContractDetailsSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.data.get('contract_id')

        contract_obj = Contract.objects.filter(id=contract_id).first()
        if not contract_obj :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)


        serializer = self.get_serializer(contract_obj, data=request.data, partial=True)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save(last_modified_by=request.user)

        if 'has_management_fee_escalation' in request.data :
            has_escalation = request.data.get('has_management_fee_escalation')
            contract_obj.has_management_fee_escalation = has_escalation
            contract_obj.save()

            contract_obj._fee_escalations.all().delete()

            fee_escalations_data = request.data.get('fee_escalations', [])

            if has_escalation is True and fee_escalations_data :
                fee_escalation_serializer = ManagementFeeEscalationSerializer(data=fee_escalations_data, many=True)
                if not fee_escalation_serializer.is_valid(raise_exception=False):
                    errors = fee_escalation_serializer.errors
                    err = error_message_function(errors)
                    return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
                fee_escalation_serializer.save(contract=contract_obj)

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)
    

class SubmitContractDetails(generics.UpdateAPIView):
    """Api to submit contract details"""

    # serializer_class = EditContractDetailsSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()

        queryset.created = timezone.now()
        queryset.status = keys.NEW
        queryset.save()

        #------generating contract---------
        
        context = details_for_contract_template(queryset)
        pdf_file = generate_contract_pdf(context)

        # contract = Contract(title=data.get("title", "Generated Contract"))

        current_datetime = timezone.now().strftime('%Y-%m-%d_%H-%M-%S')
        file_name = f"{queryset.association.name}_{current_datetime}.pdf"
        
        with open(pdf_file.name, 'rb') as f:
            queryset.generated_document.save(file_name, File(f))
        
        queryset.save()
        return Response(ResponseHandling.success_response_message(messages.CONTRACT_SUBMITTED, ""), status=status200)


class GetContractDetails(generics.RetrieveAPIView):
    """ 
    API to get contract details
    """
    serializer_class = GetContractDetailsSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(queryset)
        contract_details = serializer.data

        #-----getting previous contract details of association from CMA company database---------------
        association_code = queryset.association.property_code 
        cma_servicve = ContractService()
        previous_contract_details = cma_servicve.get_association_data_by_code(association_code)

        data = {"previous_contract_details" : previous_contract_details, "contract_details" : contract_details}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    


class SubmitForBoardExecution(generics.UpdateAPIView):
    """Api to submit contract for board execution"""

    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')
        email = request.GET.get('email')
        name = request.GET.get('name')

        if not email or not name :
            return Response(ResponseHandling.failure_response_message(messages.EMAIL_NAME_REQUIRED, {}), status=status400)

        queryset = Contract.objects.filter(id=contract_id).first()

        # document = queryset.generated_document.path

        document = queryset.generated_document.url
        document = request.build_absolute_uri(document)

        contract_type = queryset.contract_type

        if queryset.delivery_method == keys.EMAIL :
            send_email(document, contract_type, email) 
        
        elif queryset.delivery_method == keys.DOCUSIGN :
            envelope_id = send_envelope(document, contract_type, email, name)    
            if not envelope_id :
                return Response(ResponseHandling.failure_response_message(messages.DOCUSIGN_FAILED_TO_SEND_CONTRACT, {}), status=status400)
            
            queryset.docusign_envelope_id = envelope_id

        queryset.submitted_for_execution_date = timezone.now()
        queryset.status = keys.SUBMITTED_FOR_BOARD_EXECUTION
        queryset.sent_to_email = email
        queryset.sent_to_name = name
        queryset.save()
        return Response(ResponseHandling.success_response_message(messages.CONTRACT_SUBMITTED_FOR_BOARD_EXECUTION, ""), status=status200)



class FinalizeContract(generics.UpdateAPIView):
    """Api to finalize executed contract"""

    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        try :
            with transaction.atomic():
                contract_id = request.GET.get('contract_id')

                queryset = Contract.objects.filter(id=contract_id).first()

                if not queryset :
                    return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)     

                # queryset.finalized_date = timezone.now()
                # queryset.status = keys.FINALIZED
                # queryset.save()

                #--------calling rpa apis-------
                if settings.SERVER == "production" :

                    server = "production"

                    association_code = queryset.association.property_code
                    association_name = queryset.association.name
                    association_nick_name = queryset.association.nick_name

                    month = queryset.start_month
                    year = queryset.start_year

                    if queryset.contract_type == keys.ADDENDUM :
                        doc_type = "Addendum"
                    else :
                        doc_type = "Contract"    
                
                    document_url = queryset.executed_document.url
                    document_url = request.build_absolute_uri(document_url)

                    response = rpa_process(document_url, association_code, association_name, doc_type, month, year, contract_id, server, association_nick_name)
                    if response == "success" : 
                        queryset.is_finalize_requested = True
                        queryset.save()
                        return Response(ResponseHandling.success_response_message(messages.CONTRACT_SUBMITTED_FOR_VANTACA, ""), status=status200)
                    else :
                        raise Exception(f"RPA process failed")
                
                elif settings.SERVER == "staging" :

                    server = "staging"

                    association_code = "999"
                    association_name = "Presidential Valley"
                    association_nick_name = "Presidential Valley"

                    month = queryset.start_month
                    year = queryset.start_year

                    if queryset.contract_type == keys.ADDENDUM :
                        doc_type = "Addendum"
                    else :
                        doc_type = "Contract"    
                
                    document_url = queryset.executed_document.url
                    document_url = request.build_absolute_uri(document_url)

                    response = rpa_process(document_url, association_code, association_name, doc_type, month, year, contract_id, server, association_nick_name)
                    if response == "success" : 
                        queryset.is_finalize_requested = True
                        queryset.save()
                        return Response(ResponseHandling.success_response_message(messages.CONTRACT_SUBMITTED_FOR_VANTACA, ""), status=status200)
                    else :
                        raise Exception(f"RPA process failed")

                else :
                    queryset.finalized_date = timezone.now()
                    queryset.status = keys.FINALIZED
                    queryset.save()    

                    return Response(ResponseHandling.success_response_message(messages.CONTRACT_FINALIZED, ""), status=status200)    

        except Exception as e :   
            return Response(ResponseHandling.failure_response_message(messages.RPA_PROCESS_FAILED, str(e)), status=status400)



class DownloadGeneratedContract(generics.RetrieveAPIView):
    """ 
    API to download generated contract
    """
    serializer_class = DownloadGeneratedContractSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(queryset)
        data = serializer.data
   
        return Response(ResponseHandling.success_response_message(messages.CONTRACT_DOWNLOADED, data), status=status200)    



class UploadExecutedContract(generics.UpdateAPIView):
    """Api to upload executed contract """

    serializer_class = UploadExecutedContractSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)
        
        serializer = self.get_serializer(queryset, data=request.data)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save(executed_date=timezone.now(), status=keys.FINAL_REVIEW_PENDING)

        return Response(ResponseHandling.success_response_message(messages.CONTRACT_UPLOADED, ""), status=status200)



class DownloadExecutedContract(generics.RetrieveAPIView):
    """ 
    API to download executed contract
    """
    serializer_class = DownloadExecutedContractSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)

        serializer = self.get_serializer(queryset)
        data = serializer.data
       
        return Response(ResponseHandling.success_response_message(messages.CONTRACT_DOWNLOADED, data), status=status200)    



class ReviewGeneratedContract(APIView):
    """ 
    API to review generated contract
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)

        document_url = queryset.generated_document.url
        document_url = request.build_absolute_uri(document_url)
        response = requests.get(document_url)
       
        response = HttpResponse(response.content, content_type='application/pdf')
        
        response['Content-Disposition'] = 'inline; filename="file.pdf"'
        
        return response
    

class ReviewExecutedContract(APIView):
    """ 
    API to review executed contract
    """
    permission_classes = [IsAuthenticated]

    def get(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)

        document_url = queryset.executed_document.url
        document_url = request.build_absolute_uri(document_url)
        response = requests.get(document_url)
       
        response = HttpResponse(response.content, content_type='application/pdf')
        
        response['Content-Disposition'] = 'inline; filename="file.pdf"'
        
        return response




class DocusignWebhook(APIView):
    """
    Docusign webhook api

    """
   
    def post(self, request, *args, **kwargs):

        webhook_data = request.data

        envelope_id = webhook_data.get("data", {}).get("envelopeId")

        status = webhook_data.get("event")

        if status == "envelope-completed":
            contract = Contract.objects.filter(docusign_envelope_id=envelope_id).first()
            
            if contract:
                document_url = fetch_signed_document_from_docusign(envelope_id)
                if document_url:
                    # Download the signed document
                    signed_document = download_signed_document(document_url)
                    signed_document_file = ContentFile(signed_document)
            
                    current_datetime = timezone.now().strftime('%Y-%m-%d_%H-%M-%S')
                    contract.executed_document.save(f"{contract.association.name}_{current_datetime}.pdf", signed_document_file)
                    contract.status = keys.FINAL_REVIEW_PENDING
                    contract.executed_date = timezone.now()
                    contract.save()     

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)


class ListAssociationsForContract(generics.ListAPIView):
    """ 
    Api to list associations/properties for contract
    
    """
    serializer_class = ListAssociationsForContractSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination

    def list(self, request, *args, **kwargs):
        search = request.GET.get('search', None)

        queryset = Property.objects.all().order_by('name')

        # if search :
        #     queryset = queryset.filter(Q(name__icontains=search) | Q(nick_name__icontains=search) )

        if search :
            try:
                search_id = int(search)
                queryset = queryset.filter(Q(property_code__contains=search_id))
            except ValueError:
                queryset = queryset.filter(Q(name__icontains=search) | Q(nick_name__icontains=search) )
        
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True, context={'request':request})
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.NO_DATA_AVAILABLE, {'data':[],'page_info':page_info}), status=status200)
        
        data = {'data':serializer.data, 'page_info':page_info}
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)


class DeleteContract(generics.DestroyAPIView):
    """ 
    API to delete contracts (draft contracts) 

    """
    permission_classes = [IsAuthenticated]

    def destroy(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        instance = Contract.objects.filter(id=contract_id).first()
        if not instance :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)
        
        instance.delete()
        return Response(ResponseHandling.success_response_message(messages.CONTRACT_DELETED, ""), status=status200)



class ChangeDeliveryMethod(generics.UpdateAPIView):
    """Api to change delivery method"""

    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)


        if queryset.delivery_method == keys.EMAIL :
            queryset.delivery_method = keys.DOCUSIGN
        
        elif queryset.delivery_method == keys.DOCUSIGN :
            queryset.delivery_method = keys.EMAIL
            queryset.docusign_envelope_id = None

        
        # context = details_for_contract_template(queryset)
        # pdf_file = generate_contract_pdf(context)
        
        # with open(pdf_file.name, 'rb') as f:
        #     queryset.generated_document.save(f"new.pdf", File(f))
        
        queryset.save()

        if queryset.status == keys.SUBMITTED_FOR_BOARD_EXECUTION :
            document = queryset.generated_document.url
            document = request.build_absolute_uri(document)

            contract_type = queryset.contract_type

            if queryset.delivery_method == keys.EMAIL :
                send_email(document, contract_type, queryset.sent_to_email) 
            
            elif queryset.delivery_method == keys.DOCUSIGN :
                envelope_id = send_envelope(document, contract_type, queryset.sent_to_email, queryset.sent_to_name)    
                if not envelope_id :
                    return Response(ResponseHandling.failure_response_message(messages.DOCUSIGN_FAILED_TO_SEND_CONTRACT, {}), status=status400)
                
                queryset.docusign_envelope_id = envelope_id
        
            queryset.submitted_for_execution_date = timezone.now()
            queryset.save()
        return Response(ResponseHandling.success_response_message(messages.DELIVERY_METHOD_UPDATED, ""), status=status200)



class UploadUpdatedContract(generics.UpdateAPIView):
    """Api to upload updated contract """

    serializer_class = UploadUpdatedContractSerializer
    permission_classes = [IsAuthenticated]

    def update(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        queryset = Contract.objects.filter(id=contract_id).first()
        if not queryset :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)
        
        serializer = self.get_serializer(queryset, data=request.data)
        if not serializer.is_valid(raise_exception=False):
            errors = serializer.errors
            err = error_message_function(errors)
            return Response(ResponseHandling.failure_response_message(err, ""), status=status400)
        serializer.save()

        return Response(ResponseHandling.success_response_message(messages.CONTRACT_UPLOADED, ""), status=status200)



class GetAssociationBoardDetails(generics.RetrieveAPIView):
    """ 
    API to get association board details
    """
    serializer_class = GetAssociationBoardDetailsSerializer
    permission_classes = [IsAuthenticated]

    def retrieve(self, request, *args, **kwargs):
        contract_id = request.GET.get('contract_id')

        contract_obj = Contract.objects.filter(id=contract_id).first()
        if not contract_obj :
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_ID_NOT_FOUND, {}), status=status400)

        queryset = AssociationBoard.objects.filter(association=contract_obj.association).first()
        
        serializer = self.get_serializer(queryset)
        data = serializer.data
       
        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, data), status=status200)    



class RPAWebhook(APIView):
    """
    RPA webhook api
    """

    authentication_classes = [ClientIDAuthentication] 

    def post(self, request, *args, **kwargs):

        contract_id = request.data.get('contract_id')

        contract_obj = Contract.objects.filter(id=contract_id).first()
        
        if contract_obj :

            if contract_obj.status == keys.FINAL_REVIEW_PENDING :
            
                contract_obj.finalized_date = timezone.now()
                contract_obj.status = keys.FINALIZED
                contract_obj.save()

                #-----adding contract details in contract history-----
                if contract_obj.contract_type == keys.NEW_RENEWAL_CONTRACT :
                    data = get_contract_details(contract_obj)

                    contract_history_serializer = AddContractHistorySerializer(data=data)
                    if contract_history_serializer.is_valid() :
                        contract_history_obj = contract_history_serializer.save(contract_id=contract_obj, association=contract_obj.association)

                        fee_escalations = data.get('fee_escalations')
                        if fee_escalations :
                            fee_escalation_serializer = AddContractFeeEscalatiomHistorySerializer(data=fee_escalations, many=True)  
                            if fee_escalation_serializer.is_valid() :
                                fee_escalation_serializer.save(contract_history=contract_history_obj)

                else :
                    data = get_addendum_details(contract_obj) 
                    print(data)       

                    addendum_history_serializer = AddAddendumHistorySerializer(data=data)
                    if addendum_history_serializer.is_valid() :
                        addendum_history_serializer.save(contract_id=contract_obj, association=contract_obj.association)
        

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, ""), status=status200)



class ContractListForDMRM(generics.ListAPIView):
    """Api to get contract list for DM/RM"""

    serializer_class = ContractListForDMRMSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = CustomPagination
    
    def list(self, request, *args, **kwargs):
        contract_type = request.GET.get('contract_type')

        list_filter = request.GET.get('filter', 'new')

        start_month = request.GET.get('start_month')
        start_year = request.GET.get('start_year')
        search = request.GET.get('search')
        delivery_method = request.GET.get('delivery_method', 'both')
        sort_by = request.GET.get('sort_by')

        queryset = []
        
        if not contract_type : 
            return Response(ResponseHandling.failure_response_message(messages.CONTRACT_TYPE_REQUIRED, []), status=status400)
        
        
        months = {
            "January": 1, "February": 2, "March": 3, "April": 4, "May": 5, "June": 6,
            "July": 7, "August": 8, "September": 9, "October": 10, "November": 11, "December": 12
        }

        latest_manager_subquery = PropertyAssignment.objects.filter(
            property=OuterRef('association'),
            active=True  # Only active assignments
        ).order_by('-start_date')

    
        queryset = Contract.objects.filter(contract_type=contract_type).annotate(
            manager=Subquery(latest_manager_subquery.values('property_manager__full_name')[:1]),
            outstanding_days=Case(
            When(submitted_for_execution_date__isnull=False,
                then=Extract(
                    ExpressionWrapper(
                        timezone.now() - F('submitted_for_execution_date'),
                        output_field=fields.DurationField()
                    ),
                    'day'
                )),
            default=None,
            output_field=fields.IntegerField()
            ),
            start_month_number=Case(
            *[When(start_month=month, then=Value(number)) for month, number in months.items()],
            default=Value(0),  # default to 0 if month is not found (e.g., invalid data)
            output_field=IntegerField()
            )
        )

        #-------My contracts queryset--------------
        my_contracts_queryset = queryset.filter(created_by=request.user)

        my_contract_count = my_contracts_queryset.count()
        
        #-------New Contracts queryset--------------
        new_contracts_queryset = queryset.filter(status__in=[keys.NEW, keys.SUBMITTED_FOR_BOARD_EXECUTION])

        new_count = new_contracts_queryset.count()
     
        #-------Executed (Pending Final Review) queryset--------------
    
        executed_queryset = queryset.filter(status=keys.FINAL_REVIEW_PENDING)
        
        executed_count = executed_queryset.count()
        
        #-------finalized queryset--------------
        
        finalized_queryset = queryset.filter(status=keys.FINALIZED)
        
        finalized_count = finalized_queryset.count()

        #-------draft queryset--------------

        draft_queryset = queryset.filter(created_by=request.user, status=keys.DRAFT)
        
        draft_count = draft_queryset.count()

        
        
        if list_filter == "my_contracts" :
            queryset = my_contracts_queryset.order_by('created')

        elif list_filter == "new" :
            queryset = new_contracts_queryset.order_by('created')
            
        elif list_filter == "executed" :
            queryset = executed_queryset.order_by('created')
            
        elif list_filter == "finalized" :
            queryset = finalized_queryset.order_by('created')
            
        elif list_filter == "drafts" :
            queryset = draft_queryset.order_by('created')

        print(queryset)    


        if start_month and start_year :
            queryset = queryset.filter(start_month=start_month, start_year=start_year)   

        if search :
            try:
                search_id = int(search)
                queryset = queryset.filter(Q(association__property_code__contains=search_id))
            except ValueError:
                queryset = queryset.filter(Q(association__name__icontains=search) | Q(manager__icontains=search))

        if delivery_method == keys.EMAIL :
            queryset = queryset.filter(delivery_method=keys.EMAIL)
        elif delivery_method == keys.DOCUSIGN :
            queryset = queryset.filter(delivery_method=keys.DOCUSIGN)   

        if sort_by :
            if sort_by == "outstanding_days_desc" :
                queryset = queryset.order_by('-outstanding_days')  
            elif sort_by == "outstanding_days_asc" :
                queryset = queryset.order_by('outstanding_days')         
            elif sort_by == "added_date_desc" :
                queryset = queryset.order_by('-created')         
            elif sort_by == "added_date_asc" :
                queryset = queryset.order_by('created')         
            elif sort_by == "manager_desc" :
                queryset = queryset.order_by('-manager')         
            elif sort_by == "manager_asc" :
                queryset = queryset.order_by('manager')         
            elif sort_by == "start_date_desc" :
                queryset = queryset.order_by('-start_year', '-start_month_number')   
            elif sort_by == "start_date_asc" :
                queryset = queryset.order_by('start_year', 'start_month_number')   
    
                
        page, page_info = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
        
        if not queryset:
            return Response(ResponseHandling.failure_response_message(messages.OPERATION_SUCCESS, {'data': [], 'allcount': [{'title': 'My Contracts', 'count': my_contract_count, 'param': 'my_contracts'},
            {'title': 'New', 'count': new_count, 'param': 'new'},
            {'title': 'Executed (Pending Final Review)', 'count': executed_count, 'param': 'executed'},
            {'title': 'Finalized', 'count': finalized_count, 'param': 'finalized'},
            {'title': 'Drafts', 'count': draft_count, 'param': 'drafts'},], 'page_info':page_info}),status=status200)
  

        return Response(ResponseHandling.success_response_message(messages.OPERATION_SUCCESS, {'data': serializer.data, 'allcount': [{'title': 'My Contracts', 'count': my_contract_count, 'param': 'my_contracts'},
            {'title': 'New', 'count': new_count, 'param': 'new'},
            {'title': 'Executed (Pending Final Review)', 'count': executed_count, 'param': 'executed'},
            {'title': 'Finalized', 'count': finalized_count, 'param': 'finalized'},
            {'title': 'Drafts', 'count': draft_count, 'param': 'drafts'},], 'page_info':page_info}),status=status200)
