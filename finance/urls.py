from django.urls import path
from .views import home, delete_transaction, AccountListView, AccountCreateView

urlpatterns = [
    path('accounts/', AccountListView.as_view(), name='account_list'),
    path('accounts/create/', AccountCreateView.as_view(), name='account_create'),
    path('', home, name='home'),
    path('delete/<int:id>/', delete_transaction, name='delete'),
]