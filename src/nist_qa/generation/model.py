from time import perf_counter

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer, set_seed

from ..config import C, P, check
from ..schemas import GenerationTrace

G = C["generation"]


class LocalLLM:
    model = None

    def load(self):
        if self.model is not None:
            return self
        start = perf_counter()
        set_seed(G["seed"])
        device = G["device"]
        if device == "auto":
            device = "cuda" if torch.cuda.is_available() else "cpu"
        name = G["model_name"]
        self.tokenizer = AutoTokenizer.from_pretrained(name, cache_dir=P["model_cache"])
        self.model = (
            AutoModelForCausalLM.from_pretrained(
                name,
                cache_dir=P["model_cache"],
                torch_dtype=torch.float16 if device == "cuda" else torch.float32,
            )
            .to(device)
            .eval()
        )
        self.limit = self.model.config.max_position_embeddings
        self.load_seconds = perf_counter() - start
        return self

    def render(self, messages):
        return self.tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )

    def count(self, text):
        return len(self.tokenizer.encode(text, add_special_tokens=False))

    @torch.inference_mode()
    def generate(self, messages, max_new_tokens=None):
        self.load()
        prompt = self.render(messages)
        inputs = self.tokenizer(
            prompt, return_tensors="pt", add_special_tokens=False
        ).to(self.model.device)
        n = inputs.input_ids.shape[-1]
        budget = max_new_tokens or G["max_new_tokens"]
        check(n + budget <= self.limit, "Prompt exceeds model capacity")

        def sync():
            if self.model.device.type == "cuda":
                torch.cuda.synchronize()

        sync()
        t = perf_counter()
        new = self.model.generate(**inputs, do_sample=False, max_new_tokens=budget)[
            0, n:
        ]
        sync()
        return GenerationTrace(
            prompt=prompt,
            input_tokens=n,
            output_tokens=len(new),
            generation_ms=(perf_counter() - t) * 1000,
            raw_model_output=self.tokenizer.decode(new, skip_special_tokens=True),
        )
