from decimal import Decimal

from django.contrib.admin.sites import site
from django.test import TestCase
from django.urls import reverse

from .models import BlogPost, CarModel, ContactMessage, SiteSetting, Statistic, Testimonial


class ModelTests(TestCase):
    def test_car_model_slug_autogeneration_and_uniqueness(self):
        first = CarModel.objects.create(
            title='Road King',
            short_description='Short',
            description='Long description',
            price=Decimal('12000.00'),
        )
        second = CarModel.objects.create(
            title='Road King',
            short_description='Short 2',
            description='Long description 2',
            price=Decimal('14000.00'),
        )

        self.assertEqual(first.slug, 'road-king')
        self.assertEqual(second.slug, 'road-king-2')

    def test_blog_slug_autogeneration(self):
        post = BlogPost.objects.create(
            title='Fresh Launch',
            excerpt='x',
            content='y',
            is_published=True,
        )
        self.assertEqual(post.slug, 'fresh-launch')


class URLAndViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        SiteSetting.objects.create(site_name='Oberlo')
        Statistic.objects.create(label='Happy Clients', value=100, icon='images/icon-1.png', order=1)
        Testimonial.objects.create(name='Alex', role='Buyer', content='Great service.', is_active=True)

        cls.model = CarModel.objects.create(
            title='City Rider',
            short_description='Compact and efficient.',
            description='Detailed description for city rider.',
            price=Decimal('22000.00'),
            is_featured=True,
        )
        cls.post = BlogPost.objects.create(
            title='Buying Guide',
            excerpt='How to choose the right car.',
            content='Long buying guide content.',
            is_published=True,
        )

        for idx in range(7):
            CarModel.objects.create(
                title=f'Model {idx}',
                short_description='short',
                description='desc',
                price=Decimal('10000.00'),
            )
            BlogPost.objects.create(
                title=f'Post {idx}',
                excerpt='excerpt',
                content='content',
                is_published=True,
            )

    def test_named_routes_resolve_with_expected_status(self):
        routes = [
            reverse('main:home'),
            reverse('main:about'),
            reverse('main:models_list'),
            reverse('main:model_detail', kwargs={'slug': self.model.slug}),
            reverse('main:blog_list'),
            reverse('main:blog_detail', kwargs={'slug': self.post.slug}),
            reverse('main:contact'),
        ]

        for route in routes:
            with self.subTest(route=route):
                self.assertEqual(self.client.get(route).status_code, 200)

    def test_model_detail_404_for_unknown_slug(self):
        response = self.client.get(reverse('main:model_detail', kwargs={'slug': 'missing-item'}))
        self.assertEqual(response.status_code, 404)

    def test_blog_detail_404_for_unknown_slug(self):
        response = self.client.get(reverse('main:blog_detail', kwargs={'slug': 'missing-post'}))
        self.assertEqual(response.status_code, 404)

    def test_pagination_for_models_and_blog(self):
        models_page = self.client.get(reverse('main:models_list'))
        blog_page = self.client.get(reverse('main:blog_list'))

        self.assertTrue(models_page.context['is_paginated'])
        self.assertTrue(blog_page.context['is_paginated'])
        self.assertEqual(len(models_page.context['models']), 6)
        self.assertEqual(len(blog_page.context['posts']), 6)

    def test_home_contains_static_asset_reference(self):
        response = self.client.get(reverse('main:home'))
        self.assertContains(response, '/static/css/style.css')


class ContactFlowTests(TestCase):
    def test_contact_valid_post_creates_message(self):
        response = self.client.post(
            reverse('main:contact'),
            data={
                'name': 'John',
                'phone': '+123456789',
                'email': 'john@example.com',
                'message': 'Hello there',
                'honeypot': '',
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_contact_invalid_email_does_not_create_message(self):
        response = self.client.post(
            reverse('main:contact'),
            data={
                'name': 'John',
                'phone': '+123456789',
                'email': 'bad-email',
                'message': 'Hello there',
                'honeypot': '',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)

    def test_contact_honeypot_blocks_spam(self):
        response = self.client.post(
            reverse('main:contact'),
            data={
                'name': 'Bot',
                'phone': '+123456789',
                'email': 'bot@example.com',
                'message': 'Spam',
                'honeypot': 'I am a bot',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(ContactMessage.objects.count(), 0)


class AdminRegistrationTests(TestCase):
    def test_all_models_are_registered_in_admin(self):
        for model in [SiteSetting, CarModel, BlogPost, Testimonial, Statistic, ContactMessage]:
            with self.subTest(model=model.__name__):
                self.assertIn(model, site._registry)
