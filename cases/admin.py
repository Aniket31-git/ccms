from django.contrib import admin
from .models import Case
@admin.register(Case)
class CaseAdmin(admin.ModelAdmin):
    list_display = ('tracking_id','reporter','crime_type','status','date_of_crime','created_at')
    list_filter = ('crime_type','status','date_of_crime')
    search_fields = ('tracking_id','reporter__email','victim_name','location')
