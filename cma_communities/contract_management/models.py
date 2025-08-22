from django.db import models
from helper.models import CreationModificationBase
from django.contrib.auth.models import PermissionsMixin
from helper import keys, choices_keys
from django.utils.timezone import now
from user.models import *
from master.models import *
from property_management.models import *


class Contract(CreationModificationBase):
    """Model to store contract details"""
    
    # Contract Details
    contract_type = models.CharField(max_length=20, choices=choices_keys.contract_type)
    association = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_contract')
    start_month = models.CharField(max_length=20)
    start_year = models.PositiveIntegerField()
    market = models.CharField(max_length=20, blank=True, null=True)
    county = models.CharField(max_length=20, blank=True, null=True)
    no_of_built_out_units = models.PositiveIntegerField(blank=True, null=True)

    # contract term
    is_contract_term_gt_12_months = models.BooleanField(blank=True, null=True)
    no_of_months = models.PositiveIntegerField(blank=True, null=True)
    
    # Service Details
    is_changing_service_type = models.BooleanField(blank=True, null=True)
    service_type = models.CharField(max_length=30, choices=choices_keys.service_type, blank=True, null=True)
    previous_service_type = models.CharField(max_length=30, choices=choices_keys.service_type, blank=True, null=True)
    
    # Meeting Schedule Changes
    is_changing_manager_meeting_schedule = models.BooleanField(blank=True, null=True)
    virtual_manager_meetings_per_year = models.PositiveIntegerField(blank=True, null=True)
    in_person_manager_meetings_per_year = models.PositiveIntegerField(blank=True, null=True)
    previous_virtual_manager_meetings_per_year = models.PositiveIntegerField(blank=True, null=True)
    previous_in_person_manager_meetings_per_year = models.PositiveIntegerField(blank=True, null=True)
    
    is_changing_annual_meeting_schedule = models.BooleanField(blank=True, null=True)
    additional_virtual_annual_meeting = models.BooleanField(blank=True, null=True)
    additional_in_person_annual_meeting = models.BooleanField(blank=True, null=True)
    previous_additional_virtual_annual_meeting = models.BooleanField(blank=True, null=True)
    previous_additional_in_person_annual_meeting = models.BooleanField(blank=True, null=True)
    
    # Inspection Schedule Changes
    is_changing_property_inspections = models.BooleanField(blank=True, null=True)
    property_inspection_frequency = models.CharField(max_length=20, choices=choices_keys.frequency_type, blank=True, null=True)
    property_inspection_count = models.PositiveIntegerField(blank=True, null=True)
    previous_property_inspection_frequency = models.CharField(max_length=20, choices=choices_keys.frequency_type, blank=True, null=True)
    previous_property_inspection_count = models.PositiveIntegerField(blank=True, null=True)
    
    # Management Fee
    is_changing_management_fee = models.BooleanField(blank=True, null=True)
    new_management_fee = models.FloatField(blank=True, null=True)
    fee_variance = models.FloatField(blank=True, null=True)
    fee_decrease_explanation = models.TextField(blank=True, null=True)
    has_management_fee_escalation = models.BooleanField(blank=True, null=True)
    previous_management_fee = models.FloatField(blank=True, null=True)
    
    # Special Notes
    special_notes = models.TextField(blank=True, null=True)
    
    # Delivery Method
    delivery_method = models.CharField(max_length=10, choices=choices_keys.delivery_method, blank=True, null=True)
    
    # Status Tracking
    status = models.CharField(max_length=30, choices=choices_keys.contract_status, default=keys.DRAFT)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='_contract')
    last_modified_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='_contract_modified_by')
    submitted_for_execution_date = models.DateTimeField(blank=True, null=True)
    executed_date = models.DateTimeField(blank=True, null=True)
    finalized_date = models.DateTimeField(blank=True, null=True)
    
    # Document
    generated_document = models.FileField(upload_to='contract/generated', null=True, blank=True)
    executed_document = models.FileField(upload_to='variant/executed', null=True, blank=True)
    
    # DocuSign Fields
    docusign_envelope_id = models.CharField(max_length=300, blank=True, null=True)

    # Association Board details
    sent_to_name = models.CharField(max_length=200, blank=True, null=True)
    sent_to_email = models.EmailField(blank=True, null=True)

    is_finalize_requested = models.BooleanField(default=False)


class ManagementFeeEscalation(CreationModificationBase):
    """Model to store contract's management fee escalation"""

    contract = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='_fee_escalations')
    escalation_number = models.PositiveIntegerField()
    start_month = models.CharField(max_length=20)
    start_year = models.PositiveIntegerField()
    monthly_fee = models.FloatField()


class AssociationBoard(CreationModificationBase):
    """Model to store association board"""

    association = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_association_board')
    name = models.CharField(max_length=100)
    email = models.EmailField()


class ContractHistory(CreationModificationBase):
    """Model to store association contract history"""

    contract_id = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='_contract_history', null=True)
    association = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_contract_history')
    service_type = models.CharField(max_length=30)
    market = models.CharField(max_length=20)
    county = models.CharField(max_length=20)
    start_month = models.CharField(max_length=20)
    start_year = models.PositiveIntegerField()
    monthly_management_fee = models.FloatField()
    previous_monthly_management_fee = models.FloatField(blank=True, null=True)
    fee_variance = models.FloatField(blank=True, null=True)
    fee_decrease_explanation = models.TextField(blank=True, null=True)
    virtual_manager_meetings_per_year = models.PositiveIntegerField()
    in_person_manager_meetings_per_year = models.PositiveIntegerField()
    additional_virtual_annual_meeting = models.BooleanField()
    additional_in_person_annual_meeting = models.BooleanField()
    property_inspection_frequency = models.CharField(max_length=20, blank=True, null=True)
    property_inspection_count = models.PositiveIntegerField()
    special_notes = models.TextField(blank=True, null=True)
    has_management_fee_escalation = models.BooleanField(default=False)


class ContractFeeEscalationHistory(CreationModificationBase):
    """Model to store contract fee fee escalation history"""

    contract_history = models.ForeignKey(ContractHistory, on_delete=models.CASCADE, related_name='_fee_escalation_history')
    escalation_number = models.PositiveIntegerField()
    start_month = models.CharField(max_length=20)
    start_year = models.PositiveIntegerField()
    monthly_fee = models.FloatField()



class AddendumHistory(CreationModificationBase):
    """Model to store addendum history"""

    contract_id = models.ForeignKey(Contract, on_delete=models.CASCADE, related_name='_addendum_history')
    association = models.ForeignKey(Property, on_delete=models.CASCADE, related_name='_addendum_history')
    market = models.CharField(max_length=20)
    county = models.CharField(max_length=20)
    start_month = models.CharField(max_length=20)
    start_year = models.PositiveIntegerField()

    # Service Details
    changed_service_type = models.BooleanField(default=False)
    service_type = models.CharField(max_length=30, blank=True, null=True)

    # Meeting Schedule Changes
    changed_manager_meeting_schedule = models.BooleanField(default=False)
    virtual_manager_meetings_per_year = models.PositiveIntegerField(blank=True, null=True)
    in_person_manager_meetings_per_year = models.PositiveIntegerField(blank=True, null=True)

    changed_annual_meeting_schedule = models.BooleanField(default=False)
    additional_virtual_annual_meeting = models.BooleanField(blank=True, null=True)
    additional_in_person_annual_meeting = models.BooleanField(blank=True, null=True)

    # Inspection Schedule Changes
    changed_property_inspections = models.BooleanField(default=False)
    property_inspection_frequency = models.CharField(max_length=20, blank=True, null=True)
    property_inspection_count = models.PositiveIntegerField(blank=True, null=True)

    # Management Fee
    changed_management_fee = models.BooleanField(default=False)
    new_management_fee = models.FloatField(blank=True, null=True)
    previous_management_fee = models.FloatField(blank=True, null=True)
    fee_variance = models.FloatField(blank=True, null=True)
    fee_decrease_explanation = models.TextField(blank=True, null=True)

    special_notes = models.TextField(blank=True, null=True)
   
