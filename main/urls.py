from django.contrib.auth.views import LoginView, LogoutView
from django.urls import path

from .views import (
    AboutView,
    BlogPostCreateView,
    BlogPostDeleteView,
    BlogPostDetailView,
    BlogPostListView,
    BlogPostManageListView,
    BlogPostUpdateView,
    CarModelCreateView,
    CarModelDeleteView,
    CarModelDetailView,
    CarModelListView,
    CarModelManageListView,
    CarModelUpdateView,
    ContactView,
    DashboardView,
    HomeView,
)

app_name = 'main'

urlpatterns = [
    path('', HomeView.as_view(), name='home'),
    path('about/', AboutView.as_view(), name='about'),
    path('models/', CarModelListView.as_view(), name='models_list'),
    path('models/<slug:slug>/', CarModelDetailView.as_view(), name='model_detail'),
    path('blog/', BlogPostListView.as_view(), name='blog_list'),
    path('blog/<slug:slug>/', BlogPostDetailView.as_view(), name='blog_detail'),
    path('contact/', ContactView.as_view(), name='contact'),

    path('login/', LoginView.as_view(template_name='registration/login.html'), name='login'),
    path('logout/', LogoutView.as_view(next_page='main:home'), name='logout'),

    path('dashboard/', DashboardView.as_view(), name='dashboard'),
    path('dashboard/models/', CarModelManageListView.as_view(), name='dashboard_models'),
    path('dashboard/models/create/', CarModelCreateView.as_view(), name='dashboard_model_create'),
    path('dashboard/models/<int:pk>/edit/', CarModelUpdateView.as_view(), name='dashboard_model_update'),
    path('dashboard/models/<int:pk>/delete/', CarModelDeleteView.as_view(), name='dashboard_model_delete'),

    path('dashboard/posts/', BlogPostManageListView.as_view(), name='dashboard_posts'),
    path('dashboard/posts/create/', BlogPostCreateView.as_view(), name='dashboard_post_create'),
    path('dashboard/posts/<int:pk>/edit/', BlogPostUpdateView.as_view(), name='dashboard_post_update'),
    path('dashboard/posts/<int:pk>/delete/', BlogPostDeleteView.as_view(), name='dashboard_post_delete'),
]
