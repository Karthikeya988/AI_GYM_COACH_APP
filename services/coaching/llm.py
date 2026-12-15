# from services.config.workout_config import PROMPT



# class LLMCoach:

#     def __init__(self,groq_client):
#         self.client=groq_client
#         self.history=[]
#         self.system_prompt=PROMPT

#     def give_feedback(self,event,issue):
#         prompt=f"Event:{event}"
#         if issue:
#             prompt+=f"Form Issue:{issue}"

#         messages=[
#             {"role":"system","content":self.system_prompt},
#             *self.history[-10:],
#             {"role":"user","content":prompt}

#         ]
#         response=self.client.chat.completions.create(
#             model="llama-3.1-8b-instant",
#             messages=messages,
#             temperature=0.4

#         )
#         text=response.choices[0].message.content.strip()

#         self.history.append({"role":"assistant","content":text})

#         return text



from services.config.workout_config import PROMPT

MODELS = [
    "openai/gpt-oss-20b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-120b",
]


class LLMCoach:
    def __init__(self, groq_client):
        self.client = groq_client
        self.history = []
        self.system_prompt = PROMPT
        self._cache = {}

    def _fallback_feedback(self, event, issue):
        if issue:
            return issue
        fallbacks = {
            "workout_started": "Let's get started! Focus on clean form and steady breathing.",
            "set_completed": "Great set! Take a quick breather and get ready for the next one.",
            "workout_completed": "Awesome job! Workout complete—great effort today.",
        }
        return fallbacks.get(event, "Keep up the good form!")

    def give_feedback(self, event, issue):
        cache_key = (event, issue or "")
        if cache_key in self._cache:
            return self._cache[cache_key]

        prompt = f"Event: {event}"
        if issue:
            prompt += f" Form Issue: {issue}"

        messages = [
            {"role": "system", "content": self.system_prompt},
            *self.history[-4:],
            {"role": "user", "content": prompt},
        ]

        text = None
        for model_id in MODELS:
            try:
                response = self.client.chat.completions.create(
                    model=model_id,
                    messages=messages,
                    temperature=0.4,
                    max_tokens=45,
                )
                text = response.choices[0].message.content.strip()
                break
            except Exception:
                continue

        if not text:
            text = self._fallback_feedback(event, issue)

        self._cache[cache_key] = text
        self.history.append({"role": "user", "content": prompt})
        self.history.append({"role": "assistant", "content": text})

        return text

