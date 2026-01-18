from django.urls import path
from .views import AccountListView, PostLandSaleView, JournalEntryListView, TrialBalanceView
from .views import RegisterView
urlpatterns = [
    path('accounts/', AccountListView.as_view(), name='account-list'),
    path('post-sale/', PostLandSaleView.as_view(), name='post-sale'),
    path('journal-entries/', JournalEntryListView.as_view(), name='journal-entries'),
    path('trial-balance/', TrialBalanceView.as_view(), name='trial-balance'),
    path('register/', RegisterView.as_view(), name='register'),]