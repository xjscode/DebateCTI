from datasets import Dataset
import pandas as pd
from transformers import AutoTokenizer, AutoModelForCausalLM, DataCollatorForSeq2Seq, TrainingArguments, Trainer, GenerationConfig
from peft import LoraConfig, TaskType, get_peft_model, PeftModel
import torch

test_data1 = '''
It spreads to Microsoft Windows machines using several propagation methods, including the EternalBlue exploit for the CVE-2017-0144 vulnerability in the SMB service.
'''

test_datas = [test_data1]

dataset_path = "./multi_label.json"
df = pd.read_json(dataset_path, lines=True)
ds = Dataset.from_pandas(df)

model_path = "./models/llama3_8b"
tokenizer = AutoTokenizer.from_pretrained(model_path, use_fast=False, trust_remote_code=True)

def process_func(example):
    MAX_LENGTH = 1024
    instruction = example["instruction"]
    input_text = example["input"]
    output_text = example["output"]

    full_input = f"<|im_start|>user\n{instruction}\n{input_text}<|im_end|>\n<|im_start|>assistant\n"
    full_output = f"{output_text}<|im_end|>"

    instruction_enc = tokenizer(full_input, add_special_tokens=False)
    response_enc = tokenizer(full_output, add_special_tokens=False)

    input_ids = instruction_enc["input_ids"] + response_enc["input_ids"]
    attention_mask = instruction_enc["attention_mask"] + response_enc["attention_mask"]
    labels = [-100] * len(instruction_enc["input_ids"]) + response_enc["input_ids"]

    if len(input_ids) > MAX_LENGTH:
        input_ids = input_ids[:MAX_LENGTH]
        attention_mask = attention_mask[:MAX_LENGTH]
        labels = labels[:MAX_LENGTH]

    return {
        "input_ids": input_ids,
        "attention_mask": attention_mask,
        "labels": labels
    }

tokenized_dataset = ds.map(process_func, remove_columns=ds.column_names)


print("=== Pre-training inference ===")
base_model = AutoModelForCausalLM.from_pretrained(model_path, device_map="auto", torch_dtype=torch.bfloat16)
tokenizer = AutoTokenizer.from_pretrained(model_path, use_fast=False, trust_remote_code=True)

for test_data in test_datas:

    formatted_test_input = f"<|im_start|>user{test_data}<|im_end|>\n<|im_start|>assistant\n"
    inputs = tokenizer(formatted_test_input, return_tensors="pt").to(base_model.device)

    generation_config = GenerationConfig(
        eos_token_id=tokenizer.convert_tokens_to_ids("<|im_end|>"),
        pad_token_id=tokenizer.pad_token_id
    )
    base_model.generation_config = generation_config

    pre_outputs = base_model.generate(**inputs, max_new_tokens=512)
    print("=== Pre-training inference ===")
    print(f"Input: {test_data}")
    print(f"Output: {tokenizer.decode(pre_outputs[0], skip_special_tokens=True)}")


base_model.enable_input_require_grads()

lora_config = LoraConfig(
    task_type=TaskType.CAUSAL_LM,
    target_modules=["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
    inference_mode=False,
    r=8,
    lora_alpha=16,
    lora_dropout=0.1
)

model = get_peft_model(base_model, lora_config)

training_args = TrainingArguments(
    output_dir="./output/llama3_instruct_lora",
    per_device_train_batch_size=2,
    gradient_accumulation_steps=4,
    logging_steps=2,
    num_train_epochs=3,
    save_steps=100,
    learning_rate=1e-4,
    save_on_each_node=True,
    gradient_checkpointing=True
)

trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=tokenized_dataset,
    data_collator=DataCollatorForSeq2Seq(tokenizer=tokenizer, padding=True),
)

trainer.train()

trainer.save_model("./output/llama3_instruct_lora")
tokenizer.save_pretrained("./output/llama3_instruct_lora")


print("\n=== Post-training inference with LoRA ===")

base_model = AutoModelForCausalLM.from_pretrained(model_path, device_map="auto", torch_dtype=torch.bfloat16)
model = PeftModel.from_pretrained(base_model, "./output/llama3_instruct_lora")
tokenizer = AutoTokenizer.from_pretrained("./output/llama3_instruct_lora", use_fast=False, trust_remote_code=True)


for test_data in test_datas:
    formatted_test_input = f"<|im_start|>user{test_data}<|im_end|>\n<|im_start|>assistant\n"

    model.generation_config = GenerationConfig(
        eos_token_id=tokenizer.convert_tokens_to_ids("<|im_end|>"),
        pad_token_id=tokenizer.pad_token_id
    )

    inputs = tokenizer(formatted_test_input, return_tensors="pt").to(model.device)
    post_outputs = model.generate(**inputs, max_new_tokens=512)
    print(tokenizer.decode(post_outputs[0], skip_special_tokens=True))
