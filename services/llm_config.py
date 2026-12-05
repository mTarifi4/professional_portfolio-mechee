"""OpenAI model selection per task.

The GPT-6 models are reasoning models: they reject a custom temperature, so
those tasks tune reasoning effort instead.
"""

# Diagnostic checklists are the core product output, so they get the flagship model.
DIAGNOSIS_MODEL = "gpt-6.2-astra"
DIAGNOSIS_REASONING_EFFORT = "medium"

# Routing and search-query writing are narrow tasks; a fast, strong model keeps
# the latency they add to every request low.
SUPPORT_MODEL = "gpt-6.2-sol"
SUPPORT_REASONING_EFFORT = "low"

# Translation gains nothing from reasoning, and a non-reasoning model translates a
# full service procedure in well under half the time of GPT-6.2 Sol.
TRANSLATION_MODEL = "gpt-4.1"

TRANSCRIPTION_MODEL = "gpt-transcribe"
