from django.contrib import admin
from .models import Region, District, DonneeMensuelle


@admin.register(Region)
class RegionAdmin(admin.ModelAdmin):
    list_display = ("id", "nom")
    search_fields = ("nom",)


@admin.register(District)
class DistrictAdmin(admin.ModelAdmin):
    list_display = ("id", "nom", "region")
    list_filter = ("region",)
    search_fields = ("nom", "region__nom")


@admin.register(DonneeMensuelle)
class DonneeMensuelleAdmin(admin.ModelAdmin):
    list_display = (
        "district",
        "annee",
        "mois",
        "cas_simples_confirmes",
        "population_district",
    )

    list_filter = ("annee", "mois", "district__region")
    search_fields = ("district__nom", "district__region__nom")
    ordering = ("annee", "mois")