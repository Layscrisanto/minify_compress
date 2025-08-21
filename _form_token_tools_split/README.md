# Form Token Tools

Form Token Tools é uma biblioteca para compressão, descompressão e análise de formulários em JSON, 
otimizando o uso de tokens em LLMs. A ferramenta permite reduzir custos e tempo de processamento, 
mantendo a integridade total dos dados.

## Funcionalidades
- Compressão de formulários JSON com minificação de chaves e reutilização de contexto.
- Descompressão reversível sem perda de informações.
- Contagem de tokens para medir eficiência.
- CLI (Command-Line Interface) para facilitar o uso via terminal.

## Estrutura do Projeto
```
│── form_token_tools/
│   ├── __init__.py
│   ├── core.py
│   ├── utils.py
│   ├── cli.py
│── tests/
│   ├── test_core.py
│── README.md
│── requirements.txt
│── CHANGELOG.md
```

## Instalação
Clone o repositório e instale as dependências:
```bash
git clone
cd form_token_tools_split
pip install -r requirements.txt
```

## Uso
### Compressão
```bash
python -m form_token_tools.cli --compress --in "arquivo.extensao" --out "arquivo_compacto.extensao" --backend hf --hf-name "Qwen/Qwen2.5-3B-Instruct" --no-blocks --term-min-len 13 --term-min-freq 2 --term-max 8000 --normalize-ws --print-stats
```

### Descompressão
```bash
python -m form_token_tools.cli --decompress --in "arquivo_compacto.extensao" --out "arquivo_restaurado.extensao" --backend hf --hf-name "Qwen/Qwen2.5-3B-Instruct"

```

### Comparação e Estatísticas
```bash
$hf="Qwen/Qwen2.5-3B-Instruct"; function CT($f){ python -m form_token_tools.cli --compress --in "$f" --out NUL --backend hf --hf-name "$hf" --no-terms --no-blocks --no-recode-ids --no-recode-dates --print-stats 2>&1 | ConvertFrom-Json }; $o=CT "arquivo.extensao"; $c=CT "arquivo_compacto.extensao"; $r=CT "arquivo_restaurado.extensai"; [ordered]@{original_tokens=$o.base_tokens; compact_tokens=$c.base_tokens; restored_tokens=$r.base_tokens; gain_vs_original=$o.base_tokens-$c.base_tokens} | ConvertTo-Json

```

# Minificar HTML

```bash
python -m form_token_tools.cli --compress --in "site.html" --out "site.min.html" --minify auto --no-terms --no-blocks --no-recode-ids --no-recode-dates --backend hf --hf-name "Qwen/Qwen2.5-3B-Instruct" --print-stats
```

# Minificar CSS

```bash
 python -m form_token_tools.cli --compress --in "styles.css" --out "styles.min.css" --minify css --keep-css-licenses --no-terms --no-blocks --no-recode-ids --no-recode-dates --backend hf --hf-name "Qwen/Qwen2.5-3B-Instruct" --print-stats
```

# Minificar JS

```bash
python -m form_token_tools.cli --compress --in "app.js" --out "app.min.js" --minify js --no-terms --no-blocks --no-recode-ids --no-recode-dates --backend hf --hf-name "Qwen/Qwen2.5-3B-Instruct" --print-stats
```


## Requisitos
- Python 3.8+
- Bibliotecas listadas em `requirements.txt`
