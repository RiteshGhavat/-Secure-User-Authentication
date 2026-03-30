import functools
import logging
from django.shortcuts import render, redirect
from django.contrib import messages
from django.http import HttpResponse, JsonResponse
from django.views.decorators.http import require_http_methods

from .forms import RegisterForm, LoginForm
from .models import User

logger = logging.getLogger(__name__)


# ─── Auth decorators ──────────────────────────────────────────────────────────

def login_required(view_func):
    """Redirect to login if the user is not authenticated."""
    @functools.wraps(view_func)
    def wrapper(request, *args, **kwargs):
        try:
            if not request.session.get('user_id'):
                messages.warning(request, 'Please log in to access this page.')
                return redirect('login')
            return view_func(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Login required error: {e}")
            return HttpResponse("Internal Server Error", status=500)
    return wrapper


def admin_required(view_func):
    """Restrict view to admin-role users only."""
    @functools.wraps(view_func)
    @login_required
    def wrapper(request, *args, **kwargs):
        try:
            role = request.session.get('user_role')
            if role != 'admin':
                messages.error(request, 'You do not have permission.')
                return redirect('dashboard')
            return view_func(request, *args, **kwargs)
        except Exception as e:
            logger.error(f"Admin check error: {e}")
            return HttpResponse("Internal Server Error", status=500)
    return wrapper


# ─── Helper ───────────────────────────────────────────────────────────────────

def _set_user_session(request, user: User) -> None:
    """Store minimal user info in the session."""
    try:
        request.session.flush()
        request.session['user_id'] = user.user_id
        request.session['user_name'] = user.user_name
        request.session['user_email'] = user.user_email
        request.session['user_role'] = user.role
        request.session.set_expiry(0)
    except Exception as e:
        logger.error(f"Session error: {e}")
        raise


# ─── Views ────────────────────────────────────────────────────────────────────

def root_redirect(request):
    try:
        if request.session.get('user_id'):
            return redirect('dashboard')
        return redirect('login')
    except Exception as e:
        logger.error(f"Root redirect error: {e}")
        return HttpResponse("Internal Server Error", status=500)


@require_http_methods(["GET", "POST"])
def register_view(request):
    try:
        if request.session.get('user_id'):
            return redirect('dashboard')

        form = RegisterForm(request.POST or None)

        if request.method == 'POST':
            if form.is_valid():
                user = User(
                    user_name=form.cleaned_data['user_name'],
                    user_email=form.cleaned_data['user_email'],
                    role='user',
                    flag='Show',
                )
                user.set_password(form.cleaned_data['password1'])
                user.save()

                messages.success(request, 'Account created successfully!')
                return redirect('login')
            else:
                return render(request, 'users/register.html', {'form': form}, status=400)

        return render(request, 'users/register.html', {'form': form}, status=200)

    except Exception as e:
        logger.error(f"Register error: {e}")
        return HttpResponse("Internal Server Error", status=500)


@require_http_methods(["GET", "POST"])
def login_view(request):
    try:
        if request.session.get('user_id'):
            return redirect('dashboard')

        form = LoginForm(request.POST or None)

        if request.method == 'POST':
            if not form.is_valid():
                return render(request, 'users/login.html', {'form': form}, status=400)

            username = form.cleaned_data['user_name']
            password = form.cleaned_data['password']

            try:
                user = User.objects.get(user_name__iexact=username, flag='Show')
            except User.DoesNotExist:
                messages.error(request, 'Invalid username or password.')
                return render(request, 'users/login.html', {'form': form}, status=401)

            if not user.check_password(password):
                messages.error(request, 'Invalid username or password.')
                return render(request, 'users/login.html', {'form': form}, status=401)

            _set_user_session(request, user)
            messages.success(request, f'Welcome back, {user.user_name}!')

            return redirect('dashboard')

        return render(request, 'users/login.html', {'form': form}, status=200)

    except Exception as e:
        logger.error(f"Login error: {e}")
        return HttpResponse("Internal Server Error", status=500)


def logout_view(request):
    try:
        request.session.flush()
        messages.info(request, 'Logged out successfully.')
        return redirect('login')
    except Exception as e:
        logger.error(f"Logout error: {e}")
        return HttpResponse("Internal Server Error", status=500)


@login_required
def dashboard_view(request):
    try:
        context = {
            'user_name': request.session.get('user_name'),
            'user_email': request.session.get('user_email'),
            'user_role': request.session.get('user_role'),
        }
        return render(request, 'users/dashboard.html', context, status=200)

    except Exception as e:
        logger.error(f"Dashboard error: {e}")
        return HttpResponse("Internal Server Error", status=500)