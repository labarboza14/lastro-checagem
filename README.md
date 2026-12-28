# Lastro

**Um caderno público de checagens com portaria automática: cada dado só vai ao ar depois de passar por regras editoriais, testes automatizados e verificação de integridade (`SHA-256`).**

[![Lastro CI](https://github.com/labarboza14/lastro-checagem/actions/workflows/ci.yml/badge.svg)](https://github.com/labarboza14/lastro-checagem/actions/workflows/ci.yml)

- **Site no ar:** [labarboza14.github.io/lastro-checagem](https://labarboza14.github.io/lastro-checagem/)
- **Repositório:** [github.com/labarboza14/lastro-checagem](https://github.com/labarboza14/lastro-checagem)
- **Custo de operação:** R$ 0 (repositório público + GitHub Pages + GitHub Actions + Astro + Python)
- **Mantenedora:** Glória Barboza (`@labarboza14`) · Florianópolis, SC

---

## Por que o nome *Lastro*?

Na economia e na engenharia, **lastro** é a base real que sustenta um valor ou uma estrutura. Em checagem de dados públicos, o lastro de uma afirmação é objetivo: **fonte oficial, arquivo original, data de consulta, pessoa que revisou e registro público do que mudou se houver correção**.

Muitas checagens publicam apenas a frase final e um selo. O **Lastro** deixa a cozinha aberta (**Docs-as-Code**): cada verificação é um arquivo versionado no Git e passa por uma esteira automática antes de virar página publicada.

---

## Comece por aqui (atalhos por perfil)

| Perfil | Onde começar |
| :--- | :--- |
| **Quero entender rápido (sem programar)** | Leia *Como funciona em 1 minuto*, *Glossário sem jargão* e abra o [site publicado](https://labarboza14.github.io/lastro-checagem/) |
| **Jornalista, estudante ou pesquisador(a)** | Veja o estudo de caso `LC-001` e *Como conferir o CSV você mesmo* |
| **Gestão de Projetos, Produto ou Recrutamento** | Comece por [`docs/01-discovery-e-project-charter.md`](docs/01-discovery-e-project-charter.md) e [`docs/02-planejamento-eap-ciclos-e-comunicacao.md`](docs/02-planejamento-eap-ciclos-e-comunicacao.md) |
| **Engenharia, QA, Dados ou Governança** | Leia [`docs/03-arquitetura-dados-e-adrs.md`](docs/03-arquitetura-dados-e-adrs.md), [`docs/04-governanca-qa-seguranca-e-raid.md`](docs/04-governanca-qa-seguranca-e-raid.md) e o *Post-mortem* em [`docs/05-runbook-postmortem-e-roadmap.md`](docs/05-runbook-postmortem-e-roadmap.md) |
| **Quero revisar o `LC-001` ou sugerir tema** | Veja *Como contribuir* e use o [template de Issue](.github/ISSUE_TEMPLATE/nova-checagem.md) ou o [checklist de PR](.github/PULL_REQUEST_TEMPLATE.md) |

---

## Como funciona em 1 minuto

Pense em uma **biblioteca pública com conferência automática na entrada**. Antes de colocar qualquer nova ficha na estante, o sistema checa quatro perguntas:

1. **Formato:** a ficha JSON segue o molde oficial (sem campo faltando ou digitado errado)?
2. **Governança:** existe fonte oficial ou primária? Se o item já estiver como publicado, a pessoa revisora é **diferente** de quem escreveu?
3. **Transparência de correção:** se for uma retificação (errata), o registro guarda o **antes** e o **depois** sem apagar o histórico?
4. **Integridade do arquivo:** a planilha anexada tem exatamente a impressão digital (`SHA-256`) declarada na ficha?

Se alguma resposta falhar, o deploy é **bloqueado automaticamente**.

| O Lastro é | O Lastro não é |
| :--- | :--- |
| Um laboratório de **governança editorial e rastreabilidade** | Um tribunal automático ou IA emitindo veredito sozinha |
| Uma esteira **determinística** (mesma entrada, mesmo resultado) | Um portal partidário ou canal de denúncias sensíveis |
| Um site **estático** sem login, banco de dados ou rastreamento | Um espaço privado (repositório público é aberto a qualquer pessoa) |

> **Dois limites importantes:** o `SHA-256` comprova que o arquivo versionado **não sofreu alteração** desde o registro — ele não prova sozinho que a fonte externa está livre de erro ou viés. Já a marcação `noindex` pede aos buscadores para não indexarem a página, mas **não restringe acesso** em um repositório público.

---

## Modelo híbrido: duas etiquetas distintas

Para demonstrar o fluxo editorial completo sem inventar contatos ou acusações sobre órgãos reais, cada registro recebe uma etiqueta explícita:

- **`Base Pública · FLN`** (`publico_florianopolis`): leituras metodológicas sobre bases públicas agregadas de Florianópolis, sem dados pessoais (LGPD). Enquanto aguarda segunda revisão humana (`status_workflow: revisao_editorial`), a página exibe aviso, mantém `noindex` e segura a emissão pública de `ClaimReview (JSON-LD)`.
- **`Sandbox Sintético`** (`sandbox_sintetico`): cenários fictícios criados para testar dupla revisão, direito de resposta simulado e errata com *diff* visual (**Antes / Depois**). Identificados como fictícios, com `noindex` e sem `ClaimReview`.

---

## Arquitetura resumida

```mermaid
flowchart LR
    A["Ficha da checagem<br/>(content/claims/*.json)"] --> C["Validador Python<br/>scripts/validate_claims.py"]
    B["Planilha oficial<br/>(content/evidence/*.csv)"] --> C
    D["Molde oficial<br/>(schema/claim.schema.json)"] --> C
    C --> E{"Regras + SHA-256<br/>estão válidos?"}
    E -- "Não" --> F["Pipeline falha e<br/>bloqueia o deploy"]
    E -- "Sim" --> G["11 testes automáticos<br/>(pytest)"]
    G --> H["Build estático<br/>(Astro 5)"]
    H --> I["GitHub Pages<br/>(somente push na main)"]
```

---

## Caso real em destaque: `LC-001` (Florianópolis, IBGE Cidades 2022)

O primeiro registro real mostra como **a régua de comparação muda a leitura do mesmo dado**:

![Distribuição de arborização de vias públicas em Santa Catarina e na Grande Florianópolis (IBGE 2022)](docs/assets/arborizacao_sc_2022.png)

- **Pergunta metodológica:** afirmar que Florianópolis está bem arborizada só por ficar entre as 100 primeiras cidades de Santa Catarina conta a história inteira?
- **Evidência:** `content/evidence/ibge_sc_arborizacao_2022.csv` (`295` municípios de SC, `2` colunas, `0` valores nulos e `0` nomes duplicados).
- **Florianópolis:** **`47,14%`** — **91º lugar entre 295 municípios de SC** (`90` acima, `204` abaixo; à frente de `69,2%` dos municípios do estado), mas **4.389º entre 5.571 no Brasil** (`4.388` municípios acima e `1.182` abaixo — à frente de `21,2%` do país).
- **Distribuição em SC (`n = 295`):** média `36,67%` (FLN `+10,47 p.p.`), mediana `34,75%` (FLN `+12,39 p.p.`), desvio-padrão amostral `20,36 p.p.`, Q1 `21,00%`, Q3 `50,34%`, IQR `29,35 p.p.`, mínimo `0,43%` (Paial), máximo `90,65%` (Caxambu do Sul), amplitude `90,22 p.p.` e `0` outliers pela regra `1,5 × IQR`. Empate em `292º` entre Anitápolis e Salete (`1,57%`).

| Recorte Grande Florianópolis (9 municípios) | Ranking em SC | Índice (2022) | Diferença vs. FLN |
| :--- | :---: | :---: | :---: |
| Antônio Carlos | `82º` | `48,68%` | `-1,54 p.p.` |
| **Florianópolis** | **`91º`** | **`47,14%`** | **`—`** |
| Governador Celso Ramos | `126º` | `38,15%` | `-8,99 p.p.` |
| Palhoça | `150º` | `34,53%` | `-12,61 p.p.` |
| Biguaçu | `188º` | `26,07%` | `-21,07 p.p.` |
| Águas Mornas | `195º` | `24,96%` | `-22,18 p.p.` |
| São Pedro de Alcântara | `249º` | `16,03%` | `-31,11 p.p.` |
| São José | `256º` | `14,74%` | `-32,40 p.p.` |
| Santo Amaro da Imperatriz | `260º` | `13,61%` | `-33,53 p.p.` |

*(Média simples do recorte de 9 municípios: `29,32%`; mediana: `26,07%`.)*

### A trava `SHA-256` em ação (caso real no histórico do CI)

Na execução **#7** do GitHub Actions (commit `543e93d`), o pipeline **bloqueou a publicação** por divergência de hash no CSV:

- **Original no Windows** (`CRLF`, sem quebra final · `5.684` bytes): `54f4b0523ff40a4af79c230013762085459f6b68dda96ad5551777597c45aa4b`
- **Versão salva pelo editor web do GitHub** (`LF` + `\n` final · `5.390` bytes): `674e9bead57813e89ba0e699725a94e3c967b6fd338e13b919167001f0e3c8e2`

Nenhum valor da tabela mudou — apenas bytes invisíveis de fim de linha (`295` bytes `\r` removidos e `1` byte `\n` adicionado ao final; saldo de `-294` bytes). A publicação passou na execução **#8** (commit `30e3ae7`, `26s`) depois de alinhar o registro ao hash exato do arquivo versionado.

---

## Como conferir a planilha você mesmo

Baixe `content/evidence/ibge_sc_arborizacao_2022.csv` e rode um destes comandos:

- **Windows (PowerShell):**
  ```powershell
  Get-FileHash .\ibge_sc_arborizacao_2022.csv -Algorithm SHA256
  ```
- **Linux:**
  ```bash
  sha256sum ibge_sc_arborizacao_2022.csv
  ```
- **macOS:**
  ```bash
  shasum -a 256 ibge_sc_arborizacao_2022.csv
  ```

Compare o código gerado (em letras minúsculas) com o campo `sha256` exibido na página do **`LC-001`**.

---

## Glossário rápido (sem jargão)

| Termo | Explicação simples |
| :--- | :--- |
| **JSON / JSON Schema** | O `.json` é a ficha organizada da checagem; o *Schema* é o gabarito que cobra campos obrigatórios e formato correto |
| **SHA-256 (hash)** | Impressão digital de 64 caracteres de um arquivo; mudar 1 único byte gera um código diferente |
| **CI/CD (GitHub Actions)** | Automação gratuita do GitHub que testa e publica o site a cada atualização |
| **pytest** | Conjunto de 11 testes automáticos que verificam se as travas editoriais continuam funcionando |
| **Errata / diff** | Correção transparente que mostra lado a lado o valor antigo (*Antes*) e o corrigido (*Depois*) |
| **Astro (site estático)** | Gerador que transforma JSON e CSV em páginas HTML rápidas, sem servidor rodando o tempo todo |
| **LGPD** | Lei Geral de Proteção de Dados; aqui restringe o acervo a bases agregadas ou dados sintéticos |

---

## Estrutura do repositório

```text
lastro-checagem/
├── .github/
│   ├── ISSUE_TEMPLATE/nova-checagem.md              # Sugestão guiada de novo tema/revisão
│   ├── PULL_REQUEST_TEMPLATE.md                     # Checklist automático para PRs
│   └── workflows/ci.yml                             # Validação -> pytest -> build -> GitHub Pages
├── content/
│   ├── claims/
│   │   ├── LC-001-arborizacao-florianopolis-2022.json   # Ativo (Base Pública · FLN)
│   │   ├── LC-002-anos-referencia-ibge-cidades.json     # Planejado/em inclusão (metodológico)
│   │   └── LC-006-fila-exames-pedra-azul.json           # Planejado/em inclusão (Sandbox + errata)
│   └── evidence/
│       └── ibge_sc_arborizacao_2022.csv                 # Base oficial agregada (295 municípios SC)
├── docs/                                                # Documentação completa do ciclo
│   ├── README.md                                        # Índice de navegação dos documentos
│   ├── assets/arborizacao_sc_2022.png                   # Gráfico duplo do estudo de caso LC-001
│   ├── 01-discovery-e-project-charter.md                # Problema, HMW, benchmark, OKRs e escopo
│   ├── 02-planejamento-eap-ciclos-e-comunicacao.md      # EAP, 4 ciclos (S1–S4), DoR/DoD e Go/No-Go
│   ├── 03-arquitetura-dados-e-adrs.md                   # C4, dicionário de dados e ADRs 001–007
│   ├── 04-governanca-qa-seguranca-e-raid.md             # Workflow, RACI, QA, LGPD e RAID Log
│   └── 05-runbook-postmortem-e-roadmap.md               # Operação, I1–I8, retrospectiva e roadmap
├── schema/
│   └── claim.schema.json                                # Contrato JSON Schema Draft 2020-12
├── scripts/
│   ├── __init__.py
│   └── validate_claims.py                               # Validador editorial e SHA-256
├── site/
│   ├── astro.config.mjs                                 # Static + base /lastro-checagem + inline CSS
│   ├── package.json                                     # Astro ^5.0.0
│   ├── public/mock-sources/                             # Fonte fictícia do LC-006 (em inclusão)
│   └── src/
│       ├── components/ArborizacaoScPanel.astro          # Painel calculado do CSV (em inclusão)
│       ├── pages/index.astro                            # Capa com resumo e lista de checagens
│       ├── pages/checagens/[slug].astro                 # Página individual auditável
│       └── styles/global.css                            # CSS próprio (sem framework externo)
├── tests/
│   └── test_validator.py                                # 11 testes unitários automatizados
└── requirements-dev.txt                                 # jsonschema[format]>=4.20 e pytest>=8.0
```

---

## Como executar localmente (opcional)

Requer **Python 3.12+** e **Node.js 22+**:

```bash
# 1. Instalar dependências Python e validar os contratos + SHA-256
pip install -r requirements-dev.txt
python -m scripts.validate_claims \
  --claims-dir content/claims \
  --schema schema/claim.schema.json \
  --evidence-dir content/evidence \
  --require-evidence-files

# 2. Rodar os 11 testes automatizados
python -m pytest -v

# 3. Rodar ou compilar o site estático
cd site
npm install
npm run dev      # prévia local
npm run build    # gera site/dist
```

---

## Como contribuir ou revisar o `LC-001`

1. **Desative a tradução automática** do navegador em `github.com` antes de editar arquivos pela web (ela pode mexer em indentação e palavras-chave).
2. **Suba arquivos `.csv` via upload bruto** — evite editar ou salvar CSVs no editor web para não converter o fim de linha (`CRLF → LF`).
3. **Quer atuar como segundo par de olhos do `LC-001`?** Abra uma *Issue* ou *Pull Request* revisando o CSV, o cálculo estatístico e a checagem LGPD.

---

## Perguntas frequentes

- **Precisa pagar para copiar e manter um projeto assim?** Não. Com repositório público no GitHub, Pages e Actions ficam no plano gratuito.
- **Por que o `LC-001` continua como "Revisão editorial"?** Porque a trava exige que autoria e revisão sejam pessoas distintas antes de publicar. Enquanto não entra uma segunda leitura humana, ele fica retido de propósito.
- **Por que não usar IA para dar o veredito final?** Porque julgamento editorial pede responsabilidade humana. A automação cuida do que é objetivo: formato, regras verificáveis, testes e integridade dos bytes.

---

*Encontrou algum erro de cálculo, redação ou link? Abra uma Issue — correção pública faz parte da própria proposta do Lastro.*
