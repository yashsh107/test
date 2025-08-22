from helper.functions import PaginationResponseHandling
from rest_framework.pagination import PageNumberPagination
from rest_framework.exceptions import NotFound  
from rest_framework.exceptions import APIException
from rest_framework import status


class NotFound(APIException):
    status_code = status.HTTP_200_OK
    default_detail = ('bad_request.')
    default_code = 'bad_request'

class CustomPagination(PageNumberPagination):
    page_size = 10

    def paginate_queryset(self, queryset, request, view=None):
        data, page = PaginationResponseHandling.paginate_queryset(self, queryset, request, view=None)
        return data, page