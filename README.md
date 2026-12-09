# prompt-var-check

Small Python tool that checks LLM prompt templates before you send them.

Prompt bugs are easy to miss: a template uses `{context}` but the code never passes it, or the code passes `retrieved_docs` that the template never uses. This tool finds both.

## What it does
- Finds named placeholders in a `str.format` template (`{name}`, `{doc.title}`, `{items[0]}`).
- Ignores escaped braces (`{{` and `}}`), so JSON examples in prompts are safe.
- Reports **missing** variables (used but not given) and **unused** variables (given but not used).
- `safe_render()` renders the prompt or raises a clear error.
- Rejects positional placeholders (`{}` / `{0}`) so prompts stay readable.

## Use it
```python
from prompt_var_check import check, safe_render

template = "Use this context:\n{context}\n\nQuestion: {question}"
print(check(template, {"question": "What is RAG?"}).summary())
# missing: context

prompt = safe_render(template, {"question": "What is RAG?", "context": "..."})
```

CLI (exit code 1 when variables are missing, good for CI):
```
python -m prompt_var_check prompt.txt vars.json
```

## Tests
```
pip install pytest
python -m pytest -q
```

No dependencies beyond the Python standard library (3.9+).

## License
MIT
