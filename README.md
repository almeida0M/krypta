# krypta

CLI modular em Python para criptoanálise estatística automática de cifras clássicas e esquemas fracos comuns em desafios de Capture The Flag (CTFs).

Suporta **inglês (`en`)** e **português (`pt`)**, entrada via texto puro, **hex**, **base64** ou arquivo bruto (**raw bytes**), com detecção automática opcional (`--format auto`).

![krypta demo](docs/demo.gif)

---

## Instalação

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

---

## Uso rápido

### 1. Diagnóstico exploratório (`analyze`)
Exibe entropia de Shannon, Índice de Coincidência (IoC), proporção de ASCII imprimível, idioma provável ($\chi^2$), bytes mais frequentes e hipóteses de cifra:

```bash
krypta analyze "LXFOPVEFRNHR" --format text
krypta analyze --file desafio.bin --format raw
```

### 2. Quebra de XOR com chave repetida (`xor-crack`)
```bash
krypta xor-crack <ciphertext_base64> --format base64 --lang en --top 3
krypta xor-crack --file desafio.bin --format raw --lang pt
```

### 3. Quebra de cifra de Vigenère (`vigenere-crack`)
```bash
krypta vigenere-crack "<ciphertext>" --format text --lang en --top 3
krypta vigenere-crack --file cifra.txt --format text --lang pt
```

---

## Como a matemática funciona (sem mistério)

### 1. Teste Qui-Quadrado ($\chi^2$)
Mede o quão distante a frequência de letras de um candidato ($O_c$) está da frequência esperada do idioma real ($E_c$):

$$\chi^2 = \sum_{c} \frac{(O_c - E_c)^2}{E_c}$$

- Quanto **menor** o $\chi^2$, mais parecido com o idioma real.
- Para o ataque XOR, `chi_squared_bytes_score` também cobra a presença esperada de **espaços** e penaliza bytes de controle e símbolos raros.
- **Limitação:** o $\chi^2$ ignora a *ordem* das letras — `"ataque ao amanhecer"` e as mesmas letras embaralhadas recebem a mesma nota.

### 2. Log-probabilidade de n-gramas
Olha janelas deslizantes de 3 ou 4 letras (ex.: `"the"`, `"ing"`, `"que"`, `"ent"`), capturando a **ordem** que o $\chi^2$ não vê:

$$\text{score} = \sum_{i} \log_{10} P(g_i)$$

- Usamos $\log_{10}$ para somar em vez de multiplicar probabilidades minúsculas (evitando *underflow* para `0.0`).
- N-gramas ausentes recebem um *floor* negativo (`math.log10(0.01 / total)`) em vez de `0.0`, já que `0.0 = log10(1.0)` representaria 100% de certeza.

### 3. Distância de Hamming normalizada (XOR repetido)
Como $K \oplus K = 0$, fazer XOR entre dois blocos cifrados com a mesma chave **cancela a chave**:

$$C_1 \oplus C_2 = (P_1 \oplus K) \oplus (P_2 \oplus K) = P_1 \oplus P_2$$

Quando o tamanho do bloco bate com o tamanho real da chave (ou um múltiplo dele), a distância de Hamming por byte cai porque letras ASCII compartilham vários bits. O `krypta` estima os melhores tamanhos, quebra cada coluna como XOR de 1 byte e reduz períodos repetidos (`SEGREDOSEGREDO` → `SEGREDO`).

### 4. Índice de Coincidência (Vigenère)
Mede a probabilidade de sortear duas letras **iguais** ao acaso no texto:

$$\text{IoC} = \frac{\sum c_i(c_i - 1)}{N(N - 1)}$$

Em texto real, o IoC fica perto de `0.067` (EN) ou `0.075` (PT). Uma cifra de Vigenère *achata* o IoC global, mas quando dividimos o texto em $L$ colunas (onde $L$ é o tamanho real da chave), cada coluna é apenas uma Cifra de César — então o IoC de cada coluna volta para o valor de texto real.

### 5. Entropia de Shannon (`analyze`)
Mede a imprevisibilidade média em bits por byte (`0.0` a `8.0`, já que $2^8 = 256$ valores possíveis por byte):

$$H = -\sum p_i \log_2(p_i)$$

- Todos os bytes iguais → `0.0`
- Bytes aleatórios / AES / compressão → próximo de `8.0`

---

## Estrutura do projeto

```text
krypta/
├── pyproject.toml
├── .github/workflows/ci.yml
├── benchmarks/run_benchmark.py
├── src/krypta/
│   ├── cli.py              # Interface Typer + tabelas Rich
│   ├── io_utils.py         # Detecção/decodificação (auto/text/hex/base64/raw)
│   ├── scoring/
│   │   ├── frequencies.py  # Tabelas de letras e n-gramas (EN/PT)
│   │   ├── chi_squared.py  # χ² (texto e bytes com penalidades/espaço)
│   │   └── ngrams.py       # Log-probabilidade de trigramas/tetragramas
│   └── attacks/
│       ├── xor.py          # Distância de Hamming + XOR byte a byte
│       ├── vigenere.py     # IoC + deslocamento de César por coluna
│       └── analyze.py      # Entropia, IoC, frequências e hipóteses
└── tests/
```

---

## Benchmark

Resultados medidos com `.venv/bin/python benchmarks/run_benchmark.py` (Python 3.14):

| Ataque | Casos (EN + PT) | Acerto | Tempo médio |
| --- | --- | ---: | ---: |
| `xor-crack` | `ICE`, `KEY42`, `SECRET`, `CHAVE`, `SEGREDO` | **5/5 (100%)** | **371.04 ms** |
| `vigenere-crack` | `lemon`, `secret`, `crypto`, `chave`, `segredo` | **5/5 (100%)** | **51.63 ms** |

---

## Testes

```bash
pytest -v
```
