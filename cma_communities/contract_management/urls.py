from django.urls import path
from contract_management.apis import *



urlpatterns = [

    path('contracts/contract_list_for_om_dm/', ContractListForPMDM.as_view()), 
    path('contracts/contract_list_for_contact_team/', ContractListForContractTeam.as_view()), 
    path('contracts/get_association_details_for_contract/', GetAssociationDetailsForContract.as_view()), 
    path('contracts/create_contract/', CreateContract.as_view()), 
    path('contracts/add_more_contract_details/', AddMoreContractDetails.as_view()), 
    path('contracts/edit_contract_details/', EditContractDetails.as_view()), 
    path('contracts/submit_contract_details/', SubmitContractDetails.as_view()), 
    path('contracts/get_contract_details/', GetContractDetails.as_view()), 
    path('contracts/submit_for_board_execution/', SubmitForBoardExecution.as_view()), 
    path('contracts/finalize_contract/', FinalizeContract.as_view()), 
    path('contracts/download_generated_contract/', DownloadGeneratedContract.as_view()), 
    path('contracts/upload_executed_contract/', UploadExecutedContract.as_view()), 
    path('contracts/download_executed_contract/', DownloadExecutedContract.as_view()), 
    path('contracts/review_generated_contract/', ReviewGeneratedContract.as_view()), 
    path('contracts/review_executed_contract/', ReviewExecutedContract.as_view()), 
    path('contracts/docusign_webhook/', DocusignWebhook.as_view()), 
    path('contracts/list_associations_for_contract/', ListAssociationsForContract.as_view()), 
    path('contracts/delete_contract/', DeleteContract.as_view()), 
    path('contracts/change_delivery_method/', ChangeDeliveryMethod.as_view()), 
    path('contracts/upload_updated_contract/', UploadUpdatedContract.as_view()), 
    path('contracts/get_association_board_details/', GetAssociationBoardDetails.as_view()), 
    path('contracts/rpa_webhook/', RPAWebhook.as_view()), 
    path('contracts/contract_list_for_dm_rm/', ContractListForDMRM.as_view()), 
    
]