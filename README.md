# rag-uno

RAG em Python para tirar dúvidas sobre as regras oficiais do Uno.

Pipeline: carrega regras (`.md`/`.txt`/`.pdf`) → divide por seção → recupera com BM25 → (opcional) Claude responde citando as seções.

## Uso

```bash
pip install -e ".[dev]"          # extras: .[llm] (Claude), .[pdf]
rag-uno "Posso jogar Mais 4 em cima de Mais 2?"
```

Sem `ANTHROPIC_API_KEY` o programa mostra apenas os trechos recuperados. Com a chave (veja `.env.example`) e `pip install -e ".[llm]"`, gera uma resposta fundamentada.

## Regras oficiais
`data/regras_resumo.md` é uma paráfrase para demonstração. Coloque o PDF/texto oficial em `data/raw/` (ignorado pelo git, por ser material com direitos autorais).

## Testes
```bash
pytest
```
