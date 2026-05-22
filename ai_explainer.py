from transformers import AutoTokenizer, AutoModelForSeq2SeqLM

# Load once
model_name = "google/flan-t5-small"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)

def explain_error(error_msg, code_snippet):
    prompt = (
        f"Explain this compiler error in one simple sentence and suggest a fix.\n"
        f"Error: {error_msg}\nCode:\n{code_snippet}"
    )
    inputs = tokenizer(prompt, return_tensors="pt")
    outputs = model.generate(**inputs, max_new_tokens=50)
    explanation = tokenizer.decode(outputs[0], skip_special_tokens=True)
    return explanation.strip()