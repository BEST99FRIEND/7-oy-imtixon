import time

from django.contrib import messages
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView,
    DeleteView,
    DetailView,
    FormView,
    ListView,
    TemplateView,
    UpdateView,
)

from .forms import BlogPostForm, CarModelForm, ContactMessageForm
from .models import BlogPost, CarModel, ContactMessage, Statistic, Testimonial


class HomeView(TemplateView):
    template_name = 'pages/home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        featured_models = CarModel.objects.filter(is_featured=True)[:3]
        if not featured_models:
            featured_models = CarModel.objects.all()[:3]

        context['featured_models'] = featured_models
        context['featured_posts'] = BlogPost.objects.filter(is_published=True)[:3]
        context['statistics'] = Statistic.objects.all()[:4]
        context['testimonials'] = Testimonial.objects.filter(is_active=True)[:3]
        context['contact_form'] = ContactMessageForm()
        return context


class AboutView(TemplateView):
    template_name = 'pages/about.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['testimonials'] = Testimonial.objects.filter(is_active=True)[:6]
        return context


class CarModelListView(ListView):
    model = CarModel
    template_name = 'pages/models_list.html'
    context_object_name = 'models'
    paginate_by = 6


class CarModelDetailView(DetailView):
    model = CarModel
    template_name = 'pages/model_detail.html'
    context_object_name = 'model'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_models'] = CarModel.objects.exclude(pk=self.object.pk)[:3]
        return context


class BlogPostListView(ListView):
    queryset = BlogPost.objects.filter(is_published=True)
    template_name = 'pages/blog_list.html'
    context_object_name = 'posts'
    paginate_by = 6


class BlogPostDetailView(DetailView):
    queryset = BlogPost.objects.filter(is_published=True)
    template_name = 'pages/blog_detail.html'
    context_object_name = 'post'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['related_posts'] = BlogPost.objects.filter(is_published=True).exclude(
            pk=self.object.pk
        )[:3]
        return context


class ContactView(FormView):
    template_name = 'pages/contact.html'
    form_class = ContactMessageForm
    success_url = reverse_lazy('main:contact')
    throttle_seconds = 30
    session_key = 'contact_last_submit_ts'

    def form_valid(self, form):
        now = time.time()
        last_submit = self.request.session.get(self.session_key)

        if last_submit and now - float(last_submit) < self.throttle_seconds:
            wait_seconds = int(self.throttle_seconds - (now - float(last_submit)))
            form.add_error(None, f'Please wait {wait_seconds}s before sending another message.')
            return self.form_invalid(form)

        ContactMessage.objects.create(
            name=form.cleaned_data['name'],
            phone=form.cleaned_data['phone'],
            email=form.cleaned_data['email'],
            message=form.cleaned_data['message'],
        )
        self.request.session[self.session_key] = now
        messages.success(self.request, 'Your message has been sent successfully.')
        return super().form_valid(form)


class DashboardView(LoginRequiredMixin, TemplateView):
    template_name = 'dashboard/dashboard_home.html'

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['models_count'] = CarModel.objects.count()
        context['posts_count'] = BlogPost.objects.count()
        context['messages_count'] = ContactMessage.objects.count()
        return context


class CarModelManageListView(LoginRequiredMixin, ListView):
    model = CarModel
    template_name = 'dashboard/model_list.html'
    context_object_name = 'models'


class CarModelCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = CarModel
    form_class = CarModelForm
    template_name = 'dashboard/model_form.html'
    success_url = reverse_lazy('main:dashboard_models')
    success_message = 'Model created successfully.'


class CarModelUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = CarModel
    form_class = CarModelForm
    template_name = 'dashboard/model_form.html'
    success_url = reverse_lazy('main:dashboard_models')
    success_message = 'Model updated successfully.'


class CarModelDeleteView(LoginRequiredMixin, DeleteView):
    model = CarModel
    template_name = 'dashboard/model_confirm_delete.html'
    success_url = reverse_lazy('main:dashboard_models')

    def form_valid(self, form):
        messages.success(self.request, 'Model deleted successfully.')
        return super().form_valid(form)


class BlogPostManageListView(LoginRequiredMixin, ListView):
    model = BlogPost
    template_name = 'dashboard/post_list.html'
    context_object_name = 'posts'


class BlogPostCreateView(LoginRequiredMixin, SuccessMessageMixin, CreateView):
    model = BlogPost
    form_class = BlogPostForm
    template_name = 'dashboard/post_form.html'
    success_url = reverse_lazy('main:dashboard_posts')
    success_message = 'Post created successfully.'


class BlogPostUpdateView(LoginRequiredMixin, SuccessMessageMixin, UpdateView):
    model = BlogPost
    form_class = BlogPostForm
    template_name = 'dashboard/post_form.html'
    success_url = reverse_lazy('main:dashboard_posts')
    success_message = 'Post updated successfully.'


class BlogPostDeleteView(LoginRequiredMixin, DeleteView):
    model = BlogPost
    template_name = 'dashboard/post_confirm_delete.html'
    success_url = reverse_lazy('main:dashboard_posts')

    def form_valid(self, form):
        messages.success(self.request, 'Post deleted successfully.')
        return super().form_valid(form)
