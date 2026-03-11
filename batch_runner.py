import json
import csv
import os
import time
import uuid
from datetime import datetime
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
from conversation_generator import generate_single

OUTPUT_DIR = Path("output")
OUTPUT_DIR.mkdir(exist_ok=True)

def export_json(conversations, batch_id, spec=None):
    path = OUTPUT_DIR / f"batch_{batch_id}.json"
    with open(path, "w") as f:
        json.dump({
            "batch_id": batch_id,
            "generated_at": datetime.utcnow().isoformat(),
            "total_conversations": len(conversations),
            "batch_spec": spec or {},
            "conversations": conversations
        }, f, indent=2)
    return str(path)

def export_csv(conversations, batch_id):
    path = OUTPUT_DIR / f"batch_{batch_id}.csv"
    rows = []
    for conv in conversations:
        meta = conv["metadata"]
        for i, turn in enumerate(conv["turns"]):
            rows.append({
                "conversation_id": conv["conversation_id"],
                "patient_id": meta["patient_id"],
                "age": meta["age"],
                "gender": meta["gender"],
                "language": meta["language"],
                "condition": meta["condition"],
                "visit_type": meta["visit_type"],
                "chief_complaint": meta["chief_complaint"],
                "doctor": meta["doctor"],
                "turn_number": i + 1,
                "role": turn["role"],
                "speaker": turn.get("speaker", turn["role"]),
                "text": turn["text"],
                "generated_at": meta["generated_at"]
            })
    if rows:
        with open(path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
    return str(path)

def run_batch(n, condition=None, language="English", progress_callback=None, max_workers=3, spec=None):
    spec = spec or {}
    batch_id = str(uuid.uuid4())[:8].upper()
    start_time = time.time()
    conversations = []
    errors = []
    flagged = []

    def generate_one(i):
        try:
            conv = generate_single(condition, language, spec)
            return i, conv, None
        except Exception as e:
            return i, None, str(e)

    with ThreadPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(generate_one, i): i for i in range(n)}
        for future in as_completed(futures):
            i, conv, error = future.result()
            if error:
                errors.append({"index": i, "error": error})
                status = f"Error on {i+1}: {error[:60]}"
            elif conv is None:
                status = f"Skipped {i+1}: parse error (retrying not supported)"
            else:
                conversations.append(conv)
                if conv.get("quality_score") == "flag":
                    flagged.append({
                        "index": i,
                        "patient": conv["metadata"]["patient_name"],
                        "condition": conv["metadata"]["condition"],
                        "notes": conv.get("quality_notes", []),
                    })
                    status = f"[{len(conversations)}/{n}] ⚠ FLAGGED {conv['metadata']['patient_name']} — {conv['metadata']['condition']} | {'; '.join(conv.get('quality_notes', []))}"
                else:
                    status = f"[{len(conversations)}/{n}] ✓ {conv['metadata']['patient_name']} — {conv['metadata']['condition']}"
            print(status)
            if progress_callback:
                progress_callback(len(conversations), n, status)

    elapsed = round(time.time() - start_time, 1)
    json_path = export_json(conversations, batch_id, spec)
    csv_path = export_csv(conversations, batch_id)
    passed = sum(1 for c in conversations if c.get("quality_score") == "pass")
    return {
        "batch_id": batch_id,
        "requested": n,
        "generated": len(conversations),
        "passed": passed,
        "flagged": len(flagged),
        "errors": len(errors),
        "elapsed_seconds": elapsed,
        "avg_seconds_per_conversation": round(elapsed / max(len(conversations), 1), 1),
        "json_path": json_path,
        "csv_path": csv_path,
        "error_log": errors,
        "flag_log": flagged,
    }

if __name__ == "__main__":
    result = run_batch(n=3, condition="Type 2 Diabetes", language="English")
    print(json.dumps(result, indent=2))
