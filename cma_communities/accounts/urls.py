from django.urls import path
from accounts.apis import *



urlpatterns = [

    path('accounts/get_employee_list_from_job_title/', GetEmployeeListFromJobTitle.as_view()), 
    path('accounts/list_job_title/', ListJobTitle.as_view()), 
    path('accounts/get_manager_portfolio_detail/', GetManagerPortfolioDetails.as_view()), 
    path('accounts/list_employees_location/', ListEmployeesLocations.as_view()), 
    path('accounts/get_rm_dm_list/', GetRmAndDmList.as_view()), 
    path('accounts/get_user_detail/', GetUserDetail.as_view()), 
    
]