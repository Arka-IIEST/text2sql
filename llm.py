import os, json
from groq import Groq
from pydantic import BaseModel, ValidationError
from dotenv import load_dotenv
load_dotenv()

client = Groq()
MODEL = os.environ["MODEL"]

def ask_json(system: str, user: str, model_cls: type[BaseModel], retries: int = 2) -> BaseModel:
    system += "\n\nRespond ONLY with JSON matching this schema:\n" + json.dumps(model_cls.model_json_schema())
    messages = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    for attempt in range(retries + 1):
        resp = client.chat.completions.create(
            model=MODEL, messages=messages, temperature=0,
            response_format={"type": "json_object"},
        )
        raw = resp.choices[0].message.content
        try:
            return model_cls.model_validate_json(raw)
        except ValidationError as e:
            # show the model its own mistake and ask it to fix it
            messages += [
                {"role": "assistant", "content": raw},
                {"role": "user", "content": f"That JSON was invalid: {e}. Return corrected JSON only."},
            ]
    raise RuntimeError(f"LLM failed to return valid {model_cls.__name__} after {retries+1} tries")