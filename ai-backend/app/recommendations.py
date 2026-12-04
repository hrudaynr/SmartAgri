"""
Smart Agriculture AI - PlantVillage 38-class recommendation engine.

The classifier predicts one of the exact PlantVillage class names below.
Recommendations are general educational guidance, not a confirmed diagnosis
or a substitute for local agricultural extension advice.
"""

# Exact class names from the trained MobileNetV3 checkpoint.
RECOMMENDATION_CATEGORIES = {
    "Apple___Apple_scab": "fungal",
    "Apple___Black_rot": "fungal",
    "Apple___Cedar_apple_rust": "fungal",
    "Apple___healthy": "healthy",
    "Blueberry___healthy": "healthy",
    "Cherry_(including_sour)___Powdery_mildew": "fungal",
    "Cherry_(including_sour)___healthy": "healthy",
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "fungal",
    "Corn_(maize)___Common_rust_": "fungal",
    "Corn_(maize)___Northern_Leaf_Blight": "fungal",
    "Corn_(maize)___healthy": "healthy",
    "Grape___Black_rot": "fungal",
    "Grape___Esca_(Black_Measles)": "esca",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": "fungal",
    "Grape___healthy": "healthy",
    "Orange___Haunglongbing_(Citrus_greening)": "citrus_greening",
    "Peach___Bacterial_spot": "bacterial",
    "Peach___healthy": "healthy",
    "Pepper,_bell___Bacterial_spot": "bacterial",
    "Pepper,_bell___healthy": "healthy",
    "Potato___Early_blight": "fungal",
    "Potato___Late_blight": "fungal",
    "Potato___healthy": "healthy",
    "Raspberry___healthy": "healthy",
    "Soybean___healthy": "healthy",
    "Squash___Powdery_mildew": "fungal",
    "Strawberry___Leaf_scorch": "fungal",
    "Strawberry___healthy": "healthy",
    "Tomato___Bacterial_spot": "bacterial",
    "Tomato___Early_blight": "fungal",
    "Tomato___Late_blight": "fungal",
    "Tomato___Leaf_Mold": "fungal",
    "Tomato___Septoria_leaf_spot": "fungal",
    "Tomato___Spider_mites Two-spotted_spider_mite": "mite",
    "Tomato___Target_Spot": "fungal",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "viral",
    "Tomato___Tomato_mosaic_virus": "viral",
    "Tomato___healthy": "healthy",
}


def _guidance(title, summary, immediate, prevention, recovery, caution):
    """Create a consistently shaped recommendation object for the frontend."""
    return {
        "title": title,
        "summary": summary,
        "immediate_actions": immediate,
        "prevention": prevention,
        "recovery": recovery,
        "caution": caution,
    }


HEALTHY_GUIDANCE = _guidance(
    "Healthy Plant Care",
    "The model classified this image as a healthy plant. Continue routine crop "
    "monitoring; a prediction cannot rule out every disease or nutrient problem.",
    [
        "Inspect leaves, stems, and fruits regularly for unusual symptoms.",
        "Check soil moisture and irrigate according to crop needs.",
        "Remove weeds and damaged plant debris where appropriate.",
        "Check plants for insects and signs of nutrient stress.",
    ],
    [
        "Use healthy seeds or certified planting material.",
        "Maintain suitable plant spacing and field sanitation.",
        "Use balanced soil nutrition based on soil testing.",
        "Monitor crops regularly, especially after wet or humid weather.",
    ],
    [
        "Continue routine crop care and record any changes.",
        "Recheck plants if spots, wilting, curling, or unusual growth appear.",
        "Maintain balanced irrigation and nutrition.",
    ],
    "A healthy AI prediction is not a guarantee that the plant is disease-free.",
)


# Each diseased class has its own title and crop/disease-relevant guidance.
# Avoid applying pesticides solely from an AI prediction. Confirm the problem
# and follow locally registered product labels and agricultural advice.
DISEASE_GUIDANCE = {
    "Apple___Apple_scab": _guidance(
        "Apple Scab Management",
        "Apple scab can cause olive-to-dark spots on leaves and fruit and may "
        "lead to premature leaf drop, particularly during wet periods.",
        [
            "Inspect young leaves and fruit for olive or dark scab-like lesions.",
            "Remove fallen infected leaves and affected fruit where practical.",
            "Check the canopy for dense growth and poor air movement.",
        ],
        [
            "Choose locally suitable scab-resistant varieties when planting.",
            "Prune to maintain an open canopy and good air circulation.",
            "Manage fallen leaves and orchard debris after the season.",
            "Avoid unnecessary overhead irrigation and prolonged leaf wetness.",
        ],
        [
            "Monitor new leaves and fruit through wet weather.",
            "Maintain orchard sanitation and balanced tree nutrition.",
            "Record when symptoms appear and how they spread.",
        ],
        "Confirm the disease before considering fungicides; follow local orchard "
        "recommendations and product labels.",
    ),
    "Apple___Black_rot": _guidance(
        "Apple Black Rot Management",
        "Apple black rot may affect fruit, leaves, and branches. Symptoms can "
        "include frog-eye leaf spots, fruit rot, and branch cankers.",
        [
            "Inspect leaves for round spots and fruit for rotting lesions.",
            "Remove mummified fruit and dead or cankered wood where appropriate.",
            "Dispose of infected orchard debris according to local guidance.",
        ],
        [
            "Maintain orchard sanitation throughout the season.",
            "Prune dead branches and manage cankers with suitable practices.",
            "Avoid unnecessary wounds to fruit and branches.",
            "Inspect trees regularly for recurring symptoms.",
        ],
        [
            "Recheck trees for new leaf spots, fruit rot, and cankers.",
            "Remove additional infected material when appropriate.",
            "Maintain balanced irrigation and tree nutrition.",
        ],
        "Pruning and sanitation are important, but confirm the disease and seek "
        "local advice before choosing a fungicide programme.",
    ),
    "Apple___Cedar_apple_rust": _guidance(
        "Apple Cedar Rust Management",
        "Cedar-apple rust can cause yellow-orange spots on apple leaves and fruit. "
        "Its life cycle involves apple and certain juniper or cedar hosts.",
        [
            "Inspect leaves for yellow-orange spots and their undersides for structures.",
            "Check nearby juniper or cedar hosts for conspicuous rust galls.",
            "Monitor trees for premature leaf drop.",
        ],
        [
            "Choose resistant apple varieties suited to the area where available.",
            "Inspect nearby junipers and manage galls where practical and permitted.",
            "Consider host proximity when planning new orchard plantings.",
            "Monitor trees during the relevant wet spring period.",
        ],
        [
            "Monitor new foliage and fruit for fresh symptoms.",
            "Maintain tree health and remove fallen debris as appropriate.",
            "Record recurring symptoms for the next growing season.",
        ],
        "Existing lesions cannot be reversed. Confirm the disease and use local "
        "extension guidance for any control programme.",
    ),
    "Cherry_(including_sour)___Powdery_mildew": _guidance(
        "Cherry Powdery Mildew Management",
        "Powdery mildew commonly appears as a pale, powder-like growth on young "
        "leaves and shoots and can distort new growth.",
        [
            "Inspect young leaves and shoots for white powdery growth.",
            "Check whether new leaves are curling or becoming distorted.",
            "Remove severely affected material only where appropriate.",
        ],
        [
            "Maintain an open canopy and suitable plant spacing.",
            "Avoid excessive nitrogen that promotes dense, tender growth.",
            "Remove infected debris and monitor susceptible new growth.",
        ],
        [
            "Monitor new shoots for recurring powdery growth.",
            "Maintain balanced irrigation and nutrition.",
            "Record disease development during warm, humid periods.",
        ],
        "Do not diagnose from appearance alone; confirm the cause before using "
        "any locally registered treatment.",
    ),
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": _guidance(
        "Corn Gray Leaf Spot Management",
        "Gray leaf spot is a fungal disease that can produce rectangular gray "
        "or tan lesions, often beginning on lower corn leaves.",
        [
            "Inspect lower leaves for rectangular gray or tan lesions.",
            "Monitor whether lesions are moving toward upper leaves.",
            "Assess disease severity and crop growth stage.",
            "Check whether infected corn residue remains in the field.",
        ],
        [
            "Select hybrids with resistance or tolerance where available.",
            "Rotate with non-host crops where practical.",
            "Manage infected crop residue according to local recommendations.",
            "Avoid continuous corn production where disease pressure is high.",
        ],
        [
            "Monitor upper leaves and disease progress during humid weather.",
            "Maintain balanced crop nutrition and suitable irrigation.",
            "Record field areas with recurring disease.",
        ],
        "Fungicide decisions depend on hybrid, crop stage, disease pressure, and "
        "local economics; follow local agricultural recommendations.",
    ),
    "Corn_(maize)___Common_rust_": _guidance(
        "Corn Common Rust Management",
        "Common rust is associated with reddish-brown raised pustules on corn "
        "leaves, which may occur on both leaf surfaces.",
        [
            "Inspect both surfaces of leaves for reddish-brown pustules.",
            "Check nearby plants and estimate how widely symptoms are distributed.",
            "Assess crop stage and disease severity.",
        ],
        [
            "Choose resistant or tolerant hybrids where suitable.",
            "Scout fields regularly during cool, humid conditions.",
            "Maintain balanced crop nutrition and avoid unnecessary plant stress.",
        ],
        [
            "Monitor newly emerging leaves and disease progression.",
            "Keep field records to guide future hybrid selection.",
            "Maintain normal irrigation and crop care.",
        ],
        "Treatment is not automatically required. Base any fungicide decision on "
        "crop stage, susceptibility, severity, and local advice.",
    ),
    "Corn_(maize)___Northern_Leaf_Blight": _guidance(
        "Corn Northern Leaf Blight Management",
        "Northern leaf blight can produce long, elliptical or cigar-shaped gray "
        "to tan lesions on corn leaves.",
        [
            "Inspect leaves for long cigar-shaped lesions.",
            "Monitor lower leaves for upward disease progression.",
            "Check surrounding plants and assess field severity.",
        ],
        [
            "Grow resistant or tolerant hybrids where available.",
            "Rotate with non-host crops where practical.",
            "Manage infected crop residues appropriately.",
            "Avoid continuous corn where disease pressure is high.",
        ],
        [
            "Monitor upper leaves and disease development during wet weather.",
            "Maintain balanced crop nutrition.",
            "Record affected field areas for future planning.",
        ],
        "Confirm the disease and consider crop stage and severity before any "
        "fungicide decision; follow local recommendations.",
    ),
    "Grape___Black_rot": _guidance(
        "Grape Black Rot Management",
        "Grape black rot can cause brown leaf lesions and shriveled, dark "
        "mummified berries.",
        [
            "Inspect leaves, tendrils, and clusters for lesions or mummified berries.",
            "Remove infected berries and clusters where practical.",
            "Check the trellis and vine canopy for poor airflow.",
        ],
        [
            "Remove mummified fruit and infected debris from the vineyard.",
            "Prune and train vines to improve airflow and light penetration.",
            "Use healthy planting material and monitor susceptible growth.",
        ],
        [
            "Scout leaves and clusters regularly after wet weather.",
            "Remove additional infected material where appropriate.",
            "Maintain balanced vine nutrition and canopy management.",
        ],
        "Confirm the disease before treatment. Use only locally registered "
        "products and follow label directions.",
    ),
    "Grape___Esca_(Black_Measles)": _guidance(
        "Grape Esca Management",
        "Esca is a grapevine trunk disease complex that can affect woody tissues "
        "and cause leaf symptoms, fruit symptoms, and vine decline.",
        [
            "Inspect vines for leaf symptoms, trunk damage, and declining shoots.",
            "Mark affected vines and monitor symptom recurrence.",
            "Remove dead wood when appropriate and manage pruning debris.",
        ],
        [
            "Use healthy planting material.",
            "Avoid unnecessary large pruning wounds.",
            "Prune in suitable dry conditions where possible.",
            "Clean pruning tools between vines and maintain vineyard sanitation.",
        ],
        [
            "Monitor marked vines for new symptoms and vine decline.",
            "Seek expert advice before major trunk interventions.",
            "Maintain suitable irrigation and nutrition without over-stimulating growth.",
        ],
        "There is no reliable simple cure for established Esca. Fungicide sprays "
        "do not reliably cure infected trunk wood; seek local expert guidance.",
    ),
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": _guidance(
        "Grape Leaf Blight Management",
        "Grape leaf blight or Isariopsis leaf spot can cause brown leaf spots "
        "that may expand and contribute to premature leaf damage.",
        [
            "Inspect leaves for expanding brown spots and affected areas.",
            "Check lower and inner canopy leaves for symptom distribution.",
            "Remove badly affected fallen leaves where practical.",
        ],
        [
            "Maintain an open canopy to improve airflow.",
            "Avoid prolonged leaf wetness where irrigation can be managed.",
            "Remove infected plant debris and scout regularly.",
        ],
        [
            "Monitor new foliage for fresh spots.",
            "Maintain balanced vine nutrition and irrigation.",
            "Record recurring blocks or varieties.",
        ],
        "Leaf spots can have several causes. Confirm the disease before selecting "
        "a treatment and follow local vineyard guidance.",
    ),
    "Orange___Haunglongbing_(Citrus_greening)": _guidance(
        "Citrus Greening Management",
        "Citrus greening, also called Huanglongbing (HLB), is a serious citrus "
        "disease associated with the Asian citrus psyllid and bacterial pathogens.",
        [
            "Look for blotchy mottling, yellow shoots, and misshapen or unevenly colored fruit.",
            "Inspect nearby citrus trees and check for psyllid activity.",
            "Contact a local horticulture or plant-health authority for confirmation.",
        ],
        [
            "Use certified disease-free citrus planting material.",
            "Monitor and manage psyllid vectors under local guidance.",
            "Follow regional surveillance and quarantine requirements.",
            "Avoid moving potentially infected plant material.",
        ],
        [
            "Monitor nearby trees and report suspected cases as locally required.",
            "Follow official guidance for affected trees and vector management.",
            "Maintain appropriate orchard nutrition and irrigation.",
        ],
        "There is no established cure for HLB. Do not rely on fertilizers or "
        "unverified remedies to eliminate the disease; seek official local advice.",
    ),
    "Peach___Bacterial_spot": _guidance(
        "Peach Bacterial Spot Management",
        "Bacterial spot can cause small dark lesions on leaves and fruit and may "
        "lead to leaf shot-holing or fruit blemishes.",
        [
            "Inspect leaves and fruit for dark, water-soaked or angular spots.",
            "Check for leaf yellowing and premature leaf drop.",
            "Avoid handling plants while foliage is wet.",
        ],
        [
            "Choose less susceptible varieties where available.",
            "Use healthy nursery stock and maintain orchard sanitation.",
            "Avoid excessive overhead irrigation and unnecessary plant injury.",
            "Manage wind exposure and tree stress where practical.",
        ],
        [
            "Monitor new leaves and fruit for additional lesions.",
            "Remove affected debris where appropriate.",
            "Maintain balanced irrigation and nutrition.",
        ],
        "Bacterial diseases are not cured by ordinary fungicides. Confirm the "
        "problem and follow local extension recommendations for management.",
    ),
    "Pepper,_bell___Bacterial_spot": _guidance(
        "Pepper Bacterial Spot Management",
        "Bacterial spot of pepper can cause small dark or water-soaked leaf "
        "lesions and blemishes on fruit.",
        [
            "Inspect leaves and fruit for small dark or water-soaked spots.",
            "Avoid working among wet plants.",
            "Remove severely affected plant material where appropriate.",
        ],
        [
            "Use certified disease-free seed and healthy transplants.",
            "Rotate away from pepper and other susceptible hosts where practical.",
            "Use drip irrigation where feasible and avoid prolonged leaf wetness.",
            "Clean tools and equipment between affected areas.",
        ],
        [
            "Monitor new growth and fruit for additional symptoms.",
            "Remove infected debris after harvest.",
            "Maintain balanced water and nutrient management.",
        ],
        "Confirm bacterial spot before treatment. Follow local advice; fungicides "
        "do not cure established bacterial infections.",
    ),
    "Potato___Early_blight": _guidance(
        "Potato Early Blight Management",
        "Early blight, commonly associated with Alternaria species, often causes "
        "brown leaf spots with concentric rings, especially on older leaves.",
        [
            "Inspect older leaves for brown spots with target-like rings.",
            "Check lower foliage for yellowing and premature leaf drop.",
            "Assess crop stress and remove badly affected debris where appropriate.",
        ],
        [
            "Use healthy seed potatoes and suitable varieties.",
            "Rotate with non-host crops where practical.",
            "Manage volunteer potatoes and infected crop residue.",
            "Maintain adequate plant nutrition and avoid prolonged leaf wetness.",
        ],
        [
            "Monitor new foliage and disease progression.",
            "Maintain consistent irrigation and balanced nutrition.",
            "Keep records of affected areas for the next rotation.",
        ],
        "Early blight can resemble other leaf problems. Confirm the disease and "
        "follow local recommendations before using any fungicide.",
    ),
    "Potato___Late_blight": _guidance(
        "Potato Late Blight Management",
        "Late blight, caused by Phytophthora infestans, can spread rapidly in "
        "cool, wet conditions and cause water-soaked dark lesions on leaves and stems.",
        [
            "Inspect leaves for rapidly expanding dark or water-soaked lesions.",
            "Check leaf undersides for pale growth during humid conditions.",
            "Inspect stems and tubers for possible symptoms.",
            "Seek prompt confirmation from an agricultural expert.",
        ],
        [
            "Use certified disease-free seed potatoes and suitable resistant varieties.",
            "Remove volunteer potato plants and manage infected crop residues.",
            "Maintain adequate spacing and monitor weather-related disease risk.",
            "Avoid moving potentially infected plant material between fields.",
        ],
        [
            "Monitor surrounding plants closely for new symptoms.",
            "Handle and dispose of infected material according to local guidance.",
            "Inspect harvested tubers and store only healthy produce.",
        ],
        "Late blight can cause severe losses and requires prompt local management. "
        "Do not delay expert confirmation or apply products outside their labels.",
    ),
    "Squash___Powdery_mildew": _guidance(
        "Squash Powdery Mildew Management",
        "Powdery mildew commonly appears as white powdery patches on squash leaves "
        "and can reduce leaf function as it spreads.",
        [
            "Inspect both leaf surfaces for white powdery patches.",
            "Check whether affected leaves are yellowing or drying.",
            "Remove severely affected leaves only when appropriate.",
        ],
        [
            "Choose tolerant varieties where available.",
            "Provide suitable spacing and airflow.",
            "Avoid excessive nitrogen and monitor plants regularly.",
            "Manage weeds and crop debris around the planting.",
        ],
        [
            "Monitor new leaves for recurring white patches.",
            "Maintain balanced irrigation and nutrition.",
            "Remove heavily affected debris after harvest.",
        ],
        "Confirm powdery mildew before treatment. Use only locally registered "
        "products according to their labels.",
    ),
    "Strawberry___Leaf_scorch": _guidance(
        "Strawberry Leaf Scorch Management",
        "Strawberry leaf scorch can cause small dark purple-to-brown spots that "
        "may merge and make leaf tissue appear scorched.",
        [
            "Inspect leaves for small dark spots and scorched margins.",
            "Remove badly affected old leaves where appropriate.",
            "Check plant spacing and moisture around the canopy.",
        ],
        [
            "Use healthy planting material and suitable varieties.",
            "Maintain good spacing and airflow.",
            "Remove infected old leaves and crop debris.",
            "Avoid overhead irrigation when it prolongs leaf wetness.",
        ],
        [
            "Monitor new leaves for fresh spots.",
            "Maintain even soil moisture and balanced nutrition.",
            "Keep beds clean and remove old foliage as locally recommended.",
        ],
        "Leaf scorch symptoms can have other causes. Confirm the disease before "
        "selecting a treatment.",
    ),
    "Tomato___Bacterial_spot": _guidance(
        "Tomato Bacterial Spot Management",
        "Bacterial spot can cause small dark, water-soaked lesions on tomato "
        "leaves, stems, and fruit.",
        [
            "Inspect leaves and fruit for small dark or water-soaked spots.",
            "Avoid handling plants when wet.",
            "Remove severely affected plant material where appropriate.",
        ],
        [
            "Use certified disease-free seed and transplants.",
            "Rotate away from tomato and related susceptible crops where practical.",
            "Use drip irrigation and avoid prolonged leaf wetness.",
            "Disinfect tools and maintain field sanitation.",
        ],
        [
            "Monitor new leaves and fruit for additional symptoms.",
            "Remove infected crop debris after harvest.",
            "Maintain balanced irrigation and nutrition.",
        ],
        "Confirm the bacterial disease before treatment. Ordinary fungicides do "
        "not cure established bacterial infections.",
    ),
    "Tomato___Early_blight": _guidance(
        "Tomato Early Blight Management",
        "Tomato early blight commonly causes brown leaf spots with concentric "
        "rings, often beginning on older lower leaves.",
        [
            "Inspect older lower leaves for target-like brown spots.",
            "Remove badly affected lower leaves where appropriate.",
            "Check whether symptoms are progressing upward.",
        ],
        [
            "Rotate crops and avoid planting tomatoes repeatedly in the same area.",
            "Mulch to reduce soil splash onto lower leaves.",
            "Provide suitable spacing and avoid prolonged leaf wetness.",
            "Remove infected crop debris after harvest.",
        ],
        [
            "Monitor new foliage and fruit for symptoms.",
            "Maintain even irrigation and balanced nutrition.",
            "Keep lower foliage from contacting wet soil where practical.",
        ],
        "Confirm early blight before treatment; follow local recommendations and "
        "product labels for any fungicide use.",
    ),
    "Tomato___Late_blight": _guidance(
        "Tomato Late Blight Management",
        "Late blight can cause rapidly expanding water-soaked lesions on tomato "
        "leaves and stems and may affect fruit, especially in cool wet weather.",
        [
            "Inspect leaves and stems for expanding dark water-soaked lesions.",
            "Check leaf undersides for pale growth in humid conditions.",
            "Separate suspect plant material where practical and seek prompt confirmation.",
        ],
        [
            "Use healthy transplants and suitable resistant varieties where available.",
            "Remove volunteer potatoes and tomatoes that may maintain infection.",
            "Provide airflow and avoid prolonged leaf wetness.",
            "Monitor local late blight alerts and weather conditions.",
        ],
        [
            "Monitor nearby plants frequently for new symptoms.",
            "Remove infected material according to local guidance.",
            "Do not save seed or planting material from suspect infected plants.",
        ],
        "Late blight can spread quickly. Seek prompt expert confirmation and "
        "follow local disease alerts and registered product labels.",
    ),
    "Tomato___Leaf_Mold": _guidance(
        "Tomato Leaf Mold Management",
        "Tomato leaf mold is favored by high humidity and commonly produces "
        "pale or yellow areas on upper leaf surfaces with olive growth below.",
        [
            "Inspect upper leaf surfaces for pale patches.",
            "Check undersides for olive-green or gray mold growth.",
            "Improve ventilation around plants where possible.",
        ],
        [
            "Maintain spacing and ventilation, especially in protected cultivation.",
            "Avoid excessive humidity and prolonged leaf wetness.",
            "Remove infected lower leaves and crop debris where appropriate.",
            "Use resistant varieties when available.",
        ],
        [
            "Monitor new foliage and greenhouse humidity.",
            "Maintain balanced irrigation and avoid wetting foliage late in the day.",
            "Sanitize growing structures and tools between crops.",
        ],
        "Confirm leaf mold rather than other causes of leaf yellowing. Follow "
        "local recommendations before selecting a treatment.",
    ),
    "Tomato___Septoria_leaf_spot": _guidance(
        "Tomato Septoria Leaf Spot Management",
        "Septoria leaf spot commonly produces many small circular spots with "
        "dark margins and pale centers, often on lower tomato leaves.",
        [
            "Inspect lower leaves for small spots with pale centers.",
            "Remove heavily affected lower leaves where appropriate.",
            "Avoid working among wet plants.",
        ],
        [
            "Rotate crops and remove tomato debris after harvest.",
            "Mulch to reduce soil splash.",
            "Use drip irrigation where practical.",
            "Maintain spacing and airflow around plants.",
        ],
        [
            "Monitor new leaves for fresh spots.",
            "Maintain consistent irrigation and balanced nutrition.",
            "Remove additional infected debris as appropriate.",
        ],
        "Several leaf diseases look similar. Confirm Septoria before treatment "
        "and follow local product-label requirements.",
    ),
    "Tomato___Spider_mites Two-spotted_spider_mite": _guidance(
        "Tomato Spider Mite Management",
        "Two-spotted spider mites can cause fine pale stippling, bronzing, and "
        "webbing, often on the undersides of leaves.",
        [
            "Inspect leaf undersides with a hand lens for mites and eggs.",
            "Look for fine webbing, stippling, and bronzed leaves.",
            "Check nearby plants and assess how widely mites are present.",
        ],
        [
            "Monitor crops regularly, especially during hot and dry weather.",
            "Reduce dust and avoid plant water stress.",
            "Conserve beneficial predatory mites and insects.",
            "Avoid unnecessary broad-spectrum pesticide use.",
        ],
        [
            "Recheck leaf undersides after any management action.",
            "Monitor new growth for stippling and webbing.",
            "Maintain suitable irrigation and plant health.",
        ],
        "Confirm mites before using a miticide. Choose only locally registered "
        "options and follow label directions to protect beneficial organisms.",
    ),
    "Tomato___Target_Spot": _guidance(
        "Tomato Target Spot Management",
        "Target spot can produce brown circular leaf lesions, sometimes with "
        "concentric patterns, and may affect stems or fruit.",
        [
            "Inspect leaves for circular brown lesions and concentric rings.",
            "Check stems and fruit for additional spots.",
            "Remove severely affected lower leaves where appropriate.",
        ],
        [
            "Use healthy transplants and maintain crop spacing.",
            "Avoid prolonged leaf wetness and overhead irrigation where practical.",
            "Remove crop debris and rotate crops where suitable.",
            "Monitor plants regularly during humid weather.",
        ],
        [
            "Monitor new leaves and fruit for symptom development.",
            "Maintain balanced irrigation and nutrition.",
            "Remove infected debris after harvest.",
        ],
        "Target spot can resemble other tomato diseases. Confirm the diagnosis "
        "before selecting any treatment.",
    ),
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": _guidance(
        "Tomato Yellow Leaf Curl Virus Management",
        "Tomato yellow leaf curl virus can cause upward leaf curling, yellowing, "
        "stunting, and reduced fruit set. It is commonly spread by whiteflies.",
        [
            "Inspect for curled yellow leaves, stunted growth, and whiteflies.",
            "Check nearby tomato plants and susceptible weeds.",
            "Seek confirmation if symptoms are present.",
        ],
        [
            "Use healthy virus-free transplants.",
            "Monitor and manage whiteflies using locally recommended integrated methods.",
            "Remove infected plants when advised to reduce sources of virus.",
            "Control weeds that can host whiteflies or the virus.",
        ],
        [
            "Protect nearby healthy plants and monitor whitefly activity.",
            "Replace severely affected plants when recommended.",
            "Maintain field sanitation and record affected areas.",
        ],
        "There is no curative spray for an infected plant. Focus on preventing "
        "spread and managing whitefly vectors with local expert guidance.",
    ),
    "Tomato___Tomato_mosaic_virus": _guidance(
        "Tomato Mosaic Virus Management",
        "Tomato mosaic virus can cause mottled or mosaic-patterned leaves, "
        "distorted growth, and reduced plant vigor.",
        [
            "Inspect leaves for light-and-dark green mosaic patterns and distortion.",
            "Avoid touching suspect plants and then healthy plants.",
            "Seek confirmation if symptoms are present.",
        ],
        [
            "Use certified virus-free seed and healthy transplants.",
            "Clean hands, tools, and equipment between plants.",
            "Remove infected plants as locally recommended.",
            "Control weeds and avoid handling plants unnecessarily.",
        ],
        [
            "Monitor nearby plants for mosaic symptoms.",
            "Maintain sanitation during pruning and crop handling.",
            "Do not save seed from suspect infected plants.",
        ],
        "There is no curative treatment for an infected plant. Prevent mechanical "
        "spread and follow local plant-health advice.",
    ),
}


# General fallback guidance for any mapped category not yet given a specific entry.
CATEGORY_GUIDANCE = {
    "fungal": _guidance(
        "Fungal Disease Management",
        "The model identified a class commonly associated with fungal disease. "
        "Different fungal diseases need different management, so confirm the "
        "specific problem before choosing a treatment.",
        [
            "Inspect affected leaves, stems, and fruit.",
            "Check whether symptoms are spreading to nearby plants.",
            "Remove severely affected material only where appropriate.",
            "Avoid prolonged leaf wetness and improve airflow where possible.",
        ],
        [
            "Use healthy planting material and suitable crop spacing.",
            "Maintain field sanitation and remove infected debris where appropriate.",
            "Rotate crops where suitable for the crop and pathogen.",
            "Monitor crops regularly, especially in favorable disease weather.",
        ],
        [
            "Monitor new growth for additional symptoms.",
            "Maintain balanced irrigation and nutrition.",
            "Record disease development and affected areas.",
        ],
        "This is general fungal guidance, not a disease-specific prescription. "
        "Confirm the disease and use only locally registered products as labeled.",
    ),
    "bacterial": _guidance(
        "Bacterial Disease Management",
        "The model identified a class commonly associated with bacterial disease. "
        "Confirmation is important because nutrient and environmental problems "
        "can produce similar symptoms.",
        [
            "Inspect affected leaves, stems, and fruit.",
            "Avoid handling wet plants and moving suspect material between fields.",
            "Clean tools between affected and healthy plants.",
        ],
        [
            "Use certified disease-free seed or transplants.",
            "Maintain sanitation and rotate crops where appropriate.",
            "Avoid unnecessary plant injury and prolonged leaf wetness.",
            "Use irrigation practices that reduce splash where practical.",
        ],
        [
            "Monitor new growth and nearby plants.",
            "Remove infected debris where locally recommended.",
            "Maintain balanced irrigation and nutrition.",
        ],
        "Ordinary fungicides do not cure established bacterial infections. Seek "
        "local advice before selecting any bactericide or other treatment.",
    ),
    "viral": _guidance(
        "Viral Disease Management",
        "The model identified a class commonly associated with viral disease. "
        "Virus symptoms can resemble other stresses, so confirmation is important.",
        [
            "Inspect plants for mosaic patterns, curling, yellowing, or stunting.",
            "Check for insect vectors such as aphids or whiteflies where relevant.",
            "Seek expert confirmation and avoid moving suspect planting material.",
        ],
        [
            "Use certified virus-free seed and planting material.",
            "Monitor and manage insect vectors using integrated local guidance.",
            "Control weeds that may host viruses or vectors.",
            "Clean tools and maintain field sanitation.",
        ],
        [
            "Protect nearby healthy plants and monitor for new symptoms.",
            "Remove severely affected plants when recommended.",
            "Maintain good crop hygiene.",
        ],
        "Most plant viral infections have no curative treatment. Focus on preventing "
        "spread and follow local agricultural guidance.",
    ),
    "mite": _guidance(
        "Mite Management",
        "The model identified a class associated with mite damage. Confirm the "
        "presence of mites because drought, nutrient stress, and other pests can "
        "cause similar leaf symptoms.",
        [
            "Inspect leaf undersides with a hand lens for mites, eggs, or webbing.",
            "Check nearby plants for stippling or bronzing.",
            "Assess whether beneficial predatory mites are present.",
        ],
        [
            "Scout plants regularly, especially in hot and dry weather.",
            "Reduce dust and avoid plant water stress.",
            "Conserve beneficial predators and avoid unnecessary broad-spectrum sprays.",
        ],
        [
            "Recheck plants after management actions.",
            "Monitor new leaves for fresh damage.",
            "Maintain suitable irrigation and plant health.",
        ],
        "Confirm mite presence before using miticides. Follow local registration "
        "and label instructions and protect beneficial organisms.",
    ),
    "esca": _guidance(
        "Grape Esca Management",
        "Esca is a grapevine trunk disease complex that can affect woody tissues "
        "and cause vine decline.",
        [
            "Inspect vines for trunk damage, leaf symptoms, and declining shoots.",
            "Mark affected vines and remove dead wood where appropriate.",
            "Clean pruning tools between vines.",
        ],
        [
            "Use healthy planting material.",
            "Avoid unnecessary large pruning wounds.",
            "Maintain vineyard sanitation and suitable pruning practices.",
        ],
        [
            "Monitor affected vines and seek advice before major trunk interventions.",
            "Maintain balanced irrigation and nutrition.",
        ],
        "There is no reliable simple cure for established Esca. Seek local vineyard "
        "expertise; fungicides do not reliably cure infected trunk wood.",
    ),
    "citrus_greening": _guidance(
        "Citrus Greening Management",
        "The model identified a class associated with citrus greening (HLB), a "
        "serious citrus disease that requires official local guidance.",
        [
            "Inspect for blotchy mottling, yellow shoots, and uneven fruit.",
            "Check for Asian citrus psyllid activity.",
            "Contact a local plant-health authority for confirmation.",
        ],
        [
            "Use certified disease-free citrus planting material.",
            "Monitor and manage psyllid vectors under local guidance.",
            "Follow regional surveillance and movement requirements.",
        ],
        [
            "Monitor nearby citrus trees.",
            "Follow official guidance for affected trees and vector management.",
        ],
        "There is no established cure for HLB. Follow official local plant-health "
        "advice and do not rely on unverified remedies.",
    ),
}


def get_recommendations(prediction):
    """
    Return frontend-ready guidance for a prediction dictionary.

    Expected input:
        {"class_name": "Tomato___Early_blight", ...}

    The class_name must exactly match one of the trained model's labels.
    """
    if not isinstance(prediction, dict):
        return {
            "available": False,
            "message": "Prediction must be provided as a dictionary.",
        }

    class_name = prediction.get("class_name")

    if not class_name:
        return {
            "available": False,
            "message": "Prediction class name is missing.",
        }

    category = RECOMMENDATION_CATEGORIES.get(class_name)

    if category is None:
        return {
            "available": False,
            "class_name": class_name,
            "message": "No recommendation is configured for this prediction class.",
        }

    if category == "healthy":
        guidance = HEALTHY_GUIDANCE
        recommendation_type = "healthy"
    elif class_name in DISEASE_GUIDANCE:
        guidance = DISEASE_GUIDANCE[class_name]
        recommendation_type = "disease_specific"
    else:
        guidance = CATEGORY_GUIDANCE[category]
        recommendation_type = "general"

    return {
        "available": True,
        "class_name": class_name,
        "category": category,
        "recommendation_type": recommendation_type,
        **guidance,
    }


if __name__ == "__main__":
    print(f"Configured PlantVillage classes: {len(RECOMMENDATION_CATEGORIES)}")
    print(f"Disease-specific entries: {len(DISEASE_GUIDANCE)}")
    print(f"Category fallbacks: {len(CATEGORY_GUIDANCE)}")

    missing = set(RECOMMENDATION_CATEGORIES) - set(DISEASE_GUIDANCE) - {
        name for name, category in RECOMMENDATION_CATEGORIES.items()
        if category == "healthy"
    }
    print(f"Classes using general category guidance: {len(missing)}")
    for class_name in sorted(missing):
        print(f"  - {class_name}")
