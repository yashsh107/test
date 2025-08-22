from django.core.management.base import BaseCommand
from helper.functions import *
from contract_management.models import *
from property_management.models import *

class Command(BaseCommand):
    help = 'Send email notifications to PM/DM'

    def handle(self, *args, **kwargs):
        contracts = Contract.objects.filter(status=keys.SUBMITTED_FOR_BOARD_EXECUTION)  
        for contract in contracts :
            if contract.submitted_for_execution_date :
                today = datetime.today().date()

                submitted_for_execution_date = contract.submitted_for_execution_date.date()

                delta = today - submitted_for_execution_date
                days = delta.days

                property_assignment_obj = PropertyAssignment.objects.filter(property=contract.association, active=True).first()
                pm = property_assignment_obj.property_manager
                dm = property_assignment_obj.division_manager
                rm = property_assignment_obj.regional_director

                recipient_list = []


                if days == 6 :
                    if pm and pm.email :
                        recipient_list.append(pm.email)

                    if dm and dm.email :
                        recipient_list.append(dm.email)
                
                elif days == 9 :
                    if rm and rm.email :
                        recipient_list.append(rm.email)
                
                elif days == 13 :
                    recipient_list.append("yash.sharma@codenicely.in")
                    


                if recipient_list :
                    message = f"Contract #{contract.id} of {contract.association.name} is {days} days outstanding. Please take the necessary actions."
                    if days == 13 :
                        send_notification_with_gif(message, recipient_list)
                    else :    
                        send_notification(message, recipient_list)    
                
