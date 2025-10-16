# =========================================================
# train_precision_model.py  (fixed version)
# =========================================================
import re
import torch
import pandas as pd
from transformers import (
    AutoTokenizer,
    AutoModelForSeq2SeqLM,
    Trainer,
    TrainingArguments,
    DataCollatorForSeq2Seq
)
from datasets import Dataset

# ---------- STEP 1: Read and Clean Dataset ----------
def load_dataset(path):
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    # Split the text on ### Query:
    blocks = re.split(r"### Query:", text)
    queries = []
    responses = []

    for block in blocks:
        q_match = re.search(r"(.*?)### Response:", block, re.S)
        r_match = re.search(r"### Response:\s*(.*)", block, re.S)

        if q_match and r_match:
            query = q_match.group(1).strip()
            response = r_match.group(1).strip()

            # remove any trailing ###
            response = re.split(r"\n###", response)[0].strip()

            if query and response:
                queries.append(query)
                responses.append(response)

    print(f"✅ Extracted {len(queries)} valid query–response pairs")
    data = pd.DataFrame({"query": queries, "response": responses})
    return data


data = load_dataset("precision_farming_dataset.txt")

# ---------- STEP 2: Prepare Dataset ----------
train_dataset = Dataset.from_pandas(data)

# ---------- STEP 3: Load Model & Tokenizer ----------
model_name = "google/flan-t5-small"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

# ---------- STEP 4: Tokenization ----------
def preprocess(example):
    model_inputs = tokenizer(example["query"], max_length=64, truncation=True)
    labels = tokenizer(example["response"], max_length=128, truncation=True)
    model_inputs["labels"] = labels["input_ids"]
    return model_inputs

tokenized = train_dataset.map(preprocess)

# ---------- STEP 5: Training Configuration ----------
training_args = TrainingArguments(
    output_dir="./precision_model",
    learning_rate=5e-5,
    per_device_train_batch_size=2,
    num_train_epochs=25,
    weight_decay=0.01,
    logging_steps=10,
    save_total_limit=1,
)

data_collator = DataCollatorForSeq2Seq(tokenizer, model=model)

# ---------- STEP 6: Trainer ----------
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized,
    tokenizer=tokenizer,
    data_collator=data_collator,
)

# ---------- STEP 7: Train ----------
trainer.train()

# ---------- STEP 8: Save Model ----------
model.save_pretrained("./precision_model")
tokenizer.save_pretrained("./precision_model")

print("🎉 Model and tokenizer saved successfully at ./precision_model")
