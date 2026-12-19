import torch
from langdetect import detect, LangDetectException
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from tqdm.auto import tqdm

# 1. Chargement du tokenizer et du modèle
NOM_MODELE = "google/madlad400-3b-mt"
tokenizer = AutoTokenizer.from_pretrained(NOM_MODELE)
model = AutoModelForSeq2SeqLM.from_pretrained(
    NOM_MODELE,
    dtype=torch.bfloat16,
    local_files_only=True  # Mettre False si le modèle n'est pas encore en cache
)
model.eval()

# 2. Fonction de traduction par lots
def traduire_par_lots(textes, batch_size=8, max_tokens=256):
    resultats = [""] * len(textes)
    a_traduire = []

    # Filtrage rapide des textes déjà en français
    for i, t in enumerate(textes):
        if not isinstance(t, str) or not t.strip():
            resultats[i] = t
            continue
        try:
            if detect(t[:300]) == "fr":
                resultats[i] = t
                continue
        except LangDetectException:
            pass
        a_traduire.append((i, t))

    # Tri par longueur pour limiter le padding inutile dans chaque batch
    a_traduire.sort(key=lambda x: len(x[1]))

    # Inférence par lots
    for start in tqdm(range(0, len(a_traduire), batch_size), desc="Traduction batch"):
        batch = a_traduire[start:start + batch_size]
        indices = [x[0] for x in batch]
        prompts = [f"<2fr> {x[1]}" for x in batch]

        inputs = tokenizer(
            prompts,
            return_tensors="pt",
            padding=True,
            truncation=True,
            max_length=512
        ).to(model.device)

        with torch.no_grad():
            outputs = model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                num_beams=1,      # Décodage glouton : nettement plus rapide
                do_sample=False
            )

        traductions = tokenizer.batch_decode(outputs, skip_special_tokens=True)
        for idx, trad in zip(indices, traductions):
            resultats[idx] = trad

    return resultats

# 3. Exécution (en supposant que ton DataFrame `base` est déjà chargé)
basefr = base.copy()
base["titre_fr"] = traduire_par_lots(base["titre"].tolist(), batch_size=8, max_tokens=128)
basefr["resume_fr"] = traduire_par_lots(base["resume"].tolist(), batch_size=8, max_tokens=256)