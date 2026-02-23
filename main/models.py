from django.db import models
from django.template.defaultfilters import slugify
from django.urls import reverse
from django.utils import timezone


def _generate_unique_slug(model_class, value, instance_id=None):
    base_slug = slugify(value)[:200] or 'item'
    slug = base_slug
    counter = 2

    while True:
        qs = model_class.objects.filter(slug=slug)
        if instance_id:
            qs = qs.exclude(pk=instance_id)
        if not qs.exists():
            return slug
        slug = f"{base_slug}-{counter}"
        counter += 1


class SiteSetting(models.Model):
    site_name = models.CharField(max_length=120, default='Oberlo')
    logo = models.FileField(upload_to='site/', blank=True, null=True)
    phone = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    address = models.CharField(max_length=255, blank=True)
    facebook_url = models.URLField(blank=True)
    twitter_url = models.URLField(blank=True)
    linkedin_url = models.URLField(blank=True)
    instagram_url = models.URLField(blank=True)
    hero_title = models.CharField(max_length=200, default='New Model Cars')
    hero_subtitle = models.TextField(blank=True)

    class Meta:
        verbose_name = 'Site setting'
        verbose_name_plural = 'Site settings'

    def __str__(self):
        return self.site_name


class Category(models.Model):
    name = models.CharField(max_length=120, unique=True)
    slug = models.SlugField(max_length=160, unique=True, blank=True)

    class Meta:
        ordering = ['name']
        verbose_name_plural = 'categories'

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(Category, self.name, self.pk)
        super().save(*args, **kwargs)


class CarModel(models.Model):
    category = models.ForeignKey(
        Category,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='cars',
    )
    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    short_description = models.TextField()
    description = models.TextField()
    price = models.DecimalField(max_digits=12, decimal_places=2)
    image = models.FileField(upload_to='models/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('main:model_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(CarModel, self.title, self.pk)
        super().save(*args, **kwargs)


class BlogPost(models.Model):
    title = models.CharField(max_length=160)
    slug = models.SlugField(max_length=220, unique=True, blank=True)
    excerpt = models.TextField()
    content = models.TextField()
    image = models.FileField(upload_to='blog/', blank=True, null=True)
    published_at = models.DateTimeField(default=timezone.now)
    is_published = models.BooleanField(default=True)

    class Meta:
        ordering = ['-published_at']

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('main:blog_detail', kwargs={'slug': self.slug})

    def save(self, *args, **kwargs):
        if not self.slug:
            self.slug = _generate_unique_slug(BlogPost, self.title, self.pk)
        super().save(*args, **kwargs)


class Testimonial(models.Model):
    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True)
    content = models.TextField()
    photo = models.FileField(upload_to='testimonials/', blank=True, null=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ['name']

    def __str__(self):
        return self.name


class Statistic(models.Model):
    label = models.CharField(max_length=120)
    value = models.PositiveIntegerField(default=0)
    icon = models.CharField(max_length=120, default='images/icon-1.png')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order', 'id']

    def __str__(self):
        return f'{self.label}: {self.value}'


class ContactMessage(models.Model):
    name = models.CharField(max_length=120)
    phone = models.CharField(max_length=40)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_read = models.BooleanField(default=False)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'{self.name} ({self.email})'
