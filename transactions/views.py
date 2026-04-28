from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from .models import Transaction, Account
from .forms import TransactionForm

# 1. RO'YXATNI KO'RISH (LIST)
class TransactionListView(LoginRequiredMixin, View):
    def get(self, request):
        # Faqat o'ziga tegishli tranzaksiyalarni ko'rsatish
        transactions = Transaction.objects.filter(user=request.user).order_by('-created_at')
        return render(request, 'transaction_list.html', {'transactions': transactions})

# 2. YARATISH (CREATE)
class TransactionCreateView(LoginRequiredMixin, View):
    def get(self, request):
        form = TransactionForm()
        # Formada faqat o'zining hisoblarini ko'rsatish (Filtr)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        return render(request, 'transaction_form.html', {'form': form})

    def post(self, request):
        form = TransactionForm(request.POST)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        
        if form.is_valid():
            t = form.save(commit=False)
            t.user = request.user
            
            # Balansni tekshirish mantiqi
            acc = t.account
            if t.type == 'chiqim' and acc.balance < t.amount:
                form.add_error('amount', "Mablag' yetarli emas!")
                return render(request, 'transaction_form.html', {'form': form})
            
            # Balansni yangilash
            if t.type == 'kirim':
                acc.balance += t.amount
            else:
                acc.balance -= t.amount
            
            acc.save()
            t.save()
            return redirect('transaction_list')
        return render(request, 'transaction_form.html', {'form': form})

# 3. TAHRIRLASH (UPDATE)
class TransactionUpdateView(LoginRequiredMixin, View):
    def get(self, request, pk):
        # Obyektni faqat foydalanuvchiga tegishli bo'lsa olish
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        form = TransactionForm(instance=obj)
        form.fields['account'].queryset = Account.objects.filter(user=request.user)
        return render(request, 'transaction_form.html', {'form': form})

    def post(self, request, pk):
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        form = TransactionForm(request.POST, instance=obj)
        
        if form.is_valid():
            t = form.save(commit=False)
            t.user = request.user
            
            # Balansni tekshirish mantiqi
            acc = t.account
            if t.type == 'chiqim' and acc.balance < t.amount:
                form.add_error('amount', "Mablag' yetarli emas!")
                return render(request, 'transaction_form.html', {'form': form})
            
            # Balansni yangilash
            if t.type == 'kirim':
                acc.balance += t.amount
            else:
                acc.balance -= t.amount
            
            acc.save()
            t.save()
            return redirect('transaction_list')
        return render(request, 'transaction_form.html', {'form': form})

# 4. O'CHIRISH (DELETE)
class TransactionDeleteView(LoginRequiredMixin, View):
    def get(self, request, pk):
        # O'chirishdan oldin tasdiqlash sahifasini ko'rsatish
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        return render(request, 'transaction_delete.html', {'transaction': obj})

    def post(self, request, pk):
        obj = get_object_or_404(Transaction, pk=pk, user=request.user)
        # O'chirishda balansni qaytarib qo'yish (ixtiyoriy, lekin mantiqan to'g'ri)
        acc = obj.account
        if obj.type == 'kirim':
            acc.balance -= obj.amount
        else:
            acc.balance += obj.amount
        
        acc.save()
        obj.delete()
        return redirect('transaction_list')