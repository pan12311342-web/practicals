import json
from pathlib import Path
print('Автоматичний запуск оцінювання потребує GEMINI_API_KEY та побудованого index/.')
print('Набір тестів:', len(json.loads(Path('eval/cases.json').read_text(encoding='utf-8'))))
print('Метрики: expected document in context, correctness, grounding, citations, refusal; errors split into retrieval/generation.')
