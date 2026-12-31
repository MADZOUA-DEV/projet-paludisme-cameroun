from pathlib import Path

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from openpyxl import load_workbook

from paludisme.models import Region, District, DonneeMensuelle


MOIS_MAPPING = {
    "Janvier": 1,
    "Février": 2,
    "Mars": 3,
    "Avril": 4,
    "Mai": 5,
    "Juin": 6,
    "Juillet": 7,
    "Août": 8,
    "Septembre": 9,
    "Octobre": 10,
    "Novembre": 11,
    "Décembre": 12,
}


class Command(BaseCommand):
    help = "Importer les données du fichier Data_Palu.xlsx"

    def handle(self, *args, **options):
        fichier = Path("Data_Palu.xlsx")

        if not fichier.exists():
            raise CommandError(
                "Le fichier Data_Palu.xlsx est introuvable."
            )

        classeur = load_workbook(
            fichier,
            read_only=True,
            data_only=True
        )

        feuille = classeur.active

        entetes = list(
            next(feuille.iter_rows(values_only=True))
        )

        donnees_attendues = {
            "Région",
            "District",
            "Annee",
            "Mois",
            "PRECTOTCORR",
            "PRECTOTCORR_SUM",
            "RH2M",
            "T2M",
            "T2M_MAX",
            "T2M_MIN",
            "WD10M",
            "WS10M",
            "ZAE",
            "Cas graves confirmes - 5 ans et plus",
            "Cas graves confirmes - Femmes enceintes",
            "Cas graves confirmes - Moins 5 ans",
            "Cas simples confirmes",
            "Doses - TPIn 1",
            "Doses - TPIn 2",
            "Doses - TPIn 3",
            "Doses de TPI1_fe",
            "Doses de TPI3_fe",
            "MILDA distribuees - Femmes enceintes",
            "MILDA distribuees - Nourrissons",
            "Pregnant_Women",
            "SurvivingInfants",
            "12_23month",
            "DistrictPopulation",
        }

        if len(entetes) != 28 or set(entetes) != donnees_attendues:
            classeur.close()
            raise CommandError(
                "Les colonnes du fichier Excel ne correspondent "
                "pas aux 28 colonnes attendues."
            )

        index = {nom: entetes.index(nom) for nom in entetes}

        def valeur(ligne, colonne):
            return ligne[index[colonne]]

        total = 0
        donnees_a_importer = []

        try:
            with transaction.atomic():
                for numero, ligne in enumerate(
                    feuille.iter_rows(min_row=2, values_only=True),
                    start=2
                ):
                    region_nom = str(valeur(ligne, "Région")).strip()
                    district_nom = str(valeur(ligne, "District")).strip()

                    mois_nom = str(valeur(ligne, "Mois")).strip()
                    mois = MOIS_MAPPING.get(mois_nom)

                    if mois is None:
                        raise CommandError(
                            f"Mois inconnu à la ligne {numero}: {mois_nom}"
                        )

                    region, _ = Region.objects.get_or_create(
                        nom=region_nom
                    )

                    district, _ = District.objects.get_or_create(
                        nom=district_nom,
                        region=region
                    )

                    donnees_a_importer.append(
                        DonneeMensuelle(
                            district=district,
                            annee=valeur(ligne, "Annee"),
                            mois=mois,
                            prectotcorr=valeur(ligne, "PRECTOTCORR"),
                            prectotcorr_sum=valeur(ligne, "PRECTOTCORR_SUM"),
                            rh2m=valeur(ligne, "RH2M"),
                            t2m=valeur(ligne, "T2M"),
                            t2m_max=valeur(ligne, "T2M_MAX"),
                            t2m_min=valeur(ligne, "T2M_MIN"),
                            wd10m=valeur(ligne, "WD10M"),
                            ws10m=valeur(ligne, "WS10M"),
                            zae=valeur(ligne, "ZAE"),
                            cas_graves_5_ans_et_plus=valeur(
                                ligne, "Cas graves confirmes - 5 ans et plus"
                            ),
                            cas_graves_femmes_enceintes=valeur(
                                ligne, "Cas graves confirmes - Femmes enceintes"
                            ),
                            cas_graves_moins_5_ans=valeur(
                                ligne, "Cas graves confirmes - Moins 5 ans"
                            ),
                            cas_simples_confirmes=valeur(
                                ligne, "Cas simples confirmes"
                            ),
                            doses_tpin_1=valeur(ligne, "Doses - TPIn 1"),
                            doses_tpin_2=valeur(ligne, "Doses - TPIn 2"),
                            doses_tpin_3=valeur(ligne, "Doses - TPIn 3"),
                            doses_tpi1_fe=valeur(ligne, "Doses de TPI1_fe"),
                            doses_tpi3_fe=valeur(ligne, "Doses de TPI3_fe"),
                            mildas_femmes_enceintes=valeur(
                                ligne, "MILDA distribuees - Femmes enceintes"
                            ),
                            mildas_nourrissons=valeur(
                                ligne, "MILDA distribuees - Nourrissons"
                            ),
                            pregnant_women=valeur(ligne, "Pregnant_Women"),
                            surviving_infants=valeur(ligne, "SurvivingInfants"),
                            population_12_23_mois=valeur(ligne, "12_23month"),
                            population_district=valeur(
                                ligne, "DistrictPopulation"
                            ),
                        )
                    )

                    total += 1

                DonneeMensuelle.objects.bulk_create(
                    donnees_a_importer,
                    batch_size=500
                )

        finally:
            classeur.close()

        self.stdout.write(
            self.style.SUCCESS(
                f"Importation réussie : {total} données mensuelles importées."
            )
        )