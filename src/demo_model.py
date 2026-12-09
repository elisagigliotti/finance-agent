"""Select the inference backend without loading a model at dashboard startup."""

import os
from threading import Lock
import streamlit as st
from src.llm import LLM, OllamaLLM

UNSLOTH_ID = "unsloth/gemma-4-E4B-it"


def model_options():
    return [UNSLOTH_ID] if os.environ.get("FINANCE_DEMO_BACKEND") == "unsloth" else ["qwen2.5:3b", "gemma4:e4b"]


class SharedModel:
    def __init__(self, model):
        self.model = model
        self.lock = Lock()

    def complete(self, *args, **kwargs):
        with self.lock:
            return self.model.complete(*args, **kwargs)


@st.cache_resource(show_spinner="Loading the notebook model")
def gpu_model():
    return SharedModel(LLM(UNSLOTH_ID, max_seq_length=8192))


def get_model(model_id):
    return gpu_model() if model_id == UNSLOTH_ID else OllamaLLM(model_id, host=os.environ.get("FINANCE_OLLAMA_URL", "http://127.0.0.1:11434"))
