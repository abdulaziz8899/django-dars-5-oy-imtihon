from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from .models import Account
from decimal import Decimal
from .forms import AccountForm
from django.views.generic import ListView, CreateView
from django.urls import reverse_lazy
from transactions.models import Transaction, Category
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q


@login_required
def home(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')[:5]
    accounts = Account.objects.filter(user=request.user)

    all_transactions = Transaction.objects.filter(user=request.user)
    income = sum(t.amount for t in all_transactions if t.type == 'kirim')
    expense = sum(t.amount for t in all_transactions if t.type == 'chiqim')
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


@login_required
def report(request):
    transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
    accounts = Account.objects.filter(user=request.user)
    categories = Category.objects.filter(user=request.user)

    search = request.GET.get('q', '').strip()
    selected_type = request.GET.get('type', '')
    selected_account = request.GET.get('account', '')
    selected_category = request.GET.get('category', '')

    if search:
        transactions = transactions.filter(
            Q(description__icontains=search)
            | Q(category__name__icontains=search)
            | Q(account__bank_name__icontains=search)
        )

    if selected_type in ['kirim', 'chiqim']:
        transactions = transactions.filter(type=selected_type)

    if selected_account.isdigit():
        transactions = transactions.filter(account_id=selected_account)

    if selected_category.isdigit():
        transactions = transactions.filter(category_id=selected_category)

    total_balance = sum(a.balance for a in accounts)
    total_income = sum(t.amount for t in transactions if t.type == 'kirim')
    total_expense = sum(t.amount for t in transactions if t.type == 'chiqim')

    category_summary = {}
    daily = {}
    monthly = {}
    yearly = {}

    for transaction in transactions:
        key = (transaction.category.name, transaction.category.color, transaction.category.type)
        category_summary[key] = category_summary.get(key, 0) + transaction.amount

        day_key = transaction.created_at.date()
        monthly_key = transaction.created_at.strftime('%m.%Y')
        yearly_key = transaction.created_at.strftime('%Y')

        daily.setdefault(day_key, {'kirim': Decimal(0), 'chiqim': Decimal(0)})
        daily[day_key][transaction.type] += transaction.amount

        monthly.setdefault(monthly_key, {'kirim': Decimal(0), 'chiqim': Decimal(0)})
        monthly[monthly_key][transaction.type] += transaction.amount

        yearly.setdefault(yearly_key, {'kirim': Decimal(0), 'chiqim': Decimal(0)})
        yearly[yearly_key][transaction.type] += transaction.amount

    category_data = [
        {
            'name': name,
            'color': color,
            'type': type_value,
            'amount': amount,
        }
        for (name, color, type_value), amount in category_summary.items()
    ]
    category_data.sort(key=lambda item: item['amount'], reverse=True)
    max_amount = category_data[0]['amount'] if category_data else Decimal(0)
    for item in category_data:
        item['percent'] = int((item['amount'] / max_amount * 100) if max_amount else 0)

    daily_summary = [
        {'label': day.strftime('%d.%m.%Y'), 'income': values['kirim'], 'expense': values['chiqim']}
        for day, values in sorted(daily.items(), reverse=True)
    ]
    monthly_summary = [
        {'label': month, 'income': values['kirim'], 'expense': values['chiqim']}
        for month, values in sorted(monthly.items(), reverse=True)
    ]
    yearly_summary = [
        {'label': year, 'income': values['kirim'], 'expense': values['chiqim']}
        for year, values in sorted(yearly.items(), reverse=True)
    ]

    return render(request, 'hisobot.html', {
        'transactions': transactions,
        'accounts': accounts,
        'categories': categories,
        'search': search,
        'selected_type': selected_type,
        'selected_account': selected_account,
        'selected_category': selected_category,
        'total_balance': total_balance,
        'income': total_income,
        'expense': total_expense,
        'category_data': category_data,
        'daily_summary': daily_summary,
        'monthly_summary': monthly_summary,
        'yearly_summary': yearly_summary,
    })


class AccountListView(ListView):
    model = Account
    template_name = 'account_list.html'
    context_object_name = 'accounts'

    def get_queryset(self):
        return Account.objects.filter(user=self.request.user)


class AccountCreateView(LoginRequiredMixin, CreateView):
    model = Account
    template_name = 'account_create.html'
    form_class = AccountForm
    success_url = reverse_lazy('account_list')

    def form_valid(self, form):
        form.instance.user = self.request.user
        return super().form_valid(form)
          