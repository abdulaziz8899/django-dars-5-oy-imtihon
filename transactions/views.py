from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.db.models import Q
from .models import Transaction, Account, Category
from .forms import TransactionForm, CategoryForm


def _compute_updated_balances(old_transaction, new_account, new_type, new_amount):
    if old_transaction.account == new_account:
        balance = old_transaction.account.balance
        if old_transaction.type == 'kirim':
            balance -= old_transaction.amount
        else:
            balance += old_transaction.amount

        if new_type == 'kirim':
            balance += new_amount
        else:
            balance -= new_amount

        return balance, None

    old_balance = old_transaction.account.balance
    if old_transaction.type == 'kirim':
        old_balance -= old_transaction.amount
    else:
        old_balance += old_transaction.amount

    new_balance = new_account.balance
    if new_type == 'kirim':
        new_balance += new_amount
    else:
        new_balance -= new_amount

    return old_balance, new_balance


class TransactionListView(LoginRequiredMixin, View):
    def get(self, request):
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


        income = sum(t.amount for t in transactions if t.type == 'kirim')  
        expense = sum(t.amount for t in transactions if t.type == 'chiqim')

        return render(request, 'transaction_list.html', {
            'transactions': transactions,
            'accounts': accounts,
            'categories': categories,
            'search': search,
            'selected_type': selected_type,
            'selected_account': selected_account,
            'selected_category': selected_category,
            'income': income,
            'expense': expense,
        })


class TransactionCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = TransactionForm()
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)
        return render(request, 'transaction_form.html', {'form': form})

    def post(self, request):
        form = TransactionForm(request.POST)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)

        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            account = transaction.account

            if transaction.type == 'chiqim' and account.balance < transaction.amount:
                form.add_error('amount', "Mablag' yetarli emas!")
                return render(request, 'transaction_form.html', {'form': form})

            if transaction.type == 'kirim':
                account.balance += transaction.amount
            else:
                account.balance -= transaction.amount

            account.save()
            transaction.save()
            return redirect('transaction_list')

        return render(request, 'transaction_form.html', {'form': form})


class TransactionUpdateView(LoginRequiredMixin, View):
    def get(self, request, pk):
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        form = TransactionForm(instance=obj)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)
        return render(request, 'transaction_form.html', {'form': form, 'object': obj})

    def post(self, request, pk):
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        form = TransactionForm(request.POST, instance=obj)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        form.fields['category'].queryset = Category.objects.filter(user=request.user)

        if form.is_valid():
            transaction = form.save(commit=False)
            transaction.user = request.user
            new_account = transaction.account
            old_balance, new_balance = _compute_updated_balances(obj, new_account, transaction.type, transaction.amount)

            if new_balance is None:
                if old_balance < 0:
                    form.add_error('amount', "Mablag' yetarli emas!")
                    return render(request, 'transaction_form.html', {'form': form, 'object': obj})
                new_account.balance = old_balance
                new_account.save()
            else:
                if old_balance < 0 or new_balance < 0:
                    form.add_error('amount', "Yangi tranzaksiya uchun balans yetarli emas!")
                    return render(request, 'transaction_form.html', {'form': form, 'object': obj})
                obj.account.balance = old_balance
                obj.account.save()
                new_account.balance = new_balance
                new_account.save()

            transaction.save()
            return redirect('transaction_list')

        return render(request, 'transaction_form.html', {'form': form, 'object': obj})


class TransactionDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        return render(request, 'transaction_delete.html', {'transaction': obj})

    def post(self, request, pk):
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        account = obj.account
        if obj.type == 'kirim':
            account.balance -= obj.amount
        else:
            account.balance += obj.amount

        account.save()
        obj.delete()
        return redirect('transaction_list')


class CategoryListView(LoginRequiredMixin, View):
    def get(self, request):
        categories = Category.objects.filter(user=request.user).order_by('type', 'name')
        return render(request, 'category_list.html', {'categories': categories})


class CategoryCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = CategoryForm()
        return render(request, 'category_form.html', {'form': form})

    def post(self, request):
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            category.save()
            return redirect('category_list')
        return render(request, 'category_form.html', {'form': form})


class CategoryUpdateView(LoginRequiredMixin, View):
    def get(self, request, pk):
        category = get_object_or_404(Category, pk=pk, user=request.user)
        form = CategoryForm(instance=category)
        return render(request, 'category_form.html', {'form': form, 'object': category})

    def post(self, request, pk):
        category = get_object_or_404(Category, pk=pk, user=request.user)
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            return redirect('category_list')
        return render(request, 'category_form.html', {'form': form, 'object': category})


class CategoryDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        category = get_object_or_404(Category, pk=pk, user=request.user)
        return render(request, 'category_delete.html', {'category': category})

    def post(self, request, pk):
        category = get_object_or_404(Category, pk=pk, user=request.user)
        category.delete()
        return redirect('category_list')
