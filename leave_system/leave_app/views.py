from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from .forms import RegisterForm, LeaveForm
from .models import Leave
from django.core.mail import send_mail
from django.conf import settings


def home(request):
    return render(request, 'home.html')


# ✅ FIXED REGISTER FUNCTION
def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)

            # 🔥 IMPORTANT FIX: HASH PASSWORD
            user.set_password(form.cleaned_data['password'])
            user.save()

            # Send Email
            send_mail(
                'Login Credentials',
                f'Username: {user.username}\nPassword: {form.cleaned_data["password"]}',
                settings.EMAIL_HOST_USER,
                [user.email],
                fail_silently=False,
            )

            return redirect('login')
    else:
        form = RegisterForm()

    return render(request, 'register.html', {'form': form})


# ✅ LOGIN
def user_login(request):
    if request.method == 'POST':
        u = request.POST.get('username')
        p = request.POST.get('password')

        user = authenticate(request, username=u, password=p)

        if user is not None:
            login(request, user)
            return redirect('dashboard')
        else:
            return render(request, 'login.html', {
                'error': 'Invalid Username or Password'
            })

    return render(request, 'login.html')


# ✅ DASHBOARD
@login_required(login_url='login')
def dashboard(request):
    leaves = Leave.objects.filter(user=request.user)
    return render(request, 'dashboard.html', {'leaves': leaves})


# ✅ APPLY LEAVE
@login_required(login_url='login')
def apply_leave(request):
    form = LeaveForm(request.POST or None)

    if form.is_valid():
        leave = form.save(commit=False)
        leave.user = request.user
        leave.save()
        return redirect('dashboard')

    return render(request, 'apply_leave.html', {'form': form})


# ✅ LOGOUT
def logout_user(request):
    logout(request)
    return redirect('login')