from django.contrib import admin

from .models import Activity, Comment, Membership, Project, Ticket


admin.site.register([Activity, Comment, Membership, Project, Ticket])
