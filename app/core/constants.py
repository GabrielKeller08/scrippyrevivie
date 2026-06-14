"""Constants for waste classification according to ABNT NBR 10004:2024"""

# Hazard Classes
HAZARD_CLASS_I = "I"  # Perigoso
HAZARD_CLASS_II = "II"  # Não Perigoso

# Hazard Properties (Classe I)
HAZARD_INFLAMABILITY = "inflamability"
HAZARD_CORROSIVITY = "corrosivity"
HAZARD_REACTIVITY = "reactivity"
HAZARD_PATOGENICITY = "patogenicity"
HAZARD_TOXICITY_ACUTE = "toxicity_acute"
HAZARD_TOXICITY_CHRONIC = "toxicity_chronic"

# Inflamability thresholds
INFLAMABILITY_FLASH_POINT_LIMIT = 60  # °C

# Corrosivity thresholds
CORROSIVITY_PH_LOWER_LIMIT = 2
CORROSIVITY_PH_UPPER_LIMIT = 12.5
CORROSIVITY_STEEL_RATE_LIMIT = 6.35  # mm/year

# Classification stages
STAGE_1_COLLECTION = "collection_and_pre_classification"
STAGE_2_LGR = "lgr_framework"
STAGE_3_TOXICITY = "toxicity_evaluation"
STAGE_4_CONSOLIDATION = "final_consolidation"
