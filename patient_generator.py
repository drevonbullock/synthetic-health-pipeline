import random
import uuid
from datetime import datetime

CONDITIONS = [
    "Type 2 Diabetes", "Hypertension", "Asthma", "COPD", "Hypothyroidism",
    "Anxiety Disorder", "Depression", "Osteoarthritis", "Lower Back Pain",
    "Hyperlipidemia", "GERD", "Migraine", "Atrial Fibrillation", "Heart Failure",
    "Chronic Kidney Disease", "Obesity", "Sleep Apnea", "Anemia", "Gout",
    "Rheumatoid Arthritis", "Psoriasis", "Eczema", "Type 1 Diabetes",
    "Lupus", "Multiple Sclerosis", "Fibromyalgia", "IBS", "Crohn's Disease"
]

VISIT_TYPES = [
    "Annual wellness exam", "Follow-up visit", "Sick visit",
    "Medication management", "Lab results review", "New patient intake",
    "Pre-operative evaluation", "Urgent care visit"
]

CHIEF_COMPLAINTS = {
    "Type 2 Diabetes": ["blood sugar has been running high", "feeling fatigued and thirsty", "foot numbness", "blurry vision"],
    "Hypertension": ["headaches in the morning", "dizziness when standing", "routine BP check", "chest tightness"],
    "Asthma": ["wheezing at night", "shortness of breath during exercise", "inhaler not working as well", "chest tightness"],
    "COPD": ["increased shortness of breath", "chronic cough with mucus", "can't walk without getting winded", "recent flare-up"],
    "Hypothyroidism": ["extreme fatigue", "weight gain despite no changes", "cold all the time", "hair thinning"],
    "Anxiety Disorder": ["trouble sleeping", "heart racing out of nowhere", "constant worry", "panic attacks"],
    "Depression": ["no energy or motivation", "not sleeping well", "lost interest in things I used to enjoy", "feeling hopeless"],
    "Osteoarthritis": ["knee pain when climbing stairs", "stiff joints in the morning", "hip pain getting worse", "difficulty walking"],
    "Lower Back Pain": ["sharp pain after lifting", "pain radiating to leg", "can't sit for long", "woke up with back spasm"],
    "Hyperlipidemia": ["here for cholesterol follow-up", "labs were flagged", "concerned about heart health", "started new diet"],
    "GERD": ["heartburn after every meal", "waking up with acid taste", "chest burning at night", "difficulty swallowing"],
    "Migraine": ["severe headache with light sensitivity", "nausea with headache", "vision changes before headache", "migraines are more frequent"],
    "default": ["not feeling well", "follow-up on recent labs", "annual checkup", "general fatigue"]
}

MEDICATIONS = {
    "Type 2 Diabetes": ["Metformin 1000mg", "Ozempic 0.5mg", "Jardiance 10mg", "Glipizide 5mg"],
    "Hypertension": ["Lisinopril 10mg", "Amlodipine 5mg", "Losartan 50mg", "Hydrochlorothiazide 25mg"],
    "Asthma": ["Albuterol inhaler", "Fluticasone inhaler", "Montelukast 10mg", "Budesonide inhaler"],
    "Hypothyroidism": ["Levothyroxine 50mcg", "Levothyroxine 75mcg", "Synthroid 100mcg"],
    "Anxiety Disorder": ["Sertraline 50mg", "Escitalopram 10mg", "Buspirone 10mg", "Lorazepam 0.5mg PRN"],
    "Depression": ["Sertraline 100mg", "Fluoxetine 20mg", "Bupropion 150mg", "Venlafaxine 75mg"],
    "Hyperlipidemia": ["Atorvastatin 20mg", "Rosuvastatin 10mg", "Simvastatin 40mg"],
    "GERD": ["Omeprazole 20mg", "Pantoprazole 40mg", "Famotidine 20mg"],
    "default": ["None currently", "Multivitamin daily", "Ibuprofen PRN"]
}

VITALS_RANGES = {
    "Type 2 Diabetes":   {"bp": (130, 148, 82, 92), "hr": (72, 88), "temp": (98.2, 98.8), "weight_lbs": (185, 260)},
    "Hypertension":      {"bp": (138, 162, 88, 98), "hr": (68, 82), "temp": (98.0, 98.8), "weight_lbs": (165, 220)},
    "Asthma":            {"bp": (112, 128, 70, 80), "hr": (72, 92), "temp": (98.0, 99.2), "weight_lbs": (140, 190)},
    "default":           {"bp": (110, 130, 68, 80), "hr": (62, 82), "temp": (97.8, 98.8), "weight_lbs": (140, 200)},
}

FIRST_NAMES_M = ["James", "Marcus", "David", "Carlos", "Andre", "Michael", "Robert", "Kevin", "Daniel", "William", "Tyrone", "Jerome", "Anthony", "Christopher", "Joseph"]
FIRST_NAMES_F = ["Jennifer", "Maria", "Angela", "Patricia", "Linda", "Barbara", "Susan", "Michelle", "Tanya", "Keisha", "Sandra", "Ashley", "Nicole", "Rachel", "Diane"]
LAST_NAMES = ["Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Rodriguez", "Martinez", "Wilson", "Anderson", "Taylor", "Thomas", "Moore", "Jackson"]

# Language-specific name pools
NAMES_BY_LANGUAGE = {
    "Spanish": {
        "male":   ["Alejandro", "Miguel", "Carlos", "Diego", "Andrés", "José", "Luis", "Fernando", "Ricardo", "Javier", "Eduardo", "Manuel", "Roberto", "Sergio", "Héctor"],
        "female": ["Sofía", "Valentina", "Camila", "Isabella", "Gabriela", "Lucía", "Mariana", "Daniela", "Paula", "Ana", "Rosa", "Carmen", "Elena", "Laura", "Patricia"],
        "last":   ["García", "Martínez", "López", "Hernández", "González", "Pérez", "Sánchez", "Ramírez", "Torres", "Flores", "Rivera", "Vargas", "Castillo", "Morales", "Reyes"],
    },
    "French": {
        "male":   ["Jean", "Pierre", "Louis", "François", "Nicolas", "Antoine", "Julien", "Mathieu", "Thomas", "Alexandre", "Sébastien", "Cédric", "Laurent", "Marc", "Paul"],
        "female": ["Marie", "Claire", "Sophie", "Isabelle", "Camille", "Juliette", "Émilie", "Chloé", "Amélie", "Nathalie", "Audrey", "Céline", "Lucie", "Anne", "Élise"],
        "last":   ["Martin", "Bernard", "Dubois", "Thomas", "Petit", "Laurent", "Simon", "Michel", "Lefebvre", "Leroy", "Moreau", "Robert", "Richard", "Durand", "Mercier"],
    },
    "Portuguese": {
        "male":   ["João", "Pedro", "Carlos", "André", "Bruno", "Rodrigo", "Felipe", "Gustavo", "Mateus", "Lucas", "Gabriel", "Rafael", "Henrique", "Thiago", "Marcelo"],
        "female": ["Ana", "Maria", "Fernanda", "Juliana", "Camila", "Beatriz", "Mariana", "Gabriela", "Isabela", "Amanda", "Letícia", "Natália", "Carolina", "Renata", "Patrícia"],
        "last":   ["Silva", "Santos", "Oliveira", "Souza", "Lima", "Costa", "Ferreira", "Alves", "Pereira", "Rodrigues", "Nascimento", "Carvalho", "Araújo", "Gomes", "Martins"],
    },
    "Mandarin": {
        "male":   ["Wei", "Lei", "Jian", "Ming", "Hao", "Yang", "Tao", "Feng", "Cheng", "Bin", "Peng", "Long", "Jun", "Xin", "Dong"],
        "female": ["Fang", "Li", "Xiu", "Lan", "Ying", "Mei", "Na", "Juan", "Hua", "Xia", "Yan", "Ping", "Hong", "Jing", "Lin"],
        "last":   ["Wang", "Li", "Zhang", "Liu", "Chen", "Yang", "Zhao", "Huang", "Zhou", "Wu", "Xu", "Sun", "Ma", "Zhu", "Hu"],
    },
}

DOCTOR_NAMES = [
    ("Dr. Sarah Chen", "Internal Medicine"),
    ("Dr. Marcus Webb", "Family Medicine"),
    ("Dr. Priya Patel", "Internal Medicine"),
    ("Dr. James Okafor", "Family Medicine"),
    ("Dr. Elena Rodriguez", "Internal Medicine"),
    ("Dr. David Kim", "Family Medicine"),
]

DOCTOR_NAMES_BY_LANGUAGE = {
    "Spanish": [
        ("Dra. Sofía Mendoza", "Medicina Interna"),
        ("Dr. Alejandro Reyes", "Medicina Familiar"),
        ("Dra. Carmen Vargas", "Medicina Interna"),
        ("Dr. Luis Herrera", "Medicina Familiar"),
        ("Dra. Valentina Cruz", "Medicina Interna"),
        ("Dr. Roberto Fuentes", "Medicina Familiar"),
    ],
    "French": [
        ("Dr. Sophie Dupont", "Médecine Interne"),
        ("Dr. Pierre Lefebvre", "Médecine Générale"),
        ("Dr. Claire Moreau", "Médecine Interne"),
        ("Dr. Julien Bernard", "Médecine Générale"),
    ],
    "Portuguese": [
        ("Dra. Ana Oliveira", "Medicina Interna"),
        ("Dr. Bruno Santos", "Medicina de Família"),
        ("Dra. Fernanda Costa", "Medicina Interna"),
        ("Dr. Rafael Lima", "Medicina de Família"),
    ],
    "Mandarin": [
        ("Chen Yi-sheng", "内科"),
        ("Wang Yi-sheng", "全科医学"),
        ("Liu Yi-sheng", "内科"),
        ("Zhang Yi-sheng", "全科医学"),
    ],
}

def generate_patient(condition=None, language="English", age_min=18, age_max=80, gender_mix="Mixed"):
    if gender_mix == "Male Only":
        gender = "Male"
    elif gender_mix == "Female Only":
        gender = "Female"
    else:
        gender = random.choice(["Male", "Female"])
    lang_names = NAMES_BY_LANGUAGE.get(language)
    if lang_names:
        first_name = random.choice(lang_names["male"] if gender == "Male" else lang_names["female"])
        last_name  = random.choice(lang_names["last"])
    else:
        first_name = random.choice(FIRST_NAMES_M if gender == "Male" else FIRST_NAMES_F)
        last_name  = random.choice(LAST_NAMES)
    age = random.randint(max(18, age_min), min(100, age_max))
    if not condition:
        condition = random.choice(CONDITIONS)
    vr = VITALS_RANGES.get(condition, VITALS_RANGES["default"])
    systolic = random.randint(vr["bp"][0], vr["bp"][1])
    diastolic = random.randint(vr["bp"][2], vr["bp"][3])
    hr = random.randint(vr["hr"][0], vr["hr"][1])
    temp = round(random.uniform(vr["temp"][0], vr["temp"][1]), 1)
    weight = random.randint(vr["weight_lbs"][0], vr["weight_lbs"][1])
    height_in = random.randint(62, 74)
    bmi = round((weight / (height_in ** 2)) * 703, 1)
    complaints = CHIEF_COMPLAINTS.get(condition, CHIEF_COMPLAINTS["default"])
    chief_complaint = random.choice(complaints)
    meds = MEDICATIONS.get(condition, MEDICATIONS["default"])
    current_meds = random.sample(meds, min(2, len(meds)))
    visit_type = random.choice(VISIT_TYPES)
    lang_doctors = DOCTOR_NAMES_BY_LANGUAGE.get(language, DOCTOR_NAMES)
    doctor_name, specialty = random.choice(lang_doctors)
    years_dx = random.randint(1, 15)
    return {
        "patient_id": str(uuid.uuid4())[:8].upper(),
        "name": f"{first_name} {last_name}",
        "age": age,
        "gender": gender,
        "language": language,
        "condition": condition,
        "years_diagnosed": years_dx,
        "chief_complaint": chief_complaint,
        "visit_type": visit_type,
        "current_medications": current_meds,
        "vitals": {
            "blood_pressure": f"{systolic}/{diastolic} mmHg",
            "heart_rate": f"{hr} bpm",
            "temperature": f"{temp}F",
            "weight": f"{weight} lbs",
            "height": f"{height_in // 12}'{height_in % 12}\"",
            "bmi": bmi
        },
        "doctor": doctor_name,
        "specialty": specialty,
        "allergies": random.choice(["NKDA", "Penicillin", "Sulfa drugs", "Aspirin", "Latex"]),
        "insurance": random.choice(["Medicare", "Medicaid", "BlueCross BlueShield", "Aetna", "Cigna", "United Healthcare", "Uninsured"]),
        "generated_at": datetime.utcnow().isoformat()
    }

def generate_batch_profiles(n, condition=None, language="English", age_min=18, age_max=80, gender_mix="Mixed"):
    return [generate_patient(condition, language, age_min, age_max, gender_mix) for _ in range(n)]
