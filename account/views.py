from django.contrib.auth.views import PasswordResetView, PasswordResetDoneView
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from .forms import UserRegisterForm, UserLoginForm, EditProfileForm
from django.contrib.auth.models import User
from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.mixins import LoginRequiredMixin
from home.models import Post
from django.contrib.auth import views as auth_views
from django.urls import reverse_lazy
from .models import Relation


class UserRegisterView(View):
    form_class = UserRegisterForm
    template_name = 'account/register.html'

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home:home')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            User.objects.create_user(
                cd['username'], cd['email'], password=cd['password1']
            )
            messages.success(request, 'اکانت شما با موفقیت ساخته شد✅', 'success')
            return redirect('home:home')

        return render(request, self.template_name, {'form': form})


class UserLoginView(View):
    form_class = UserLoginForm
    template_name = 'account/login.html'

    def setup(self, request, *args, **kwargs):
        self.next = request.GET.get('next')
        return super().setup(request, *args, **kwargs)

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect('home:home')
        return super().dispatch(request, *args, **kwargs)

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {'form': form})

    def post(self, request):
        form = self.form_class(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            user = authenticate(request, username=cd['username'], password=cd['password'])
            if user is not None:
                login(request, user)
                messages.success(request, 'شما با موفقیت وارد شدید', 'success')
                if self.next:
                    return redirect(self.next)
                return redirect('home:home')
            messages.error(request, 'نام کاربری یا پسورد اشتباه است!', 'warning')
        return render(request, self.template_name, {'form': form})


class UserLogoutView(LoginRequiredMixin, View):
    def get(self, request):
        logout(request)
        messages.success(request, 'شما با موفقیت از اکانت خود خارج شدید', 'success')
        return redirect('home:home')


class UserProfileView(LoginRequiredMixin, View):
    def get(self, request, user_id):
        user = get_object_or_404(User, pk=user_id)
        posts = Post.objects.filter(user=user)

        is_following = False
        relation = Relation.objects.filter(from_user=request.user, to_user=user)
        if relation.exists():
            is_following = True

        followers_qs = Relation.objects.filter(to_user=user)
        followers_count = followers_qs.count()

        total_likes = sum(post.pvotes.count() for post in posts)

        context = {
            'user': user,
            'posts': posts,
            'is_following': is_following,
            'followers_count': followers_count,
            'followers_list': followers_qs,
            'total_likes': total_likes
        }
        return render(request, 'account/profile.html', context)

class UserPsswordResetView(PasswordResetView):
    template_name = 'account/password_reset_form.html'
    success_url = reverse_lazy('account:password_reset_done')  # اینجا هم اصلاح شد تا با urls هماهنگ شود
    email_template_name = 'account/password_reset_email.txt'
    html_email_template_name = 'account/password_reset_email.html'


class UserPasswordResetDoneView(auth_views.PasswordResetDoneView):
    template_name = 'account/password_reset_done.html'


class UserPasswordResetConfirmView(auth_views.PasswordResetConfirmView):
    template_name = 'account/password_reset_confirm.html'
    success_url = reverse_lazy('account:password_reset_complete')


class UserPasswordResetCompleteView(auth_views.PasswordResetCompleteView):
    template_name = 'account/password_reset_complete.html'


# --- کلاس جدید و اصلاح شده برای فالو/آنفالو ---
class UserFollowView(LoginRequiredMixin, View):
    def get(self, request, user_id):
        user = get_object_or_404(User, id=user_id)
        relation = Relation.objects.filter(from_user=request.user, to_user=user)

        if relation.exists():
            relation.delete()
            messages.success(request, 'کاربر آنفالو شد', 'warning')
        else:
            Relation.objects.create(from_user=request.user, to_user=user)
            messages.success(request, 'کاربر فالو شد', 'success')

        # بازگشت به همان صفحه‌ای که کاربر در آن بوده است
        return redirect(request.META.get('HTTP_REFERER', 'home:home'))


class UserEditView(LoginRequiredMixin, View):
    form_class = EditProfileForm

    def get(self, request):
        # بررسی وجود پروفایل برای جلوگیری از ارور
        if hasattr(request.user, 'profile'):
            form = self.form_class(instance=request.user.profile, initial={'email': request.user.email})
        else:
            # اگر پروفایل نبود (نادرست است اما برای امنیت)
            form = self.form_class(initial={'email': request.user.email})

        return render(request, 'account/edit_profile.html', {'form': form})

    def post(self, request):
        # بررسی وجود پروفایل
        if hasattr(request.user, 'profile'):
            form = self.form_class(request.POST, instance=request.user.profile)
        else:
            # ساخت پروفایل اگر وجود نداشت (اختیاری)
            from .models import Profile
            Profile.objects.create(user=request.user)
            form = self.form_class(request.POST, instance=request.user.profile)

        if form.is_valid():
            form.save()
            request.user.email = form.cleaned_data['email']
            request.user.save()
            messages.success(request, 'Profile updated successfully', 'success')
            return redirect('account:user_profile', user_id=request.user.id)

        return render(request, 'account/edit_profile.html', {'form': form})