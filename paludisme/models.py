from django.db import models
# Les mois de l'année
MOIS_CHOICES = [
    (1, "Janvier"),
    (2, "Février"),
    (3, "Mars"),
    (4, "Avril"),
    (5, "Mai"),
    (6, "Juin"),
    (7, "Juillet"),
    (8, "Août"),
    (9, "Septembre"),
    (10, "Octobre"),
    (11, "Novembre"),
    (12, "Décembre"),
]


# 1. Modèle des régions
class Region(models.Model):
    nom = models.CharField(max_length=100, unique=True)

    class Meta:
        ordering = ["nom"]
        verbose_name = "Région"
        verbose_name_plural = "Régions"

    def __str__(self):
        return self.nom


# 2. Modèle des districts
class District(models.Model):
    nom = models.CharField(max_length=100)
    region = models.ForeignKey(
        Region,
        on_delete=models.PROTECT,
        related_name="districts"
    )

    class Meta:
        ordering = ["nom"]
        verbose_name = "District"
        verbose_name_plural = "Districts"
        constraints = [
            models.UniqueConstraint(
                fields=["region", "nom"],
                name="unique_district_par_region"
            )
        ]

    def __str__(self):
        return f"{self.nom} - {self.region.nom}"


# 3. Modèle des données mensuelles
class DonneeMensuelle(models.Model):

    district = models.ForeignKey(
        District,
        on_delete=models.PROTECT,
        related_name="donnees_mensuelles"
    )

    annee = models.PositiveSmallIntegerField()
    mois = models.PositiveSmallIntegerField(choices=MOIS_CHOICES)

    # Données climatiques
    prectotcorr = models.DecimalField(max_digits=12, decimal_places=6)
    prectotcorr_sum = models.DecimalField(max_digits=12, decimal_places=6)
    rh2m = models.DecimalField(max_digits=12, decimal_places=6)
    t2m = models.DecimalField(max_digits=12, decimal_places=6)
    t2m_max = models.DecimalField(max_digits=12, decimal_places=6)
    t2m_min = models.DecimalField(max_digits=12, decimal_places=6)
    wd10m = models.DecimalField(max_digits=12, decimal_places=6)
    ws10m = models.DecimalField(max_digits=12, decimal_places=6)

    # Zone agroécologique
    zae = models.CharField(max_length=100)

    # Données sanitaires : cas confirmés
    cas_graves_5_ans_et_plus = models.PositiveBigIntegerField()
    cas_graves_femmes_enceintes = models.PositiveBigIntegerField()
    cas_graves_moins_5_ans = models.PositiveBigIntegerField()
    cas_simples_confirmes = models.PositiveBigIntegerField()

    # Données sanitaires : doses de TPI
    doses_tpin_1 = models.PositiveBigIntegerField()
    doses_tpin_2 = models.PositiveBigIntegerField()
    doses_tpin_3 = models.PositiveBigIntegerField()
    doses_tpi1_fe = models.PositiveBigIntegerField()
    doses_tpi3_fe = models.PositiveBigIntegerField()

    # Distribution des MILDA
    mildas_femmes_enceintes = models.PositiveBigIntegerField()
    mildas_nourrissons = models.PositiveBigIntegerField()

    # Données démographiques
    pregnant_women = models.DecimalField(max_digits=15, decimal_places=6)
    surviving_infants = models.DecimalField(max_digits=15, decimal_places=6)
    population_12_23_mois = models.DecimalField(max_digits=15, decimal_places=6)
    population_district = models.DecimalField(max_digits=15, decimal_places=6)

    class Meta:
        ordering = ["annee", "mois", "district__nom"]
        verbose_name = "Donnée mensuelle"
        verbose_name_plural = "Données mensuelles"
        constraints = [
            models.UniqueConstraint(
                fields=["district", "annee", "mois"],
                name="unique_donnee_district_annee_mois"
            )
        ]

    def __str__(self):
        return f"{self.district.nom} - {self.mois}/{self.annee}"