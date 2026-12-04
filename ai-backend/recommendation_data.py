# =====================================================
# SMART AGRICULTURE AI
# RECOMMENDATION DATABASE - 38 CLASSES
# =====================================================

RECOMMENDATION_DATA = {

    # APPLE
    "Apple___Apple_scab": "fungal",
    "Apple___Black_rot": "fungal",
    "Apple___Cedar_apple_rust": "fungal",
    "Apple___healthy": "healthy",

    # BLUEBERRY
    "Blueberry___healthy": "healthy",

    # CHERRY
    "Cherry_(including_sour)___Powdery_mildew": "fungal",
    "Cherry_(including_sour)___healthy": "healthy",

    # CORN
    "Corn_(maize)___Cercospora_leaf_spot Gray_leaf_spot": "fungal",
    "Corn_(maize)___Common_rust_": "fungal",
    "Corn_(maize)___Northern_Leaf_Blight": "fungal",
    "Corn_(maize)___healthy": "healthy",

    # GRAPE
    "Grape___Black_rot": "fungal",
    "Grape___Esca_(Black_Measles)": "esca",
    "Grape___Leaf_blight_(Isariopsis_Leaf_Spot)": "fungal",
    "Grape___healthy": "healthy",

    # ORANGE
    "Orange___Haunglongbing_(Citrus_greening)": "bacterial_like",

    # PEACH
    "Peach___Bacterial_spot": "bacterial",
    "Peach___healthy": "healthy",

    # PEPPER
    "Pepper,_bell___Bacterial_spot": "bacterial",
    "Pepper,_bell___healthy": "healthy",

    # POTATO
    "Potato___Early_blight": "fungal",
    "Potato___Late_blight": "fungal",
    "Potato___healthy": "healthy",

    # RASPBERRY
    "Raspberry___healthy": "healthy",

    # SOYBEAN
    "Soybean___healthy": "healthy",

    # SQUASH
    "Squash___Powdery_mildew": "fungal",

    # STRAWBERRY
    "Strawberry___Leaf_scorch": "fungal",
    "Strawberry___healthy": "healthy",

    # TOMATO
    "Tomato___Bacterial_spot": "bacterial",
    "Tomato___Early_blight": "fungal",
    "Tomato___Late_blight": "fungal",
    "Tomato___Leaf_Mold": "fungal",
    "Tomato___Septoria_leaf_spot": "fungal",
    "Tomato___Spider_mites Two-spotted_spider_mite": "mite",
    "Tomato___Target_Spot": "fungal",
    "Tomato___Tomato_Yellow_Leaf_Curl_Virus": "viral",
    "Tomato___Tomato_mosaic_virus": "viral",
    "Tomato___healthy": "healthy"
}


# =====================================================
# GENERAL AGRICULTURAL GUIDANCE
# =====================================================

GUIDANCE = {

    "healthy": {
        "title": "Healthy Plant Care",

        "summary": "No disease was identified by the model. Continue regular crop monitoring.",

        "immediate_actions": [
            "Continue regular plant inspections.",
            "Maintain balanced irrigation.",
            "Remove weeds around the crop.",
            "Maintain appropriate nutrient levels."
        ],

        "prevention": [
            "Use healthy seeds and planting materials.",
            "Maintain proper plant spacing.",
            "Monitor plants for early disease symptoms.",
            "Maintain field sanitation."
        ],

        "recovery": [
            "Continue regular crop maintenance.",
            "Monitor new leaf growth.",
            "Maintain balanced soil moisture."
        ],

        "caution": "A healthy prediction does not guarantee that the plant is disease-free."
    },

    "fungal": {
        "title": "Fungal Disease Management",

        "summary": "The model identified a condition commonly associated with fungal disease.",

        "immediate_actions": [
            "Inspect the plant for visible lesions and affected leaves.",
            "Remove severely affected plant material where appropriate.",
            "Dispose of infected debris safely.",
            "Avoid unnecessary overhead irrigation.",
            "Improve airflow around the plants."
        ],

        "prevention": [
            "Use disease-free planting material.",
            "Maintain suitable plant spacing.",
            "Avoid prolonged leaf wetness.",
            "Rotate crops where appropriate.",
            "Regularly monitor the crop."
        ],

        "recovery": [
            "Monitor newly emerging leaves.",
            "Maintain balanced irrigation and nutrition.",
            "Remove additional affected material when appropriate."
        ],

        "caution": "Confirm the disease before applying fungicides. Use only locally registered products according to their labels."
    },

    "bacterial": {
        "title": "Bacterial Disease Management",

        "summary": "The model identified a condition commonly associated with bacterial infection.",

        "immediate_actions": [
            "Inspect affected leaves and plant tissues.",
            "Avoid handling wet plants unnecessarily.",
            "Remove severely affected material where appropriate.",
            "Clean tools between plants.",
            "Avoid moving potentially infected plant material."
        ],

        "prevention": [
            "Use certified disease-free seeds and seedlings.",
            "Maintain field sanitation.",
            "Avoid unnecessary plant injuries.",
            "Control weeds that may host pathogens.",
            "Avoid working in wet fields when possible."
        ],

        "recovery": [
            "Monitor newly developing leaves.",
            "Maintain balanced irrigation.",
            "Remove infected plant debris."
        ],

        "caution": "Bacterial diseases require accurate identification. Fungicides do not generally cure established bacterial infections."
    },

    "viral": {
        "title": "Viral Disease Management",

        "summary": "The model identified a condition associated with viral infection.",

        "immediate_actions": [
            "Inspect plants for abnormal leaf patterns and growth.",
            "Isolate suspected infected planting material where practical.",
            "Remove confirmed infected plants when recommended by local agricultural experts.",
            "Inspect nearby plants for similar symptoms."
        ],

        "prevention": [
            "Use certified virus-free planting material.",
            "Monitor insect vectors such as whiteflies and aphids.",
            "Control weeds that may act as virus hosts.",
            "Disinfect tools when appropriate.",
            "Regularly inspect surrounding crops."
        ],

        "recovery": [
            "Monitor surrounding healthy plants.",
            "Replace severely affected plants with healthy planting material when appropriate.",
            "Maintain good field sanitation."
        ],

        "caution": "Viral infections generally cannot be cured using fungicides or ordinary fertilizers."
    },

    "mite": {
        "title": "Spider Mite Management",

        "summary": "The model identified symptoms associated with spider mite damage.",

        "immediate_actions": [
            "Inspect the underside of leaves for mites and webbing.",
            "Check nearby plants for infestation.",
            "Remove severely affected leaves where appropriate.",
            "Avoid excessive dust around plants."
        ],

        "prevention": [
            "Monitor plants regularly.",
            "Maintain adequate irrigation.",
            "Preserve beneficial predatory insects.",
            "Avoid unnecessary broad-spectrum pesticide applications."
        ],

        "recovery": [
            "Monitor new leaf growth.",
            "Reinspect plants for mite activity.",
            "Maintain suitable growing conditions."
        ],

        "caution": "Confirm mite presence before using miticides. Follow local agricultural recommendations."
    },

    "esca": {
        "title": "Grape Esca Management",

        "summary": "Esca is a grapevine trunk disease that affects woody tissues and can cause vine decline.",

        "immediate_actions": [
            "Inspect vines for trunk damage and leaf symptoms.",
            "Remove dead wood where appropriate.",
            "Remove infected pruning material from the vineyard.",
            "Disinfect pruning tools between plants.",
            "Consult an agricultural expert before major trunk interventions."
        ],

        "prevention": [
            "Use healthy planting material.",
            "Avoid unnecessary large pruning wounds.",
            "Avoid pruning immediately before rainy weather.",
            "Protect pruning wounds using locally recommended methods.",
            "Maintain vineyard sanitation."
        ],

        "recovery": [
            "Monitor vines for new healthy growth.",
            "Inspect trunks regularly.",
            "Maintain balanced irrigation and nutrition."
        ],

        "caution": "Established Esca infections cannot be reliably cured using fungicide applications."
    },

    "bacterial_like": {
        "title": "Citrus Greening Management",

        "summary": "The model identified symptoms associated with citrus greening, also called Huanglongbing (HLB).",

        "immediate_actions": [
            "Inspect leaves and fruits for characteristic symptoms.",
            "Contact a local agricultural expert for confirmation.",
            "Inspect nearby citrus trees.",
            "Check for Asian citrus psyllid activity."
        ],

        "prevention": [
            "Use certified disease-free citrus planting material.",
            "Monitor and manage psyllid populations.",
            "Follow regional citrus disease surveillance guidance.",
            "Avoid moving potentially infected plant material."
        ],

        "recovery": [
            "Monitor surrounding trees.",
            "Maintain appropriate orchard nutrition.",
            "Follow local agricultural disease-management programmes."
        ],

        "caution": "Citrus greening is a serious disease with no established cure. Confirm suspected infections with an agricultural authority."
    }
}