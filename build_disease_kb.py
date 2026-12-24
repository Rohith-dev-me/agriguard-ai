"""Generate structured Disease & Treatment Knowledge Base for all 38 PlantVillage classes."""

from __future__ import annotations

import json
from pathlib import Path

PROJECT_DIR = Path(__file__).resolve().parent
CLASS_NAMES_PATH = PROJECT_DIR / "data" / "class_names.json"
OUT_PATH = PROJECT_DIR / "data" / "disease_info.json"

# Curated, accurate agricultural descriptions, medicines, and care steps per condition key
DISEASE_KB: dict[str, dict] = {
    "Apple___Apple_scab": {
        "crop": "Apple",
        "condition": "Apple Scab",
        "is_healthy": False,
        "pathogen": "Fungus (Venturia inaequalis)",
        "severity": "Moderate to High",
        "description": "A common fungal disease that infects apple leaves and fruit, reducing photosynthesis and causing premature leaf drop.",
        "symptoms": "Olive-green to dark brown velvety spots on leaves that later turn black and may cause leaves to curl or fall early.",
        "medicine": "Apply protective fungicides such as Captan, Mancozeb, or Myclobutanil starting at bud break and repeating every 7–14 days in wet weather.",
        "organic_care": "Use wettable sulfur or copper-based fungicide sprays; prune the canopy to improve airflow and dry leaves faster.",
        "prevention": "Rake and destroy fallen leaves in autumn to remove overwintering spores, and avoid overhead irrigation."
    },
    "Apple___Black_rot": {
        "crop": "Apple",
        "condition": "Black Rot (Frogeye Leaf Spot)",
        "is_healthy": False,
        "pathogen": "Fungus (Botryosphaeria obtusa)",
        "severity": "Moderate to High",
        "description": "A fungal infection causing characteristic 'frogeye' spots on leaves and firm dark rot on apples.",
        "symptoms": "Small circular purple flecks on upper leaf surfaces that enlarge into tan/brown centers with distinct purple-brown borders.",
        "medicine": "Apply Captan, Thiophanate-methyl, or Strobulurin (e.g., Azoxystrobin) fungicides during the growing season per label directions.",
        "organic_care": "Prune out dead wood, cankers, and mummified fruit; apply copper or sulfur sprays early in the season.",
        "prevention": "Remove mummified apples and prune dead branches well below visible cankers; sanitize pruning shears between cuts."
    },
    "Apple___Cedar_apple_rust": {
        "crop": "Apple",
        "condition": "Cedar Apple Rust",
        "is_healthy": False,
        "pathogen": "Fungus (Gymnosporangium juniperi-virginianae)",
        "severity": "Moderate",
        "description": "A fungal disease that alternates between eastern red cedar/juniper trees and apple trees.",
        "symptoms": "Bright yellow-orange spots on the upper leaf surface that develop tiny black dots and raised tube-like structures underneath.",
        "medicine": "Apply Myclobutanil or Mancozeb at pink-bud through petal-fall stages.",
        "organic_care": "Use sulfur or copper sprays preventively before spring rains; remove nearby juniper galls if feasible.",
        "prevention": "Plant rust-resistant apple varieties and avoid planting apples within a few hundred meters of juniper/cedar hosts."
    },
    "Cherry_(including_sour)___Powdery_mildew": {
        "crop": "Cherry",
        "condition": "Powdery Mildew",
        "is_healthy": False,
        "pathogen": "Fungus (Podosphaera clandestina)",
        "severity": "Moderate",
        "description": "A fungal disease that thrives in warm, dry days with cool humid nights, coating young cherry shoots and leaves.",
        "symptoms": "White powdery fungal growth on young leaves, curling upward or cupping of leaves, and stunted shoot tips.",
        "medicine": "Apply Myclobutanil, Trifloxystrobin, or Potassium Bicarbonate fungicides at first sign of white powder.",
        "organic_care": "Spray neem oil, horticultural oil, or wettable sulfur (avoid sulfur in temperatures above 30°C to prevent leaf burn).",
        "prevention": "Prune dense interior branches for air circulation and avoid excessive nitrogen fertilizer that drives soft new growth."
    },
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": {
        "crop": "Corn (Maize)",
        "condition": "Gray Leaf Spot",
        "is_healthy": False,
        "pathogen": "Fungus (Cercospora zeae-maydis)",
        "severity": "High",
        "description": "A major foliar fungal disease of corn favored by warm, humid weather and heavy crop residue.",
        "symptoms": "Narrow, rectangular tan-to-gray lesions bounded by leaf veins ('matchstick' lesions) that merge and blight entire leaves.",
        "medicine": "Apply foliar fungicides containing Azoxystrobin, Pyraclostrobin, or Propiconazole between tasseling and silking if disease reaches upper leaves.",
        "organic_care": "Remove severely infected lower leaves on small plots and improve field drainage/airflow.",
        "prevention": "Rotate corn with non-host crops (like soybean), till/bury infected residue, and plant resistant hybrids."
    },
    "Corn_(maize)___Common_rust_": {
        "crop": "Corn (Maize)",
        "condition": "Common Rust",
        "is_healthy": False,
        "pathogen": "Fungus (Puccinia sorghi)",
        "severity": "Low to Moderate",
        "description": "A wind-borne fungal rust that appears in cool-to-warm, moist conditions.",
        "symptoms": "Small, elongated cinnamon-brown pustules scattered on both upper and lower leaf surfaces that release powdery rust spores.",
        "medicine": "For sweet corn or severe outbreaks, apply Azoxystrobin, Mancozeb, or Propiconazole fungicides.",
        "organic_care": "Copper or sulfur-based sprays can slow early spread in small garden plots.",
        "prevention": "Plant rust-resistant corn hybrids and avoid late-season planting when spore loads peak."
    },
    "Corn_(maize)___Northern_Leaf_Blight": {
        "crop": "Corn (Maize)",
        "condition": "Northern Corn Leaf Blight",
        "is_healthy": False,
        "pathogen": "Fungus (Exserohilum turcicum)",
        "severity": "Moderate to High",
        "description": "A fungal leaf blight that reduces grain fill when upper leaves are infected early.",
        "symptoms": "Long, cigar-shaped (elliptical) gray-green to tan lesions (2.5–15 cm long) running parallel to leaf edges.",
        "medicine": "Apply Strobilurin or Triazole fungicides (e.g., Azoxystrobin + Propiconazole) if lesions appear before or during tasseling.",
        "organic_care": "Remove infected lower leaves in small plots and avoid overhead watering late in the day.",
        "prevention": "Use resistant hybrids, rotate crops for 1–2 years, and manage infected corn residue."
    },
    "Grape___Black_rot": {
        "crop": "Grape",
        "condition": "Black Rot",
        "is_healthy": False,
        "pathogen": "Fungus (Guignardia bidwellii)",
        "severity": "High",
        "description": "A destructive fungal disease of grapes that attacks leaves, shoots, and berries in warm, wet weather.",
        "symptoms": "Circular reddish-brown leaf spots with dark borders and tiny black fruiting dots arranged in a ring.",
        "medicine": "Apply Mancozeb, Captan, or Myclobutanil from early shoot growth through fruit set.",
        "organic_care": "Use copper-based sprays early and prune out infected leaves and shriveled 'mummy' berries.",
        "prevention": "Train vines on trellises for rapid drying, remove mummified clusters, and keep weeds cleared under vines."
    },
    "Grape___Esca_(Black_Measles)": {
        "crop": "Grape",
        "condition": "Esca (Black Measles)",
        "is_healthy": False,
        "pathogen": "Fungal complex (Phaeomoniella, Phaeoacremonium spp.)",
        "severity": "High",
        "description": "A chronic grapevine trunk disease that blocks water transport and causes classic 'tiger-stripe' leaves.",
        "symptoms": "Interveinal yellow-to-reddish-brown striping ('tiger stripes') on leaves, sometimes accompanied by dark spots on berries.",
        "medicine": "No curative chemical spray exists once inside the trunk; protect fresh pruning wounds with Thiophanate-methyl or Trichoderma wound sealants.",
        "organic_care": "Apply biological Trichoderma paste to pruning wounds; remove and burn dead/severely affected cordons.",
        "prevention": "Prune during dry weather, disinfect tools between vines, and avoid large pruning cuts when possible."
    },
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": {
        "crop": "Grape",
        "condition": "Isariopsis Leaf Blight",
        "is_healthy": False,
        "pathogen": "Fungus (Pseudocercospora vitis)",
        "severity": "Moderate",
        "description": "A late-season fungal leaf spot that weakens vines and reduces sugar accumulation.",
        "symptoms": "Irregular dark brown to black spots with yellowish halos on leaves, leading to premature defoliation.",
        "medicine": "Apply Copper oxychloride, Mancozeb, or Carbendazim sprays at 10–14 day intervals during humid weather.",
        "organic_care": "Spray Bordeaux mixture or copper hydroxide and remove fallen infected leaves.",
        "prevention": "Maintain open canopy airflow and avoid excessive overhead irrigation."
    },
    "Orange___Haunglongbing_(Citrus_greening)": {
        "crop": "Orange (Citrus)",
        "condition": "Huanglongbing (Citrus Greening)",
        "is_healthy": False,
        "pathogen": "Bacterium (Candidatus Liberibacter asiaticus)",
        "severity": "Critical",
        "description": "A devastating bacterial disease spread by the Asian citrus psyllid that starves the tree of nutrients.",
        "symptoms": "Asymmetrical blotchy yellow mottling across leaf veins (unlike uniform nutrient deficiency), stunted shoots, and bitter, lopsided green fruit.",
        "medicine": "There is no chemical cure for infected trees; control the psyllid vector with Imidacloprid or Spinosad, and support trees with balanced foliar micronutrients (Zn, Mn, Fe).",
        "organic_care": "Use neem oil or insecticidal soap against psyllids; remove and destroy confirmed severely infected trees to protect neighboring citrus.",
        "prevention": "Always plant certified disease-free nursery stock and monitor regularly for Asian citrus psyllids."
    },
    "Peach___Bacterial_spot": {
        "crop": "Peach",
        "condition": "Bacterial Spot",
        "is_healthy": False,
        "pathogen": "Bacterium (Xanthomonas arboricola pv. pruni)",
        "severity": "Moderate to High",
        "description": "A bacterial disease favored by warm, rainy, and windy spring weather that causes 'shot-hole' leaves.",
        "symptoms": "Small water-soaked angular spots that turn purple-brown, dry up, and drop out leaving ragged shot-holes.",
        "medicine": "Apply Copper-based bactericides at dormancy/bud swell, or Oxytetracycline sprays during early cover sprays where permitted.",
        "organic_care": "Use low-rate copper hydroxide sprays early in the season and avoid high-nitrogen fertilizers.",
        "prevention": "Plant resistant peach cultivars and establish windbreaks to reduce wind-blown rain injury."
    },
    "Pepper,_bell___Bacterial_spot": {
        "crop": "Bell Pepper",
        "condition": "Bacterial Spot",
        "is_healthy": False,
        "pathogen": "Bacterium (Xanthomonas campestris pv. vesicatoria)",
        "severity": "High",
        "description": "A fast-spreading bacterial disease that causes leaf drop and scabby, unmarketable peppers.",
        "symptoms": "Small water-soaked lesions that turn dark brown/black with yellow halos; leaves yellow and drop early.",
        "medicine": "Spray Copper hydroxide mixed with Mancozeb every 7–10 days during wet weather.",
        "organic_care": "Apply OMRI-listed copper soap sprays; immediately remove and discard heavily infected lower leaves.",
        "prevention": "Use disease-free seeds/transplants, water at the base (drip irrigation), and rotate away from peppers/tomatoes for 2–3 years."
    },
    "Potato___Early_blight": {
        "crop": "Potato",
        "condition": "Early Blight",
        "is_healthy": False,
        "pathogen": "Fungus (Alternaria solani)",
        "severity": "Moderate",
        "description": "A common fungal disease starting on older lower leaves, especially when plants are stressed.",
        "symptoms": "Dark brown circular spots with concentric 'target-board' rings surrounded by a yellow halo.",
        "medicine": "Apply Chlorothalonil, Mancozeb, or Azoxystrobin fungicides every 7–10 days once spots appear.",
        "organic_care": "Use copper-based fungicides or Bacillus subtilis bio-fungicides; remove infected lower leaves.",
        "prevention": "Mulch soil to prevent spore splash, maintain adequate nitrogen/potassium nutrition, and rotate crops."
    },
    "Potato___Late_blight": {
        "crop": "Potato",
        "condition": "Late Blight",
        "is_healthy": False,
        "pathogen": "Oomycete (Phytophthora infestans)",
        "severity": "Critical",
        "description": "An aggressive water-mold disease that can destroy entire potato/tomato fields within days in cool, wet weather.",
        "symptoms": "Large, irregular water-soaked dark green/brown patches on leaf edges with white fuzzy mold on the underside in humid weather.",
        "medicine": "Immediately apply systemic + protectant fungicides such as Metalaxyl-M + Mancozeb, Cymoxanil, or Chlorothalonil.",
        "organic_care": "Apply preventive copper hydroxide before rain; destroy (do not compost) infected plants immediately to stop spread.",
        "prevention": "Plant certified disease-free seed tubers, hill soil around stems, and avoid overhead watering."
    },
    "Squash___Powdery_mildew": {
        "crop": "Squash",
        "condition": "Powdery Mildew",
        "is_healthy": False,
        "pathogen": "Fungus (Podosphaera xanthii)",
        "severity": "Moderate",
        "description": "A widespread fungal disease on cucurbits that reduces leaf photosynthesis and fruit quality.",
        "symptoms": "Talcum-like white powdery spots on upper and lower leaf surfaces that spread until leaves turn yellow and dry out.",
        "medicine": "Apply Myclobutanil, Chlorothalonil, or Potassium Bicarbonate sprays at first symptoms.",
        "organic_care": "Spray neem oil, sulfur, or diluted milk/baking soda solution; ensure good spacing between vines.",
        "prevention": "Choose powdery-mildew-resistant squash varieties and plant in full sun with good airflow."
    },
    "Strawberry___Leaf_scorch": {
        "crop": "Strawberry",
        "condition": "Leaf Scorch",
        "is_healthy": False,
        "pathogen": "Fungus (Diplocarpon earlianum)",
        "severity": "Moderate",
        "description": "A fungal disease that gives strawberry foliage a dried, 'scorched' appearance.",
        "symptoms": "Numerous irregular dark purple-to-reddish blotches on upper leaves that merge, turning the leaf brown and brittle.",
        "medicine": "Apply Captan or Myclobutanil fungicides after harvest or during active spring growth.",
        "organic_care": "Remove and destroy infected old leaves after harvest; apply copper-based sprays if needed.",
        "prevention": "Use drip irrigation, avoid overcrowding plants, and renovate strawberry beds annually."
    },
    "Tomato___Bacterial_spot": {
        "crop": "Tomato",
        "condition": "Bacterial Spot",
        "is_healthy": False,
        "pathogen": "Bacterium (Xanthomonas spp.)",
        "severity": "High",
        "description": "A bacterial infection common in warm, wet weather that spots both leaves and fruit.",
        "symptoms": "Small dark brown, water-soaked greasy spots (under 3 mm) that may have yellow halos and cause leaf yellowing.",
        "medicine": "Apply Copper hydroxide + Mancozeb every 7–10 days to slow bacterial spread.",
        "organic_care": "Use copper-based organic sprays and avoid handling wet plants.",
        "prevention": "Use certified clean seeds, stake/prune tomatoes for airflow, and water only at the soil line."
    },
    "Tomato___Early_blight": {
        "crop": "Tomato",
        "condition": "Early Blight",
        "is_healthy": False,
        "pathogen": "Fungus (Alternaria solani)",
        "severity": "Moderate to High",
        "description": "A very common tomato fungal disease that progresses from the oldest bottom leaves upward.",
        "symptoms": "Dark brown lesions with concentric target rings and surrounding yellow tissue on lower leaves.",
        "medicine": "Apply Chlorothalonil, Mancozeb, or Azoxystrobin fungicides on a 7–10 day schedule.",
        "organic_care": "Prune off lower infected leaves, mulch the base with straw, and spray copper or Bacillus subtilis.",
        "prevention": "Stake plants off the ground, rotate crops every 2–3 years, and avoid wetting foliage."
    },
    "Tomato___Late_blight": {
        "crop": "Tomato",
        "condition": "Late Blight",
        "is_healthy": False,
        "pathogen": "Oomycete (Phytophthora infestans)",
        "severity": "Critical",
        "description": "A rapid, destructive blight that spreads quickly via wind-borne spores in cool, damp weather.",
        "symptoms": "Large, irregular greasy brown-black blotches on leaves and stems with white downy growth underneath in high humidity.",
        "medicine": "Apply Metalaxyl-M + Mancozeb, Chlorothalonil, or Dimethomorph immediately to protect healthy foliage.",
        "organic_care": "Use preventive copper sprays; pull and bag severely infected plants immediately (never compost).",
        "prevention": "Space plants generously, use drip irrigation, and monitor weather alerts during cool, rainy weeks."
    },
    "Tomato___Leaf_Mold": {
        "crop": "Tomato",
        "condition": "Leaf Mold",
        "is_healthy": False,
        "pathogen": "Fungus (Passalora fulva)",
        "severity": "Moderate",
        "description": "A fungal disease especially common in greenhouses, polyhouses, and high-humidity gardens.",
        "symptoms": "Pale green-to-yellow patches on the upper leaf surface with olive-green to velvety gray-purple mold on the underside.",
        "medicine": "Apply Chlorothalonil, Mancozeb, or Copper-based fungicides.",
        "organic_care": "Increase greenhouse ventilation, reduce humidity below 85%, and remove affected lower leaves.",
        "prevention": "Plant resistant tomato varieties and water early in the morning so leaves dry quickly."
    },
    "Tomato___Septoria_leaf_spot": {
        "crop": "Tomato",
        "condition": "Septoria Leaf Spot",
        "is_healthy": False,
        "pathogen": "Fungus (Septoria lycopersici)",
        "severity": "Moderate to High",
        "description": "A fungal leaf spot that causes heavy lower-leaf yellowing and defoliation after fruit set.",
        "symptoms": "Many small circular spots (2–3 mm) with dark brown margins and tan/gray centers containing tiny black specks.",
        "medicine": "Apply Chlorothalonil, Mancozeb, or Copper fungicides every 7–10 days.",
        "organic_care": "Remove spotted lower leaves carefully and mulch around the base to stop soil splash.",
        "prevention": "Clean up all tomato debris after harvest, control nightshade weeds, and rotate crops."
    },
    "Tomato___Spider_mites Two-spotted_spider_mite": {
        "crop": "Tomato",
        "condition": "Two-Spotted Spider Mite",
        "is_healthy": False,
        "pathogen": "Pest (Tetranychus urticae)",
        "severity": "Moderate to High",
        "description": "Tiny sap-sucking mites that multiply rapidly in hot, dry, dusty conditions.",
        "symptoms": "Fine yellow/white stippling (pinprick dots) on upper leaves, bronzing, and fine silk webbing on leaf undersides.",
        "medicine": "Apply targeted miticides/acaricides such as Abamectin or Spiromesifen (avoid broad-spectrum insecticides that kill predatory mites).",
        "organic_care": "Spray insecticidal soap, neem oil, or a strong jet of water on leaf undersides; release predatory mites (Phytoseiulus persimilis).",
        "prevention": "Keep plants well-watered (drought stress worsens mites) and reduce dust near crop rows."
    },
    "Tomato___Target_Spot": {
        "crop": "Tomato",
        "condition": "Target Spot",
        "is_healthy": False,
        "pathogen": "Fungus (Corynespora cassiicola)",
        "severity": "Moderate",
        "description": "A fungal disease favored by warm temperatures and prolonged leaf wetness.",
        "symptoms": "Small pinpoint brown spots that expand into target-like lesions with concentric rings and yellow halos, often dropping early.",
        "medicine": "Apply Azoxystrobin, Chlorothalonil, or Mancozeb fungicides.",
        "organic_care": "Prune lower branches for airflow and apply copper-based bio-fungicides.",
        "prevention": "Avoid overhead irrigation, stake plants, and rotate away from solanaceous crops."
    },
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": {
        "crop": "Tomato",
        "condition": "Tomato Yellow Leaf Curl Virus (TYLCV)",
        "is_healthy": False,
        "pathogen": "Virus (Begomovirus, spread by whiteflies)",
        "severity": "Critical",
        "description": "A viral disease transmitted by silverleaf whiteflies that severely stunts plant growth and flower set.",
        "symptoms": "Upward curling/cupping of young leaves, yellowing along leaf margins, bushy stunted growth, and flower drop.",
        "medicine": "Viruses cannot be cured with sprays; control the whitefly vector using Imidacloprid, Thiamethoxam, or Pyriproxyfen.",
        "organic_care": "Use yellow sticky traps, neem oil, or insecticidal soap against whiteflies; rogue (remove) infected plants early.",
        "prevention": "Plant TYLCV-resistant tomato varieties and use fine insect-proof netting in nurseries."
    },
    "Tomato___Tomato_mosaic_virus": {
        "crop": "Tomato",
        "condition": "Tomato Mosaic Virus (ToMV)",
        "is_healthy": False,
        "pathogen": "Virus (Tobamovirus)",
        "severity": "High",
        "description": "A highly contagious mechanical virus spread by hands, tools, and contaminated seed.",
        "symptoms": "Light-and-dark green mottled 'mosaic' patterns on leaves, fern-like leaf distortion, and stunted growth.",
        "medicine": "No chemical cure exists for viral infections; remove and destroy infected plants immediately to prevent spread.",
        "organic_care": "Wash hands thoroughly with soap/milk and disinfect tools with 10% bleach or trisodium phosphate before touching healthy plants.",
        "prevention": "Use certified virus-free resistant varieties and avoid tobacco use near tomato plants."
    },
}


def build_healthy_entry(raw_label: str) -> dict:
    crop_raw = raw_label.split("___", 1)[0]
    crop_clean = crop_raw.replace("_", " ").replace(",", "").strip()
    return {
        "crop": crop_clean,
        "condition": "Healthy",
        "is_healthy": True,
        "pathogen": "None detected",
        "severity": "None",
        "description": f"This {crop_clean} leaf appears healthy with uniform green coloration and no visible signs of fungal, bacterial, or viral lesions.",
        "symptoms": "No disease spots, wilting, powdery coating, or pest stippling detected.",
        "medicine": "No chemical or fungicide treatment is needed.",
        "organic_care": "Continue balanced watering at the root zone, adequate sunlight, and regular nutrient feeding.",
        "prevention": "Inspect leaf undersides weekly, maintain good plant spacing for airflow, and sanitize garden tools."
    }


def main() -> None:
    class_names: list[str] = json.loads(CLASS_NAMES_PATH.read_text(encoding="utf-8"))
    kb: dict[str, dict] = {}
    for cls in class_names:
        if cls in DISEASE_KB:
            kb[cls] = DISEASE_KB[cls]
        elif cls.endswith("___healthy"):
            kb[cls] = build_healthy_entry(cls)
        else:
            raise KeyError(f"Missing KB entry for {cls}")

    OUT_PATH.write_text(json.dumps(kb, indent=2), encoding="utf-8")
    print(f"Generated {len(kb)} disease KB entries -> {OUT_PATH}")


if __name__ == "__main__":
    main()
