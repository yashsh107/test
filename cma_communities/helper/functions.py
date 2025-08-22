from django.db.models import F, ExpressionWrapper, IntegerField, Case, When, Sum, Q, DecimalField, OuterRef, Value, Subquery
from django.db.models.functions import Coalesce
from datetime import date, datetime, timedelta
from property_management.models import *
from django.db.models.functions import ExtractYear, ExtractMonth, Cast
from django.db.models import F, Q, Sum, Case, When, ExpressionWrapper, IntegerField, DecimalField, Value, BooleanField
from django.db.models.functions import ExtractDay
from master.serializers import ListBonusStructureDataSerializer
from property_management.serializers import QuarterlyDetailsForPropertyManagerSerializer, QuarterlyDetailsForDivisionManagerSerializer, LostPropertyDetailsSerializer, QuarterlyDetailsForRegionalDirectorSerializer, DivisionManagerQuarterlyDetailSerializer, QuarterlyDetailsForPropertyManagerSerializer2, LostPropertySerializer, PMQuarterlyDetailSerializer, PMLostPropertyDetailSerializer, DMQuarterlyDetailSerializer, RegionalDirectorQuarterlyDetailSerializer, RDQuarterlyDetailSerializer



import logging
import random
# Django and rest_framework import 
from django.conf import settings
from django.core.mail import send_mail, EmailMessage
from rest_framework import status
# Application import
from helper import keys
from user.models import * 
from user.serializers import *
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework.exceptions import APIException
import json
from datetime import datetime
import time
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, Border, Side
from openpyxl.utils import get_column_letter
from io import BytesIO
from django.template.loader import render_to_string
from weasyprint import HTML
import tempfile
import requests
from helper.cma_database_service import *
from num2words import num2words
from django.core.mail import EmailMultiAlternatives
from email.mime.image import MIMEImage
import os
from contract_management.models import ManagementFeeEscalation
from contract_management.serializers import ManagementFeeEscalationSerializer





#-------------------------- STATUS CODE ---------------------------

status200 = status.HTTP_200_OK
status201 = status.HTTP_201_CREATED
status202 = status.HTTP_202_ACCEPTED
status204 = status.HTTP_204_NO_CONTENT
status400 = status.HTTP_400_BAD_REQUEST
status401 = status.HTTP_401_UNAUTHORIZED
status404 = status.HTTP_404_NOT_FOUND


#-------------------------------------- GENERAL FUNCTIONS ------------------------------------

class ResponseHandling:
    def failure_response_message(detail,result):
        """
        error message for failure
        :param detail: message to show in detail
        :param result : message or result to show
        :returns: dictionary
        """
        return {'detail' : detail, 'result' : result}

    def success_response_message(detail,result):
        """
        success message for Success
        :param detail: message to show in detail
        :param result : message or result to show
        :returns: dictionary
        """
        return {'detail' : detail, 'result' : result}


def error_message_function(errors):
    """
    return error message when serializer is not valid
    :param errors: error object
    :returns: string
    """
    for key, values in errors.items():
        error = [value[:] for value in values]
        err = ' '.join(map(str,error))
        return err


#--------Function to generate tokens---------
def get_tokens_for_user(user):
    refresh = RefreshToken.for_user(user)

    return {
        'refresh': str(refresh),
        'access': str(refresh.access_token),
    }  

#----------- 
class NotFound(APIException):
    status_code = status.HTTP_404_NOT_FOUND
    default_detail = ('bad_request.')
    default_code = 'bad_request'  

#------------
class PaginationResponseHandling:
    def paginate_queryset(self, queryset, request, view=None):
        """
        override function to given custom response when page not found
        """
        page_size = self.get_page_size(request)
        if not page_size:
            return None

        paginator = self.django_paginator_class(queryset, page_size)
        page_number = request.query_params.get(self.page_query_param, 1)
        if page_number in self.last_page_strings:
            page_number = paginator.num_pages

        try:
            self.page = paginator.page(page_number)
            total_page = self.page.paginator.num_pages
        except Exception as exc:
            msg = {
                            'detail' : "No Page Found",
                            'result' : "", 
                        }
            raise NotFound(msg)

        if paginator.num_pages > 1 and self.template is not None:
            self.display_page_controls = True

        self.request = request
        page_info = {
            "total_page" : total_page,
            "total_object" : paginator.count,
            "current_page" : int(page_number)
        }
        return list(self.page), page_info




def get_quarter_dates(year, quarter):
    if quarter == 1:
        start_date = date(year, 1, 1)
        end_date = date(year, 3, 31)
    elif quarter == 2:
        start_date = date(year, 4, 1)
        end_date = date(year, 6, 30)
    elif quarter == 3:
        start_date = date(year, 7, 1)
        end_date = date(year, 9, 30)
    elif quarter == 4:
        start_date = date(year, 10, 1)
        end_date = date(year, 12, 31)
    else:
        raise ValueError("Quarter must be between 1 and 4.")
    
    return start_date, end_date



def quaterly_management_fees(employee_type, employee_id, start_period, end_period):

    # start_period = datetime.strptime(start_period, "%Y-%m-%d").date()
    # end_period = datetime.strptime(end_period, "%Y-%m-%d").date()

    current_month = start_period.replace(day=1)
    months = []
    while current_month <= end_period:
        months.append(current_month.strftime("%B"))  # Get month name (e.g., "January")
        current_month += timedelta(days=32)  # Move to the next month
        current_month = current_month.replace(day=1)
    
    if employee_type == keys.PROPERTY_MANAGER :
        queryset = PropertyAssignment.objects.filter(property_manager=employee_id,start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))
    elif employee_type == keys.DIVISION_MANAGERS :
        queryset = PropertyAssignment.objects.filter(division_manager=employee_id,start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))
    else :
        queryset = PropertyAssignment.objects.filter(regional_director=employee_id,start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))

    num = 1
    for month in months:
        month_index = datetime.strptime(month, "%B").month
        twentieth_of_month = start_period.replace(month=month_index, day=20)
        month_key = f"month_{num}"
        queryset = queryset.annotate(**{
            month_key: Case(
                When(
                    # Q(start_date__month__lte=month_index, end_date__month__gte=month_index) &
                    Q(start_date__lte=twentieth_of_month) &
                    (Q(end_date__gt=twentieth_of_month) | Q(end_date__isnull=True)),
                    then=Value(True)
                ),
                default=Value(False),
                output_field=BooleanField()
            )
        })
        num = num + 1

    records = queryset.annotate(
        effective_start=Case(
            When(start_date__gte=start_period, then=F('start_date')),
            default=start_period
        ),
        effective_end=Case(
            When(end_date__isnull=True, then=end_period),  
            When(end_date__lte=end_period, then=F('end_date')),
            default=end_period
        ),
        effective_start_day=ExtractDay('effective_start'),
        effective_end_day=ExtractDay('effective_end'),
        effective_start_year=ExtractYear('effective_start'),
        effective_end_year=ExtractYear('effective_end'),
        effective_start_month=ExtractMonth('effective_start'),
        effective_end_month=ExtractMonth('effective_end')
    ).annotate(
        start_month_count=Case(
            When(effective_start_day__lte=20, then=1),
            default=0,
            output_field=IntegerField()
        ),
        end_month_count=Case(
            When(end_date__isnull=True, then=1), 
            When(effective_end_day__gte=20, then=1),
            default=0,
            output_field=IntegerField()
        )
    ).annotate(
        total_months=ExpressionWrapper(
            (
                (F('effective_end_year') - F('effective_start_year')) * 12 +
                F('effective_end_month') - F('effective_start_month') +
                F('start_month_count') - (1 - F('end_month_count'))
            ),
            output_field=IntegerField()
        )
    ).annotate(
        # monthly_fee=F('property___management_fee__monthly_fee')
        monthly_fee=Coalesce(F('property___management_fee__monthly_fee'), Value(0))
    ).annotate(
        total_fee=ExpressionWrapper(
            F('total_months') * F('monthly_fee'),
            output_field=DecimalField()
        )
    )
    # print(records.values())

    # records_data = PropertyManagementDetailsSerializer(records, many=True).data
    # print(records_data)

    # values = records.values('property_manager').distinct()
    # for value in values :
    #     print(value.get('property_manager'))

    # total_fees = records.aggregate(total_fee=Sum('total_fee'))['total_fee'] or 0

    total_fees = sum(record['total_fee'] for record in records.values('total_fee'))

    return float(total_fees), records


def quarterly_lost_fee(employee_type, employee_id, start_period, end_period) :

    if employee_type == keys.PROPERTY_MANAGER :
        queryset = LostProperty.objects.filter(property_manager=employee_id, date__range=(start_period, end_period))
    elif employee_type == keys.DIVISION_MANAGERS :
        queryset = LostProperty.objects.filter(division_manager=employee_id, date__range=(start_period, end_period))
    else :
        queryset = LostProperty.objects.filter(regional_director=employee_id, date__range=(start_period, end_period))

    queryset = queryset.annotate(monthly_fee=F('property___management_fee__monthly_fee'))
 
    total_fee = queryset.annotate(monthly_fee=F('property___management_fee__monthly_fee')).aggregate(total_fee=Sum('monthly_fee'))['total_fee'] or 0
    
    quarterly_lost_fee = total_fee * 3
    return float(quarterly_lost_fee), queryset
    


def calculate_bonus(employee_type, employee_id, start_period, end_period) :

    sub_total_management_fee_of_quarter, records = quaterly_management_fees(employee_type, employee_id, start_period, end_period)

    total_lost_fee_of_quarter, lost_property_records = quarterly_lost_fee(employee_type, employee_id, start_period, end_period)

    total_management_fee_of_quarter = sub_total_management_fee_of_quarter - total_lost_fee_of_quarter

    annualized_management_fee = total_management_fee_of_quarter * 4
    annualized_lost_fee = total_lost_fee_of_quarter * 4

    
    if employee_type == keys.PROPERTY_MANAGER :
        bonus_calculation_details = {}

        employee_obj = Employee.objects.filter(id=employee_id).first()
        employee_market = employee_obj.market
        employee_name = employee_obj.full_name

        bonus_structure_obj = BonusStructure.objects.filter(division_group__divisions=employee_market, start_range__lte=annualized_management_fee).filter(Q(end_range__gte=annualized_management_fee) | Q(end_range__isnull=True)).first()
        if bonus_structure_obj :
            bonus_percentage = bonus_structure_obj.percentage
        else :
            bonus_percentage = 0    

        total_bonus_for_quarter = (total_management_fee_of_quarter * bonus_percentage)/100    
        total_bonus_for_quarter = round(total_bonus_for_quarter, 2)

        bonus_calculation_details['sub_total_management_fee'] = sub_total_management_fee_of_quarter
        bonus_calculation_details['total_lost_fee_for_quarter'] = total_lost_fee_of_quarter
        bonus_calculation_details['total_management_fee_for_quarter'] = total_management_fee_of_quarter
        bonus_calculation_details['annualized_management_fee'] = annualized_management_fee
        bonus_calculation_details['anualized_lost_fee'] = annualized_lost_fee
        bonus_calculation_details['total_bonus'] = total_bonus_for_quarter

        # bonus_calculation_details.append({'name' : 'Sub-total of management fee', 'value' : sub_total_management_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Total lost fee for quarter', 'value' : total_lost_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Total management fee for quarter', 'value' : total_management_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Annualized management fee', 'value' : annualized_management_fee})
        # bonus_calculation_details.append({'name' : 'Annualized lost fee', 'value' : annualized_lost_fee})
        # bonus_calculation_details.append({'name' : 'Total Bonus', 'value' : total_bonus_for_quarter})

        #------getting quarterly details-------
        quarterly_details = QuarterlyDetailsForPropertyManagerSerializer(records, many=True).data

        #------getting lost property details----
        lost_property_details = LostPropertyDetailsSerializer(lost_property_records, many=True).data

        #-----getting bonus structure--------
        bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=employee_market)
        bonus_structure = ListBonusStructureDataSerializer(bonus_structure_objs, many=True).data

        data = {'bonus_calculation_details' : bonus_calculation_details, 'total_bonus' : total_bonus_for_quarter, 'bonus_structure' : bonus_structure, 'employee_name' : employee_name, 'quarterly_details' : quarterly_details, 'lost_property_details' : lost_property_details}

        return data
    
    elif employee_type == keys.DIVISION_MANAGERS :
        bonus_calculation_details = {}

        employee_obj = Employee.objects.filter(id=employee_id).first()
        job_type = employee_obj.job_type
        employee_name = employee_obj.full_name

        if job_type == keys.PORTFOLIO :
            flat_bonus = 500
        else :
            flat_bonus = 1500

        bonus_on_management_fee = (total_management_fee_of_quarter * 1)/100 

        total_bonus = flat_bonus + bonus_on_management_fee
        total_bonus = round(total_bonus, 2)

        bonus_calculation_details['sub_total_management_fee'] = sub_total_management_fee_of_quarter
        bonus_calculation_details['total_lost_fee_for_quarter'] = total_lost_fee_of_quarter
        bonus_calculation_details['total_management_fee_for_quarter'] = total_management_fee_of_quarter
        bonus_calculation_details['annualized_management_fees'] = annualized_management_fee
        bonus_calculation_details['annualized_lost_fee'] = annualized_lost_fee
        bonus_calculation_details['bonus_on_management_fees'] = bonus_on_management_fee
        bonus_calculation_details['flat_bonus'] = flat_bonus
        bonus_calculation_details['total_bonus'] = total_bonus

        # bonus_calculation_details.append({'name' : 'Sub-total of management fee', 'value' : sub_total_management_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Total lost fee for quarter', 'value' : total_lost_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Total management fee for quarter', 'value' : total_management_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Annualized management fee', 'value' : annualized_management_fee})
        # bonus_calculation_details.append({'name' : 'Annualized lost fee', 'value' : annualized_lost_fee})
        # bonus_calculation_details.append({'name' : '1% Bonus on Management Fees', 'value' : bonus_on_management_fee})
        # bonus_calculation_details.append({'name' : 'Flat Bonus', 'value' : flat_bonus})
        # bonus_calculation_details.append({'name' : 'Total Bonus', 'value' : total_bonus})

        #-------getting details------
        values = records.values('property_manager').distinct()
    
        quarterly_details = QuarterlyDetailsForDivisionManagerSerializer(values, many=True, context={'start_date' : start_period, 'end_date' : end_period}).data

        data = {'bonus_calculation_details' : bonus_calculation_details, 'total_bonus' : total_bonus, 'employee_name' : employee_name, 'quarterly_details' : quarterly_details}

        return data

    else :
        bonus_calculation_details = {}

        employee_obj = Employee.objects.filter(id=employee_id).first()
        employee_name = employee_obj.full_name

        bonus_on_management_fee = (total_management_fee_of_quarter * 0.25)/100  
        bonus_on_management_fee = round(bonus_on_management_fee, 2)

        bonus_calculation_details['sub_total_management_fee'] = sub_total_management_fee_of_quarter
        bonus_calculation_details['total_lost_fee_for_quarter'] = total_lost_fee_of_quarter
        bonus_calculation_details['total_management_fee_for_quarter'] = total_management_fee_of_quarter
        bonus_calculation_details['annualized_management_fee'] = annualized_management_fee
        bonus_calculation_details['annualized_lost_fee'] = annualized_lost_fee
        bonus_calculation_details['bonus_on_management_fees'] = bonus_on_management_fee
        bonus_calculation_details['total_bonus'] = bonus_on_management_fee

        # bonus_calculation_details.append({'name' : 'Sub-total of management fee', 'value' : sub_total_management_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Total lost fee for quarter', 'value' : total_lost_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Total management fee for quarter', 'value' : total_management_fee_of_quarter})
        # bonus_calculation_details.append({'name' : 'Annualized management fee', 'value' : annualized_management_fee})
        # bonus_calculation_details.append({'name' : 'Annualized lost fee', 'value' : annualized_lost_fee})
        # bonus_calculation_details.append({'name' : '0.25% Bonus on Management Fees', 'value' : bonus_on_management_fee})
        # bonus_calculation_details.append({'name' : 'Total Bonus', 'value' : bonus_on_management_fee})

        #-------getting details------
        values = records.values('division_manager').distinct()
    
        quarterly_details = QuarterlyDetailsForRegionalDirectorSerializer(values, many=True, context={'start_date' : start_period, 'end_date' : end_period}).data

        data = {'bonus_calculation_details' : bonus_calculation_details, 'total_bonus' : bonus_on_management_fee, 'employee_name' : employee_name, 'quarterly_details' : quarterly_details}

        return data


def generate_property_manager_bonus_excel(data):

    file_name = f"{data['employee_name']} {data['quarter']}.xlsx"
    
    wb = Workbook()
    ws = wb.active
    ws.title = "Bonus Calculation"

    # Title and employee name with added space
    ws.merge_cells("A1:F1")
    ws["A1"] = f"Quarterly Bonus Worksheet: {data['quarter']}"
    ws["A1"].font = Font(bold=True, size=14)
    ws["A1"].alignment = Alignment(horizontal="center")

    ws.append([])  # Add space below title

    ws.merge_cells("A3:F3")
    ws["A3"] = f"Property Manager : {data['employee_name']}"
    ws["A3"].font = Font(bold=True, size=12)
    ws["A3"].alignment = Alignment(horizontal="center")

    ws.append([])  # Add space below property manager name

    # for detail in data['months'] :


    # Table headers
    headers = [
        "Property Name", data['months'][0], data['months'][1], data['months'][2], "Total Months",
        "2024 Monthly Management Fee", "2024 Total Management Fee"
    ]
    ws.append(headers)
    for col in ws.iter_cols(min_row=5, max_row=5, min_col=1, max_col=len(headers)):
        for cell in col:
            cell.font = Font(bold=True)
            cell.alignment = Alignment(horizontal="center")

    # Adding quarterly details dynamically
    for detail in data["quarterly_details"]:
        row = [
            detail["property_name"],
            "\u2713" if detail["month_1"] else "X",
            "\u2713" if detail["month_2"] else "X",
            "\u2713" if detail["month_3"] else "X",
            detail["total_months"],
            f"${float(detail['monthly_fee']):,.2f}",
            f"${float(detail['total_fee']):,.2f}"
        ]
        ws.append(row)

    # Adding Subtotal row
    ws.append([])
    subtotal_row = [
        "", "", "", "", "", "Subtotal Managed for Q3 2024:", f"${data['sub_total_management_fee']}"
    ]
    ws.append(subtotal_row)
    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True) if cell.column == 6 else None

    # Lost properties section
    ws.append([])
    lost_headers = ["Lost Properties", "", "", "Date Lost", "", "2024 Monthly Management Fee", "Total Lost Quarterly Fee"]
    ws.append(lost_headers)
    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True)
        cell.alignment = Alignment(horizontal="center")
    for lost_property in data["lost_property_details"]:
        row = [
            lost_property["property_name"], "", "",
            lost_property["date_lost"], "",
            f"${float(lost_property['monthly_fee']):,.2f}",
            f"${float(lost_property['total_lost_fee']):,.2f}"
        ]
        ws.append(row)

    # Adding Lost subtotal row
    ws.append([])
    lost_subtotal_row = [
        "", "", "", "", "", "Subtotal Lost for Q3 2024:", f"${data['total_lost_fee_for_quarter']:.2f}"
    ]
    ws.append(lost_subtotal_row)
    for cell in ws[ws.max_row]:
        cell.font = Font(bold=True) if cell.column == 6 else None

    # Total section
    ws.append([])
    ws.append([])
    totals = [
        ("Subtotal Managed for Q3 2024:", f"${data['sub_total_management_fee']}"),
        ("Subtotal Lost for Q3 2024:", f"${data['total_lost_fee_for_quarter']}"),
        ("Total Management Fees for Q3 2024:", f"${data['total_management_fee_for_quarter']}"),
        ("Annualized Management Fees:", f"${data['annualized_management_fee']}"),
        ("Total Q3 2024 Bonus:", f"${data['total_bonus']}")
    ]
    for key, value in totals:
        ws.append([key, value, "", "", "", "", ""])
        for cell in ws[ws.max_row]:
            cell.font = Font(bold=True) if cell.column == 1 else None

    # Bonus structure section
    ws.append([])
    ws.append([])
    ws.append(["", "", "", "", "", "", "Bonus Structure"])
    ws.append(["", "", "", "", "", "Start Range", "End Range", "Percentage"])
    for bonus in data["bonus_structure"]:
        row = ["", "", "", "", "",
            f"${float(bonus['start_range'])}",
            f"${float(bonus['end_range'])}",
            f"{bonus['percentage']}%"
        ]
        ws.append(row)

    # Adjust column widths
    for col in ws.columns:
        max_length = 0
        col_letter = get_column_letter(col[0].column)
        for cell in col:
            # Check if cell is part of a merged range
            if not any(cell.coordinate in merged_range for merged_range in ws.merged_cells.ranges):
                if cell.value:
                    max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[col_letter].width = max_length + 2

    # wb.save(file_name)

    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    return file_stream, file_name


def generate_division_manager_bonus_excel(data):
    file_name = f"{data['employee_name']} {data['quarter']}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Bonus Calculation"


    # Quarter and Division Manager Info
    ws['A1'] = f"Quarterly Bonus Worksheet :"
    ws['A1'].alignment = Alignment(horizontal="center")

    ws['B1'] = data['quarter']
    ws['B1'].alignment = Alignment(horizontal="center")

    ws['A3'] = f"Division Manager :"
    ws['A3'].alignment = Alignment(horizontal="center")

    ws['B3'] = data['employee_name']
    ws['B3'].alignment = Alignment(horizontal="center")
    
    ws['A1'].font = Font(bold=True)
    ws['A3'].font = Font(bold=True)

    # Table Headers
    ws['A6'] = "Property Manager"
    ws['A6'].alignment = Alignment(horizontal="center")
    ws['B6'] = "Quarterly Management Fees"
    ws['B6'].alignment = Alignment(horizontal="center")

    ws['A6'].font = Font(bold=True)
    ws['B6'].font = Font(bold=True)

    # Adding Data Rows
    row = 7  # Start data from row 7
    for detail in data["quarterly_details"]:
        ws[f'A{row}'] = detail['property_manager']
        ws[f'B{row}'] = f"$ {detail['total_management_fee_of_quarter']}"
        row += 1

    # Summary Data (Below the Table)
    row += 2
    # ws[f'A{row}'] = f"Sub Total Management Fees for {data['quarter']}:"
    # ws[f'A{row}'].font = Font(bold=True)
    # ws[f'B{row}'] = f'$ {data["bonus_calculation_details"]["sub_total_management_fee"]}'


    row += 1
    ws[f'A{row}'] = f"Total Management Fees for {data['quarter']}:"
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'$ {data["total_management_fee_for_quarter"]}'

    # row += 1
    # ws[f'A{row}'] = "Annualized Management Fees:"
    # ws[f'A{row}'].font = Font(bold=True)
    # ws[f'B{row}'] = f'$ {data["bonus_calculation_details"]["annualized_management_fees"]}'

    row += 1
    ws[f'A{row}'] = f"Total Lost Fees for {data['quarter']}:"
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'$ {data["total_lost_fee_for_quarter"]}'

    row += 1
    ws[f'A{row}'] = "Annualized Lost Fees:"
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'$ {data["annualized_lost_fee"]}'

    row += 1
    ws[f'A{row}'] = "1% Bonus on Management Fees:"
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'$ {data["bonus_on_management_fees"]}'

    row += 1
    ws[f'A{row}'] = "Flat Bonus:"
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'$ {data["flat_bonus"]}'

    row += 1
    ws[f'A{row}'] = f"Total {data['quarter']} Bonus:"
    ws[f'A{row}'].font = Font(bold=True)
    ws[f'B{row}'] = f'$ {data["total_bonus"]}'

    for col_cells in ws.columns:
        col_letter = col_cells[0].column  # Get the column number
        max_length = 0
        for cell in col_cells:
            if not isinstance(cell, type(ws.cell(row=1, column=1))):  # Skip merged cells
                continue
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[cell.column_letter].width = max_length + 2

    # Save Excel File
    # wb.save(file_name)

    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    return file_stream, file_name



def generate_regional_director_bonus_excel(data):

    file_name = f"{data['employee_name']} {data['quarter']}.xlsx"

    wb = Workbook()
    ws = wb.active
    ws.title = "Bonus Calculation"

    # Title Formatting
    # ws.merge_cells("A1:F1")
    # ws["A1"] = f"Quarterly Bonus Worksheet: {data['quarter']}"
    # ws["A1"].font = Font(bold=True, size=14)
    # ws["A1"].alignment = Alignment(horizontal="center")

    # ws.append([])  # Add space below title

    # ws.merge_cells("A3:F3")
    # ws["A3"] = f"Regional Director : {data['employee_name']}"
    # ws["A3"].font = Font(bold=True, size=12)
    # ws["A3"].alignment = Alignment(horizontal="center")

    #----
    ws['A1'] = f"Quarterly Bonus Worksheet :"
    ws['A1'].alignment = Alignment(horizontal="center")

    ws['B1'] = data['quarter']
    ws['B1'].alignment = Alignment(horizontal="center")

    ws['A3'] = f"Regional Director :"
    ws['A3'].alignment = Alignment(horizontal="center")

    ws['B3'] = data['employee_name']
    ws['B3'].alignment = Alignment(horizontal="center")
    
    ws['A1'].font = Font(bold=True)
    ws['A3'].font = Font(bold=True)

    ws.append([])

    # Table Headers
    ws['A6'] = "Division Manager"
    ws['B6'] = "Quarterly Management Fees"

    for col in ['A', 'B']:
        ws[f'{col}6'].alignment = Alignment(horizontal="center")
        ws[f'{col}6'].font = Font(bold=True)

    # Adding Data Rows
    row = 7
    for detail in data["quarterly_details"]:
        ws[f'A{row}'] = detail['division_manager']
        ws[f'B{row}'] = f"$ {detail['total_management_fee_of_quarter']}"
        row += 1

    # Summary Data
    row += 2
    summary_keys = [
        # "Sub Total Management Fees for",
        # "Total Lost Fees for",
        "Total Management Fees for",
        # "Annualized Management Fees",
        # "Annualized Lost Fees",
        "Bonus on Management Fees",
        f"Total {data['quarter']} Bonus"
    ]

    summary_values = [
        # data["bonus_calculation_details"]["sub_total_management_fee"],
        data["total_management_fee_for_quarter"],
        data["bonus_on_management_fees"],
        data["total_bonus"]
        # data["bonus_calculation_details"]["total_lost_fee_for_quarter"],
        # data["bonus_calculation_details"]["annualized_management_fee"],
        # data["bonus_calculation_details"]["annualized_lost_fee"],
    ]

    for i in range(len(summary_keys)):
        ws[f'A{row}'] = f"{summary_keys[i]} {data['quarter']}:" if "for" in summary_keys[i] else summary_keys[i]
        ws[f'A{row}'].font = Font(bold=True)
        ws[f'B{row}'] = f'$ {summary_values[i]}'
        row += 1

    # Auto-adjust column width while skipping merged cells
    for col_cells in ws.columns:
        col_letter = col_cells[0].column  # Get the column number
        max_length = 0
        for cell in col_cells:
            if not isinstance(cell, type(ws.cell(row=1, column=1))):  # Skip merged cells
                continue
            if cell.value:
                max_length = max(max_length, len(str(cell.value)))
        ws.column_dimensions[cell.column_letter].width = max_length + 2

    # Save Excel File
    # wb.save(file_name)

    file_stream = BytesIO()
    wb.save(file_stream)
    file_stream.seek(0)

    return file_stream, file_name



def property_manager_quaterly_management_details(employee_id, start_period, end_period):

    current_month = start_period.replace(day=1)
    months = []
    while current_month <= end_period:
        months.append(current_month.strftime("%B"))  # Get month name (e.g., "January")
        current_month += timedelta(days=32)  # Move to the next month
        current_month = current_month.replace(day=1)
    
    queryset = PropertyAssignment.objects.filter(property_manager=employee_id,start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))
    
    num = 1
    for month in months:
        month_index = datetime.strptime(month, "%B").month
        twentieth_of_month = start_period.replace(month=month_index, day=20)
        month_key = f"month_{num}"
        queryset = queryset.annotate(**{
            month_key: Case(
                When(
                    # Q(start_date__month__lte=month_index, end_date__month__gte=month_index) &
                    Q(start_date__lte=twentieth_of_month) &
                    (Q(end_date__gt=twentieth_of_month) | Q(end_date__isnull=True)),
                    then=Value(True)
                ),
                default=Value(False),
                output_field=BooleanField()
            )
        })
        num = num + 1

    queryset = queryset.annotate(
        effective_start=Case(
            When(start_date__gte=start_period, then=F('start_date')),
            default=start_period
        ),
        effective_end=Case(
            When(end_date__isnull=True, then=end_period),  
            When(end_date__lte=end_period, then=F('end_date')),
            default=end_period
        ),
        effective_start_day=ExtractDay('effective_start'),
        effective_end_day=ExtractDay('effective_end'),
        effective_start_year=ExtractYear('effective_start'),
        effective_end_year=ExtractYear('effective_end'),
        effective_start_month=ExtractMonth('effective_start'),
        effective_end_month=ExtractMonth('effective_end')
    ).annotate(
        start_month_count=Case(
            When(effective_start_day__lte=20, then=1),
            default=0,
            output_field=IntegerField()
        ),
        end_month_count=Case(
            When(end_date__isnull=True, then=1), 
            When(effective_end_day__gte=20, then=1),
            default=0,
            output_field=IntegerField()
        )
    ).annotate(
        total_months=ExpressionWrapper(
            (
                (F('effective_end_year') - F('effective_start_year')) * 12 +
                F('effective_end_month') - F('effective_start_month') +
                F('start_month_count') - (1 - F('end_month_count'))
            ),
            output_field=IntegerField()
        )
    ).annotate(
        # monthly_fee=F('property___management_fee__monthly_fee')
        monthly_fee=Coalesce(F('property___management_fee__monthly_fee'), Value(0), output_field=DecimalField(max_digits=10, decimal_places=2))
    ).annotate(
        total_fee=ExpressionWrapper(
            F('total_months') * F('monthly_fee'),
            output_field=DecimalField()
        )
    )

    return queryset


def division_manager_quaterly_management_details(employee_id, start_period, end_period):
    
    queryset = PropertyAssignment.objects.filter(division_manager=employee_id, start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))
    queryset = queryset.values('property_manager').distinct()
    return queryset

def regional_director_quaterly_management_details(employee_id, start_period, end_period):
    
    queryset = PropertyAssignment.objects.filter(regional_director=employee_id, start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True))
    queryset = queryset.values('division_manager').distinct()
    return queryset





fee_subquery = PropertyManagementFeeRecord.objects.filter(
    property=OuterRef('property_id')
    # date__gte=OuterRef('effective_start'),  # Dynamic Start Date
    # date__lte=OuterRef('effective_end')     # Dynamic End Date
).values('property').annotate(
    total_fee=Coalesce(Sum('monthly_fee'), Value(0), output_field=DecimalField(max_digits=10, decimal_places=2))
).values('total_fee')


def pm_quaterly_details(employee_id, start_period, end_period, properties, division_manager):

    current_month = start_period.replace(day=1)
    months = []
    while current_month <= end_period:
        months.append(current_month.strftime("%B"))  # Get month name (e.g., "January")
        current_month += timedelta(days=32)  # Move to the next month
        current_month = current_month.replace(day=1)
    
    queryset = PropertyAssignment.objects.filter(property__in=properties, property_manager=employee_id, start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True)).filter(Q(division_manager=division_manager) | Q(division_manager=None))
    
    num = 1
    for month in months:
        month_index = datetime.strptime(month, "%B").month
        twentieth_of_month = start_period.replace(month=month_index, day=20)
        month_key = f"month_{num}"
        queryset = queryset.annotate(**{
            month_key: Case(
                When(
                    # Q(start_date__month__lte=month_index, end_date__month__gte=month_index) &
                    Q(start_date__lte=twentieth_of_month) &
                    (Q(end_date__gt=twentieth_of_month) | Q(end_date__isnull=True)),
                    then=Value(True)
                ),
                default=Value(False),
                output_field=BooleanField()
            )
        })
        num = num + 1

    queryset = queryset.annotate(
        effective_start=Case(
            When(start_date__gte=start_period, then=F('start_date')),
            default=start_period
        ),
        effective_end=Case(
            When(end_date__isnull=True, then=end_period),  
            When(end_date__lte=end_period, then=F('end_date')),
            default=end_period
        ),
        effective_start_day=ExtractDay('effective_start'),
        effective_end_day=ExtractDay('effective_end'),
        effective_start_year=ExtractYear('effective_start'),
        effective_end_year=ExtractYear('effective_end'),
        effective_start_month=ExtractMonth('effective_start'),
        effective_end_month=ExtractMonth('effective_end')
    ).annotate(
        start_month_count=Case(
            When(effective_start_day__lte=20, then=1),
            default=0,
            output_field=IntegerField()
        ),
        end_month_count=Case(
            When(end_date__isnull=True, then=1), 
            When(effective_end_day__gte=20, then=1),
            default=0,
            output_field=IntegerField()
        )
    ).annotate(
        total_months=ExpressionWrapper(
            (
                (F('effective_end_year') - F('effective_start_year')) * 12 +
                F('effective_end_month') - F('effective_start_month') +
                F('start_month_count') - (1 - F('end_month_count'))
            ),
            output_field=IntegerField()
        )
    ).annotate(
        # monthly_fee=F('property___management_fee__monthly_fee')
        # monthly_fee=Coalesce(F('property___management_fee__monthly_fee'), Value(0), output_field=DecimalField(max_digits=10, decimal_places=2))
        monthly_fee=Coalesce(Subquery(fee_subquery), Value(0), output_field=DecimalField(max_digits=10, decimal_places=2)) / Value(3)
    ).annotate(
        total_fee=ExpressionWrapper(
            F('total_months') * F('monthly_fee'),
            output_field=DecimalField()
        )
    ).order_by('property__name')

    return queryset







def calculate_division_bonus(year, quarter, employee_id, pm_approve_by_date, bonus_payout_date, employee_obj, dm_bonus_obj) :
    
    # year = 2024
    # quarter = 4
    # employee_id = 21
    # employee_obj = Employee.objects.filter(id=employee_id).first()
    start_period, end_period = get_quarter_dates(year, quarter)
    employee_market = employee_obj.market
    employee_name = employee_obj.full_name
    job_type = employee_obj.job_type
    print(start_period)
    print(end_period)
    
    
    queryset = PropertyAssignment.objects.filter(division_manager=employee_id, start_date__lte=end_period).filter(Q(end_date__gte=start_period) | Q(end_date__isnull=True)).exclude(property_manager=None)
    property_managers = queryset.values('property_manager').distinct()
    properties = queryset.values('property').distinct()
    
    for property_manager in property_managers :
        property_manager_obj = Employee.objects.filter(id=property_manager['property_manager']).first()
        property_manager_name = property_manager_obj.full_name
        property_manager_market = property_manager_obj.market
        property_manager_job_type = property_manager_obj.job_type

        bonus_obj = EmployeeBonusDetails.objects.create(employee=property_manager_obj, employee_type=keys.PROPERTY_MANAGER, division_manager=employee_obj, quarter=quarter, year=year, pm_approve_by_date=pm_approve_by_date, bonus_payout_date=bonus_payout_date)    

        #------getting quarterly details-------
        # quarterly_management_queryset = property_manager_quaterly_management_details(property_manager_obj, start_period, end_period)
        # quarterly_details = QuarterlyDetailsForPropertyManagerSerializer(quarterly_management_queryset, many=True).data
        quarterly_management_queryset = pm_quaterly_details(property_manager_obj, start_period, end_period, properties, employee_obj)
        quarterly_details = QuarterlyDetailsForPropertyManagerSerializer2(quarterly_management_queryset, many=True, context={'start_period' : start_period, 'end_period' : end_period, 'quarter' : quarter, 'year' : year}).data
        # sub_total_management_fee = quarterly_management_queryset.aggregate(total = Sum(F('total_fee')))['total'] or 0
        # print(sub_total_management_fee)
        
        quarterly_detail_serializer = PMQuarterlyDetailSerializer(data=quarterly_details, many=True)
        if quarterly_detail_serializer.is_valid() :
            quarterly_detail_serializer.save(bonus=bonus_obj)

        pm_quarterly_detail_obj = PropertyManagerQuarterlyDetails.objects.filter(bonus=bonus_obj, total_fee=0) 
        if pm_quarterly_detail_obj :
            pm_quarterly_detail_obj.delete()

        
        # quarterly_details_objs = PropertyManagerQuarterlyDetails.objects.filter(bonus=bonus_obj) 
        pm_properties = PropertyManagerQuarterlyDetails.objects.filter(bonus=bonus_obj).values('property').distinct() 
        for property in pm_properties :
            quarterly_details_objs = PropertyManagerQuarterlyDetails.objects.filter(property=property.get('property'), bonus=bonus_obj)
            if quarterly_details_objs.count() > 1 :
                aggregated_record = quarterly_details_objs.aggregate(
                    month1=Sum(Cast("month1", IntegerField())),
                    month2=Sum(Cast("month2", IntegerField())),
                    month3=Sum(Cast("month3", IntegerField())),
                    total_months=Sum("total_months"),
                    total_fee=Sum("total_fee")
                    )        
                
                aggregated_record["month1"] = True if aggregated_record["month1"] else False
                aggregated_record["month2"] = True if aggregated_record["month2"] else False
                aggregated_record["month3"] = True if aggregated_record["month3"] else False

                monthly_fee = quarterly_details_objs.first().monthly_fee
                property_obj = quarterly_details_objs.first().property
                
                quarterly_details_objs.delete()
                created_obj = PropertyManagerQuarterlyDetails.objects.create(bonus=bonus_obj, property=property_obj, month1=aggregated_record["month1"], month2=aggregated_record["month2"], month3=aggregated_record["month3"], total_months=aggregated_record["total_months"], monthly_fee=monthly_fee, total_fee=round(aggregated_record["total_fee"], 2))
                # if created_obj :
                #     quarterly_details_objs.delete()
        
        
        sub_total_management_fee = PropertyManagerQuarterlyDetails.objects.filter(bonus=bonus_obj).aggregate(total = Sum(F('total_fee')))['total'] or 0    

        #------getting lost property details----
        lost_property_queryset = LostProperty.objects.filter(property_manager=property_manager_obj, division_manager=employee_obj, date__range=(start_period, end_period))
        lost_property_details = LostPropertySerializer(lost_property_queryset, many=True).data
        # total_lost_fee = lost_property_queryset.aggregate(total=Sum('monthly_fee'))['total'] or 0

        lost_property_detail_serializer = PMLostPropertyDetailSerializer(data=lost_property_details, many=True)
        if lost_property_detail_serializer.is_valid() :
            lost_property_detail_serializer.save(bonus=bonus_obj)

        total_quarterly_lost_fee = PropertyManagerLostPropertyDetails.objects.filter(bonus=bonus_obj).aggregate(total = Sum(F('total_lost_fee')))['total'] or 0        


        #-----getting bonus structure--------
        bonus_structure_objs = BonusStructure.objects.filter(division_group__divisions=property_manager_market)
        bonus_structure = ListBonusStructureDataSerializer(bonus_structure_objs, many=True).data

        total_quarterly_management_fee = float(sub_total_management_fee) - float(total_quarterly_lost_fee)
        annualized_management_fee = total_quarterly_management_fee * 4

        bonus_structure_obj = bonus_structure_objs.filter(start_range__lte=annualized_management_fee).filter(Q(end_range__gte=annualized_management_fee) | Q(end_range__isnull=True)).first()
        if bonus_structure_obj :
            bonus_percentage = bonus_structure_obj.percentage
        else :
            bonus_percentage = 0    

        if property_manager_job_type == keys.ON_SITE :  
            bonus_percentage = 0  

        total_bonus = (total_quarterly_management_fee * bonus_percentage)/100    
        total_bonus = round(total_bonus, 2)
        
        # data = {'employee_name' : property_manager_name, 'quarterly_details' : quarterly_details, 'lost_property_details' : lost_property_details, 'bonus_structure' : bonus_structure, 'sub_total_management_fee' : float(sub_total_management_fee), 'total_lost_fee_for_quarter' : float(total_quarterly_lost_fee), 'total_management_fee_for_quarter' : total_quarterly_management_fee, 'annualized_management_fee' : annualized_management_fee, 'total_bonus' : total_bonus}

        bonus_obj.total_quarterly_management_fee = total_quarterly_management_fee
        bonus_obj.total_bonus = total_bonus
        bonus_obj.sub_total_management_fee = round(sub_total_management_fee, 2)
        bonus_obj.total_quarterly_lost_fee = total_quarterly_lost_fee
        bonus_obj.status = keys.PM_APPROVAL_PENDING
        bonus_obj.save()



    #-----calculating for division manager-------------
    # dm_bonus_obj = EmployeeBonusDetails.objects.create(employee=employee_obj, employee_type=keys.DIVISION_MANAGERS, quarter=quarter, year=year)    

    quarterly_details = DivisionManagerQuarterlyDetailSerializer(property_managers, many=True, context={'quarter' : quarter, 'year' : year, 'division_manager' : employee_obj}).data

    dm_quarterly_detail_serializer = DMQuarterlyDetailSerializer(data=quarterly_details, many=True)
    if dm_quarterly_detail_serializer.is_valid() :
        dm_quarterly_detail_serializer.save(bonus=dm_bonus_obj)

    dm_quarterly_detail_obj = DivisionManagerQuarterlyDetails.objects.filter(bonus=dm_bonus_obj, quarterly_management_fee=0) 
    if dm_quarterly_detail_obj :
        dm_quarterly_detail_obj.delete()

    employee_bonus_obj = EmployeeBonusDetails.objects.filter(employee_type=keys.PROPERTY_MANAGER, division_manager=employee_obj, quarter=quarter, year=year, total_quarterly_management_fee=0)    
    if employee_bonus_obj :
        employee_bonus_obj.delete()


    if job_type == keys.PORTFOLIO :
        flat_bonus = 500
    else :
        flat_bonus = 1500 


    total_management_fee_for_quarter = DivisionManagerQuarterlyDetails.objects.filter(bonus=dm_bonus_obj).aggregate(total = Sum(F('quarterly_management_fee')))['total'] or 0    

    bonus_on_management_fee = (total_management_fee_for_quarter * 1)/100 

    total_bonus = flat_bonus + bonus_on_management_fee
    total_bonus = round(total_bonus, 2)

    lost_fee = LostProperty.objects.filter(division_manager=employee_obj, date__range=(start_period, end_period)).aggregate(total=Sum('monthly_fee'))['total'] or 0
    total_lost_fee = lost_fee * 3

    dm_bonus_obj.total_quarterly_management_fee = total_management_fee_for_quarter
    dm_bonus_obj.total_bonus = total_bonus
    dm_bonus_obj.total_quarterly_lost_fee = total_lost_fee
    dm_bonus_obj.status = keys.PM_APPROVAL_PENDING
    dm_bonus_obj.save()

    # lost_fee = LostProperty.objects.filter(division_manager=employee_id, date__range=(start_period, end_period)).aggregate(total=Sum('monthly_fee'))['total'] or 0
    # annualized_lost_fee = lost_fee * 4
    
    # data = {'employee_name' : employee_name, 'quarterly_details' : quarterly_details, 'total_management_fee_for_quarter' : float(total_management_fee_for_quarter), 'bonus_on_management_fees' : float(bonus_on_management_fee), 'flat_bonus' : flat_bonus, 'total_bonus' : float(total_bonus), 'total_lost_fee_for_quarter' : float(lost_fee), 'annualized_lost_fee' : float(annualized_lost_fee)}
    
    

    # dm_bonus_obj = EmployeeBonusDetails.objects.filter(employee=employee_obj, quarter=quarter, year=year).first()
    # if dm_bonus_obj :
    #     dm_bonus_obj.total_quarterly_management_fee = total_management_fee_for_quarter
    #     dm_bonus_obj.total_bonus = total_bonus
    #     dm_bonus_obj.bonus_details = data 
    #     dm_bonus_obj.save()


def calculate_regional_director_bonus(year, quarter, employee_id, rm_approve_by_date, bonus_payout_date) :
    employee_obj = Employee.objects.filter(id=employee_id).first()
    start_date, end_date = get_quarter_dates(year, quarter)

    rd_bonus_obj = EmployeeBonusDetails.objects.create(employee=employee_obj, employee_type=keys.REGIONAL_DIRECTOR, quarter=quarter, year=year, rm_approve_by_date=rm_approve_by_date, bonus_payout_date=bonus_payout_date)    

    if employee_obj.full_name == "Robyn Hicks" : 
        queryset = PropertyAssignment.objects.filter(regional_director=employee_id, start_date__lte=end_date).filter(Q(end_date__gte=start_date) | Q(end_date__isnull=True)).exclude(division_manager=None).exclude(division_manager__market__in=[1, 2])
    else :
        queryset = PropertyAssignment.objects.filter(regional_director=employee_id, start_date__lte=end_date).filter(Q(end_date__gte=start_date) | Q(end_date__isnull=True)).exclude(division_manager=None).filter(division_manager__market__in=[1, 2])
    
    division_managers = queryset.values('division_manager').distinct()

    quarterly_details = RegionalDirectorQuarterlyDetailSerializer(division_managers, many=True, context={'start_date' : start_date, 'end_date' : end_date, 'quarter' : quarter, 'year' : year}).data  
    
    rd_quarterly_detail_serializer = RDQuarterlyDetailSerializer(data=quarterly_details, many=True)
    if rd_quarterly_detail_serializer.is_valid() :
        rd_quarterly_detail_serializer.save(bonus=rd_bonus_obj)

    rd_quarterly_detail_obj = RegionalDirectorQuarterlyDetails.objects.filter(bonus=rd_bonus_obj, quarterly_management_fee=0) 
    if rd_quarterly_detail_obj :
        rd_quarterly_detail_obj.delete()    

    total_management_fee_for_quarter = RegionalDirectorQuarterlyDetails.objects.filter(bonus=rd_bonus_obj).aggregate(total = Sum(F('quarterly_management_fee')))['total'] or 0        

    total_bonus = (total_management_fee_for_quarter * 0.25)/100  
    total_bonus = round(total_bonus, 2)    

    lost_fee = LostProperty.objects.filter(regional_director=employee_obj, date__range=(start_date, end_date)).aggregate(total=Sum('monthly_fee'))['total'] or 0
    total_lost_fee = lost_fee * 3

    rd_bonus_obj.total_quarterly_management_fee = total_management_fee_for_quarter
    rd_bonus_obj.total_bonus = total_bonus
    rd_bonus_obj.total_quarterly_lost_fee = total_lost_fee
    rd_bonus_obj.status = keys.DM_APPROVAL_PENDING
    rd_bonus_obj.save()


#------function to send email notification--------
def send_notification(message, recipient_list) :

    subject = "Reminder"

    email = EmailMessage(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,  # From email (usually your email)
        recipient_list  # To email (recipient's email)
    )
   
    email.send()  # Send the email


def send_notification_with_gif(message, recipient_list):
    subject = "Reminder"
    from_email = settings.DEFAULT_FROM_EMAIL

    # Create the email message
    email = EmailMultiAlternatives(
        subject,
        "",  # Plain text part (can be blank)
        from_email,
        recipient_list
    )

    # Embed the GIF into the HTML body using Content-ID
    html_content = f"""
        <html>
            <body>
                <p>{message}</p>
                <img src="cid:dragon_gif" alt="Dragon">
            </body>
        </html>
    """
    email.attach_alternative(html_content, "text/html")

    # Attach the GIF with a Content-ID
    gif_url = "https://cma-production-bucket.s3.amazonaws.com/media/template_image/unnamed.gif"

    response = requests.get(gif_url)

    if response.status_code == 200:
        img = MIMEImage(response.content, _subtype="gif")
        img.add_header("Content-ID", "<dragon_gif>")
        img.add_header("Content-Disposition", "inline", filename="dragon.gif")
        email.attach(img)
    else:
        print("❌ Failed to download GIF from URL.")

    email.send()


#-------function to send email-----------
def send_email(document_url, contract_type, recipient_email):
    if contract_type == keys.NEW_RENEWAL_CONTRACT :
        subject = "CMA Contract For Execution"
        message = "Dear Board,\n\nThank you for entrusting CMA to manage your association. As a follow-up to your discussion with your manager, an updated CMA contract is attached for your review and signature. We kindly request that you return the signed contract within 5 business days. Completing this process will ensure we are aligned regarding expectations for the year ahead.\n\nIf you have any questions, please contact your manager or division manager. We appreciate your partnership and thank you for being a valued client of Community Management Associates.\n\n\n Sincerely,\nCommunity Management Associates, Inc."
    else :
        subject = "CMA Addendum For Execution"
        message = "Dear Board,\n\nThank you for entrusting CMA to manage your association. As a follow-up to your discussion with your manager, an updated CMA addendum is attached for your review and signature. We kindly request that you return the signed addendum within 5 business days. Completing this process will ensure we are aligned regarding expectations for the year ahead.\n\nIf you have any questions, please contact your manager or division manager. We appreciate your partnership and thank you for being a valued client of Community Management Associates.\n\n\n Sincerely,\nCommunity Management Associates, Inc."

    subject = subject
    message = message

    # document_url = "https://arang-staging.s3.amazonaws.com/media/variant/images/New_testing_document.pdf"
    
    # Download the file 
    response = requests.get(document_url)
    if response.status_code != 200:
        raise Exception(f"Failed to fetch document. Status code: {response.status_code}")

    document_test = response.content
    file_in_memory = BytesIO(document_test)
    
    # Attach the contract document
    # contract_file_path = file_in_memory  # Path to the document file
    email = EmailMessage(
        subject,
        message,
        settings.DEFAULT_FROM_EMAIL,  # From email (usually your email)
        [recipient_email]  # To email (recipient's email)
    )

    # email.content_subtype = "html"
    
    # Attach the contract document (using the file path)
    email.attach('', file_in_memory.read(), 'application/pdf')  # Attach the file to the email
    email.send()  # Send the email



#-------function to generate pdf-------------
def generate_contract_pdf(context):
    market = context.get('market')
    service_type = context.get('service_type')
    assoc_type_id = context.get('assoc_type_id')
    contract_type = context.get('contract_type')
    print(market, service_type, assoc_type_id)

    if contract_type == keys.NEW_RENEWAL_CONTRACT :

        if market == "Atlanta" and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '1_template.html'
        elif market == "Atlanta" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '2_template.html'
        elif market == "Atlanta" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '2_template.html'
        elif market == "Atlanta" and service_type.lower() == keys.FINANCIAL_ONLY.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '3_template.html'
        elif market == "Birmingham" and service_type.lower() == keys.FINANCIAL_ONLY.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '7_template.html'
        elif market == "Birmingham" and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '4_template.html'
        elif market == "Birmingham" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (-4, -1, -5) :
            template = '5_template.html'
        elif market == "Birmingham" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (1, -2, 2) :
            template = '6_template.html'
        elif market == "Birmingham" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (-4, -1, -5) :
            template = '5_template.html'
        elif market == "Birmingham" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (1, -2, 2) :
            template = '6_template.html'
        elif market == "Fairhope" and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '24_template.html'
        elif market == "Fairhope" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (-4, -1, -5) :
            template = '25_template.html'
        elif market == "Fairhope" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (-4, -1, -5) :
            template = '25_template.html'
        elif market == "Fairhope" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (1, -2, 2) :
            template = '26_template.html'
        elif market == "Fairhope" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (1, -2, 2) :
            template = '26_template.html'
        elif market == "Fairhope" and service_type.lower() == keys.FINANCIAL_ONLY.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '27_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (-4, -1, -5) :
            template = '19_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (1, -2, 2) :
            template = '20_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (-4, -1, -5) :
            template = '21_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (-4, -1, -5) :
            template = '21_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (1, -2, 2) :
            template = '22_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (1, -2, 2) :
            template = '22_template.html'
        elif market in ["Destin", "Santa Rosa"] and service_type.lower() == keys.FINANCIAL_ONLY.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '23_template.html'
        elif market == "Nashville" and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '28_template.html'
        elif market == "Nashville" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '29_template.html'
        elif market == "Nashville" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '29_template.html'
        elif market == "Nashville" and service_type.lower() == keys.FINANCIAL_ONLY.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '30_template.html'
        elif market == "Mississippi" and service_type.lower() == keys.ON_SITE.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '34_template.html'
        elif market == "Mississippi" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (-4, -1, -5) :
            template = '35_template.html'
        elif market == "Mississippi" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (-4, -1, -5) :
            template = '35_template.html'
        elif market == "Mississippi" and service_type.lower() == keys.FULL_SERVICE.lower() and assoc_type_id in (1, -2, 2) :
            template = '36_template.html'
        elif market == "Mississippi" and service_type.lower() == keys.HYBRID.lower() and assoc_type_id in (1, -2, 2) :
            template = '36_template.html'
        elif market == "Mississippi" and service_type.lower() == keys.FINANCIAL_ONLY.lower() and assoc_type_id in (1, -2, 2, -4, -1, -5) :
            template = '37_template.html'
        else :
            template = 'contract.html'

    else :
        if service_type.lower() == keys.ON_SITE.lower() :  
            template = '31_template.html' 
        elif service_type.lower() == keys.FULL_SERVICE.lower() :    
            template = '32_template.html' 
        else :
            template = '33_template.html'     

    # template = '37_template.html'

    base_url = settings.FONT_BASE_URL
    html_string = render_to_string(template, context)
    temp_pdf = tempfile.NamedTemporaryFile(suffix=".pdf", delete=False)
    HTML(string=html_string, base_url=base_url).write_pdf(temp_pdf.name)
    return temp_pdf


def get_token_for_rpa() :
    """function to get token for rpa"""

    url = "https://cloud.uipath.com/identity_/connect/token"
    headers = {
        "Content-Type": "application/x-www-form-urlencoded"
    }
    data = {
        "client_id": "5d353d57-5be9-489b-9b66-69fb1acbdc24",
        "client_secret": "x*Fwv2sm?3m~YbdsS8ESho)bC2d?oZQip~Y4S$qm(gP3h4IdPv(QWyToIh$y)*Y8",
        "grant_type": "client_credentials",
        "scope": "OR.Queues.Write OR.Queues.Read"
    }

    response = requests.post(url, headers=headers, data=data)

    if response.status_code == 200:
        token_info = response.json()
        return token_info['access_token']
    else:
        raise Exception(f"Failed to retrieve token: {response.status_code} - {response.text}")


def rpa_process(document, association_code, association_name, doc_type, month, year, contract_id, server, association_nick_name):
    """
    function to call RPA process to upload contract 
    """
    # url = f"https://cloud.uipath.com/cmarxwncsm/DefaultTenant/orchestrator_/odata/Queues/UiPathODataSvc.AddQueueItem"
    url = f"https://cloud.uipath.com/guiehxpo/DefaultTenant/orchestrator_/odata/Queues/UiPathODataSvc.AddQueueItem"
    headers = {
        'Content-Type': 'application/json',
        'X-UIPATH-OrganizationUnitId': '103777',
        "Authorization": f"Bearer {get_token_for_rpa()}"
    }

    payload = {
        "itemData": {
            "Priority": "High",
            "Name": "CreateActionItem_Queue",
            "SpecificContent": {
                "AssociationCode": association_code,
                "AssociationName": association_name,
                "AssociationNickname" : association_nick_name,
                "Attachment": document,
                "ActionType": "z Testing - contract doc (Yash)",
                "docType": doc_type,
                "Month" : month,
                "Year" : year,
                "ContractId" : contract_id,
                "Server" : server
            
            },
            "Reference": ""
        }
    }

   
    response = requests.post(url, headers=headers, json=payload)
    print(response.text)
    if response.status_code == 201:
        return "success"
    else:
        raise Exception(f"RPA failed: {response.status_code} - {response.text}")
    


def rpa_to_update_association():
    """
    function to call RPA process to update association (for manager reassignment)
    """
    url = f"https://cloud.uipath.com/cmarxwncsm/DefaultTenant/orchestrator_/odata/Queues/UiPathODataSvc.AddQueueItem"
    headers = {
        'Content-Type': 'application/json',
        'X-UIPATH-OrganizationUnitId': '92730',
        "Authorization": f"Bearer {get_token_for_rpa()}"
    }

    payload = {
            "itemData": {
            "Priority": "High",
            "Name": "UpdateAssociationQueue",
            "SpecificContent": {
                "Association": "Presidential Valley",
                "Code": "999",
                "Manager": "Model",
                "Division Manager": ""
            },
            "Reference": ""
        }
    }

   
    response = requests.post(url, headers=headers, json=payload)
    print(response.text)
    if response.status_code == 201:
        return "success"
    else:
        raise Exception(f"RPA failed: {response.status_code} - {response.text}")
    




#-----function to get details for contract template-------

def details_for_contract_template(queryset) :
    association_code = queryset.association.property_code 
    cma_servicve = ContractService()
    previous_contract_details = cma_servicve.get_association_data_by_code(association_code)

    if queryset.is_changing_service_type == True :
        service_type = queryset.service_type
    else :
        service_type =  previous_contract_details.get('service_type')    

    if queryset.is_changing_property_inspections == True :
        property_inspection_frequency = queryset.property_inspection_frequency
        property_inspection_count = queryset.property_inspection_count
    else :
        property_inspection_frequency = previous_contract_details.get('visit_frequency')    
        property_inspection_count = previous_contract_details.get('number_of_property_visits')    

    if queryset.is_changing_manager_meeting_schedule == True :
        virtual_manager_meetings_per_year = queryset.virtual_manager_meetings_per_year
        in_person_manager_meetings_per_year = queryset.in_person_manager_meetings_per_year    
    else :
        virtual_manager_meetings_per_year = previous_contract_details.get('number_of_virtual_meetings_per_year')    
        in_person_manager_meetings_per_year = previous_contract_details.get('number_of_in_person_meetings_per_year')    

    if queryset.is_changing_management_fee == True :
        monthly_fee = queryset.new_management_fee
    else :
        monthly_fee = previous_contract_details.get('monthly_management_fee')            

    if queryset.is_changing_annual_meeting_schedule == True :
        if queryset.additional_virtual_annual_meeting == True :
            additional_meeting = "virtual"
        elif queryset.additional_in_person_annual_meeting == True :
            additional_meeting = "in-person"    
        else :
            additional_meeting = "no"  
    else :
        if previous_contract_details.get('additional_virtual_annual_meeting').lower() == "y" :
            additional_meeting = "virtual"
        elif previous_contract_details.get('additional_in_person_annual_meeting').lower() == "y" :
            additional_meeting = "in-person"
        else :
            additional_meeting = "no"

    if queryset.is_contract_term_gt_12_months == True :
        no_of_months = queryset.no_of_months
    else :
        no_of_months = 12   

    association_name =  queryset.association.name
    if not association_name.strip().endswith('.'):
        association_name = association_name.strip() + '.'

    monthly_fee = "{:,.2f}".format(monthly_fee)    


    fee_escalation_obj = ManagementFeeEscalation.objects.filter(contract=queryset)
    if fee_escalation_obj :
        fee_escalations = ManagementFeeEscalationSerializer(fee_escalation_obj, many=True).data
    else :
        fee_escalations = []    


    if in_person_manager_meetings_per_year > 1 :
        meeting_text = "meetings"    
    else :
        meeting_text = "meeting"     

    if property_inspection_count > 1 :
        times_text = "times"
        drive_text = "drives"
    else :
        times_text = "time"
        drive_text = "drive"


    context = {
        "contract_type" : queryset.contract_type,
        "market" : queryset.market,
        "service_type" : service_type,
        "assoc_type_id" : queryset.association.assoc_type_id,
        "association_name": association_name,
        # "agreement_date": f'{queryset.start_month, queryset.start_year}',
        "start_month": queryset.start_month,
        "start_year": queryset.start_year,
        "county": queryset.county,
        "no_of_properties" : queryset.association.property_count,
        "no_of_build_out_lots" : queryset.no_of_built_out_units,
        "development_name": queryset.association.name,
        "property_inspection_frequency" : property_inspection_frequency,
        "property_inspection_count" : property_inspection_count,
        "property_inspection_count_in_words" : num2words(property_inspection_count).title(),
        "virtual_manager_meetings_per_year" : virtual_manager_meetings_per_year,
        "virtual_manager_meetings_per_year_in_words" : num2words(virtual_manager_meetings_per_year).title(),
        "in_person_manager_meetings_per_year" : in_person_manager_meetings_per_year,
        "in_person_manager_meetings_per_year_in_words" : num2words(in_person_manager_meetings_per_year).title(),
        "additional_meeting" : additional_meeting,
        "monthly_management_fee" : monthly_fee,
        "no_of_months" : no_of_months,
        "no_of_months_in_words" : num2words(no_of_months).title(),
        "fee_escalations" : fee_escalations,
        "meeting_text" : meeting_text,
        "times_text" : times_text,
        "drive_text" : drive_text
    }
    
    return context


#---- function to get contract details

def get_contract_details(queryset) :

    association_code = queryset.association.property_code 
    cma_servicve = ContractService()
    previous_contract_details = cma_servicve.get_association_data_by_code(association_code)

    if queryset.is_changing_service_type == True :
        service_type = queryset.service_type
    else :
        service_type =  previous_contract_details.get('service_type')    

    if queryset.is_changing_property_inspections == True :
        property_inspection_frequency = queryset.property_inspection_frequency
        property_inspection_count = queryset.property_inspection_count
    else :
        property_inspection_frequency = previous_contract_details.get('visit_frequency')    
        property_inspection_count = previous_contract_details.get('number_of_property_visits')    

    if queryset.is_changing_manager_meeting_schedule == True :
        virtual_manager_meetings_per_year = queryset.virtual_manager_meetings_per_year
        in_person_manager_meetings_per_year = queryset.in_person_manager_meetings_per_year    
    else :
        virtual_manager_meetings_per_year = previous_contract_details.get('number_of_virtual_meetings_per_year')    
        in_person_manager_meetings_per_year = previous_contract_details.get('number_of_in_person_meetings_per_year')    

    if queryset.is_changing_management_fee == True :
        monthly_fee = queryset.new_management_fee
        fee_variance = queryset.fee_variance
        fee_decrease_explanation = queryset.fee_decrease_explanation
    else :
        monthly_fee = previous_contract_details.get('monthly_management_fee')      
        fee_variance = 0
        fee_decrease_explanation = None
      
    previous_monthly_fee = previous_contract_details.get('monthly_management_fee')      

    fee_escalation_obj = ManagementFeeEscalation.objects.filter(contract=queryset)
    if fee_escalation_obj :
        has_management_fee_escalation = True
        fee_escalations = ManagementFeeEscalationSerializer(fee_escalation_obj, many=True).data
    else :
        has_management_fee_escalation = False
        fee_escalations = []    
     

    if queryset.is_changing_annual_meeting_schedule == True : 
        additional_virtual_annual_meeting = queryset.additional_virtual_annual_meeting
        additional_in_person_annual_meeting = queryset.additional_in_person_annual_meeting
    else :    
        if previous_contract_details.get('additional_virtual_annual_meeting').lower() == "y" :
            additional_virtual_annual_meeting = True
        else :
            additional_virtual_annual_meeting = False

        if previous_contract_details.get('additional_in_person_annual_meeting').lower() == "y" :
            additional_in_person_annual_meeting = True
        else :
            additional_in_person_annual_meeting = False


    context = {
        "market" : queryset.market,
        "service_type" : service_type,
        "start_month": queryset.start_month,
        "start_year": queryset.start_year,
        "county": queryset.county,
        "property_inspection_frequency" : property_inspection_frequency,
        "property_inspection_count" : property_inspection_count,
        "virtual_manager_meetings_per_year" : virtual_manager_meetings_per_year,
        "in_person_manager_meetings_per_year" : in_person_manager_meetings_per_year,
        "monthly_management_fee" : monthly_fee,
        "fee_escalations" : fee_escalations,
        "previous_monthly_management_fee" : previous_monthly_fee,
        "fee_variance" : fee_variance,
        "fee_decrease_explanation" : fee_decrease_explanation,
        "additional_virtual_annual_meeting" : additional_virtual_annual_meeting,
        "additional_in_person_annual_meeting" : additional_in_person_annual_meeting,
        "special_notes" : queryset.special_notes,
        "has_management_fee_escalation" : has_management_fee_escalation
    }
    
    return context




def get_addendum_details(queryset) :

    data = {"market" : queryset.market, "county" : queryset.county, "start_month" : queryset.start_month, "start_year" : queryset.start_year, "special_notes" : queryset.special_notes}
    
    if queryset.is_changing_service_type == True :
        data["changed_service_type"] = queryset.is_changing_service_type
        data["service_type"] = queryset.service_type
    
    if queryset.is_changing_manager_meeting_schedule == True :
        data["changed_manager_meeting_schedule"] = queryset.is_changing_manager_meeting_schedule
        data["virtual_manager_meetings_per_year"] = queryset.virtual_manager_meetings_per_year
        data["in_person_manager_meetings_per_year"] = queryset.in_person_manager_meetings_per_year
    
    if queryset.is_changing_annual_meeting_schedule == True :
        data["changed_annual_meeting_schedule"] = queryset.is_changing_annual_meeting_schedule
        data["additional_virtual_annual_meeting"] = queryset.additional_virtual_annual_meeting
        data["additional_in_person_annual_meeting"] = queryset.additional_in_person_annual_meeting
    
    if queryset.is_changing_property_inspections == True :
        data["changed_property_inspections"] = queryset.is_changing_property_inspections
        data["property_inspection_frequency"] = queryset.property_inspection_frequency
        data["property_inspection_count"] = queryset.property_inspection_count

    if queryset.is_changing_management_fee == True :
        data["changed_management_fee"] = queryset.is_changing_management_fee
        data["new_management_fee"] = queryset.new_management_fee
        data["previous_management_fee"] = queryset.previous_management_fee
        data["fee_variance"] = queryset.fee_variance
        data["fee_decrease_explanation"] = queryset.fee_decrease_explanation

    
    return data


#----function to generate otp------
def generate_otp():
    """
    returns 6 digit random number
    """
    otp = random.randint(100000, 999999)
    return otp


#-----function to send otp in email-----
def send_otp(user_email, otp):
    
    subject = 'OTP For Verification'
    message = f'Your OTP for changing password is {otp}'
    email_from = settings.DEFAULT_FROM_EMAIL
    recipient_list = [user_email]
    send_mail( subject, message, email_from, recipient_list ) 
