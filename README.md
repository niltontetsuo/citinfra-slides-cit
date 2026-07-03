# citinfra_project_template

Template para criação de agentes de IA no **Claude Code**, contendo a estrutura básica, convenções e diretrizes necessárias para configurar e utilizar um agente dentro deste padrão.

## Sumário

- [Visão geral](#visão-geral)
- [Pré-requisitos](#pré-requisitos)
- [Quick start](#quick-start)
- [Estrutura `.claude/`](#estrutura-claude)
  - [Diretórios](#diretórios)
  - [Convenção de nomenclatura](#convenção-de-nomenclatura)
  - [Exemplo mínimo de arquivo](#exemplo-mínimo-de-arquivo)
  - [Arquivos de configuração](#arquivos-de-configuração)
  - [Hierarquia de settings](#hierarquia-de-settings)
- [Diretório `docs/`](#diretório-docs)
- [CLAUDE.md](#claudemd)
  - [Estrutura recomendada](#estrutura-recomendada)
  - [Exemplo prático](#exemplo-prático)
- [Avançado](#avançado)
  - [Segurança e secrets](#segurança-e-secrets)
  - [Integrações externas (MCPs)](#integrações-externas-mcps)
  - [Ownership e contribuição](#ownership-e-contribuição)
  - [Compatibilidade de versão](#compatibilidade-de-versão)
- [Referências](#referências)

---

## Visão geral

Este template organiza tudo o que o Claude Code precisa para operar dentro de um projeto: subagentes especializados, comandos reutilizáveis, regras globais, skills complexas e a documentação de contexto (`CLAUDE.md`).

Estrutura resumida de um projeto que usa este template:

```
meu-projeto/
├── .claude/
│   ├── agents/
│   ├── commands/
│   ├── rules/
│   ├── skills/
│   │   └── citinfra-skill-<nomedoskill>/
│   ├── settings.json
│   └── settings.local.json
├── docs/
└── CLAUDE.md
```

---

## Pré-requisitos

- **Claude Code instalado** — instalador nativo (recomendado, sem dependência de Node.js) ou via npm (requer Node.js 18+). Guia oficial: [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup)
- **Conta com acesso ao Claude Code** — plano Pro, Max, Team, Enterprise ou Console (a conta gratuita do Claude.ai não dá acesso ao Claude Code)
- **Conexão com internet** — o Claude Code depende da API da Anthropic
- **Git** configurado, para versionamento do projeto e do template

---

## Quick start

1. Clone este template para o repositório do seu novo agente.
2. Renomeie os placeholders (`<nomedoskill>`, nomes de agentes/commands) para refletir o caso de uso real.
3. Preencha o `CLAUDE.md` com o contexto do projeto (stack, propósito, regras — veja a [seção dedicada](#claudemd)).
4. Rode `claude` na raiz do projeto e valide que o agente reconhece a estrutura (`/agents`, `/mcp` e comandos customizados devem aparecer disponíveis).

---

## Estrutura `.claude/`

> Referência oficial: [code.claude.com/docs/pt/claude-directory](https://code.claude.com/docs/pt/claude-directory)

### Diretórios

| Diretório | Função | Quando usar |
|---|---|---|
| `agents/` | Define um **subagent** especializado, com ferramentas próprias | Quando uma tarefa exige um agente dedicado, com escopo e permissões isoladas do agente principal |
| `commands/` | Prompts de arquivo único (mesmo mecanismo de uma skill) | Tarefas diretas, com prompt simples, sem múltiplas fases ou sub-fluxos |
| `rules/` | Instruções com escopo de tópico, carregadas em **toda execução**, opcionalmente restritas a um caminho (path gate) | Convenções globais do projeto: padrão de commit, segurança, idioma de resposta |
| `skills/<citinfra-skill-nomedoskill>/` | Prompts reutilizáveis, invocados via `/nome` ou auto-invocados pelo contexto | Fluxos complexos: múltiplas fases, condicionais, subagentes paralelos ou integração entre múltiplos sistemas |

**Regra prática para decidir onde colocar uma instrução:**
- É simples e direta? → `commands/`
- É uma regra que vale para qualquer tarefa no projeto? → `rules/`
- Precisa de várias etapas, decisões ou orquestração? → `skills/`
- Precisa de um agente com ferramentas/permissões próprias? → `agents/`

### Convenção de nomenclatura

- Skills seguem obrigatoriamente o padrão `citinfra-skill-<nomedoskill>` (ex.: `citinfra-skill-deploy-gcp`), para diferenciar skills do time de outras skills públicas/plugins.
- Agents e commands devem usar nomes descritivos em `kebab-case`, sem o prefixo `citinfra-` (ex.: `agents/db-migration-reviewer.md`, `commands/gerar-changelog.md`).

### Exemplo mínimo de arquivo

Estrutura básica de um arquivo em `commands/`:

```markdown
---
description: Gera um resumo executivo do último deploy
---

Você é um assistente de DevOps. Analise o log de deploy fornecido e produza
um resumo de até 5 linhas, destacando: status, duração, e eventuais falhas.
```

A mesma lógica (front-matter + prompt) se aplica a `agents/`, com a adição de campos como `tools` para restringir quais ferramentas o subagent pode usar.

### Arquivos de configuração

| Arquivo | Função | Versionado no Git? |
|---|---|---|
| `settings.json` | Configurações específicas do projeto | Sim |
| `settings.local.json` | Configurações locais — usar para **secrets e senhas** | Não (está no `.gitignore`) |

### Hierarquia de settings

As configurações são carregadas em camadas, da mais específica para a mais geral. Em caso de conflito, **a camada mais específica prevalece**:

```
1. settings.local.json         (local, específico da sua máquina)
        ↓ sobrepõe
2. settings.json (projeto)     (específico deste repositório)
        ↓ sobrepõe
3. settings.json (instalação do Claude Code) (configuração global)
```

Ou seja: se uma mesma chave existir nos três arquivos, vale o valor definido em `settings.local.json`.

---

## Diretório `docs/`

Reúne os documentos e arquivos de referência que trazem **contexto de negócio e conhecimento de domínio** para o agente — algo que ele não teria apenas lendo o código (ex.: especificações, decisões de arquitetura, glossários, runbooks).

---

## CLAUDE.md

O `CLAUDE.md` é o manual de instruções e contexto do projeto, **exclusivo para a IA** — diferente do `README.md`, que é escrito para humanos.

Como cada sessão do Claude Code começa "em branco" (sem memória de sessões anteriores), o `CLAUDE.md` funciona como memória persistente: é ele que faz o onboarding do agente e o ensina a trabalhar corretamente dentro daquele repositório específico.

### Estrutura recomendada

O `CLAUDE.md` deve cobrir três pilares:

1. **O Quê — Stack e Arquitetura**
   Quais tecnologias o projeto usa? Como os diretórios estão organizados? Se for um monorepo, onde ficam os pacotes compartilhados e onde ficam as aplicações?

2. **O Porquê — Propósito**
   Qual é o objetivo do sistema e qual é a função de cada parte do código? Isso dá ao Claude contexto de negócio para propor soluções mais alinhadas.

3. **O Como — Regras e Execução**
   Como o Claude deve trabalhar na prática? Quais os comandos exatos para instalar dependências, rodar testes ou compilar (ex.: "use `bun` em vez de `npm`")? Quais padrões arquiteturais, convenções de nomenclatura e regras de estilo não devem ser quebrados?

### Exemplo prático

```markdown
# Projeto Dashboard Analytics
Este é o front-end principal para o painel de clientes.

## Stack
- React 18, Next.js (App Router), TypeScript, Tailwind CSS.

## Comandos
- Instalar dependências: `pnpm install`
- Rodar testes: `pnpm test` (sempre rode os testes após alterar componentes)
- Verificação de tipos: `pnpm typecheck`

## Regras de Código e Comportamento
- Simplicidade em primeiro lugar: não crie abstrações se não for estritamente necessário.
- Nunca use `any` ou `@ts-ignore` no TypeScript.
- Se encontrar código morto não relacionado à sua tarefa atual, apenas avise — não o delete.
- Siga o padrão de imports absolutos (ex.: `@/components/...`).
```

---

## Avançado

> Conteúdo operacional e de governança — necessário para times que vão manter ou escalar o template, não para o uso do dia a dia.

### Segurança e secrets

- Nunca commitar secrets, mesmo em `settings.local.json` local — preferir integração com um gerenciador de secrets (ex.: Secret Manager) quando o agente precisar de credenciais em runtime.
- Revisar periodicamente o `.gitignore` para garantir que `settings.local.json` e quaisquer diretórios de cache/credenciais permaneçam fora do controle de versão.
- Tratar tokens de MCPs (Jira, Google Drive, etc.) com o mesmo cuidado de uma senha de produção.

### Integrações externas (MCPs)

- Conexões com sistemas externos (Jira, Google Drive, Slack, etc.) são configuradas fora da estrutura `.claude/` do projeto, no nível de instalação do Claude Code ou da conta.
- Ao criar um `agent` ou `skill` que dependa de um MCP específico, documentar essa dependência no próprio arquivo (front-matter ou comentário), para que quem for reutilizar saiba o que precisa estar conectado.

### Ownership e contribuição

- Definir um responsável (ou squad) pela manutenção deste template, para receber propostas de mudança na estrutura base.
- Alterações que afetem `rules/` ou a hierarquia de `settings` têm impacto em todos os projetos que herdam o template — tratar como *breaking change* e comunicar antes de propagar.

### Compatibilidade de versão

- Este template foi validado contra a documentação oficial do Claude Code disponível em [code.claude.com/docs/en/setup](https://code.claude.com/docs/en/setup). Como o produto evolui rapidamente, revisar a documentação oficial ao atualizar este template.
- Registrar aqui a versão do Claude Code usada na última validação, para facilitar o diagnóstico de incompatibilidades futuras.

---

## Referências

- [Documentação oficial — Estrutura `.claude/` (Claude Code)](https://code.claude.com/docs/pt/claude-directory)
- [Documentação oficial — Setup e requisitos do Claude Code](https://code.claude.com/docs/en/setup)
