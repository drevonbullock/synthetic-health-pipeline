import anthropic
import json
import uuid
import os
from datetime import datetime
from patient_generator import generate_patient
from dotenv import load_dotenv
load_dotenv()

client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

def build_prompt(patient, spec=None):
    meds = ", ".join(patient["current_medications"])
    vitals = patient["vitals"]
    spec = spec or {}

    turn_range = spec.get("turn_range", "12–20")
    use_case   = spec.get("use_case", "AI Model Training")
    client_name = spec.get("client_name", "")
    org         = spec.get("organization", "")
    instructions = spec.get("special_instructions", "").strip()

    spec_block = ""
    if client_name or org or use_case or instructions:
        spec_block = "\nDATASET SPEC:\n"
        if client_name:
            spec_block += f"- Client: {client_name}"
            if org:
                spec_block += f" ({org})"
            spec_block += "\n"
        if use_case:
            spec_block += f"- Intended Use: {use_case}\n"
        if instructions:
            spec_block += f"- Special Instructions: {instructions}\n"

    language = patient["language"]

    LANG_INSTRUCTIONS = {
        "Spanish": (
            "INSTRUCCIÓN DE IDIOMA: Genera TODA la conversación completamente en español. "
            "Esto incluye el diálogo del médico, el diálogo del paciente, el resumen clínico, "
            "la evaluación (assessment), el plan de tratamiento y el seguimiento (follow_up). "
            "No uses inglés en ninguna parte de la respuesta JSON."
        ),
        "French": (
            "INSTRUCTION DE LANGUE : Génère toute la conversation entièrement en français. "
            "Cela inclut les dialogues du médecin et du patient, le résumé clinique, "
            "l'évaluation, le plan de traitement et le suivi. "
            "N'utilise pas d'anglais dans aucune partie de la réponse JSON."
        ),
        "Mandarin": (
            "语言指示：请用中文（普通话）完整生成所有对话内容，"
            "包括医生和患者的对话、临床摘要、评估、治疗方案和随访说明。"
            "JSON响应中不得使用英文。"
        ),
        "Portuguese": (
            "INSTRUÇÃO DE IDIOMA: Gere toda a conversa completamente em português. "
            "Isso inclui o diálogo do médico, o diálogo do paciente, o resumo clínico, "
            "a avaliação, o plano de tratamento e o acompanhamento. "
            "Não use inglês em nenhuma parte da resposta JSON."
        ),
    }
    lang_instruction = LANG_INSTRUCTIONS.get(language, "")
    lang_block = f"\n{lang_instruction}\n" if lang_instruction else ""

    return f"""You are generating a synthetic doctor-patient conversation for AI training data.
This is entirely fictional and contains no real patient information.
{spec_block}{lang_block}
PATIENT PROFILE:
- Name: {patient["name"]} | Age: {patient["age"]} | Gender: {patient["gender"]}
- Primary Condition: {patient["condition"]} (diagnosed {patient["years_diagnosed"]} years ago)
- Chief Complaint: "{patient["chief_complaint"]}"
- Visit Type: {patient["visit_type"]}
- Current Medications: {meds}
- Allergies: {patient["allergies"]}
- Vitals: BP {vitals["blood_pressure"]}, HR {vitals["heart_rate"]}, Temp {vitals["temperature"]}, Weight {vitals["weight"]}, BMI {vitals["bmi"]}
- Attending Physician: {patient["doctor"]} ({patient["specialty"]})
- Language: {language}

Generate a realistic, clinically accurate doctor-patient conversation for this visit.
The conversation MUST be exactly {turn_range} turns — no shorter, no longer.
Patients use lay terminology, express worry, ask about cost, sometimes interrupt.
Doctors are warm but efficient.

FORMAT: Respond ONLY with valid JSON, no preamble, no markdown:
{{
  "turns": [
    {{"role": "doctor", "speaker": "{patient["doctor"]}", "text": "..."}},
    {{"role": "patient", "speaker": "{patient["name"]}", "text": "..."}}
  ],
  "clinical_summary": {{
    "assessment": "...",
    "plan": "...",
    "follow_up": "..."
  }}
}}"""

def _parse_json(raw):
    """Try to parse JSON from raw text, with increasingly aggressive cleanup."""
    raw = raw.strip()
    # Strip markdown code fences
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
        raw = raw.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        pass
    # Strip everything before first { and after last }
    start = raw.find("{")
    end = raw.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(raw[start:end + 1])
        except json.JSONDecodeError:
            pass
    raise ValueError(f"Could not parse JSON from response (len={len(raw)})")


def _score_conversation(turns, clinical_summary):
    """Run quality checks and return (quality_score, quality_notes)."""
    notes = []

    roles = {t.get("role", "") for t in turns}
    if len(turns) < 12:
        notes.append(f"Turn count too low: {len(turns)} (minimum 12)")
    if "doctor" not in roles:
        notes.append("Missing doctor turns")
    if "patient" not in roles:
        notes.append("Missing patient turns")

    for field in ("assessment", "plan", "follow_up"):
        if not clinical_summary.get(field, "").strip():
            notes.append(f"Clinical summary missing field: {field}")

    quality_score = "flag" if notes else "pass"
    return quality_score, notes


def generate_conversation(patient, spec=None):
    try:
        prompt = build_prompt(patient, spec)
        message = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=2000,
            messages=[{"role": "user", "content": prompt}]
        )
        raw = message.content[0].text
        conversation_data = _parse_json(raw)
        turns = conversation_data.get("turns", [])
        clinical_summary = conversation_data.get("clinical_summary", {})
        quality_score, quality_notes = _score_conversation(turns, clinical_summary)
        return {
            "conversation_id": str(uuid.uuid4()),
            "metadata": {
                "patient_id": patient["patient_id"],
                "patient_name": patient["name"],
                "age": patient["age"],
                "gender": patient["gender"],
                "language": patient["language"],
                "condition": patient["condition"],
                "visit_type": patient["visit_type"],
                "chief_complaint": patient["chief_complaint"],
                "doctor": patient["doctor"],
                "specialty": patient["specialty"],
                "vitals": patient["vitals"],
                "current_medications": patient["current_medications"],
                "allergies": patient["allergies"],
                "generated_at": datetime.utcnow().isoformat()
            },
            "turns": turns,
            "clinical_summary": clinical_summary,
            "turn_count": len(turns),
            "quality_score": quality_score,
            "quality_notes": quality_notes,
        }
    except Exception as e:
        print(f"[generate_conversation] failed for {patient.get('name','?')} / {patient.get('condition','?')}: {e}")
        return None

def generate_single(condition=None, language="English", spec=None):
    spec = spec or {}
    patient = generate_patient(
        condition,
        language,
        age_min=spec.get("age_min", 18),
        age_max=spec.get("age_max", 80),
        gender_mix=spec.get("gender_mix", "Mixed"),
    )
    return generate_conversation(patient, spec)
