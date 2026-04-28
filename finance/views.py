from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Account
from decimal import Decimal
from django.views.generic import ListView, CreateView, UpdateView, DeleteView, DetailView
from django.urls import reverse_lazy    
from .forms import AccountForm
from transactions.models import Transaction
from django.contrib.auth.mixins import LoginRequiredMixin
@login_required
def home(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
    accounts = Account.objects.filter(user=request.user)

    income = sum(t.amount for t in transactions if t.type == 'kirim')
    expense = sum(t.amount for t in transactions if t.type == 'chiqim')
    total_balance = sum(a.balance for a in accounts)

    return render(request, 'home.html', {
        'transactions': transactions,
        'accounts': accounts,
        'income': income,
        'expense': expense,
        'total_balance': total_balance,
    })

@login_required
def delete_transaction(request, transaction_id):
    transaction = get_object_or_404(Transaction, id=transaction_id, user=request.user)
    account = transaction.account

    if transaction.type == 'kirim':
        account.balance -= transaction.amount
    else:
        account.balance += transaction.amount

    account.save()
    transaction.delete()

    return redirect('home')


class AccountListView(ListView):
    model = Account
    template_name = 'account_list.html'
    context_object_name = 'accounts'

    def get_queryset(self):
        return Account.objects.filter(user=self.request.user)
    

class  AccountCreateView(LoginRequiredMixin, CreateView):
    model = Account
    template_name = 'account_create.html'
    form_class = AccountForm
    success_url = reverse_lazy('account_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)          