# Desafio Final - Assistente Inteligente de Análise de Código

## Objetivo

Construir um assistente inteligente de análise de código que combina **todas as técnicas** aprendidas ao longo do curso de Prompt Engineering. Este projeto integrador permite que você aplique, de forma prática e unificada, os conceitos de cada capítulo em um cenário realista de revisão automatizada de código Python.

## Descrição

O desafio consiste em 6 exercícios progressivos, cada um focando em técnicas específicas do curso, todos aplicados ao domínio de análise e revisão de código:

### Exercício 1 - Análise Zero-shot e Role-based (`1-analise-zero-shot.py`)
**Técnicas:** Zero-shot prompting, Role prompting (Capítulo 1)

Crie um assistente de revisão de código usando abordagem zero-shot. Compare a qualidade da análise com e sem role prompting, onde o LLM atua como um revisor de código sênior.

### Exercício 2 - Few-shot + Chain of Thought (`2-analise-few-shot-cot.py`)
**Técnicas:** Few-shot learning, Chain of Thought (Capítulo 1)

Forneça exemplos de revisões anteriores (few-shot) e use Chain of Thought para raciocínio passo a passo. Compare três abordagens: few-shot apenas, CoT apenas, e a combinação de ambos. A saída deve ser JSON estruturado.

### Exercício 3 - Tree of Thoughts para Revisão Arquitetural (`3-analise-tot.py`)
**Técnicas:** Tree of Thoughts (Capítulo 1)

Analise código de múltiplas perspectivas arquiteturais usando Tree of Thoughts:
- Ramo 1: Análise de Segurança
- Ramo 2: Análise de Performance
- Ramo 3: Análise de Manutenibilidade

Cada ramo é uma chamada separada ao LLM, e os resultados são sintetizados em uma revisão consolidada.

### Exercício 4 - Pipeline de Prompt Chaining (`4-prompt-chain-review.py`)
**Técnicas:** Prompt Chaining (Capítulo 1)

Implemente um pipeline de 3 estágios:
1. **Identificação:** Encontrar todos os problemas no código
2. **Classificação:** Priorizar por severidade (critical, warning, info)
3. **Correção:** Gerar sugestões de correção para cada problema

O resultado final é salvo em `review_result.md`.

### Exercício 5 - Versionamento de Prompts (`5-prompt-versionado.py`)
**Técnicas:** Gerenciamento e versionamento de prompts com YAML (Capítulo 5)

Crie um sistema de versionamento de prompts usando arquivos YAML:
- **v1:** Prompt básico de revisão de código
- **v2:** Prompt aprimorado com foco em segurança

Carregue os prompts de um registro YAML e execute ambas as versões no mesmo código para comparar resultados.

### Exercício 6 - Avaliação Comparativa (`6-avaliacao-comparativa.py`)
**Técnicas:** Avaliação pairwise, LLM-as-Judge (Capítulo 7)

Compare os prompts v1 e v2 do exercício anterior usando LLM-as-Judge:
- Avaliação pairwise em múltiplas amostras de código
- Cálculo de taxa de vitória (win rate) para cada versão
- Relatório detalhado com justificativas

## Configuração do Ambiente

### 1. Criar e Ativar Ambiente Virtual

```bash
cd 8-desafio

# Criar ambiente virtual
python -m venv venv

# Ativar ambiente virtual
# No macOS/Linux:
source venv/bin/activate

# No Windows:
venv\Scripts\activate
```

### 2. Instalar Dependências

```bash
pip install -r requirements.txt
```

### 3. Configuração das Variáveis de Ambiente

```bash
# Copiar arquivo de exemplo
cp .env.example .env

# Editar o arquivo .env e adicionar sua chave
# OPENAI_API_KEY=sua_chave_aqui
```

### 4. Executar os Exercícios

```bash
# Executar cada exercício individualmente
python 1-analise-zero-shot.py
python 2-analise-few-shot-cot.py
python 3-analise-tot.py
python 4-prompt-chain-review.py
python 5-prompt-versionado.py
python 6-avaliacao-comparativa.py
```

## Critérios de Avaliação

| Critério | Peso | Descrição |
|----------|------|-----------|
| **Aplicação das técnicas** | 30% | Uso correto e efetivo de cada técnica de prompt engineering |
| **Qualidade dos prompts** | 25% | Clareza, especificidade e eficácia dos prompts criados |
| **Integração** | 20% | Capacidade de combinar múltiplas técnicas de forma coerente |
| **Análise comparativa** | 15% | Qualidade da comparação entre abordagens diferentes |
| **Código e organização** | 10% | Clareza do código, documentação e estrutura do projeto |

## Estrutura de Arquivos

```
8-desafio/
├── README.md
├── requirements.txt
├── .env.example
├── utils.py
├── 1-analise-zero-shot.py
├── 2-analise-few-shot-cot.py
├── 3-analise-tot.py
├── 4-prompt-chain-review.py
├── 5-prompt-versionado.py
├── 6-avaliacao-comparativa.py
└── prompts/
    ├── registry.yaml
    └── code-reviewer/
        ├── v1/
        │   └── prompt.yaml
        └── v2/
            └── prompt.yaml
```
