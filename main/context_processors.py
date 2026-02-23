from .models import SiteSetting


def site_context(request):
    return {
        'site_setting': SiteSetting.objects.first(),
    }
