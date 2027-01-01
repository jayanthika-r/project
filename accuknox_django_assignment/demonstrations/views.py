from django.http import HttpResponse


def home(request):
    return HttpResponse(
        "AccuKnox Django assignment is ready. "
        "Run: python manage.py demonstrate_all and python manage.py test"
    )
